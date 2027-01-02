"""One deterministic tick of the slice: intents, then bodies, then fire, then physics (the tile spec's tick order).

No clock and no IO here: ``Sim.step`` takes the tick's intents and runs exactly one tick of the engine's
``Simulation``, so the same intents give the same state, which is what replay checks (``replay``). The server paces it
to the wall clock from outside. The fire and the body's heat only decide; every change to the world is a record the
tick hands to ``Simulation.step``, which applies them through the applier in one write window, then runs physics.
"""

from __future__ import annotations

import hashlib
import math
import struct
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import astuple, replace

import numpy as np

from maxim_overdrive import data
from simcore.core.applier import Outcome
from simcore.core.body.needs.registry import NeedRegistry
from simcore.core.checks import shown
from simcore.core.frames import CellFrame
from simcore.core.fuel import FuelStore
from simcore.core.intents import RECORD_KIND_OF, V0_IGNITE_RADIUS_M, Action, Extinguish, Ignite, LogRecord
from simcore.core.intents import Strike as StrikeAction
from simcore.core.scene import Box
from simcore.core.simulation import SimConfig, Simulation
from simcore.core.world import HeatSource, World
from slice2_server import ai, alley, heat_debt, los, nav, npc, room
from slice2_server.body import Body, Cells, Command, blocked, check_no_tunnelling, impulse, step
from slice2_server.config import NPC_STATES, SliceConfig
from slice2_server.data_center import DataCenter
from slice2_server.fire import Decision, Fire, Fuel, FuelMaterial, Point, fuels_from, nearest_point
from slice2_server.intents import Ask, Intent, Kindle, Move, Say, Strike
from slice2_server.reach import nearest_in_front

CHEST_M = 1.0  # where on the body radiation and air temperature are read, above the feet
PLAYER, FIRE = 1, 2  # the records' actor ids; a tick's records are handed over in the log's key order
TICK_US = 100_000
# Physics on every tick (the engine's default is every fifth). Not for the numbers: the same scripted run gives the
# same event ticks at both cadences (review, 2026-11-23). For the digest: at one tick per physics step the engine
# carries no source history from tick to tick, so ``Sim.digest`` covers every state a later tick depends on. At five,
# the exposure's segments outlive a tick and nothing outside the engine can read them, so two diverged runs could
# share a digest. The engine's own per-tick digest (step 5a, PR 4b) ends the reason.
ENGINE = SimConfig(tick_us=TICK_US, physics_every=1)


