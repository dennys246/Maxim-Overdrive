"""Each sample's outcome, re-derived from its raw replies (plan §7: the scorer never trusts a recorded verdict).

- **B arms and C2:** every attempt is re-checked (``check.check_attempt``) with the pack the header names, found by its
  hash in ``packs/``; the scored attempt is re-chosen (``loop.scored``), and a disagreement with the record is counted.
- **The A3 rerun:** stage 1's protocol exactly (``protocol.classify`` on the last attempt, as stage 1 scores it), and
  step 5 and the diagnostics on its spec, so C1 can be reported beside C0 (brief §5, delta 1 D5).

The composites' automatic parts (brief §5): a **C0 candidate** passes M1 and carries no M2 flag (stage 1's
``Sample.degenerate``); a **C1 candidate** is a C0 candidate with no step 5 fault. A label then decides each.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import geometry  # stage 1's, read-only
import protocol  # stage 1's, read-only
import score  # stage 1's, read-only: its Sample holds M2's flags

from simcore.core.digest import digest
from specgen1b import HERE, loop, rules, solids
from specgen1b.arms import A3_PACK, A3_RERUN, ARMS
from specgen1b.check import check_attempt, densities
from specgen1b.faults import READ, Fault
from specgen1b.instrument import Instrument
from specgen1b.pack import Pack, read_pack
from specgen1b.records import SampleKey
from specgen1b.strict import FileRefused


@dataclass(frozen=True)
class Outcome:
    key: SampleKey
    stratum: str
    family: str | None
    seen: bool | None
    klass: str
    code: str | None
    m1_pass: bool
    degenerate: bool  # any of stage 1's M2 flags
    s2_codes: tuple[str, ...]  # S2 (brief §5): the scored attempt's codes of steps 2 to 5, for every arm alike
    step5_faults: int
    components: int | None
    com_over_base: bool | None
    attempts: int
    scored_disagrees: bool
    tokens: int
    wall_s: float
    spec: dict[str, Any] | None = field(default=None, compare=False, repr=False)  # the scored attempt's, for renders

    @property
    def c0_candidate(self) -> bool:
        return self.m1_pass and not self.degenerate

    @property
    def c1_candidate(self) -> bool:
        return self.c0_candidate and self.step5_faults == 0


def packs_by_hash(inst: Instrument, base: Path = HERE) -> dict[str, Pack]:
    found = [read_pack(p, inst) for p in sorted((base / "packs").glob("pack_*.yaml"))]
    return {p.sha256: p for p in found}


def _degenerate(spec: Mapping[str, Any] | None, meta: Mapping[str, Any]) -> bool:
    prims = None if spec is None else protocol.authored(spec)
    s = score.Sample("", "", "", "", 0, protocol.Verdict(protocol.ACCEPTED), None, prims, "", 0, 0, 0.0, meta)
    return any(s.degenerate.values())


def _cost(rec: Mapping[str, Any]) -> tuple[int, float]:
    a = rec["attempts"]
    tokens = sum((x.get("prompt_tokens") or 0) + (x.get("completion_tokens") or 0) for x in a)
    return tokens, sum(x.get("wall_s") or 0.0 for x in a)


def _b_outcome(
    rec: Mapping[str, Any], head: Mapping[str, Any], pack: Pack, inst: Instrument, arms_yaml: Mapping[str, Any]
) -> tuple[Any, int, bool]:
    a = ARMS[head["arm"]]
    constrained = head["schema_digest"] is not None
    if constrained and head["schema_digest"] != digest(pack.schema(a)):
        raise FileRefused(f"a {head['arm']} run's schema digest isn't its pack's schema: not this pack's run (DB5)")
    checked = []
    for x in rec["attempts"]:
        finish = "length" if x.get("context_overflow") else x["finish"]
        c = check_attempt(x["raw"], finish, arm=a, grammar=constrained, inst=inst, arms_yaml=arms_yaml,
                          schema=pack.schema(a) if a.hosted else None)  # fmt: skip
        checked.append((c, {"passes": loop.passes(a, c), "m1_pass": c.m1_pass}))
    i = loop.scored([flags for _, flags in checked])
    return checked[i][0], len(checked), i != rec["scored"]


def a3_verdict(attempts: Sequence[Mapping[str, Any]], arms_yaml: Mapping[str, Any]) -> tuple[Any, Any]:
    """Stage 1's A3 verdict on a sample, as stage 1 scores it: its last attempt, an overflow read as truncated. The one
    place this is read, for the A3 rerun's outcomes and for stage 1's own replies alike (O106)."""
    last = attempts[-1]
    finish = "length" if last["context_overflow"] else last["finish"]
    return protocol.classify(last["raw"], finish, A3_RERUN, arms_yaml)


def _a3_outcome(rec: Mapping[str, Any], inst: Instrument, arms_yaml: Mapping[str, Any]) -> Any:
    verdict, spec = a3_verdict(rec["attempts"], arms_yaml)
    faults: tuple[Fault, ...] = ()  # step 5's, when it ran
    diag = None
    if verdict.m1_pass and spec is not None:
        prims = protocol.authored(spec)
        assert prims is not None
        judged = solids.judge([geometry.shape(p) for p in prims], tol=inst.contact_tolerance_um)
        faults = rules.faults(judged, None)
        diag = rules.diagnose(prims, judged, densities())
    return verdict, spec, faults, diag


def outcome(
    rec: Mapping[str, Any],
    head: Mapping[str, Any],
    meta: Mapping[str, Any],
    *,
    packs: Mapping[str, Pack],
    inst: Instrument,
    arms_yaml: Mapping[str, Any],
) -> Outcome:
    key = SampleKey(**rec["key"])
    tokens, wall = _cost(rec)
    prompt = rec["prompt"]
    if key.pack == A3_PACK:
        verdict, spec, step5, diag = _a3_outcome(rec, inst, arms_yaml)
        klass, code, m1, attempts, disagrees = verdict.klass, verdict.code, verdict.m1_pass, len(rec["attempts"]), False
        s2 = tuple(f.code for f in step5) if m1 else (() if code is None else (code,))  # steps 2-4's code, as stage 1's
    else:
        if key.pack not in packs:
            raise FileRefused(f"no pack in packs/ has the hash {key.pack}: a run's pack must stay in the tree")
        c, attempts, disagrees = _b_outcome(rec, head, packs[key.pack], inst, arms_yaml)
        spec, step5, diag = c.spec, c.rule_faults, c.diagnostics
        found = (c.fault,) if c.fault is not None else c.rule_faults
        s2 = tuple(f.code for f in found if f.step != READ)  # brief §5: steps 2 to 5
        klass, code, m1 = c.klass, (c.verdict.code if c.verdict else (c.fault.code if c.fault else None)), c.m1_pass
    return Outcome(
        key=key,
        stratum=prompt["stratum"],
        family=prompt["family"],
        seen=prompt["seen"],
        klass=klass,
        code=code,
        m1_pass=m1,
        degenerate=m1 and _degenerate(spec, meta),
        s2_codes=s2,
        step5_faults=len(step5),
        components=None if diag is None else diag.components,
        com_over_base=None if diag is None else diag.com_over_base,
        attempts=attempts,
        scored_disagrees=disagrees,
        tokens=tokens,
        wall_s=wall,
        spec=spec,
    )
