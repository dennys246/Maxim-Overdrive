"""A logged tick, stepped (`docs/design/sim_core.md` §14): how it ended, as its tick line says, and the class of what it
raised, named as the line names it. The recorder steps each tick through here and logs its ending; replay steps each
tick the same way and compares the ending with the log's.
"""

from __future__ import annotations

from dataclasses import dataclass

from simcore.core.intents import LogRecord
from simcore.core.simulation import Simulation, TickReport

__all__ = ["Ending", "TickRaised", "raised_name", "step_tick"]


def raised_name(exc: BaseException) -> str:
    """An exception's class as a tick line names it: its ``__name__``, as a wire name (printable ASCII, no ``:``, at
    most 64 characters) with no character c14n escapes (``"``, ``\\``), so the log a crash leaves is one its own reader
    takes, within the writer's bound on a tick line (step 6c review, Wire S2; delta round, Wire D1)."""
    name = "".join(c if 0x21 <= ord(c) <= 0x7E and c not in ':"\\' else "_" for c in type(exc).__name__)
    return name[:64] or "_"


@dataclass(frozen=True)
class Ending:
    """How a tick ended, as its tick line says: its status, its digest when it published, and the class of what it
    raised when it didn't."""

    status: str
    digest: bytes | None
    raised: str | None = None


class TickRaised(Exception):
    """A logged tick's step raised: ``ending`` says how the tick ended, and ``error`` is what it raised, which the
    recorder logs and raises again and replay compares with the log."""

    def __init__(self, ending: Ending, error: Exception) -> None:
        super().__init__(f"tick ended {ending.status}: {ending.raised}")
        self.ending, self.error = ending, error


def step_tick(simulation: Simulation, records: tuple[LogRecord, ...]) -> tuple[Ending, TickReport]:
    """Step one logged tick: ``published`` with its report, or `TickRaised` saying how it ended if the step raised,
    ``unpublished`` when the clock had moved (the tick committed and its publication raised) or ``rolled_back`` when
    it hadn't (the window rolled back). An interrupt isn't an Exception: it leaves the tick unended."""
    tick = simulation.tick
    try:
        report = simulation.step(records)
    except Exception as exc:
        status = "unpublished" if simulation.tick != tick else "rolled_back"
        raise TickRaised(Ending(status, None, raised_name(exc)), exc) from exc
    return Ending("published", report.digest), report
