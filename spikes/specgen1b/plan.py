"""Step 3 (brief §4), r1 only, on the converted geometry: ``plan_ref``, then ``plan_rest``. The first fault ends the
attempt's checks (steps 1 to 4 stop at their first refusal), so causes are tried in one fixed order:

1. ``plan_ref``, in the brief's order: a ``rests_on`` entry that isn't a plan index (parts in order), then a
   primitive whose ``part`` isn't one (primitives in order); a part whose name an earlier part has; a part resting on
   itself; a part with no primitive. Each cause has its own sentence (owner, 2026-11-30, O103).
2. ``plan_rest``: a ``rests_on`` entry no primitive of the part touches, with contact as step 5 judges it
   (``solids.joined``: in contact or overlapping; overlap is step 5's to report). ``"floor"`` is the spec's base
   (``subcell_solids.md`` §8.4): it holds when one of the part's primitives is in the base (owner, 2026-11-30, O103).
"""

from __future__ import annotations

from collections.abc import Sequence

from geometry import Shape  # stage 1's, read-only

from specgen1b import solids
from specgen1b.faults import PLAN, Fault
from specgen1b.reply import PlanPart


def _ref(cause: str, **at: int) -> Fault:
    return Fault(PLAN, "plan_ref", cause, tuple(at.items()))


def _rests_on_unknown(plan: Sequence[PlanPart], owners: Sequence[int]) -> Fault | None:
    for p, part in enumerate(plan):
        if any(isinstance(r, int) and not 0 <= r < len(plan) for r in part.rests_on):
            return _ref("rests_on_unknown", part=p)
    return None


def _primitive_unknown(plan: Sequence[PlanPart], owners: Sequence[int]) -> Fault | None:
    for i, owner in enumerate(owners):
        if not 0 <= owner < len(plan):
            return _ref("primitive_unknown", primitive=i)
    return None


def _duplicate_name(plan: Sequence[PlanPart], owners: Sequence[int]) -> Fault | None:
    for p, part in enumerate(plan):
        earlier = [q for q in range(p) if plan[q].name == part.name]
        if earlier:
            return _ref("duplicate_name", part=p, other=earlier[0])
    return None


def _self_rest(plan: Sequence[PlanPart], owners: Sequence[int]) -> Fault | None:
    for p, part in enumerate(plan):
        if p in part.rests_on:
            return _ref("self_rest", part=p)
    return None


def _no_primitive(plan: Sequence[PlanPart], owners: Sequence[int]) -> Fault | None:
    owned = set(owners)
    for p in range(len(plan)):
        if p not in owned:
            return _ref("no_primitive", part=p)
    return None


PLAN_REF_CAUSES = (_rests_on_unknown, _primitive_unknown, _duplicate_name, _self_rest, _no_primitive)


def plan_ref(plan: Sequence[PlanPart], owners: Sequence[int]) -> Fault | None:
    """The first cause that holds, in ``PLAN_REF_CAUSES``' order (the brief's)."""
    for cause in PLAN_REF_CAUSES:
        found = cause(plan, owners)
        if found is not None:
            return found
    return None


def plan_rest(plan: Sequence[PlanPart], owners: Sequence[int], shapes: Sequence[Shape], *, tol: int) -> Fault | None:
    """Every ``rests_on`` entry checked in order; references are valid here (``plan_ref`` ran first)."""
    base = solids.base_of(shapes, tol=tol)
    members = {p: [i for i, o in enumerate(owners) if o == p] for p in range(len(plan))}
    for p, part in enumerate(plan):
        for target in part.rests_on:
            if target == "floor":
                if not any(i in base for i in members[p]):
                    return Fault(PLAN, "plan_rest", "floor", (("part", p),))
                continue
            assert isinstance(target, int)
            if not any(solids.joined(shapes[i], shapes[j], tol=tol) for i in members[p] for j in members[target]):
                return Fault(PLAN, "plan_rest", "part", (("part", p), ("other", target)))
    return None


def check(plan: Sequence[PlanPart], owners: Sequence[int], shapes: Sequence[Shape] | None, *, tol: int) -> Fault | None:
    """Step 3: the first plan fault, or None. ``plan_rest`` needs geometry: when a primitive doesn't build
    (``shapes`` is None), only ``plan_ref`` runs here, and step 4 refuses the geometry with place's own code."""
    return plan_ref(plan, owners) or (None if shapes is None else plan_rest(plan, owners, shapes, tol=tol))