class Sim:
    def __init__(self, config: SliceConfig, *, dx_m: float = 0.2, tick_s: float = 0.1) -> None:
        if round(tick_s * 1_000_000) != TICK_US:
            raise ValueError(f"the slice runs the engine's {TICK_US} us tick, not {tick_s} s")
        check_no_tunnelling(config.body, tick_s, dx_m)
        self.config, self.tick_s, self.tick = config, tick_s, 0
        scene, table = alley.scene(), data.materials()
        store = FuelStore.of(data.fuel_catalogue())  # empty: the slice places no fuel, but every world has a store
        self._world = World(scene.build(table, dx_m=dx_m), limits=data.action_limits(), fuel=store)  # read: sources
        self._engine = Simulation(self._world, config=ENGINE, needs=NeedRegistry(tick_us=ENGINE.tick_us))  # no need
        self._pending: list[tuple[int, str, Action]] = []  # this tick's records: actor, target, action
        self._seq = {PLAYER: 0, FIRE: 0}
        self.body = Body(*alley.SPAWN_M, feet_z=alley.FLOOR_TOP_M)
        self.command = Command()
        self.heat = heat_debt.start(config.heat)
        self._passing = frozenset(table.by_name[name].id for name in los.PASSING)
        self.fire = Fire(config.fuel.fire, _fuels(config, scene.primitives, table), sight=self._sight)
        self._check_fits_the_limits()
        v = config.npc.vendor
        self.vendor = Body(v.stall_x, v.stall_y, feet_z=alley.FLOOR_TOP_M, yaw=math.pi)
        # What the vendor is doing and what about (``npc.Doing``). Its state is the simulation's (in ``numbers``); the
        # target and the refuge come from each tick's decision, derived, so they never enter the digest.
        self.vendor_doing, self.charges = npc.Doing("idle"), v.charges
        self.dc = DataCenter(config)  # the room's air, the fan, the rack, the tank and the AI behind the wall
        self._douse_by: dict[str, str] = {}  # who asked for each douse the fire hasn't committed yet: vendor or ai
        cells = Cells(self.frame.solid, self.frame.dx_m)
        # The field the vendor walks by (``nav``); a cache of what the cells decide, so never in the digest.
        self._nav = nav.Nav(cells, self.vendor.feet_z, config.body)
        for spot, (x, y) in (("stall", (v.stall_x, v.stall_y)), ("safe spot", (v.safe_x, v.safe_y)),
                             ("far safe spot", (v.safe_end_x, v.safe_end_y))):  # fmt: skip
            if blocked(cells, x, y, self.vendor.feet_z, config.body):
                raise ValueError(f"the vendor's {spot} ({x}, {y}) is inside a solid")
            # A free point on a square the body can't stand at the centre of has no route, and the vendor would slide
            # straight at it and pin, as in session 1 (fix pass review, EX1).
            if not self._nav.reaches((v.stall_x, v.stall_y), nav.Goal(point=(x, y))):
                raise ValueError(f"the vendor's {spot} ({x}, {y}) has no route from its stall")

    def _check_fits_the_limits(self) -> None:
        limits, radius = self._engine.limits, self.config.fuel.fire.source_radius_m
        lowest, highest = V0_IGNITE_RADIUS_M  # v0 `ignite`'s bounds, frozen with its vocabulary (O224 R4)
        if not lowest <= radius <= highest:
            raise ValueError(f"fire.source_radius_m {radius} is outside the action limits")
        for fuel in self.fire.fuels.values():
            if fuel.peak_power_w() > limits.max_power_w:
                raise ValueError(f"the {fuel.name} would burn at {fuel.peak_power_w():.0f} W, over the action limits")
        st = self.config.strike
        if not limits.min_sigma_m <= st.sigma_m <= limits.max_sigma_m:
            raise ValueError(f"strike.sigma_m {st.sigma_m} is outside the action limits")
        if max(st.energy_j, st.overdrive_energy_j) > limits.max_energy_j:
            raise ValueError(f"a strike's energy is over the action limits' {limits.max_energy_j:.0f} J")

    @property
    def sources(self) -> Mapping[str, HeatSource]:
        """The world's heat sources, read-only: what the fire's decisions became in the world."""
        return self._world.sources

    @property
    def frame(self) -> CellFrame:
        return self._engine.frames.latest.cells

    def step(self, intents: Sequence[Intent]) -> list[dict[str, object]]:
        """One tick. Returns the events it caused, for the client and the session log."""
        events = [e for intent in intents if (e := self._take(intent)) is not None]
        frame = self.frame
        command = self._effective(self.command)
        cells = Cells(frame.solid, frame.dx_m)
        step(self.body, command, cells, self.config.body, self.tick_s)
        events += self._vendor_step(cells)
        events += self._ai_step()
        self._heat_body(command)
        decisions, fire_events = self.fire.step(self.tick_s)
        drawn = self._ventilate(decisions)
        for decision in decisions:
            self._apply(decision, drawn.get(decision.region, 0.0))
        events += fire_events + self._after_fire(fire_events)
        self._run_engine_tick(events)
        self.tick += 1
        return events

    def _submit(self, actor: int, target: str, action: Action) -> None:
        self._pending.append((actor, target, action))

    def _run_engine_tick(self, events: list[dict[str, object]]) -> None:
        """Hand the tick's records to the engine, which applies them and runs physics in one window, and check each
        was applied: reach and powers were checked against the limits before submitting, so a refusal is a bug."""
        records = []
        for actor, target, action in self._pending:
            self._seq[actor] += 1
            kind = RECORD_KIND_OF[type(action)]
            records.append(LogRecord(self._engine.tick, 0, actor, self._seq[actor], kind, target, action))
        self._pending = []
        records.sort(key=lambda r: r.key)
        report = self._engine.step(records)
        for record, outcome in zip(records, report.outcomes, strict=True):
            if not outcome.success:
                raise RuntimeError(f"the applier refused the {record.kind} on the {record.target}: {outcome.error}")
        strikes = iter(o for r, o in zip(records, report.outcomes, strict=True) if r.kind == "strike")
        for event in events:
            if event["what"] == "strike" and event["ok"]:
                event["destroyed_m3"] = _destroyed_m3(next(strikes))

    def _take(self, intent: Intent) -> dict[str, object] | None:
        if isinstance(intent, Move):
            self.command = intent.command
            return None
        if isinstance(intent, Kindle):
            return self._kindle()
        if isinstance(intent, Strike):
            return self._strike()
        if isinstance(intent, Say):
            return None  # words reach the voices on the server, never the simulation
        if isinstance(intent, Ask):  # the server's mapping of words the AI heard: a request it weighs, and a reply
            self.dc.hear(intent.act, answered=intent.answered)
            return {"type": "event", "what": "ai_heard", "act": intent.act}
        raise TypeError(f"not an intent: {type(intent).__name__}")  # a programming error: intents are parsed first

    def _effective(self, command: Command) -> Command:
        """A tripped body has no Overdrive and runs slow."""
        if not self.heat.tripped:
            return command
        return replace(command, effort=command.effort * self.config.heat.tripped_speed_factor, overdrive=False)

    def _chest(self) -> Point:
        return (self.body.x, self.body.y, self.body.feet_z + CHEST_M)

    def _heat_body(self, command: Command) -> None:
        heat_debt.step(
            self.heat,
            self.config.heat,
            overdrive=command.overdrive,  # on while held, moving or not (owner, 2026-11-24)
            air_c=air_mean_c(self.frame, self._chest(), self.config.heat.sense_radius_m),
            radiant_w_m2=self.fire.flux_at(self._chest()),
            in_puddle=alley.in_puddle(self.body.x, self.body.y),
            dt=self.tick_s,
        )

    def _sight(self, source: str, a: Point, b: Point, target: str | None) -> bool:
        """Radiation's line of sight through the cells as they are now (``los.py``)."""
        f = self.frame
        own = frozenset(f.regions[name].id for name in (source, target) if name is not None)
        return los.clear(f.material, f.fields["region_id"], f.dx_m, a, b, passing=self._passing, own=own)

    def _ventilate(self, decisions: Sequence[Decision]) -> dict[str, float]:
        """The data center's air over the tick, with the fires as they burn this tick held over it; returns the heat
        the fan takes from each fire, which leaves its convective power for the cells (``room.py``, the books)."""
        rf = self.config.fuel.fire.radiant_fraction
        burning = [d for d in decisions if not d.out]
        plumes = tuple(_plume(self.fire.fuels[d.region], d.power_w, rf) for d in burning)
        drawn = self.dc.ventilate(plumes, self.tick_s)
        return {d.region: w for d, w in zip(burning, drawn, strict=True)}

    def _apply(self, decision: Decision, drawn_w: float) -> None:
        if decision.out:
            action: Ignite | Extinguish = Extinguish()
        else:
            # The cells get the convective share only: the radiated share (radiant_fraction) leaves the flame,
            # some of it reaching skins and bodies (fire.flux_at), the rest exported unreceived, as the tile spec
            # books flame radiation. Without the debit, radiation would add energy on top of the world's.
            fire = self.config.fuel.fire
            # The fan's draw leaves too, into the room (``_ventilate``); it is never more than the convective share.
            action = Ignite(decision.power_w * (1.0 - fire.radiant_fraction) - drawn_w, fire.source_radius_m)
        self._submit(FIRE, decision.region, action)  # powers were checked against the limits at start

    def _kindle(self) -> dict[str, object]:
        burnable = ((n, f.bounds) for n, f in self.fire.fuels.items() if not f.burnt_out)
        target = nearest_in_front(self.body, burnable, self.config.kindle.reach_m)
        if target is None:
            return {"type": "event", "what": "kindle", "ok": False, "error": "nothing that burns within reach"}
        why_not = self.fire.kindle(target)
        return {"type": "event", "what": "kindle", "region": target, "ok": why_not is None, "error": why_not}

    def _strike(self) -> dict[str, object]:
        """Hit the nearest named solid in front: cracks where it lands; in Overdrive, harder, with heat and recoil."""
        s, b = self.config.strike, self.body
        solids = (
            (n, r.footprint.bounds_m)
            for n, r in self.frame.regions.items()
            if r.solid and n != "floor" and r.cells.any()
        )
        target = nearest_in_front(b, solids, s.reach_m)
        if target is None:
            return {"type": "event", "what": "strike", "ok": False, "error": "nothing within reach"}
        overdrive = self._effective(self.command).overdrive
        point = nearest_point(self.frame.regions[target].footprint.bounds_m, self._chest())
        energy = s.overdrive_energy_j if overdrive else s.energy_j
        self._submit(PLAYER, target, StrikeAction(energy, s.sigma_m, point))  # applied at the tick's end
        if overdrive:
            heat_debt.add_heat(self.heat, self.config.heat, s.overdrive_heat_j)
            impulse(b, -math.cos(b.yaw) * s.recoil_ns, -math.sin(b.yaw) * s.recoil_ns, self.config.body)
        return {"type": "event", "what": "strike", "region": target, "ok": True, "overdrive": overdrive,
                "energy_j": energy, "destroyed_m3": 0.0}  # fmt: skip  # filled in once the engine applies it

    def _vendor_step(self, cells: Cells) -> list[dict[str, object]]:
        """Perceive (by oracle), decide, move, and douse through the fire and the applier."""
        v, b = self.vendor, self.body
        burning = [
            npc.SeenFire(f.name, f.centroid, f.bounds, f.power_w()) for f in self.fire.fuels.values() if f.burning
        ]
        seen = npc.Perception(
            self.fire.flux_at((v.x, v.y, v.feet_z + CHEST_M)), burning, b.x, b.y, self.heat.core_c,
            self.config.heat.warn_c, self.charges, self.vendor_state,
        )  # fmt: skip
        self._nav.update(cells)
        decision = npc.decide(v, seen, self.config.npc.vendor, self._nav)
        step(v, decision.command, cells, self.config.body, self.tick_s)
        if decision.command.effort == 0.0:
            npc.face(v, *self._facing_point(decision, b))
        if decision.douse is not None:
            self.fire.douse(decision.douse)  # an ask: the fire commits it in its step, beside the world's change
            self._douse_by[decision.douse] = "vendor"
        return self._vendor_becomes(npc.Doing(decision.state, decision.target, decision.refuge))

    @property
    def vendor_state(self) -> str:
        return self.vendor_doing.state

    def _vendor_becomes(self, doing: npc.Doing) -> list[dict[str, object]]:
        """A change of the vendor's state, as a structured event: the server's voice turns it into words. What the
        state is about is kept every tick, changed or not: a warning moves to a nearer fire, a flight to the other
        refuge."""
        changed, self.vendor_doing = doing.state != self.vendor_state, doing
        if not changed:
            return []
        return [{"type": "event", "what": "npc", "state": doing.state, "target": doing.target,
                 "player_core_c": self.heat.core_c}]  # fmt: skip

    def _ai_step(self) -> list[dict[str, object]]:
        """The AI perceives (by its listed inputs), decides and acts; its alley head's douse goes to the fire."""
        # A fire the vendor is putting out this tick isn't the AI's to spray: one douse, one douser (review A4).
        burning = [name for name, f in self.fire.fuels.items() if f.burning and name not in self._douse_by]
        name = ai.FUELS[0]  # the stall, the fuel its threat is read on (config.parse holds fuel.yaml to it)
        stall = self.fire.fuels.get(name)
        threat = 0.0
        if stall is not None and not stall.burning and not stall.burnt_out:
            threat = self.fire.flux_on(name) / self.fire.critical_flux_w_m2(name)
        before = self.dc.ai_state
        acted = self.dc.think(burning, threat, self.tick_s)
        if acted.douse is not None:
            self.fire.douse(acted.douse)
            self._douse_by[acted.douse] = "ai"
        d = acted.decision
        if d.state == before:
            return []
        return [{"type": "event", "what": "ai", "state": d.state, "act": d.act, "score": d.score,
                 "exposure": self.dc.exposure}]  # fmt: skip

    def _after_fire(self, fire_events: list[dict[str, object]]) -> list[dict[str, object]]:
        """A douse the fire committed: the vendor's spends its charge; the AI's spent its tank when it acted."""
        events = []
        asked, self._douse_by = self._douse_by, {}
        for event in fire_events:
            if event["what"] == "doused":
                by = asked[str(event["region"])]  # every douse has its one douser; a missing one is a bug
                event["by"] = by
                if by == "vendor":
                    self.charges -= 1
                    events += self._vendor_becomes(npc.Doing("doused", str(event["region"])))
        return events

    def _facing_point(self, decision: npc.NpcDecision, player: Body) -> tuple[float, float]:
        if decision.target is not None:
            c = self.fire.fuels[decision.target].centroid
            return c[0], c[1]
        return player.x, player.y

    def overdrive_on(self) -> bool:
        """Whether Overdrive is actually on this tick: held and not tripped. Moving isn't needed: every embodiment
        component is to be modifiable by it, not only movement (owner, 2026-11-24)."""
        return self._effective(self.command).overdrive

    def chest(self) -> Point:
        return self._chest()

    def digest(self) -> str:
        """Every bit of state that replay must reproduce, and that later ticks depend on: cells, body, command, heat,
        the vendor, the data center (its air, fan, rack, tank and AI), the fires (their growth clocks included) and
        the world's heat sources. Complete only because physics runs every tick (``ENGINE``)."""
        f, h = self.frame, hashlib.sha256()
        for array in (f.material, f.integrity, f.temperature):
            h.update(array.tobytes())
        numbers = [
            *astuple(self.body),
            *astuple(self.command),
            *astuple(self.heat),
            *astuple(self.vendor),
            self.charges,
            *self.dc.numbers(),
        ]
        numbers.append(NPC_STATES.index(self.vendor_state))
        for fuel in self.fire.fuels.values():
            numbers += [fuel.fuel_kg, fuel.skin_c, fuel.released_j, fuel.burning, fuel.burnt_out, fuel.burning_s]
        numbers += [src.power_w for _, src in sorted(self.sources.items())]
        h.update(struct.pack(f"<{len(numbers)}d", *(float(n) for n in numbers)))
        h.update(struct.pack("<qd", self.tick, f.time_s))
        return h.hexdigest()


