"""Stage 1b's feedback messages, built from ``feedback.yaml``'s fixed sentences and whole-number indices, and for step
4's spec faults place's own ``agent_text`` (brief §4 "Feedback": "its code and sentence, as A3 feeds them"). That text
is engine-written: a code and at most a field name simcore wrote, never input (``simcore.core.refusals``, the
``Refused`` invariant), so no message carries model text (build checklist; build round 1, BB3).

The findings live only in the generator's loop: never a ``RefusalCode``, ``agent_text`` an NPC reads, or anything an
NPC perceives (round 1, SF-1). Which faults an arm feeds back is the loop's decision (``loop.feeds``); this module
only words them.
"""

from __future__ import annotations

import string
from collections.abc import Sequence
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

from specgen1b import HERE
from specgen1b.faults import CONVERT, PLAN, READ, RULES, WORLD, Fault
from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

FEEDBACK = HERE / "feedback.yaml"
_KEYS = {
    "version",
    "closing",
    "parse_failure",
    "world_outcome",
    "world_outcome_codes",
    "never_fed",
    "spec_faults",
    "rule_faults",
    "place_codes",
}
# The indices each code's sentences may name, and must name all of (brief §4: "the indices the code concerns").
SLOTS = {
    ("out_of_range", "reach"): {"primitive"},
    ("out_of_range", "domain"): {"primitive"},
    ("plan_form", "form"): set(),
    ("plan_ref", "rests_on_unknown"): {"part"},
    ("plan_ref", "primitive_unknown"): {"primitive"},
    ("plan_ref", "self_rest"): {"part"},
    ("plan_ref", "duplicate_name"): {"part", "other"},
    ("plan_ref", "no_primitive"): {"part"},
    ("plan_rest", "part"): {"part", "other"},
    ("plan_rest", "floor"): {"part"},
    ("parts_overlap", None): {"primitive", "part", "other_primitive", "other_part"},
    ("parts_disconnected", None): {"primitive", "part"},
}


@dataclass(frozen=True)
class Sentences:
    closing: str
    parse_failure: str
    world_outcome: str
    world_outcome_codes: frozenset[str]
    never_fed: frozenset[str]
    fixed: dict[tuple[str, str | None], str]  # (code, cause) for steps 2, 3 and 5
    place_codes: dict[str, str]

    def is_world_outcome(self, code: str | None) -> bool:
        return code in self.world_outcome_codes


def _fields(template: str) -> set[str]:
    return {f for _, f, _, _ in string.Formatter().parse(template) if f is not None}


def read_sentences(path: Path) -> Sentences:
    raw = read_yaml_mapping(path)
    exact_keys(raw, _KEYS, path.name)
    version(raw, 1, path.name)
    fixed: dict[tuple[str, str | None], str] = {}
    for code, causes in raw["spec_faults"].items():
        for cause, text in causes.items():
            fixed[(code, cause)] = text
    for code, text in raw["rule_faults"].items():
        fixed[(code, None)] = text
    if set(fixed) != set(SLOTS):
        raise FileRefused(f"{path.name}: sentences for {sorted(map(str, fixed))}, expected {sorted(map(str, SLOTS))}")
    for key, text in fixed.items():
        if _fields(text) != SLOTS[key]:
            raise FileRefused(f"{path.name}: {key}'s sentence names {sorted(_fields(text))}, not {sorted(SLOTS[key])}")
    for text in (raw["closing"], raw["parse_failure"], raw["world_outcome"], *raw["place_codes"].values()):
        if _fields(text):
            raise FileRefused(f"{path.name}: a sentence that names no index has a slot: {text!r}")
    return Sentences(
        closing=raw["closing"],
        parse_failure=raw["parse_failure"],
        world_outcome=raw["world_outcome"],
        world_outcome_codes=frozenset(raw["world_outcome_codes"]),
        never_fed=frozenset(raw["never_fed"]),
        fixed=fixed,
        place_codes=dict(raw["place_codes"]),
    )


@cache
def load_sentences() -> Sentences:
    return read_sentences(FEEDBACK)


def sentence(f: Fault, s: Sentences) -> str:
    """One fault's words: "<code>: <sentence>", or step 4's agent_text and its code's sentence, or the world outcome's
    sentence alone. A fault with no sentence here is a bug and raises KeyError."""
    if f.step == READ:
        return s.parse_failure
    if f.step == WORLD:
        if f.code in s.never_fed:  # D34: too_small passes M1, so a loop that feeds it back has a bug upstream
            raise ValueError(f"{f.code} is never fed back (feedback.yaml never_fed)")
        if s.is_world_outcome(f.code):
            return s.world_outcome
        return f"{f.agent_text}: {s.place_codes[f.code]}"
    assert f.step in (CONVERT, PLAN, RULES), f.step
    key = (f.code, f.cause)
    template = s.fixed[key]
    if set(f.at) != SLOTS[key]:
        raise KeyError(f"{key} names {sorted(SLOTS[key])}, the fault carries {sorted(f.at)}")
    return f"{f.code}: " + template.format(**f.at)


def message(faults: Sequence[Fault], s: Sentences | None = None) -> str:
    """Every fault fed back, in step order, then the closing sentence: one user turn (brief §4, "The loop")."""
    if not faults:
        raise ValueError("a feedback message needs at least one fault")
    s = load_sentences() if s is None else s
    ordered = sorted(faults, key=lambda f: f.step)  # stable: within a step, the check's own order stands
    return " ".join([*(sentence(f, s) for f in ordered), s.closing])


def as_records(faults: Sequence[Fault]) -> list[dict[str, Any]]:
    return [f.record() for f in faults]
