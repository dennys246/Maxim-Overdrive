"""Tier-1 replay (`docs/design/boundaries.md` §6.2, §6.3; `sim_core.md` §11 bar 4): a log plus the world it was
recorded in reproduces that world, tick by tick.

The world is the simulation the caller builds from the run's documents (`Simulation.from_documents`, or
`Simulation.restore` with them for a segment opened at a restore), and its identity is the only world a replay
compares: a log whose world part isn't the simulation's is refused before any tick (``content_mismatch``), naming
the entries that differ. Each tick is stepped as the recorder stepped it (`log_step.step_tick`) and its ending
compared with its tick line: the status, the class of what it raised, and the digest when it published. The
environment and the SEM slots are compared and reported: equal digests are promised only where every entry that
changes a run's bits matches (``log_header.BIT_ENTRIES``; AGENTS.md, "Determinism").

Row lanes are compared by name (`sem_stimuli.md` §5): a lane in one header only, or with another key, is reported in
``sem`` as ``lanes.<name>``. The replaying world's chains (`lane_chains.Chains`) over the log's lanes that kept their
keys are compared with the log's (O195): the combined chain on every published tick when they are all the log's lanes,
and each kept lane's chain where the log carries them. Differing chains make the replay inexact and are named, and
replay goes on. When lanes changed, the ticks after the last ``lane_chains`` line that compared a kept lane are
unchecked, from the first published tick when none kept its key, which makes it inexact too. A difference no
``lane_chains`` line names leaves ``lanes`` empty, and an unchecked tick names none either.

Each join replay applies opens its body's two per-NPC lanes, whose keys must be this world's (`npc_lanes.md` §5); a
join from a log before v3 opens none. A per-NPC lane is bound, and so is a row lane a logged NPC's table binds: once a
lane is bound, a bound lane's difference, a difference no ``lane_chains`` line names and an unchecked tick each refuse
the replay (``content_mismatch``; O191, O195), where an unbound lane's only make it inexact.

Replay calls nothing live: no model, no Maxim, no clock.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from simcore.core.lines import Join
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.simulation import Simulation, TickReport
from simcore.core.stimuli.lane_names import per_npc
from simcore.host.intent_log import Log, TickBatch
from simcore.host.lane_chains import Chains
from simcore.host.log_header import BIT_ENTRIES, Header, sem_of, world_of
from simcore.host.log_step import Ending, TickRaised, step_tick

__all__ = ["Replay", "replay"]


@dataclass(frozen=True)
class Replay:
    """What a replay found. ``first_difference`` is the first tick that ended otherwise than its log says (another
    digest, another status, or another raise), and replay stops there. ``unchecked`` are the ticks whose publication
    raised when recorded, which carry no digest: their own outcomes go uncompared, and a difference they start is
    found at the next published tick. ``environment`` and ``sem`` name the entries that differ from the recording's.
    ``tail`` counts the records of a tick the log ends in the middle of, which replay doesn't step.
    ``lane_difference`` is the first tick a compared lane chain differs (by that tick, when found at a ``lane_chains``
    line), ``lanes`` every lane named as differing, and ``lanes_unchecked_from`` the first of the ticks no lane
    comparison reached (O195)."""

    ticks: int
    first_difference: int | None
    unchecked: tuple[int, ...]
    environment: tuple[str, ...]
    sem: tuple[str, ...] = ()
    tail: int = 0
    lane_difference: int | None = None
    lanes: tuple[str, ...] = ()
    lanes_unchecked_from: int | None = None

    @property
    def exact(self) -> bool:
        """Every tick compared and equal, on an environment whose bits match the recording's."""
        bits = any(k in BIT_ENTRIES for k in self.environment)
        lanes = self.lane_difference is None and self.lanes_unchecked_from is None
        return self.first_difference is None and not self.unchecked and not bits and lanes


def _differ(recorded: Mapping[str, object], ours: Mapping[str, object]) -> tuple[str, ...]:
    return tuple(sorted(k for k, v in recorded.items() if ours.get(k) != v))


def _keys(sem: Mapping[str, object]) -> dict[str, object]:
    """Each lane's key entry by name: the row lanes', and a restored segment's standing per-NPC lanes'."""
    entries: tuple[Mapping[str, object], ...] = (*(sem["lanes"] or ()), *(sem["standing"] or ()))  # type: ignore[misc]
    return {str(e["name"]): e for e in entries}


