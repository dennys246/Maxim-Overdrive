"""The text view (brief §5, T3): ``view-1``, items 1 to 4, and ``view-1a``, items 1 to 3, as a pure function of a
converted spec and its plan parts. Every item reads the spec only, never what the world holds (D36 (3)), and shows only
what can differ between objects (O165a; the prompt review's B-1 and S-1).

1. **Parts:** each part (the list's under T2, else r1's plan parts), its primitives, and under T2 how many it built
   against how many the list gave it.
2. **Contacts:** for each pair of parts in index order, whether they touch and whether they overlap (and by how much),
   by stage 1b's ``solids`` (step 5's contact rule); for a pair that is neither, that they meet only at an edge or
   corner, or the gap between them when it is at most 5 cm. Then overlaps between primitives of one part, and each
   primitive step 5 finds with no chain of contacts to the floor (``solids.judge``, the same source as
   ``parts_disconnected``).
3. **Extents:** the object's and each part's, from its low corner to its high corner in centimetres; a part's is the
   box around its primitives.
4. **Three views** (``grids.py``).

Parts, pairs and primitives are walked in index order and no set or dict is iterated into the text, so the text is
the same under every ``PYTHONHASHSEED`` (tested in two processes).
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import geometry  # stage 1's, read-only
import protocol  # stage 1's, read-only
from geometry import Shape
from specgen1b import solids
from specgen1b.reply import Converted

from specgen1c import grids
from specgen1c.measure import bounds, cm, depth_um, gap_um
from specgen1c.parts import PartsList

VIEW_1, VIEW_1A = "view-1", "view-1a"
VERSIONS = (VIEW_1, VIEW_1A)
GAP_SHOWN_UM = 50_000  # brief §5: each gap up to 5 cm


@dataclass(frozen=True)
class Object:
    """What the view reads: each primitive's shape and part, and each part's name and function."""

    shapes: tuple[Shape, ...]
    owners: tuple[int, ...]
    names: tuple[str, ...]
    functions: tuple[str, ...]
    counts: tuple[int, ...] | None  # the list's counts, under T2

    def members(self, p: int) -> list[int]:
        return [i for i, o in enumerate(self.owners) if o == p]


def read_object(converted: Converted, listed: PartsList | None) -> Object:
    """The view's input from an r1 attempt that built (step 4 passed it, so every primitive and owner is valid)."""
    prims = protocol.authored(converted.spec)
    if prims is None or converted.plan is None or converted.owners is None:
        raise ValueError("the view reads an r1 object whose primitives build")
    plan = converted.plan
    if listed is not None and listed.names() != tuple(p.name for p in plan):
        raise ValueError("under T2 the plan parts are the list's, in its order")
    if any(not 0 <= o < len(plan) for o in converted.owners):
        raise ValueError("every primitive's part is a plan index (step 3 holds it)")
    counts = None if listed is None else tuple(p.count for p in listed.parts)
    shapes = tuple(geometry.shape(p) for p in prims)
    return Object(shapes, converted.owners, tuple(p.name for p in plan), tuple(p.function for p in plan), counts)


def parts(obj: Object) -> list[str]:
    lines = ["Parts:"]
    for p, name in enumerate(obj.names):
        members = obj.members(p)
        prims = "primitives " + ", ".join(map(str, members)) if members else "no primitives"
        listed = "" if obj.counts is None else f"; {len(members)} built, at least {obj.counts[p]} listed"
        lines.append(f"part {p} {name} ({obj.functions[p]}): {prims}{listed}")
    return lines


def _pair(obj: Object, p: int, q: int, tol: int) -> str | None:
    pairs = [(obj.shapes[i], obj.shapes[j]) for i in obj.members(p) for j in obj.members(q)]
    touch = any(solids.touches(a, b, tol=tol) for a, b in pairs)
    depths = [depth_um(a, b) for a, b in pairs if solids.overlaps(a, b, tol=tol)]
    said = (["touch"] if touch else []) + ([f"overlap by {cm(max(depths))} cm"] if depths else [])
    if said:
        return f"parts {p} and {q}: " + "; ".join(said)
    gap = min((gap_um(a, b) for a, b in pairs), default=None)
    if gap == 0:
        return f"parts {p} and {q}: meet only at an edge or corner, which is not contact"
    return None if gap is None or gap > GAP_SHOWN_UM else f"parts {p} and {q}: {cm(gap)} cm apart"


def _within_part(obj: Object, tol: int) -> list[str]:
    lines = []
    for p in range(len(obj.names)):
        members = obj.members(p)
        for x, i in enumerate(members):
            for j in members[x + 1 :]:
                if solids.overlaps(obj.shapes[i], obj.shapes[j], tol=tol):
                    depth = cm(depth_um(obj.shapes[i], obj.shapes[j]))
                    lines.append(f"part {p}: primitives {i} and {j} overlap by {depth} cm")
    return lines


def floating(obj: Object, tol: int) -> list[str]:
    """Each primitive with no chain of contacts to the floor, as step 5 finds it (``solids.judge``)."""
    found = solids.judge(obj.shapes, tol=tol).disconnected
    if not found:
        return ["Not reaching the floor: none"]
    lines = ["Not reaching the floor:"]
    for i in found:
        p = obj.owners[i]
        lines.append(f"primitive {i} (part {p} {obj.names[p]}): no chain of contacts down to the floor")
    return lines


def contacts(obj: Object, tol: int) -> list[str]:
    n = len(obj.names)
    found = [_pair(obj, p, q, tol) for p in range(n) for q in range(p + 1, n)]
    pairs = [line for line in found if line is not None]
    return ["Contacts:", *(pairs or ["no two parts touch, overlap or come within 5 cm"]), *_within_part(obj, tol)]


def _extent(shapes: Sequence[Shape]) -> str:
    lo = [min(bounds(s)[0][a] for s in shapes) for a in range(3)]
    hi = [max(bounds(s)[1][a] for s in shapes) for a in range(3)]
    return "(" + ", ".join(map(cm, lo)) + ") to (" + ", ".join(map(cm, hi)) + ")"


def extents(obj: Object) -> list[str]:
    lines = ["Extents in cm, (x, y, z) low corner to high corner:", f"object: {_extent(obj.shapes)}"]
    for p, name in enumerate(obj.names):
        members = [obj.shapes[i] for i in obj.members(p)]
        lines.append(f"part {p} {name}: {_extent(members) if members else 'none'}")
    return lines


def render(version: str, converted: Converted, *, tol: int, listed: PartsList | None = None) -> str:
    """``view-1`` or ``view-1a`` of one object; any other version is refused."""
    if version not in VERSIONS:
        raise ValueError(f"no view {version!r}; this code renders {list(VERSIONS)}")
    obj = read_object(converted, listed)
    lines = [*parts(obj), *contacts(obj, tol), *floating(obj, tol), *extents(obj)]
    if version == VIEW_1:
        lines += grids.views(obj.shapes, obj.owners)
    return "\n".join(lines)
