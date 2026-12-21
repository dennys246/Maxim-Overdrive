"""Tier-1 replay (`docs/design/boundaries.md` §6.2, §6.3; `sim_core.md` §11 bar 4): a log plus the world it was
recorded in reproduces that world, tick by tick.

The world is the simulation the caller builds from the run's documents (`Simulation.from_documents`, or
`Simulation.restore` with them for a segment opened at a restore), and its identity is the only world a replay
compares: a log whose world part isn't the simulation's is refused before any tick (``content_mismatch``), naming
the entries that differ. Each tick is stepped as the recorder stepped it (`log_step.step_tick`) and its ending
compared with its tick line: the status, the class of what it raised, and the digest when it published. The
environment and the SEM slots are compared and reported: equal digests are promised only where every entry that
changes a run's bits matches (``log_header.BIT_ENTRIES``; CLAUDE.md, "Determinism").

Row lanes are compared by name (`sem_stimuli.md` §5): a lane in one header only, or with another key, is reported in
``sem`` as ``lanes.<name>``. The replaying world's chains (`lane_chains.Chains`) over the log's lanes that kept their
keys are compared with the log's (O195): the combined chain on every published tick when they are all the log's lanes,
and each kept lane's chain where the log carries them. Differing chains make the replay inexact and are named, and
replay goes on. When lanes changed, the ticks after the last ``lane_chains`` line that compared a kept lane are
unchecked, from the first published tick when none kept its key, which makes it inexact too. A difference no
``lane_chains`` line names leaves ``lanes`` empty, and an unchecked tick names none either: the agent line counts both
as bound (O191, O195).

Replay calls nothing live: no model, no Maxim, no clock.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from simcore.core.refusals import RefusalCode, Refused
from simcore.core.simulation import Simulation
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
    entries: tuple[Mapping[str, object], ...] = sem["lanes"] or ()  # type: ignore[assignment]  # a ListOf
    return {str(e["name"]): e for e in entries}


class _Lanes:
    """The lane half of a replay (O195): the keys compared by name, then each published tick's chains over the log's
    lanes that kept their keys. When those are all the log's lanes, the combined hash is compared on every published
    tick; otherwise the kept lanes are compared only where the log carries ``lane_chains``, and the ticks after the
    last such line are unchecked, every published tick when no lane kept its key."""

    def __init__(self, recorded: Header, ours: Header) -> None:
        theirs, mine = _keys(recorded.sem), _keys(ours.sem)
        self.changed = tuple(sorted(n for n in theirs.keys() | mine.keys() if theirs.get(n) != mine.get(n)))
        kept = tuple(n for n in recorded.lanes if n not in self.changed)
        self._whole = kept == recorded.lanes  # the log's combined hash is ours to reproduce
        self._chains = Chains(kept)
        self.first: int | None = None
        self.named: set[str] = set()
        self.unchecked_from: int | None = None

    def sem(self, recorded: Header, ours: Header) -> tuple[str, ...]:
        """The SEM slots that differ: each but ``lanes`` by name, and each lane that differs as ``lanes.<name>``."""
        others = _differ({k: v for k, v in recorded.sem.items() if k != "lanes"}, ours.sem)
        return tuple(sorted((*others, *(f"lanes.{n}" for n in self.changed))))

    def compare(self, batch: TickBatch, digests: tuple[tuple[str, bytes], ...]) -> None:
        """Advance our chains over a published tick and compare them with ``batch``'s line."""
        kept = set(self._chains.names)
        ours = self._chains.advance(batch.tick, tuple((n, d) for n, d in digests if n in kept))
        if self._whole and ours.lanes != batch.lanes.lanes:
            self._differs(batch.tick, ())
        if batch.lanes.lane_chains is None or not kept:  # no kept lane's chain to compare on this tick
            if not self._whole and self.unchecked_from is None:
                self.unchecked_from = batch.tick  # checked only if a later line compares a kept lane's chain
            return
        self.unchecked_from = None
        mine = dict(ours.lane_chains or ())
        names = tuple(n for n, c in batch.lanes.lane_chains if n in mine and mine[n] != c)
        if names:
            self._differs(batch.tick, names)

    def _differs(self, tick: int, names: tuple[str, ...]) -> None:
        self.first = tick if self.first is None else self.first
        self.named.update(names)


def replay(log: Log, simulation: Simulation, *, environment: Mapping[str, object]) -> Replay:
    """Step ``simulation`` through ``log``'s ticks and compare each tick's ending with the log. Refused before any
    tick if the log's world part isn't the simulation's (``content_mismatch``) or the log starts at another tick."""
    _check_world(log, simulation)
    ours = Header.read({**log.header.document(), "sem": sem_of(simulation)}, "the replay's SEM slots")
    lanes = _Lanes(log.header, ours)
    ticks, unchecked, first = 0, list[int](), None
    for batch in log.batches:
        ticks += 1
        try:
            ending, report = step_tick(simulation, batch.records)
        except TickRaised as raised:  # a finding, compared with how the recorded tick ended
            ending, report = raised.ending, None
        if ending != Ending(batch.status, batch.digest, batch.raised):
            first = batch.tick
            break
        if report is not None:
            lanes.compare(batch, report.lanes)
        if batch.status == "unpublished":
            unchecked.append(batch.tick)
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