class _Lanes:
    """The lane half of a replay (O195; `npc_lanes.md` §5): row lane keys compared by name, each join's per-NPC lane
    keys compared as replay applies it, then each published tick's chains over the lanes that kept their keys. When
    those are all the log's lanes, the combined hash is compared on every published tick; otherwise the kept lanes are
    compared only where the log carries ``lane_chains``, and the ticks after the last such line are unchecked, every
    published tick when no lane kept its key. A lane is **bound** if it is a per-NPC lane, or a row lane a logged
    NPC's table binds: a bound lane's difference refuses the replay, and so does an unchecked tick or a difference no
    ``lane_chains`` line names once any lane is bound (O191, O195)."""

    def __init__(self, recorded: Header, ours: Header, *, owners: Mapping[str, int]) -> None:
        theirs, mine = _keys(recorded.sem), _keys(ours.sem)
        self.changed = tuple(sorted(n for n in theirs.keys() | mine.keys() if theirs.get(n) != mine.get(n)))
        self._rows = tuple(n for n in recorded.lanes if n not in self.changed)
        standing = tuple(n for n in recorded.standing if n not in self.changed)  # a restored segment's (§2)
        self._whole = not set(self.changed) & theirs.keys()  # the log's combined hash is ours to reproduce
        joins_carry_lanes = recorded.forms.joins_carry_lanes
        self._chains = Chains(self._rows, standing, joins_carry_lanes=joins_carry_lanes, owners=owners)
        self._unlaned: set[str] = set()  # the lanes of bodies a join from before v3 brought: they open none (§2)
        self.bound: set[str] = set(recorded.standing) | set(ours.standing)  # per-NPC lanes are bound (§5)
        self.first: int | None = None
        self.named: set[str] = set()
        self.unchecked_from: int | None = None

    def sem(self, recorded: Header, ours: Header) -> tuple[str, ...]:
        """The SEM slots that differ: each but ``lanes`` by name, and each lane that differs as ``lanes.<name>``."""
        others = _differ({k: v for k, v in recorded.sem.items() if k not in _LANE_SLOTS}, ours.sem)
        return tuple(sorted((*others, *(f"lanes.{n}" for n in self.changed))))

    def joined(
        self, simulation: Simulation, batch: TickBatch, report: TickReport | None, before: frozenset[int]
    ) -> None:
        """Each join the tick applied opens its two lanes: their keys must be the ones this world gives them, or the
        replay is refused, naming the lanes (``content_mismatch``, §5). A join from before v3 opens none. A tick whose
        publication raised has no report, but committed: its joins applied are those whose bodies stand now and
        stood not ``before`` the tick (code review, Determinism D-1; delta Architecture DA-N2)."""
        standing = set(simulation.lanes.owners.values()) - before
        applied = (o.success for o in report.outcomes) if report is not None else (False for _ in batch.records)
        for record, success in zip(batch.records, applied, strict=True):
            if not (isinstance(record, Join) and (success or (report is None and record.actor_id in standing))):
                continue
            ours = simulation.lanes.joining(record.body_key, record.bindings)
            if record.lanes is None:
                self._unlaned.update(name for name, _ in ours)
                continue
            differ = [name for (name, key), (_, mine) in zip(record.lanes, ours, strict=True) if key != mine]
            if differ:
                message = f"tick {batch.tick}: lanes {', '.join(differ)} have other keys in this world"
                raise Refused(message, code=RefusalCode.CONTENT_MISMATCH, field="lanes")
            self.bound.update(name for name, _ in ours)
            self.bound.update(b.row for b in (record.bindings.bindings if record.bindings is not None else ()))

    def saw(self, batch: TickBatch) -> None:
        self._chains.saw(batch.records)

    def compare(self, batch: TickBatch, digests: tuple[tuple[str, bytes], ...], owners: Mapping[str, int]) -> None:
        """Advance our chains over a published tick, ``owners`` each per-NPC lane's body, and compare them with
        ``batch``'s line."""
        ours = self._chains.advance(batch.tick, tuple((n, d) for n, d in digests if self._kept(n)), owners)
        if self._whole and ours.lanes != batch.lanes.lanes:
            self._differs(batch.tick, ())
        if batch.lanes.lane_chains is None or not self._chains.names:  # no kept lane's chain on this tick
            if not self._whole and self.unchecked_from is None:
                self.unchecked_from = batch.tick  # checked only if a later line compares a kept lane's chain
            return
        self.unchecked_from = None
        mine = dict(ours.lane_chains or ())
        theirs = dict(batch.lanes.lane_chains)
        names = tuple(sorted(n for n in mine.keys() | theirs.keys() if self._kept(n) and mine.get(n) != theirs.get(n)))
        if names:
            self._differs(batch.tick, names)

    def _kept(self, name: str) -> bool:
        return name not in self._unlaned and (name in self._rows or name not in self.changed)

    def _differs(self, tick: int, names: tuple[str, ...]) -> None:
        self.first = tick if self.first is None else self.first
        self.named.update(names)

    def check_bound(self, *, whole: bool) -> None:
        """Refuse the replay (``content_mismatch``) if a bound lane differs or changed its key, or, once any lane is
        bound and the replay ran ``whole`` (no tick ended otherwise), if a difference names no lane or a tick went
        unchecked (O191, O195; `npc_lanes.md` §5). A later tick's own finding never excuses a bound lane's (code
        review, Determinism D-3)."""
        # every per-NPC lane is bound (§5), one a join never opened here too (code review, Executor S3)
        bound = sorted(n for n in self.named | set(self.changed) if n in self.bound or per_npc(n))
        if bound:
            message = f"bound lanes differ: {', '.join(bound)}"
            raise Refused(message, code=RefusalCode.CONTENT_MISMATCH, field="lanes")
        if not whole:
            return
        if self.bound and self.first is not None and not self.named:
            raise Refused(f"a lane differs from tick {self.first}, and no lane_chains line names it", code=_BOUND)
        if self.bound and self.unchecked_from is not None:
            raise Refused(f"ticks from {self.unchecked_from} are unchecked, and a lane is bound", code=_BOUND)


