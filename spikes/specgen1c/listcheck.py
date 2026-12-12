"""The list check (brief §4, T2): after step 5, on authored geometry, every listed part has at least its ``count``
primitives. Step 3 already holds each part's first primitive and each ``on`` (``plan_ref``, ``plan_rest``), so this
check adds only the count.

Its fault, ``parts_count``, names the part's index (the sentence looks up its name) and the two counts. An attempt
with one doesn't pass the loop; it decides no M1 or C1 verdict. It catches a listed part never built, not a part the
list forgot.
"""

from __future__ import annotations

from collections.abc import Sequence

from specgen1b import loop
from specgen1b.arms import Arm
from specgen1b.check import Checked
from specgen1b.faults import Fault

from specgen1c.parts import PartsList

COUNT_STEP = 6  # after stage 1b's step 5


def parts_count(listed: PartsList, owners: Sequence[int]) -> tuple[Fault, ...]:
    """Every part with fewer primitives than its ``count``, in part order."""
    found = []
    for p, part in enumerate(listed.parts):
        built = sum(1 for o in owners if o == p)
        if built < part.count:
            found.append(Fault(COUNT_STEP, "parts_count", None, (("part", p), ("count", part.count), ("built", built))))
    return tuple(found)


def list_faults(listed: PartsList, c: Checked) -> tuple[Fault, ...]:
    """The list check on one checked attempt: it runs only where step 5 ran (brief §4, "after step 5")."""
    if not c.step5_ran:
        return ()
    assert c.converted is not None
    assert c.converted.owners is not None  # an r1 attempt: the list's geometry is always r1 once inserted
    return parts_count(listed, c.converted.owners)


def passes(arm: Arm, c: Checked, faults: Sequence[Fault]) -> bool:
    """Stage 1b's pass (M1, and no step 5 fault in an H2 arm), and no list fault."""
    return loop.passes(arm, c) and not faults