def _plume(fuel: Fuel, power_w: float, radiant_fraction: float) -> room.Plume:
    """What the plume needs of a burning object: its power this tick and the convective share of it, rising from its
    top face (gamey: a box burns on every face, and its top is where the flames gather), over a disc of its
    footprint's area."""
    (x0, y0, _), (x1, y1, z1) = fuel.bounds
    diameter = math.sqrt(4.0 * (x1 - x0) * (y1 - y0) / math.pi)
    convective = (1.0 - radiant_fraction) * power_w
    return room.Plume(power_w, convective, fuel.centroid[0], fuel.centroid[1], z1, diameter)


def _destroyed_m3(outcome: Outcome) -> float:
    return float(sum(e.destroyed_volume_m3 for e in outcome.effects))


def _fuels(config: SliceConfig, primitives: Sequence[object], table: object) -> dict:
    """The fire's fuels: the fuel file's numbers with each material's density and heat capacity from the world."""
    boxes = {p.name: (p.material, p.bounds_m) for p in primitives if isinstance(p, Box) and p.name}
    materials = {}
    for name, entry in config.fuel.materials.items():
        if name not in table.by_name:  # type: ignore[attr-defined]  # a named refusal, never a KeyError (delta 4)
            raise ValueError(f"fuel names the material {shown(name)}, which the world's material table doesn't have")
        m = table[name]  # type: ignore[index]
        materials[name] = FuelMaterial(
            entry.releasable_energy_j_kg, entry.ignition_c, entry.burn_rate_kg_s_m2,
            m.density_kg_m3, m.density_kg_m3 * m.specific_heat_j_kgk,
        )  # fmt: skip
    fire = config.fuel.fire
    return fuels_from(
        boxes,
        config.fuel.objects,
        materials,
        floor_z=alley.FLOOR_TOP_M,
        ambient_c=fire.ambient_c,
        growth_s=fire.growth_s,
    )