_LANE_SLOTS = ("lanes", "standing")  # compared lane by lane, as ``lanes.<name>``
_BOUND = RefusalCode.CONTENT_MISMATCH  # a bound lane the replay can't vouch for: the world it fed differs


def replay(log: Log, simulation: Simulation, *, environment: Mapping[str, object]) -> Replay:
    """Step ``simulation`` through ``log``'s ticks and compare each tick's ending with the log. Refused before any
    tick if the log's world part isn't the simulation's (``content_mismatch``) or the log starts at another tick."""
    _check_world(log, simulation)
    ours = Header.read({**log.header.document(), "sem": sem_of(simulation)}, "the replay's SEM slots")
    lanes = _Lanes(log.header, ours, owners=simulation.lanes.owners)
    ticks, unchecked, first = 0, list[int](), None
    for batch in log.batches:
        ticks += 1
        before = frozenset(simulation.lanes.owners.values())
        try:
            ending, report = step_tick(simulation, batch.records)
        except TickRaised as raised:  # a finding, compared with how the recorded tick ended
            ending, report = raised.ending, None
        if ending != Ending(batch.status, batch.digest, batch.raised):
            first = batch.tick
            break
        lanes.saw(batch)
        if batch.status != "rolled_back":  # a tick that committed applied its joins, published or not
            lanes.joined(simulation, batch, report, before)
        if report is not None:
            lanes.compare(batch, report.lanes, simulation.lanes.owners)
        if batch.status == "unpublished":
            unchecked.append(batch.tick)
    lanes.check_bound(whole=first is None)  # past a tick that ended otherwise, lanes compare nothing more
    return Replay(
        ticks,
        first,
        tuple(unchecked),
        _differ(log.header.environment, environment),
        lanes.sem(log.header, ours),
        len(log.tail),
        lanes.first,
        tuple(sorted(lanes.named)),
        lanes.unchecked_from,
    )


def _check_world(log: Log, simulation: Simulation) -> None:
    """Refuse a replay whose world part isn't the log's (``content_mismatch``) or that starts at another tick."""
    ours = Header.read({**log.header.document(), **world_of(simulation)}, "the replay's world").world
    differ = _differ(log.header.world, ours)
    if differ:
        raise Refused(f"the replay's world is not the log's: {', '.join(differ)}", code=RefusalCode.CONTENT_MISMATCH)
    if simulation.tick != log.header.first_tick:
        message = f"a log from tick {log.header.first_tick} on a simulation at tick {simulation.tick}"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="first_tick")
