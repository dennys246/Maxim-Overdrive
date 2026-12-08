"""Tier-1 replay (`docs/design/boundaries.md` §6.2, §6.3; `sim_core.md` §11 bar 4): a log plus the world it was
recorded in reproduces that world, tick by tick.

The world is the simulation the caller builds from the run's documents (`Simulation.from_documents`, or
`Simulation.restore` with them for a segment opened at a restore), and its identity is the only world a replay
compares: a log whose world part isn't the simulation's is refused before any tick (``content_mismatch``), naming
the entries that differ. Each tick is stepped as the recorder stepped it (`intent_log.step_tick`) and its ending
compared with its tick line: the status, the class of what it raised, and the digest when it published. The
environment and the SEM slots are compared and reported: equal digests are promised only where every entry that
changes a run's bits matches (``intent_log.BIT_ENTRIES``; CLAUDE.md, "Determinism").

Replay calls nothing live: no model, no Maxim, no clock.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass

from simcore.core.refusals import RefusalCode, Refused
from simcore.core.simulation import Simulation
from simcore.host.intent_log import BIT_ENTRIES, EMPTY_SEM, Ending, Header, Log, TickRaised, step_tick, world_of

__all__ = ["Replay", "replay"]


@dataclass(frozen=True)
class Replay:
    """What a replay found. ``first_difference`` is the first tick that ended otherwise than its log says (another
    digest, another status, or another raise), and replay stops there. ``unchecked`` are the ticks whose publication
    raised when recorded, which carry no digest: their own outcomes go uncompared, and a difference they start is
    found at the next published tick. ``environment`` and ``sem`` name the entries that differ from the recording's.
    ``tail`` counts the records of a tick the log ends in the middle of, which replay doesn't step."""

    ticks: int
    first_difference: int | None
    unchecked: tuple[int, ...]
    environment: tuple[str, ...]
    sem: tuple[str, ...] = ()
    tail: int = 0

    @property
    def exact(self) -> bool:
        """Every tick compared and equal, on an environment whose bits match the recording's."""
        bits = any(k in BIT_ENTRIES for k in self.environment)
        return self.first_difference is None and not self.unchecked and not bits


def _differ(recorded: Mapping[str, object], ours: Mapping[str, object]) -> tuple[str, ...]:
    return tuple(sorted(k for k, v in recorded.items() if ours.get(k) != v))


def replay(log: Log, simulation: Simulation, *, environment: Mapping[str, object]) -> Replay:
    """Step ``simulation`` through ``log``'s ticks and compare each tick's ending with the log. Refused before any
    tick if the log's world part isn't the simulation's (``content_mismatch``) or the log starts at another tick."""
    ours = Header.read({**log.header.document(), **world_of(simulation)}, "the replay's world").world
    differ = _differ(log.header.world, ours)
    if differ:
        raise Refused(f"the replay's world is not the log's: {', '.join(differ)}", code=RefusalCode.CONTENT_MISMATCH)
    if simulation.tick != log.header.first_tick:
        message = f"a log from tick {log.header.first_tick} on a simulation at tick {simulation.tick}"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="first_tick")
    found = {"environment": _differ(log.header.environment, environment), "sem": _differ(log.header.sem, EMPTY_SEM)}
    ticks, unchecked = 0, list[int]()
    for batch in log.batches:
        ticks += 1
        try:
            ending, _ = step_tick(simulation, batch.records)
        except TickRaised as raised:  # a finding, compared with how the recorded tick ended
            ending = raised.ending
        if ending != Ending(batch.status, batch.digest, batch.raised):
            return Replay(ticks, batch.tick, tuple(unchecked), **found, tail=len(log.tail))
        if batch.status == "unpublished":
            unchecked.append(batch.tick)
    return Replay(ticks, None, tuple(unchecked), **found, tail=len(log.tail))