def air_mean_c(frame: CellFrame, centre: Point, radius_m: float) -> float:
    """The mean temperature of the air cells within ``radius_m`` of ``centre``: a reduction over a volume in metres.
    Cells are weighted by whether their centre is inside, which is coarse for a 1 m sphere of 0.2 m cells, and
    accepted in this lane: no outcome is decided from it, only a heat flow."""
    dx, (nx, ny, nz) = frame.dx_m, frame.shape
    lo = [max(0, math.floor((c - radius_m) / dx)) for c in centre]
    hi = [min(n, math.ceil((c + radius_m) / dx)) for c, n in zip(centre, (nx, ny, nz), strict=True)]
    ii, jj, kk = (np.arange(a, b) for a, b in zip(lo, hi, strict=True))
    x, y, z = ((ii + 0.5) * dx)[:, None, None], ((jj + 0.5) * dx)[None, :, None], ((kk + 0.5) * dx)[None, None, :]
    inside = (x - centre[0]) ** 2 + (y - centre[1]) ** 2 + (z - centre[2]) ** 2 <= radius_m**2
    window = np.s_[lo[0] : hi[0], lo[1] : hi[1], lo[2] : hi[2]]
    air = inside & (frame.material[window] == 0)
    if not air.any():  # a body's chest is always in air; no air here means the body is inside a solid, a bug
        raise RuntimeError(f"no air within {radius_m} m of {centre}")
    return float(np.asarray(frame.temperature)[window][air].mean())


def replay(config: SliceConfig, ticks: Iterable[Sequence[Intent]], *, dx_m: float = 0.2) -> str:
    """Rerun a session from its intents, one sequence per tick, and return the final digest."""
    sim = Sim(config, dx_m=dx_m)
    for intents in ticks:
        sim.step(intents)
    return sim.digest()
