"""Tier-1 replay (`docs/design/boundaries.md` §6.2, §6.3; `sim_core.md` §11 bar 4): a log plus the world it was
recorded in reproduces that world, tick by tick.

The world is the simulation the caller builds from the run's documents (`Simulation.from_documents`, or
`Simulation.restore` with them for a segment opened at a restore), and its identity is the only world a replay
compares: a log whose world part isn't the simulation's is refused before any tick (``content_mismatch``), naming
the entries that differ. Each tick is stepped as the recorder stepped it (`intent_log.step_tick`) and its ending
compared with its tick line: the status, the class of what it raised, and the digest when it published. The
environment and the SEM slots are compared and reported: equal digests are promised only where every entry that
changes a run's bits matches (``intent_log.BIT_ENTRIES``; CLAUDE.md, "Determinism").

Row lanes are compared by name (`sem_stimuli.md` §5): a lane in one header only, or with another key, is reported in
``sem`` as ``lanes.<name>``. The replaying world's chains (`lane_chains.Chains`) are compared with the log's: the
combined chain on every published tick when every key matches, and each equal-keyed lane's chain where the log
carries them. Differing chains make the replay inexact and are named with their first tick, and replay goes on; a
difference no ``lane_chains`` line names leaves ``lanes`` empty, which the agent line counts as bound (O191).

Replay calls nothing live: no model, no Maxim, no clock.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from simcore.core.refusals import RefusalCode, Refused
from simcore.core.simulation import Simulation
from simcore.host.intent_log import (
    BIT_ENTRIES,
    Ending,
    Header,
    Log,
    TickBatch,
    TickRaised,
    sem_of,
    step_tick,
    world_of,
)
from simcore.host.lane_chains import Chains

__all__ = ["Replay", "replay"]


@dataclass(frozen=True)
class Replay:
    """What a replay found. ``first_difference`` is the first tick that ended otherwise than its log says (another
    digest, another status, or another raise), and replay stops there. ``unchecked`` are the ticks whose publication
    raised when recorded, which carry no digest: their own outcomes go uncompared, and a difference they start is
    found at the next published tick. ``environment`` and ``sem`` name the entries that differ from the recording's.
    ``tail`` counts the records of a tick the log ends in the middle of, which replay doesn't step. ``lane_difference``
    is the first tick a compared lane chain differs, and ``lanes`` the lanes named as differing there or later."""

    ticks: int
    first_difference: int | None
    unchecked: tuple[int, ...]
    environment: tuple[str, ...]
    sem: tuple[str, ...] = ()
    tail: int = 0
    lane_difference: int | None = None
    lanes: tuple[str, ...] = ()

    @property
    def exact(self) -> bool:
        """Every tick compared and equal, on an environment whose bits match the recording's."""
        bits = any(k in BIT_ENTRIES for k in self.environment)
        return self.first_difference is None and not self.unchecked and not bits and self.lane_difference is None


def _differ(recorded: Mapping[str, object], ours: Mapping[str, object]) -> tuple[str, ...]:
    return tuple(sorted(k for k, v in recorded.items() if ours.get(k) != v))


def _keys(sem: Mapping[str, object]) -> dict[str, object]:
    entries: tuple[Mapping[str, object], ...] = sem["lanes"] or ()  # type: ignore[assignment]  # a ListOf
    return {str(e["name"]): e for e in entries}


class _Lanes:
    """The lane half of a replay: the keys compared by name, then each published tick's chains."""

    def __init__(self, recorded: Header, ours: Header) -> None:
        theirs, mine = _keys(recorded.sem), _keys(ours.sem)
        self.changed = tuple(sorted(n for n in theirs.keys() | mine.keys() if theirs.get(n) != mine.get(n)))
        self._same = (theirs == mine) and recorded.lanes == ours.lanes  # every key, in one order
        self._chains = Chains(ours.lanes)
        self.first: int | None = None
        self.named: tuple[str, ...] = ()

    def sem(self, recorded: Header, ours: Header) -> tuple[str, ...]:
        """The SEM slots that differ: each but ``lanes`` by name, and each lane that differs as ``lanes.<name>``."""
        others = _differ({k: v for k, v in recorded.sem.items() if k != "lanes"}, ours.sem)
        return tuple(sorted((*others, *(f"lanes.{n}" for n in self.changed))))

    def compare(self, batch: TickBatch, digests: tuple[tuple[str, bytes], ...]) -> None:
        """Advance our chains over a published tick and compare them with ``batch``'s line."""
        ours = self._chains.advance(batch.tick, digests)
        if self._same and ours.lanes != batch.lanes.lanes:
            self._differs(batch.tick, ())
        if ours.lane_chains is None or batch.lanes.lane_chains is None:
            return
        mine = dict(ours.lane_chains)
        names = tuple(n for n, c in batch.lanes.lane_chains if n in mine and n not in self.changed and mine[n] != c)
        if names:
            self._differs(batch.tick, names)

    def _differs(self, tick: int, names: tuple[str, ...]) -> None:
        self.first = tick if self.first is None else self.first
        self.named = self.named or names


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
        lanes.named,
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
