"""The data center behind the wall: its air, its fan, its rack, its tank and its AI (plan §3.3, §3.5).

Everything here is a lumped node or a switch, not cells: the room's air (``room.py``), the rack (``rack.py``), the
tank (``tank.py``) and the AI's state, with the AI's choice made in ``ai.py``. ``Sim`` owns the cells, the bodies and
the fire, and hands this module what it reads of them each tick (the plumes, the fires the camera sees, the stall's
threat). An act that changes the cells (the alley head dousing a fire) goes back to ``Sim`` as a target, which asks
the fire, and the fire's douse reaches the world through the applier like the vendor's.

Every act costs the rack ``act_heat_j`` and raises ``exposure`` by one; a reply to the player costs ``talk_heat_j``
and one exposure too (plan §3.5). Exposure is a number in slice 2: shown and logged, and it costs nothing more (§7).
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import astuple, dataclass

from slice2_server import ai, alley, rack, room, tank
from slice2_server.config import SliceConfig


@dataclass(frozen=True)
class Acted:
    """What the AI did this tick, for ``Sim``: its decision, and the fuel the alley head is to douse, if any."""

    decision: ai.AiDecision
    douse: str | None


class DataCenter:
    def __init__(self, config: SliceConfig) -> None:
        self._config = config
        r = config.room
        self.air_c = r.room.start_c
        self.rack = rack.start(r.rack)
        self.fan_on = True  # the AI switches it; a tripped rack leaves it as it was (owner, 2026-12-14)
        self.tank = tank.Tank()
        self.exposure = 0
        self.ai_state = "idle"
        self.ticks_since_act: int | None = None  # None until it first acts: it may act from the first tick
        self.request: str | None = None
        self.request_age_s = 0.0
        self.intake_c = r.outdoor_c  # the fan's air last tick: what the room takes, and what the AI reads
        # The plumes the tick was ventilated with, for readers; not in the digest, as no later tick reads them.
        self.plumes: tuple[room.Plume, ...] = ()

    # The air ------------------------------------------------------------------------------------------------------

    def ventilate(self, plumes: tuple[room.Plume, ...], dt: float) -> tuple[float, ...]:
        """Step the rack and the room's air over the tick with ``plumes`` held over it. Returns the heat the fan
        takes from each plume, 0 while it is off: that heat leaves the fire's share for the cells (``room.py``)."""
        r = self._config.room
        self.plumes = plumes
        at, flow = room.Intake(*alley.INTAKE_M), r.room.fan_flow_kg_s
        drawn = room.draws(plumes, at, outdoor_c=r.outdoor_c, flow_kg_s=flow)
        self.intake_c = r.outdoor_c + sum(drawn) / (flow * room.AIR_CP_J_KG_K)
        shed_w = rack.step(self.rack, r.rack, air_c=self.air_c, dt=dt)
        self.air_c = room.step(self.air_c, r.room, rack_w=shed_w, fan_on=self.fan_on, intake_c=self.intake_c, dt=dt)
        return drawn if self.fan_on else tuple(0.0 for _ in drawn)

    # The AI ---------------------------------------------------------------------------------------------------------

    def hear(self, act: str | None, *, answered: bool) -> None:
        """The player's words reached the camera. A request is fresh from now; words that ask for nothing leave an
        earlier request standing ("spray the stall!", then "hurry!"). Only a reply spoken costs a talk: the server
        answers at most one at a time and none while the rack is down (``hearing.hear``)."""
        if act is not None:
            self.request, self.request_age_s = act, 0.0
        if answered:
            self._cost(self._config.ai.mind.talk_heat_j)

    def think(self, burning: Sequence[str], stall_threat: float, dt: float) -> Acted:
        """Perceive, decide and act: the fan and the room head here, the alley head as a target for ``Sim``."""
        seen = ai.Perception(
            self.air_c, self.intake_c, self.rack.core_c, self._config.room.rack.trip_c, self.rack.tripped,
            self.fan_on, self.tank.full, tuple(sorted(burning)), stall_threat, self.request, self.request_age_s,
        )  # fmt: skip
        if self.ticks_since_act is not None:
            self.ticks_since_act += 1  # counted in whole ticks: fifty sums of 0.1 s needn't make 5.0 s
        since = math.inf if self.ticks_since_act is None else self.ticks_since_act * dt
        decision = ai.decide(seen, self._config.ai.values, self._config.ai.mind, since_act_s=since)
        self.request_age_s += dt
        self.ai_state = decision.state
        if decision.act is None:
            return Acted(decision, None)
        self.ticks_since_act = 0  # an act at tick k may be followed at tick k + cooldown_s / dt
        self._cost(self._config.ai.mind.act_heat_j)
        return Acted(decision, self._carry_out(decision.act))

    def _carry_out(self, act: str) -> str | None:
        if act in ("fan_on", "fan_off"):
            self.fan_on = act == "fan_on"
            return None
        if act == "spray_room":
            spent = tank.spend(self.tank, "room")
            assert spent, "the room head is offered only while the tank is full (ai.scores)"
            r = self._config.room
            self.air_c = tank.sprayed_room_c(self.air_c, r.room.capacity_j_k, r.tank)
            self.rack.tripped_s = max(self.rack.tripped_s, r.tank.wet_trip_s)  # the water wets the rack
            return None
        target = act.removeprefix("spray_")  # the alley head: the stall or the dumpster
        spent = tank.spend(self.tank, target)
        assert spent, "the alley head is offered only while the tank is full (ai.scores)"
        return target

    def _cost(self, heat_j: float) -> None:
        self.rack.core_c += heat_j / self._config.room.rack.capacity_j_k
        self.exposure += 1

    # Replay ---------------------------------------------------------------------------------------------------------

    def numbers(self) -> list[float]:
        """Every number of its state a later tick depends on, for ``Sim.digest``."""
        spent = (None, "room", "dumpster", "stall")
        return [
            self.air_c, self.fan_on, *astuple(self.rack), self.tank.full, spent.index(self.tank.spent_on),
            self.exposure, ai.STATES.index(self.ai_state),
            -1 if self.ticks_since_act is None else self.ticks_since_act, self.request_age_s, self.intake_c,
            -1 if self.request is None else ai.REQUESTS.index(self.request),
        ]  # fmt: skip
