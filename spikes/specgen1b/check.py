"""One attempt through stage 1b's five steps (brief §4), as a pure function of the reply: read, convert, plan, the world
(stage 1's bounds check, then ``place`` in a fresh empty scene), then the upcoming spec rules.

In steps 1 to 4 the first refusal ends the attempt's checks. Step 5 runs on every attempt that passed steps 1 to 3
and that step 4 accepted or refused only ``too_small`` (round 1, A3, E1), whatever the arm, and reports every fault.
Step 5 decides no M1 verdict. The generator's loop (``loop.py``) and the scorer (``scorer.py``) both read this one
function, so what the loop fed back and what the scorer counts can't drift apart.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from functools import cache
from typing import Any

import geometry  # stage 1's, read-only
import protocol  # stage 1's, read-only

from maxim_overdrive.data import materials
from simcore.core.refusals import RefusalCode, agent_text
from specgen1b import plan, rules, solids
from specgen1b.arms import Arm
from specgen1b.faults import WORLD, Fault
from specgen1b.instrument import Instrument
from specgen1b.reply import R1, Converted, convert, parse_fault, read

PLAN_FAULT = "plan_fault"  # the class of an attempt step 3 refused; every other class is stage 1's


@dataclass(frozen=True)
class Checked:
    """How one attempt ended. ``fault`` is the one fault of steps 1 to 4, if any; ``rule_faults`` and
    ``diagnostics`` exist only when step 5 ran."""

    klass: str
    fault: Fault | None
    verdict: protocol.Verdict | None  # step 4's, when the attempt reached it
    converted: Converted | None
    step5_ran: bool = False
    rule_faults: tuple[Fault, ...] = ()
    diagnostics: rules.Diagnostics | None = None

    @property
    def m1_pass(self) -> bool:
        """Stage 1's M1 (plan §5): step 4 accepted the spec, or refused it only as ``too_small``."""
        return self.verdict is not None and self.verdict.m1_pass

    @property
    def spec(self) -> dict[str, Any] | None:
        return None if self.converted is None else self.converted.spec


@cache
def densities() -> dict[str, float]:
    return {name: m.density_kg_m3 for name, m in materials().by_name.items()}


def _world_fault(v: protocol.Verdict) -> Fault:
    assert v.code is not None
    return Fault(WORLD, v.code, v.field, (), v.agent_text)


def _world(spec: Mapping[str, Any], arms_yaml: Mapping[str, Any]) -> protocol.Verdict:
    """Step 4 exactly as stage 1's ``protocol.classify`` runs it, after the parse: the bounds check, then place."""
    if protocol.outside_world(spec):
        code = RefusalCode(arms_yaml["protocol"]["a3_scorer_refusals"]["outside_world"])
        return protocol.Verdict(protocol.OUTSIDE, code.value, None, agent_text(code))
    return protocol.place_verdict(spec)


def check_attempt(
    content: str,
    finish: str | None,
    *,
    arm: Arm,
    grammar: bool,
    inst: Instrument,
    arms_yaml: Mapping[str, Any],
    schema: Mapping[str, Any] | None = None,
) -> Checked:
    """``schema`` is the arm's full schema for a hosted arm, whose provider can't enforce it (O110); else None."""
    klass, reply = read(content, finish, grammar=grammar, schema=schema)
    if reply is None:
        assert klass is not None
        return Checked(klass, parse_fault() if klass == protocol.PARSE_FAILURE else None, None, None)
    converted = convert(
        reply, form=arm.form, reach_cm=inst.reach_cm, limit_cm=inst.limit_cm, functions=inst.functions, arms=arms_yaml
    )
    if isinstance(converted, Fault):
        return Checked(protocol.REFUSED, converted, None, None)
    prims = protocol.authored(converted.spec)
    shapes = None if prims is None else [geometry.shape(p) for p in prims]
    tol = inst.contact_tolerance_um
    if arm.form == R1:
        assert converted.plan is not None
        assert converted.owners is not None
        plan_fault = plan.check(converted.plan, converted.owners, shapes, tol=tol)
        if plan_fault is not None:
            return Checked(PLAN_FAULT, plan_fault, None, converted)
    verdict = _world(converted.spec, arms_yaml)
    if not verdict.m1_pass:
        return Checked(verdict.klass, _world_fault(verdict), verdict, converted)
    assert prims is not None  # place built them
    assert shapes is not None
    judged = solids.judge(shapes, tol=tol)
    return Checked(
        verdict.klass,
        None,
        verdict,
        converted,
        step5_ran=True,
        rule_faults=rules.faults(judged, converted.owners),
        diagnostics=rules.diagnose(prims, judged, densities()),
    )
