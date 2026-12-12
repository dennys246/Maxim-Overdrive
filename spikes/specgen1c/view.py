"""The text view (brief §5, T3): ``view-1``, items 1 to 4, and ``view-1a``, items 1 to 3, as a pure function of a
converted spec and its plan parts. Every item reads the spec only, never what the world holds (D36 (3)).

1. **Coverage:** each part (the list's under T2, else r1's plan parts), its primitives, and whether it is present.
2. **Contacts:** for each pair of parts in index order, whether they touch and whether they overlap (and by how much),
   by stage 1b's ``solids`` (step 5's contact rule); for a pair that is neither, the gap between them when it is at
   most 5 cm. Then overlaps between primitives of one part, and each part's chain to the floor: the shortest path of
   joined parts down to the spec's base (§8.4), ties to the lowest index.
3. **Sizes:** the object's width (x), depth (y) and height (z), and each part's, in centimetres.
4. **Three views** (``grids.py``).

Parts, pairs and primitives are walked in index order and no set or dict is iterated into the text, so the text is
the same under every ``PYTHONHASHSEED`` (tested in two processes).
"""

from __future__ import annotations

from collections import deque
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


def coverage(obj: Object) -> list[str]:
    lines = ["Coverage:"]
    for p, name in enumerate(obj.names):
        members = obj.members(p)
        listed = "" if obj.counts is None else f"; listed {obj.counts[p]}"
        prims = "primitives " + ", ".join(map(str, members)) if members else "no primitives"
        lines.append(f"part {p} {name} ({obj.functions[p]}): {prims}{listed}; {'present' if members else 'missing'}")
    return lines


def _pair(obj: Object, p: int, q: int, tol: int) -> str | None:
    pairs = [(obj.shapes[i], obj.shapes[j]) for i in obj.members(p) for j in obj.members(q)]
    touch = any(solids.touches(a, b, tol=tol) for a, b in pairs)
    depths = [depth_um(a, b) for a, b in pairs if solids.overlaps(a, b, tol=tol)]
    said = (["touch"] if touch else []) + ([f"overlap by {cm(max(depths))} cm"] if depths else [])
    if said:
        return f"parts {p} and {q}: " + "; ".join(said)
    gap = min((gap_um(a, b) for a, b in pairs), default=None)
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


def _adjacent(obj: Object, tol: int) -> list[list[int]]:
    n = len(obj.names)
    near: list[list[int]] = [[] for _ in range(n)]
    for i in range(len(obj.shapes)):
        for j in range(i + 1, len(obj.shapes)):
            p, q = obj.owners[i], obj.owners[j]
            if p != q and q not in near[p] and solids.joined(obj.shapes[i], obj.shapes[j], tol=tol):
                near[p].append(q)
                near[q].append(p)
    return [sorted(n_) for n_ in near]


def _levels(on_floor: Sequence[int], near: Sequence[Sequence[int]]) -> dict[int, int]:
    """Each part's number of joins from the base (0 for a part on it), breadth first; a part with none is absent."""
    level = dict.fromkeys(on_floor, 0)
    queue = deque(on_floor)
    while queue:
        p = queue.popleft()
        for q in near[p]:
            if q not in level:
                level[q] = level[p] + 1
                queue.append(q)
    return level


def chains(obj: Object, tol: int) -> list[str]:
    """Each part's shortest chain of joined parts to the base. Of the shortest chains, each step goes to the
    lowest-index joined part one level closer to the floor (plan §3 item 11's tie rule)."""
    base = solids.base_of(obj.shapes, tol=tol)
    near = _adjacent(obj, tol)
    level = _levels(sorted({obj.owners[i] for i in base}), near)
    lines = ["Chains to the floor:"]
    for p in range(len(obj.names)):
        if p not in level:
            lines.append(f"part {p}: no chain to the floor")
            continue
        path, at = [p], p
        while level[at] > 0:
            at = min(q for q in near[at] if level.get(q) == level[at] - 1)
            path.append(at)
        lines.append(f"part {p}: " + " -> ".join([*map(str, path), "floor"]))
    return lines


def contacts(obj: Object, tol: int) -> list[str]:
    n = len(obj.names)
    found = [_pair(obj, p, q, tol) for p in range(n) for q in range(p + 1, n)]
    pairs = [line for line in found if line is not None]
    return ["Contacts:", *(pairs or ["no two parts touch, overlap or come within 5 cm"]), *_within_part(obj, tol)]


def _size(shapes: Sequence[Shape]) -> str:
    lo = [min(bounds(s)[0][a] for s in shapes) for a in range(3)]
    hi = [max(bounds(s)[1][a] for s in shapes) for a in range(3)]
    return " x ".join(cm(h - low) for low, h in zip(lo, hi, strict=True)) + " cm"


def sizes(obj: Object) -> list[str]:
    lines = ["Sizes (width x depth x height):", f"object: {_size(obj.shapes)}"]
    for p, name in enumerate(obj.names):
        members = [obj.shapes[i] for i in obj.members(p)]
        lines.append(f"part {p} {name}: {_size(members) if members else 'none'}")
    return lines


def render(version: str, converted: Converted, *, tol: int, listed: PartsList | None = None) -> str:
    """``view-1`` or ``view-1a`` of one object; any other version is refused."""
    if version not in VERSIONS:
        raise ValueError(f"no view {version!r}; this code renders {list(VERSIONS)}")
    obj = read_object(converted, listed)
    lines = [*coverage(obj), *contacts(obj, tol), *chains(obj, tol), *sizes(obj)]
    if version == VIEW_1:
        lines += grids.views(obj.shapes, obj.owners)
    return "\n".join(lines)
