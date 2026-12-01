"""A fault one of stage 1b's checks found (brief §4): its step, its code, the cause that picks its sentence, and the
indices it concerns. Indices are whole numbers this code read off positions in the reply, never text the model wrote,
so a fault can be echoed back to the model and stored without carrying model text (round 1, SF-1)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

# Which step found it (brief §4): 1 read, 2 convert, 3 plan, 4 the world, 5 the upcoming spec rules.
READ, CONVERT, PLAN, WORLD, RULES = 1, 2, 3, 4, 5


@dataclass(frozen=True)
class Fault:
    step: int
    code: str
    cause: str | None = None  # picks the sentence within a code (plan_ref's causes, plan_rest's floor or part)
    indices: tuple[tuple[str, int], ...] = ()  # ("part", 2), ("primitive", 5), ...
    agent_text: str | None = field(default=None, compare=True)  # step 4 only: refusals.agent_text, engine-written

    def __post_init__(self) -> None:
        for name, value in self.indices:
            if not isinstance(name, str) or type(value) is not int:
                raise TypeError(f"a fault's indices are (name, whole number) pairs, got {(name, value)!r}")

    @property
    def at(self) -> dict[str, int]:
        return dict(self.indices)

    def record(self) -> dict[str, Any]:
        """The fault as a run record stores it."""
        return {
            "step": self.step,
            "code": self.code,
            "cause": self.cause,
            "indices": dict(self.indices),
            "agent_text": self.agent_text,
        }

    @staticmethod
    def from_record(r: Mapping[str, Any]) -> Fault:
        return Fault(r["step"], r["code"], r["cause"], tuple(r["indices"].items()), r["agent_text"])
