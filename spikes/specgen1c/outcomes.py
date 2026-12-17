"""Each sample's outcome, from its re-derived calls (``rescore``; plan step 5). Throwaway spike code.

- **M1, the M2 flags and step 5's faults** are stage 1b's, read off the scored object as its call's loop checked it;
  a sample whose list never passed names no object and fails M1 (brief §4). A **C1 candidate** passes M1 with no M2
  flag and no step 5 fault (stage 1b's ``outcomes.Outcome.c1_candidate``); the list check decides neither (brief §3).
- **Cost:** calls by role, tokens and wall time; ``parts_budget`` refusals for O164's per-step count, from every call
  (the list call's and each round's revised list).
- **Step P's two counts** (plan step 5, from the prompt review's C4 and A8): a sample whose geometry retries repeat
  step 4's ``out_of_range``, the world's refusal, which names no primitive (C4; under B3's grammar only a cylinder
  reaches it), and a sample with a fed-back message over 2,000 characters holding a ``parts_overlap`` sentence (A8).
"""

from __future__ import annotations

import itertools
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from specgen1b.faults import WORLD

from specgen1c import listcall, round
from specgen1c.records import SampleKey
from specgen1c.rescore import Rederived
from specgen1c.seeds import GEOMETRY

LONG_MESSAGE = 2_000  # A8's trigger: a fed-back message over 2,000 characters (plan step 5)


@dataclass(frozen=True)
class Outcome:
    key: SampleKey
    name: str  # the pipeline's name in pipelines.yaml, from the run's provenance: a label, never an identity
    batch: int | None  # the step's batch b; None on the panel
    stratum: str
    m1_pass: bool
    m2_flags: tuple[str, ...]
    step5_faults: int
    list_faults: int
    calls: Mapping[str, int]  # by role
    budget_refusals: int
    scored_disagrees: bool
    verdicts_disagree: bool
    tokens: int
    wall_s: float
    oor_repeat: bool  # C4's trigger
    long_overlap: bool  # A8's trigger
    spec: dict[str, Any] | None = field(default=None, compare=False, repr=False)  # the scored object's, for the page

    @property
    def c1_candidate(self) -> bool:
        return self.m1_pass and not self.m2_flags and self.step5_faults == 0


def _world_oor(c: Mapping[str, Any]) -> bool:
    return any(f["step"] == WORLD and f["code"] == "out_of_range" for f in c["faults"])


def oor_repeat(calls: Sequence[Mapping[str, Any]]) -> bool:
    """Two geometry attempts in a row carrying step 4's ``out_of_range``: the retry repeated it (C4)."""
    geometry = [c for c in calls if c["role"] == GEOMETRY]
    return any(_world_oor(a) and _world_oor(b) for a, b in itertools.pairwise(geometry))


def long_overlap(calls: Sequence[Mapping[str, Any]]) -> bool:
    """A fed-back message over 2,000 characters on an attempt with a ``parts_overlap`` fault (A8)."""
    return any(
        isinstance(c.get("fed_back"), str)
        and len(c["fed_back"]) > LONG_MESSAGE
        and any(f["code"] == "parts_overlap" for f in c["faults"])
        for c in calls
    )


def outcome(rec: Mapping[str, Any], r: Rederived, meta: Mapping[str, Any], *, name: str, batch: int | None) -> Outcome:
    calls = r.calls
    c = r.checked
    m1 = c is not None and c.m1_pass
    return Outcome(
        key=SampleKey(**rec["key"]),
        name=name,
        batch=batch,
        stratum=rec["prompt"]["stratum"],
        m1_pass=m1,
        m2_flags=tuple(sorted(round.m2_flags(c, meta))) if c is not None else (),
        step5_faults=len(c.rule_faults) if c is not None else 0,
        list_faults=r.list_faults,
        calls=dict(sorted(Counter(x["role"] for x in calls).items())),
        budget_refusals=listcall.budget_refusals(calls),
        scored_disagrees=r.scored_disagrees,
        verdicts_disagree=r.verdicts_disagree,
        tokens=sum((x["prompt_tokens"] or 0) + (x["completion_tokens"] or 0) for x in calls),
        wall_s=sum(x["wall_s"] or 0.0 for x in calls),
        oor_repeat=oor_repeat(calls),
        long_overlap=long_overlap(calls),
        spec=c.spec if m1 and c is not None else None,
    )
