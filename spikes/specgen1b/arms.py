"""Stage 1b's arms (brief §6), the one table every module reads. Code branches on an arm's flags, never on its name,
so no arm reaches a branch by accident (round 1, W16: stage 1's code branches on ``arm != "A0"``)."""

from __future__ import annotations

from dataclasses import dataclass

from specgen1b.reply import R0, R1


@dataclass(frozen=True)
class Arm:
    name: str
    form: str  # the reply format: r0 or r1 (brief §3)
    h1: bool  # plan first, with plan feedback
    h2: bool  # step 5's faults fed back, and the loop continues on them
    h3: bool  # corner-plus-size boxes
    hosted: bool = False  # C2: a hosted model, the ceiling diagnostic, never a candidate (O58, O97)

    @property
    def hypotheses(self) -> tuple[str, ...]:
        return tuple(h for h, on in (("H1", self.h1), ("H2", self.h2), ("H3", self.h3)) if on)


ARMS = {
    a.name: a
    for a in (
        Arm("B0", R0, h1=False, h2=False, h3=False),
        Arm("B1", R1, h1=True, h2=False, h3=False),
        Arm("B2", R1, h1=True, h2=True, h3=False),
        Arm("B3", R1, h1=True, h2=True, h3=True),
        Arm("C2", R1, h1=True, h2=True, h3=False, hosted=True),  # B2's pack on a hosted model (brief §6)
    )
}
# The arms the rule may read: every local B arm, never the hosted ceiling (O58: a hosted model is never the caller
# candidate), derived from the flags so a new arm can't join by its name.
B_ARMS = tuple(a.name for a in ARMS.values() if not a.hosted)
HOSTED = tuple(a.name for a in ARMS.values() if a.hosted)
A3_RERUN = "A3"  # stage 1's A3, rerun with stage 1's arms.yaml and protocol exactly (brief §6)
A3_PACK = "stage1-a3"  # what an A3 rerun sample's key carries in place of a pack hash (brief §6, §7)


def arm(name: str) -> Arm:
    if name not in ARMS:
        raise KeyError(f"no stage 1b arm {name!r}; the arms are {sorted(ARMS)}")
    return ARMS[name]
