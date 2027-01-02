"""The region table's rows and its rules: what a region is, how it is named, and how its id is given (sim_core.md §7).

A region is a named part of the world. Its cells are the grid's ``region_id`` cells, so they live with the cells
(``simcore.core.grid``), which own the table and write it inside the write window; what a row holds, the one rule for
a name, and the next row a name gets are this module's, and change for reasons the cells' storage doesn't.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from functools import cached_property

import numpy as np
import numpy.typing as npt

from simcore.core.checks import MAXIM_TARGET_ALIASES, entity_key, shown
from simcore.core.geometry import Mask, Point
from simcore.core.readonly import frozen
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Text

# The one rule for a region's name, whoever names it (a scene file, an imagined object, code): printable, bounded,
# and never a name Maxim resolves to the agent itself (step 3b(b) delta review, D-S1, D-S2).
REGION_NAME = Text(reserved=tuple(MAXIM_TARGET_ALIASES))

MAX_REGION_ID = 2**16 - 1  # region_id is u16 (sim_core.md §7); id 0 is unowned. judge refuses before Topology would


# A region's authored extent in metres, (min corner, max corner). It is kept beside the region's cells because the
# cells depend on the grid spacing and the authored bounds don't, so anything that asks "is this point on the region?"
# gets the same answer at every spacing.
Bounds = tuple[tuple[float, float, float], tuple[float, float, float]]


@dataclass(frozen=True)
class Footprint:
    """A region's authored shape in metres: its bounding box and its volume-weighted centroid."""

    bounds_m: Bounds
    centroid_m: Point


@dataclass(frozen=True)
class RegionEntry:
    """A row of the region table (sim_core.md §7): the region's id in ``region_id``, its authored footprint, and
    whether it was solid when named. Ids are given in naming order from 1 and never reused (no region is removed)."""

    id: int
    footprint: Footprint
    solid: bool  # made of a solid material when named; air regions (rooms, doorways) never own a strike point


@dataclass(frozen=True)
class Region(RegionEntry):
    """A named part of the world. ``cells`` move with the grid spacing (and lose cells to later paints);
    ``footprint``, the authored shape, doesn't, so "where is it" and "is this point on it" get the same answer at
    every spacing. The cells are the region's ``region_id`` cells (world_model.md §5's one accessor), found once, when
    first read, from ``ids``: a read-only array (the store's owner at rest, its frozen view in a window), so a region
    is a snapshot of the moment it was taken and no holder can write the ids through it."""

    ids: npt.NDArray[np.generic] = field(compare=False, repr=False)

    def __post_init__(self) -> None:
        if self.ids.flags.writeable:
            raise ValueError("a region reads a read-only region_id (boundaries §5.1)")

    @cached_property
    def cells(self) -> Mask:
        # Frozen means deep (boundaries §5.1): a read-only mask, so no holder can repaint the region through it.
        return frozen(self.ids == self.id)


def taken(table: Mapping[str, RegionEntry], region: str) -> str | None:
    """The name in ``table`` that ``region`` clashes with under Maxim's name normalisation (``entity_key``), or None:
    Maxim resolves an NPC's "crate" to whichever entity normalises to it, so "Crate" and "crate" can't both be named."""
    key = entity_key(region)
    return next((r for r in table if entity_key(r) == key), None)


def full(table: Mapping[str, RegionEntry]) -> bool:
    """Whether ``table`` has no id left for another row: ids are given from 1 (sim_core.md §7) and never reused
    (world_model.md §5, F10)."""
    return len(table) >= MAX_REGION_ID


def new_row(table: Mapping[str, RegionEntry], region: str, footprint: Footprint, *, solid: bool) -> RegionEntry:
    """The row ``region`` would take in ``table``, or a Refused: its name broken or ``taken``, or the table ``full``.
    Ids are given in naming order from 1 (sim_core.md §7). Writes nothing: the cells' owner adds the row, inside its
    window, and stage 2 asks ``taken`` and ``full`` before the window, so the two refuse by one rule."""
    REGION_NAME.convert(region, "a region's name")
    clash = taken(table, region)
    if clash is not None:
        message = f"region {shown(region)} already exists" + ("" if clash == region else f" (as {shown(clash)})")
        raise Refused(message, code=RefusalCode.NAME_TAKEN)
    if full(table):
        raise Refused(f"a world holds at most {MAX_REGION_ID} regions", code=RefusalCode.OUT_OF_RANGE)
    return RegionEntry(len(table) + 1, footprint, solid)  # no region is ever removed, so the count is the highest id
