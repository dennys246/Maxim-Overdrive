"""Step 6.0b's fuel objects (fire_solid §1): the store, its segments and nodes, and how objects enter the world."""

from __future__ import annotations

import ast
import dataclasses
import inspect
import math
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from hypothesis import assume, given
from hypothesis import strategies as st

from maxim_overdrive import data
from simcore.core import fuel, topology
from simcore.core import scene as scene_module
from simcore.core.config import T3
from simcore.core.fuel import FuelDraft, FuelSnapshot, FuelStore, Tables, appended, judge
from simcore.core.fuel_catalogue import Recipe, first_node_m, node_reach_m
from simcore.core.fuel_geometry import (
    ROD,
    SLAB,
    Axis,
    Placement,
    axis_of,
    coordinate_um,
    node_thicknesses_m,
    solid_of,
    strips_um,
)
from simcore.core.fuel_rows import (
    MAX_OBJECT_ID,
    NewObject,
    Placed,
    Rows,
    build_rows,
    initial_density,
    placement_of,
)
from simcore.core.grid import MaterialGrid
from simcore.core.overlap import Box, Cylinder, overlaps
from simcore.core.readonly import frozen
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.scene import constructing
from simcore.core.simulation import Simulation
from simcore.core.world import World
from simcore.core.world_limits import WorldLimits
from simcore.core.writers import UndeclaredWriter, WindowClosed
from tests._cells import as_law
from tests._fuel import (
    BOARD,
    CATALOGUE,
    CHEMISTRY_FIXTURE,
    COMPONENTS,
    LIMITS,
    SIX_STICKS,
    STICK,
    draft_of,
    empty_store,
    fuelled_documents,
)
from tests._sim import no_needs, world_of

MOST_NODES = 256  # NODE_RULE's bound on max_nodes_per_part


def test_a_strip_cut_is_whole_strips_then_the_remainder() -> None:
    assert strips_um(0.05, 0.02) == (20_000, 20_000, 10_000)
    assert strips_um(0.04, 0.02) == (20_000, 20_000)
    assert strips_um(0.01, 0.02) == (10_000,)


def test_a_strip_cut_refuses_a_length_off_the_micrometre() -> None:
    with pytest.raises(Refused, match="whole number of micrometres"):
        strips_um(0.0400005, 0.02)


@given(st.integers(1, 10_000_000), st.integers(1, 1_000_000))
def test_strips_sum_to_the_length_and_only_the_last_is_short(total_um: int, strip_um: int) -> None:
    cut = strips_um(total_um / 1e6, strip_um / 1e6)
    assert sum(cut) == total_um
    assert all(s == strip_um for s in cut[:-1])
    assert 0 < cut[-1] <= strip_um


def test_nodes_grow_by_the_stretch_and_the_last_is_the_remainder() -> None:
    assert node_thicknesses_m(0.007, 0.001, 2.0, 8) == pytest.approx((0.001, 0.002, 0.004))
    nodes = node_thicknesses_m(0.01, 0.001, 2.0, 8)
    assert nodes[:3] == (0.001, 0.002, 0.004)
    assert nodes[3] == pytest.approx(0.003)


def test_one_node_when_the_first_reaches_the_depth() -> None:
    assert node_thicknesses_m(0.0005, 0.001, 1.5, 4) == (0.0005,)


def test_more_nodes_than_the_recipe_allows_is_a_programming_error() -> None:
    with pytest.raises(TypeError, match="past the recipe's 2"):
        node_thicknesses_m(0.01, 0.001, 1.0, 2)


@pytest.mark.parametrize(("depth", "first"), [(0.0, 0.001), (0.01, 0.0), (float("nan"), 0.001)])
def test_a_part_needs_a_positive_depth_and_first_node(depth: float, first: float) -> None:
    with pytest.raises(TypeError, match="must be positive"):
        node_thicknesses_m(depth, first, 1.2, 8)


@given(
    st.floats(1e-4, 0.5),
    st.floats(1e-5, 1e-2),
    st.floats(1.0, 3.0),
)
def test_nodes_sum_to_the_depth_and_agree_with_the_catalogues_reach(depth: float, first: float, stretch: float) -> None:
    assume(node_reach_m(first, stretch, MOST_NODES) >= depth)  # only recipes the catalogue admits
    nodes = node_thicknesses_m(depth, first, stretch, MOST_NODES)
    assert all(n > 0 for n in nodes)
    assert sum(nodes) == pytest.approx(depth, rel=1e-12)
    # the catalogue judges a recipe by node_reach_m; the store's count must be the least that reaches by it
    assert node_reach_m(first, stretch, len(nodes)) >= depth or len(nodes) == 1
    assert len(nodes) == 1 or node_reach_m(first, stretch, len(nodes) - 1) < depth


# -- placement (fire_solid §1.1, O267) -------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("vector", "axis"), [((0, 0, 2), Axis(2, 1)), ((-0.5, 0, 0), Axis(0, -1)), ((0, 3, 0), Axis(1, 1))]
)
def test_an_axis_is_its_direction_along_x_y_or_z(vector: tuple[float, float, float], axis: Axis) -> None:
    assert axis_of(vector, "axis") == axis


@pytest.mark.parametrize("vector", [(0, 0, 0), (1, 1, 0), (0.6, 0, 0.8), (0, 1e-9, 1)])
def test_a_zero_or_tilted_axis_is_refused_bad_axis(vector: tuple[float, float, float]) -> None:
    with pytest.raises(Refused, match="O267") as refused:
        axis_of(vector, "a rod's axis")
    assert refused.value.code is RefusalCode.BAD_AXIS


def test_a_non_finite_axis_is_refused_before_its_direction_is_read() -> None:
    with pytest.raises(Refused) as refused:
        axis_of((float("nan"), 0, 1), "axis")
    assert refused.value.code is RefusalCode.NOT_FINITE


def test_a_slab_needs_two_different_axes() -> None:
    with pytest.raises(Refused, match="must differ") as refused:
        Placement(SLAB, (0, 0, 0), (Axis(0, 1), Axis(0, -1)), (1.0, 0.5, 0.01))
    assert refused.value.code is RefusalCode.BAD_AXIS


def test_a_placement_takes_its_kinds_number_of_axes_and_sizes() -> None:
    with pytest.raises(TypeError, match="takes 1 axes and 2 sizes"):
        Placement(ROD, (0, 0, 0), (Axis(0, 1), Axis(1, 1)), (1.0, 0.01))


@pytest.mark.parametrize(
    ("origin", "size"), [((0.0000005, 0, 0), (1.0, 0.01)), ((0, 0, 0), (1.0, 0.0100004)), ((2000.0, 0, 0), (1.0, 0.01))]
)
def test_a_placement_off_the_micrometre_or_past_the_extent_is_refused(
    origin: tuple[float, ...], size: tuple[float, ...]
) -> None:
    with pytest.raises(Refused) as refused:
        Placement(ROD, origin, (Axis(0, 1),), size)  # type: ignore[arg-type]  # three coordinates
    assert refused.value.code is RefusalCode.OUT_OF_RANGE


@pytest.mark.parametrize(
    ("a", "b", "normal"),
    [
        (Axis(0, 1), Axis(1, 1), Axis(2, 1)),
        (Axis(1, 1), Axis(0, 1), Axis(2, -1)),
        (Axis(1, 1), Axis(2, 1), Axis(0, 1)),
        (Axis(2, 1), Axis(0, 1), Axis(1, 1)),
        (Axis(0, -1), Axis(1, 1), Axis(2, -1)),
        (Axis(0, -1), Axis(2, -1), Axis(1, -1)),
    ],
)
def test_a_slabs_face_normal_is_its_length_axis_cross_its_width_axis(a: Axis, b: Axis, normal: Axis) -> None:
    placement = Placement(SLAB, (0, 0, 0), (a, b), (1.0, 0.5, 0.01))
    assert placement.face_axis == normal
    assert normal.unit == tuple(np.cross(a.unit, b.unit))


def test_a_rods_orientation_is_its_axis_and_its_box_is_its_cylinders() -> None:
    rod = Placement(ROD, (1.0, 2.0, 0.5), (Axis(2, -1),), (0.4, 0.01))
    assert rod.face_axis == Axis(2, -1)
    assert rod.depth_m == 0.01
    assert rod.box_um() == ((990_000, 1_990_000, 100_000), (1_010_000, 2_010_000, 500_000))


def test_a_slabs_box_runs_from_its_origin_along_each_signed_axis() -> None:
    slab = Placement(SLAB, (1.0, 1.0, 0.0), (Axis(0, -1), Axis(1, 1)), (0.6, 0.3, 0.02))
    # length along -x, width along +y: the face normal is -x cross +y = -z, so the thickness runs down from z = 0
    assert slab.box_um() == ((400_000, 1_000_000, -20_000), (1_000_000, 1_300_000, 0))
    assert slab.length_m == 0.6
    assert slab.depth_m == 0.02


# -- rows (fire_solid §1.1, §1.2) ------------------------------------------------------------------------------------

T_K = 293.15


def _placed(recipe: Recipe, placement: Placement, object_id: int = 1, region_id: int = 7) -> Placed:
    first = first_node_m(recipe, CHEMISTRY_FIXTURE)
    return Placed(object_id, recipe, region_id, placement, T_K, first)


def test_the_density_columns_run_in_component_id_order() -> None:
    assert COMPONENTS == ("cellulose_like", "char_like", "wax_like", "wax_liquid_like")


def test_a_boards_density_is_its_skeleton_by_fraction_plus_its_loadings() -> None:
    density = initial_density(BOARD, COMPONENTS)
    assert density.tolist() == [0.8 * BOARD.bulk_density_kg_m3, 0.2 * BOARD.bulk_density_kg_m3, 50.0, 0.0]


def test_a_rods_rows_are_its_strips_along_its_axis_each_with_two_full_profiles() -> None:
    rod = Placement(ROD, (1.0, 2.0, 0.5), (Axis(1, -1),), (0.05, 0.01))
    rows = build_rows(_placed(STICK, rod), COMPONENTS, node_base=40)
    profile = node_thicknesses_m(0.01, first_node_m(STICK, CHEMISTRY_FIXTURE), STICK.stretch, STICK.max_nodes_per_part)
    n = len(profile)
    seg = rows.segments
    assert seg["seg"].tolist() == [0, 1, 2]
    assert seg["centre"].tolist() == [[1.0, 1.99, 0.5], [1.0, 1.97, 0.5], [1.0, 1.955, 0.5]]
    assert seg["orientation"].tolist() == [[0.0, -1.0, 0.0]] * 3
    assert seg["area"].tolist() == [2 * math.pi * 0.01 * s for s in (0.02, 0.02, 0.01)]
    assert seg["part_area"][:, 1].tolist() == [0.0] * 3
    assert seg["node_offset"].tolist() == [[40, 40 + n], [40 + 2 * n, 40 + 3 * n], [40 + 4 * n, 40 + 5 * n]]
    nodes = rows.nodes
    assert len(nodes["node"]) == 3 * 2 * n
    assert nodes["thickness"][:n].tolist() == list(profile)
    assert nodes["part"][: 2 * n].tolist() == [0] * n + [1] * n
    assert nodes["density"][:, 0].tolist() == [600.0] * (6 * n)
    assert set(nodes["t_k"].tolist()) == {T_K}
    assert rows.widest_part == n
    assert rows.area_m2 == pytest.approx(2 * math.pi * 0.01 * 0.05, rel=1e-15)
    obj = rows.objects
    assert (int(obj["object_id"][0]), int(obj["recipe_id"][0]), int(obj["region_id"][0]), int(obj["kind"][0])) == (
        1,
        1,
        7,
        0,
    )
    assert obj["geometry"][0].tolist() == [1.0, 2.0, 0.5, 0.0, -1.0, 0.0, 0.05, 0.01, 0.0, 0.0, 0.0, 0.0]


def test_a_slabs_strips_lie_on_its_exposed_face_spanning_its_width() -> None:
    # length along +x, width along -z: the face normal is +x cross -z = +y, so the face is thickness up y from origin
    slab = Placement(SLAB, (0.0, 1.0, 0.4), (Axis(0, 1), Axis(2, -1)), (0.03, 0.1, 0.02))
    rows = build_rows(_placed(BOARD, slab), COMPONENTS, node_base=0)
    assert rows.segments["centre"].tolist() == [[0.01, 1.02, 0.35], [0.025, 1.02, 0.35]]
    assert rows.segments["orientation"].tolist() == [[0.0, 1.0, 0.0]] * 2
    assert rows.segments["area"].tolist() == [0.02 * 0.1, 0.01 * 0.1]
    assert rows.objects["geometry"][0].tolist() == [0.0, 1.0, 0.4, 1.0, 0.0, 0.0, 0.0, 0.0, -1.0, 0.03, 0.1, 0.02]
    assert int(rows.objects["kind"][0]) == 1


# -- the store (fire_solid §1.1, §1.3, §1.4) -------------------------------------------------------------------------


def _rod_at(y_m: float, radius_m: float = 0.01) -> Placement:
    """A 5 cm rod along x at (1, y_m, 0.5)."""
    return Placement(ROD, (1.0, y_m, 0.5), (Axis(0, 1),), (0.05, radius_m))


def _new(placement: Placement, recipe: Recipe = STICK) -> NewObject:
    return NewObject(recipe, placement, T_K, first_node_m(recipe, CHEMISTRY_FIXTURE))


def _rows(object_id: int, placement: Placement, recipe: Recipe = STICK) -> Rows:
    return build_rows(_placed(recipe, placement, object_id), COMPONENTS, node_base=0)


def _store(limits: WorldLimits = LIMITS) -> FuelStore:
    return empty_store(limits)


def _insert(draft: FuelDraft, placement: Placement, region_id: int = 9) -> None:
    draft.append(draft.admit(_new(placement)), region_id=region_id, token=topology._TOPOLOGY)


def test_an_insert_appends_in_id_order_names_its_region_and_moves_the_counter() -> None:
    store = _store()
    with store.drafting() as draft:
        _insert(draft, _rod_at(0.1), region_id=4)
        _insert(draft, _rod_at(0.2), region_id=5)
    t = store.tables
    assert t.objects["object_id"].tolist() == [1, 2]
    assert t.objects["region_id"].tolist() == [4, 5]
    assert t.segments["object_id"].tolist() == [1, 1, 1, 2, 2, 2]
    assert t.next_object_id == 3
    assert store.version == 1
    assert store.components == COMPONENTS
    assert t.nodes["object_id"].tolist() == sorted(t.nodes["object_id"].tolist())
    assert int(t.segments["node_offset"][3, 0]) == t.nodes_count // 2  # object 2's first node row
    assert not t.nodes["t_k"].flags.writeable


def test_a_window_that_raises_changes_nothing_and_an_unchanged_one_keeps_the_version() -> None:
    """Review Tx1: a window whose body raises leaves the store as it was, and its draft, kept past it, reaches the
    store by no later window; a window that changes nothing keeps the version (and so every digest keyed on it)."""
    store = _store()
    kept: list[FuelDraft] = []
    with pytest.raises(RuntimeError, match="midway"):
        _insert_then_fail(store, kept)
    assert (store.tables.objects_count, store.version) == (0, 0)
    with store.drafting() as later:
        assert later is not kept[0]
        assert later.tables is store.tables  # the new window drafts the store's tables, not the dropped draft's
    assert (store.tables.objects_count, store.version) == (0, 0)


def _insert_then_fail(store: FuelStore, kept: list[FuelDraft]) -> None:
    with store.drafting() as draft:
        _insert(draft, _rod_at(0.1))
        kept.append(draft)
        raise RuntimeError("midway")


def test_the_store_has_one_window_at_a_time() -> None:
    """A second window while one is open would be overwritten by the first's commit, so it is refused, and the first
    still commits what it drafted."""
    store = _store()
    with store.drafting() as draft:
        _insert(draft, _rod_at(0.1))
        with pytest.raises(WindowClosed, match="one owner at a time"), store.drafting():
            pass  # pragma: no cover - the second window is refused before its body runs
    assert (store.tables.objects_count, store.version) == (1, 1)
    with store.drafting():  # and the window is free again after it closes
        pass


def test_a_snapshot_keeps_the_store_it_was_taken_from_and_restores_it_at_its_version() -> None:
    """A checkpoint's store is a value: a commit after it is taken replaces the store's tables, never the snapshot's."""
    store = _store()
    with store.drafting() as draft:
        _insert(draft, _rod_at(0.1))
    taken = store.snapshot()
    assert isinstance(taken, FuelSnapshot)
    with store.drafting() as later:
        _insert(later, _rod_at(0.3))
    assert (taken.tables.objects_count, taken.version) == (1, 1)
    back = FuelStore.restored(taken)
    assert (back.tables, back.version, back.components) == (taken.tables, 1, COMPONENTS)
    assert back.snapshot().limits is taken.limits  # review Eo2: the restored store keeps the world limits
    assert store.tables.objects_count == 2


def test_a_worlds_store_is_built_from_its_catalogue_which_holds_its_limits_and_components() -> None:
    """Review A7: one holder of the limits and the components, the catalogue."""
    store = FuelStore.of(CATALOGUE)
    assert (store.components, store.version, store.tables.objects_count) == (COMPONENTS, 0, 0)
    assert store.snapshot().limits is CATALOGUE.limits


def test_a_store_of_a_chemistry_with_no_component_holds_densities_zero_wide() -> None:
    """The default documents' chemistry has no component, and every world built from documents holds a store: its
    density column is a vector column with no entries, never a plain column (a width of 0 once meant both)."""
    empty = Tables.empty(0)
    assert empty.nodes["density"].shape == (0, 0)
    assert empty.nodes["t_k"].shape == (0,)
    assert FuelStore(empty, limits=LIMITS, components=()).components == ()


def test_rows_admitted_against_another_state_are_refused() -> None:
    draft = draft_of(_store())
    stale = draft.admit(_new(_rod_at(0.1)))
    _insert(draft, _rod_at(0.3))
    with pytest.raises(TypeError, match="another state"):
        draft.append(stale, region_id=1, token=topology._TOPOLOGY)


@pytest.mark.parametrize("token", [None, object(), "topology", scene_module._CONSTRUCTION])
def test_only_topologys_token_appends_to_the_fuel_tables(token: object) -> None:
    """The registry names Topology the fuel tables' one runtime writer (digest commit, A2): an append holding any
    other token, construction's included, or a look-alike, is refused, and the draft is unchanged."""
    draft = draft_of(_store())
    rows = draft.admit(_new(_rod_at(0.1)))
    with pytest.raises(UndeclaredWriter, match="Topology alone"):
        draft.append(rows, region_id=1, token=token)
    assert draft.tables.objects_count == 0
    draft.append(rows, region_id=1, token=topology._TOPOLOGY)
    assert draft.tables.objects_count == 1


def _with_a_rod(store: FuelStore) -> Tables:
    """Tables holding one rod, built off a draft of ``store`` no window holds, so ``store`` is unchanged."""
    side = draft_of(store)
    _insert(side, _rod_at(0.1))
    return side.tables


def test_a_drafts_tables_change_only_through_append() -> None:
    """Review Ar2, Tr1: the token holds only if `append` is the one way in, so a draft's tables are not settable."""
    store = _store()
    with store.drafting() as draft, pytest.raises(AttributeError):
        draft.tables = _with_a_rod(_store())  # type: ignore[misc]
    assert (store.tables.objects_count, store.version) == (0, 0)


def test_no_public_method_of_the_store_takes_a_draft() -> None:
    """Review Ar2, Tr1 (and 4a's round 1, Executor E2, Wire W3): tables reach a store only as its own window's draft,
    changed by Topology's `append`, so no public method of the store takes a draft from outside, one built by hand
    included."""
    takes_a_draft = [
        name
        for name, member in vars(FuelStore).items()
        if not name.startswith("_")
        and callable(getattr(FuelStore, name))
        and "FuelDraft" in str(inspect.signature(getattr(FuelStore, name)).parameters)
    ]
    assert takes_a_draft == []
    assert "drafting" in vars(FuelStore)  # non-vacuity: the scan reads the store's own methods


_STORE_STATE = frozenset({"_tables", "_version", "_draft"})
# Each write as (place, field): a place allowed one field writes no other (4a's delta 3, Architecture N3-A2).
_STORE_STATE_WRITERS = frozenset(
    {
        ("FuelDraft.__init__", "_tables"),  # a draft's own tables, which only its window's commit installs
        ("FuelDraft.append", "_tables"),
        ("FuelStore.__init__", "_tables"),
        ("FuelStore.__init__", "_version"),
        ("FuelStore.__init__", "_draft"),
        ("FuelStore._prepare_commit.install", "_tables"),
        ("FuelStore._prepare_commit.install", "_version"),
        ("FuelStore._open_window", "_draft"),  # opened and closed with the window (4a's delta 2, Executor E5)
        ("FuelStore._close_window", "_draft"),
    }
)


def _written(child: ast.AST) -> str | None:
    """The state field a node writes or spells: an assigned attribute, a string (a `setattr`, say) or a keyword
    (`__dict__.update(_tables=...)`; 4a's delta 2, Concurrency N5)."""
    if isinstance(child, ast.Attribute) and isinstance(child.ctx, ast.Store) and child.attr in _STORE_STATE:
        return child.attr
    if isinstance(child, ast.Constant) and isinstance(child.value, str) and child.value in _STORE_STATE:
        return child.value
    if isinstance(child, ast.keyword) and child.arg in _STORE_STATE:
        return child.arg
    return None


def _state_writes(tree: ast.Module) -> set[tuple[str, str]]:
    """Every write or spelling of a `_tables`, `_version` or `_draft` field in the module, as (`Class.method.inner`,
    field); a write at module level has the empty path."""
    found: set[tuple[str, str]] = set()

    def visit(node: ast.AST, path: str) -> None:
        for child in ast.iter_child_nodes(node):
            field = _written(child)
            if field is not None:
                found.add((path, field))
            if isinstance(child, ast.FunctionDef | ast.AsyncFunctionDef | ast.ClassDef):
                visit(child, f"{path}.{child.name}" if path else child.name)
            else:
                visit(child, path)

    visit(tree, "")
    return found


def test_the_stores_tables_and_version_change_only_in_its_commit() -> None:
    """O301 (4a's delta 1, Architecture N-A1): within `fuel.py`, a store's tables and version are written only as it
    is built and as its window commits (`_prepare_commit`'s `install`), and its draft only as it is built and its
    window opens and closes; a write anywhere else in the module, public or not, is a path around the window no scan
    of calls would see. What this scan does not hold, each recorded in `docs/plans/checklists.md` (4a's delta 3): a
    name computed at run time (`"_tab" + "les"`), which no scan of the source sees; and another module reaching in by
    reflection (`vars(store).update(...)`, `store.__dict__[...]`, `object.__setattr__`), which ruff's SLF001 does not
    flag either (Executor E7, Wire W3-1); `x._tables` from another module is SLF001's, a constant `setattr` B010's.
    Subclassing the store, however its base is spelt, is mypy's: `FuelStore` is `final` (Architecture N3-A1)."""
    assert _state_writes(ast.parse(Path(fuel.__file__).read_text(encoding="utf-8"))) == _STORE_STATE_WRITERS


def test_a_closed_draft_refuses_an_append_and_keeps_its_tables() -> None:
    """`FuelDraft.close` is its window's last word: rows admitted before it are refused after it, the tables kept."""
    draft = draft_of(_store())
    rows = draft.admit(_new(_rod_at(0.3)))
    draft.close()
    with pytest.raises(WindowClosed, match="window has closed"):
        draft.append(rows, region_id=1, token=topology._TOPOLOGY)
    assert draft.tables.objects_count == 0


@pytest.mark.parametrize("raises", [False, True], ids=["committed", "rolled-back"])
def test_a_draft_takes_no_append_once_its_window_has_closed(raises: bool) -> None:
    """4a's round 1, Architecture A1, Concurrency C2: a draft kept past its window would take an append that reaches no
    store; it raises instead, whether its window committed or rolled back (boundaries §4.1: a write anywhere else
    raises)."""
    store, kept = _store(), list[FuelDraft]()
    if raises:
        with pytest.raises(RuntimeError, match="midway"):
            _insert_then_fail(store, kept)
    else:
        with store.drafting() as draft:
            kept.append(draft)
    rows = kept[0].admit(_new(_rod_at(0.3)))
    with pytest.raises(WindowClosed, match="window has closed"):
        kept[0].append(rows, region_id=1, token=topology._TOPOLOGY)
    assert (store.tables.objects_count, store.version) == (0, 0)


def test_a_store_holds_its_nodes_densities_one_per_component() -> None:
    with pytest.raises(TypeError, match="hold 4 densities, not 3"):
        FuelStore(Tables.empty(4), limits=LIMITS, components=COMPONENTS[:3])


# Each limit set just above what one 5 cm rod needs (1 object, 3 segments, 2 x 3 x its widest part padded nodes, its
# side's area), so the first fits and the second, its twin beside it, passes the limit.
_ONE_ROD: dict[RefusalCode, Callable[[Rows], dict[str, Any]]] = {
    RefusalCode.WORLD_LIMIT_OBJECTS: lambda r: {"max_objects": 1},
    RefusalCode.WORLD_LIMIT_SEGMENTS: lambda r: {"max_segments": 5},
    RefusalCode.WORLD_LIMIT_NODES: lambda r: {"max_padded_nodes": 2 * 6 * r.widest_part - 1},
    RefusalCode.WORLD_LIMIT_AREA: lambda r: {"max_surface_m2": 1.5 * r.area_m2},
}


@pytest.mark.parametrize("code", list(_ONE_ROD))
def test_the_second_object_past_a_world_limit_is_refused_and_the_draft_is_unchanged(code: RefusalCode) -> None:
    draft = draft_of(_store(dataclasses.replace(LIMITS, **_ONE_ROD[code](_rows(1, _rod_at(0.1))))))
    _insert(draft, _rod_at(0.1))
    before = draft.tables
    with pytest.raises(Refused) as refused:
        draft.admit(_new(_rod_at(0.2)))
    assert refused.value.code is code
    assert draft.tables is before
    assert draft.next_object_id == 2  # a refusal consumes no id


def test_the_padded_count_takes_the_widest_part_in_the_world() -> None:
    # a thin rod after a thick one is padded to the thick one's width: one node under that count refuses it, which an
    # undercount (the thin rod's own width) would admit (review E2)
    thick, thin = _rows(1, _rod_at(1.0, 0.02)), _rows(2, _rod_at(1.5, 0.002))
    assert thin.widest_part < thick.widest_part
    exact = 2 * 6 * thick.widest_part
    draft = draft_of(_store(dataclasses.replace(LIMITS, max_padded_nodes=exact)))
    _insert(draft, _rod_at(1.0, 0.02))
    _insert(draft, _rod_at(1.5, 0.002))
    assert draft.tables.padded_nodes(segments=6, widest=draft.tables.widest_part) == exact
    short = draft_of(_store(dataclasses.replace(LIMITS, max_padded_nodes=exact - 1)))
    _insert(short, _rod_at(1.0, 0.02))
    with pytest.raises(Refused) as refused:
        _insert(short, _rod_at(1.5, 0.002))
    assert refused.value.code is RefusalCode.WORLD_LIMIT_NODES


def test_the_counter_is_refused_at_its_end_never_wrapped() -> None:
    tables = dataclasses.replace(Tables.empty(len(COMPONENTS)), next_object_id=MAX_OBJECT_ID + 1)
    with pytest.raises(Refused, match="never wrapped") as refused:
        judge(tables, _rows(1, _rod_at(0.1)), LIMITS)
    assert refused.value.code is RefusalCode.OBJECT_IDS_EXHAUSTED


def test_an_empty_store_has_no_widest_part() -> None:
    assert Tables.empty(4).widest_part == 0


@pytest.mark.parametrize(("y_m", "refused"), [(0.1185, True), (0.119, False), (0.121, False)])
def test_a_rod_overlapping_another_by_more_than_a_millimetre_takes_its_space(y_m: float, refused: bool) -> None:
    # two parallel rods of radius 1 cm: axes 18.5 mm apart overlap by 1.5 mm (refused); 19 mm apart by exactly 1 mm,
    # which §1.3 allows; 21 mm apart, not at all
    draft = draft_of(_store())
    _insert(draft, _rod_at(0.1))
    if not refused:
        _insert(draft, _rod_at(y_m))
        assert draft.tables.objects_count == 2
        return
    before = draft.tables
    with pytest.raises(Refused, match="overlaps fuel object 1") as caught:
        draft.admit(_new(_rod_at(y_m)))
    assert caught.value.code is RefusalCode.SPACE_TAKEN
    assert draft.tables is before


def test_a_stored_placement_reads_back_as_it_was_placed() -> None:
    for where, recipe in (
        (_rod_at(0.3), STICK),
        (Placement(SLAB, (0.0, 1.0, 0.4), (Axis(0, 1), Axis(2, -1)), (0.3, 0.1, 0.02)), BOARD),
    ):
        rows = _rows(1, where, recipe)
        assert placement_of(int(rows.objects["kind"][0]), rows.objects["geometry"][0]) == where


# -- Topology inserts (fire_solid §1.4, O216) ------------------------------------------------------------------------


def _grid() -> MaterialGrid:
    return MaterialGrid.empty((2.0, 2.0, 1.0), data.materials(), dx_m=0.2)


def test_an_insert_names_a_cellless_solid_region_with_the_objects_box_then_appends_its_rows() -> None:
    g, draft = _grid(), draft_of(_store())
    v = g.topology_version
    with constructing(g):
        topology.apply(g, [topology.InsertFuel("stick", _new(_rod_at(0.1)))], fuel=draft)
    region = g.regions["stick"]
    assert region.solid
    assert region.footprint.bounds_m == ((1.0, 0.09, 0.49), (1.05, 0.11, 0.51))
    assert region.footprint.centroid_m == (1.025, 0.1, 0.5)
    assert not region.cells.any()  # an object owns no cell (world_model §5)
    assert draft.tables.objects["region_id"].tolist() == [region.id]
    assert g.topology_version == v + 1


def test_a_refused_insert_names_no_region_and_takes_no_id() -> None:
    g, draft = _grid(), draft_of(_store())
    with constructing(g):
        topology.apply(g, [topology.InsertFuel("first", _new(_rod_at(0.1)))], fuel=draft)
        with pytest.raises(Refused) as refused:
            topology.apply(g, [topology.InsertFuel("second", _new(_rod_at(0.1)))], fuel=draft)
        assert refused.value.code is RefusalCode.SPACE_TAKEN
        assert list(g.regions) == ["first"]  # inside the window: a rollback can't hide a row named before the refusal
        assert draft.next_object_id == 2


def test_a_fuel_insert_without_the_fuel_draft_is_a_programming_error() -> None:
    g = _grid()
    with constructing(g), pytest.raises(TypeError, match="fuel store's draft"):
        topology.apply(g, [topology.InsertFuel("stick", _new(_rod_at(0.1)))])


def test_tables_given_without_their_solids_rebuild_them_and_still_refuse_an_overlap() -> None:
    """``solids`` is derived, never stored: tables made from their columns alone (as a checkpoint will make them)
    rebuild it, so the store still refuses fuel overlapping fuel it already holds."""
    store = _store()
    draft = draft_of(store)
    _insert(draft, _rod_at(1.0))
    t = draft.tables
    bare = Tables(t.objects, t.segments, t.nodes, t.next_object_id, t.area_m2)
    assert len(bare.solids) == 1
    rebuilt = FuelDraft(bare, LIMITS, COMPONENTS)
    with pytest.raises(Refused) as refused:
        rebuilt.admit(_new(_rod_at(1.0)))
    assert refused.value.code is RefusalCode.SPACE_TAKEN


def test_the_broad_phase_sends_no_far_solid_to_the_exact_test_and_an_append_adds_one_box(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Review Ed1: the broad phase and the index grown by appends are what make the build linear (F2); with either
    deleted the answers stay right and only these counts see it."""
    counts = {"exact": 0, "solid": 0}

    def counted(name: str, real: Callable[..., Any]) -> Callable[..., Any]:
        def call(*args: Any, **kwargs: Any) -> Any:
            counts[name] += 1
            return real(*args, **kwargs)

        return call

    monkeypatch.setattr("simcore.core.overlap_index.overlaps", counted("exact", overlaps))
    monkeypatch.setattr(fuel, "_solid", counted("solid", fuel._solid))
    draft = draft_of(_store())
    for k in range(20):
        _insert(draft, _rod_at(0.05 + 0.08 * k))  # 1 cm rods 8 cm apart: no two boxes near
    assert counts == {"exact": 0, "solid": 20}


def test_an_overlap_refusal_names_the_object_it_overlaps() -> None:
    """Review Ed3: the id is the overlapped row's, not the first row's."""
    draft = draft_of(_store())
    for y in (0.1, 0.5, 0.9):
        _insert(draft, _rod_at(y))
    with pytest.raises(Refused, match="overlaps fuel object 2 by"):
        draft.admit(_new(_rod_at(0.5)))


def test_tables_replaced_at_the_same_count_judge_overlap_by_their_own_objects() -> None:
    """A table made by ``dataclasses.replace`` can't carry another table's index (review Dd1, Ad6, Wd5): one object
    swapped for another at the same count is judged by the new object's shape, not the old one's."""
    here, there = draft_of(_store()), draft_of(_store())
    _insert(here, _rod_at(1.0))
    _insert(there, _rod_at(2.0))
    assert len(here.tables.solids) == 1  # read, so the index the replace starts from is built
    t = there.tables
    swapped = dataclasses.replace(here.tables, objects=t.objects, segments=t.segments, nodes=t.nodes)
    with pytest.raises(Refused) as refused:
        FuelDraft(swapped, LIMITS, COMPONENTS).admit(_new(_rod_at(2.0)))
    assert refused.value.code is RefusalCode.SPACE_TAKEN
    FuelDraft(swapped, LIMITS, COMPONENTS).admit(_new(_rod_at(1.0)))  # the old shape no longer stands there


def test_tables_that_keep_their_objects_keep_their_overlap_index() -> None:
    """A write that leaves the objects alone (the solid law's nodes, each tick) doesn't rebuild the index (review
    Fd2): it is kept with the geometry column it was built from."""
    draft = draft_of(_store())
    _insert(draft, _rod_at(1.0))
    _insert(draft, _rod_at(2.0))
    t = draft.tables
    assert dataclasses.replace(t, nodes=t.nodes).solids is t.solids


def test_a_coordinate_is_whole_micrometres_within_the_largest_length() -> None:
    assert coordinate_um(-0.25, "x") == -250_000
    cases = ((0.0000005, RefusalCode.OUT_OF_RANGE), (1e9, RefusalCode.OUT_OF_RANGE), (math.nan, RefusalCode.NOT_FINITE))
    for bad, code in cases:
        with pytest.raises(Refused) as refused:
            coordinate_um(bad, "x")
        assert refused.value.code is code


def test_a_placement_becomes_the_overlap_tests_shape() -> None:
    rod = solid_of(_rod_at(1.0, 0.02))
    assert rod == Cylinder(0, (1_000_000, 1_050_000), (1_000_000, 500_000), 20_000)
    slab = Placement(SLAB, (0.0, 0.0, 0.0), (Axis(0, 1), Axis(1, 1)), (0.5, 0.2, 0.02))
    assert solid_of(slab) == Box(((0, 500_000), (0, 200_000), (0, 20_000)))


def test_rows_append_after_the_tables_and_move_the_counter() -> None:
    tables = appended(Tables.empty(len(COMPONENTS)), _rows(1, _rod_at(1.0)))
    assert (tables.objects_count, tables.next_object_id) == (1, 2)
    assert tables.segments_count == len(_rows(1, _rod_at(1.0)).segments["seg"])


def test_more_objects_at_once_than_the_store_has_room_for_are_refused() -> None:
    draft = draft_of(_store(dataclasses.replace(LIMITS, max_objects=2)))
    _insert(draft, _rod_at(1.0))
    draft.refuse_past_objects(1)
    with pytest.raises(Refused) as refused:
        draft.refuse_past_objects(2)
    assert refused.value.code is RefusalCode.WORLD_LIMIT_OBJECTS


@pytest.mark.parametrize("radius_m", [0.002, 0.01, 0.02])
def test_a_rods_nodes_as_cylindrical_shells_hold_its_volume(radius_m: float) -> None:
    """fire_solid §1.2 (review P2): a rod's node is the cylindrical shell between its depths. Read so, the stored rows
    hold the rod's volume, πr²L for length L, to rounding; read as planar thickness times the segment's side area they
    would hold 2πr²L, twice it."""
    placement = _rod_at(1.0, radius_m)
    rows = _rows(1, placement)
    seg, nodes = rows.segments, rows.nodes
    shells = planar = 0.0
    for s in range(len(seg["seg"])):
        length = float(seg["area"][s]) / (2 * math.pi * radius_m)  # a strip's side is 2πr times its length
        mine = (nodes["seg"] == seg["seg"][s]) & (nodes["part"] == 0)  # the unignited part holds the whole area
        outer = radius_m
        for t in nodes["thickness"][mine]:
            inner = outer - float(t)
            shells += math.pi * (outer * outer - inner * inner) * length
            planar += float(t) * float(seg["area"][s])
            outer = inner
        assert abs(outer) < 1e-12  # the profile reaches the axis
    volume = math.pi * radius_m * radius_m * placement.length_m
    assert shells == pytest.approx(volume, rel=1e-12)
    assert planar == pytest.approx(2 * volume, rel=1e-12)


def test_a_reader_of_a_worlds_fuel_holds_a_value_and_cannot_change_the_worlds_store() -> None:
    """O290 (Question W, reviews Ao1, To1): `World.fuel` hands out a snapshot, never the store, so a reader that builds
    a store from it and commits changes that store alone; the world's tables and version stand."""
    world = world_of(Simulation.from_documents(fuelled_documents(SIX_STICKS), dx_m=0.2, config=T3, needs=no_needs(T3)))
    seen = world.fuel
    assert isinstance(seen, FuelSnapshot)
    theirs = FuelStore.restored(seen)
    with theirs.drafting() as draft:
        _insert(draft, _rod_at(1.0))
    assert (theirs.version, theirs.tables.objects_count) == (2, len(SIX_STICKS) + 1)
    now = world.fuel
    assert now is not None
    assert now.tables is seen.tables
    assert (now.version, now.tables.objects_count) == (1, len(SIX_STICKS))


def _six_sticks_world(monkeypatch: pytest.MonkeyPatch) -> tuple[World, list[FuelDraft]]:
    """A world holding the six sticks, and the drafts its store's windows hand out from now on: the world's window
    hands its draft to no one yet (6.0b PR (4b) gives it to `imagine`), so a test takes it as the window opens."""
    world = world_of(Simulation.from_documents(fuelled_documents(SIX_STICKS), dx_m=0.2, config=T3, needs=no_needs(T3)))
    real, drafts = FuelStore.drafting, []

    @contextmanager
    def taken(self: FuelStore) -> Iterator[FuelDraft]:
        with real(self) as draft:
            drafts.append(draft)
            yield draft

    monkeypatch.setattr(FuelStore, "drafting", taken)
    return world, drafts


@pytest.mark.parametrize("cells", [True, False], ids=["cells", "sources-only"])
def test_the_worlds_window_commits_what_its_fuel_draft_holds(monkeypatch: pytest.MonkeyPatch, cells: bool) -> None:
    """fire_solid §1.1, O290 (review Ad1): the world's window composes the fuel store's with the grid's, whether it
    copies the cells or only holds them, so what Topology appends to the tick's draft is the store's once it closes."""
    world, drafts = _six_sticks_world(monkeypatch)
    with world.writing(cells=cells):
        _insert(drafts[-1], _rod_at(1.0))
    assert (world.fuel.version, world.fuel.tables.objects_count) == (2, len(SIX_STICKS) + 1)


def test_a_world_window_that_raises_commits_no_fuel(monkeypatch: pytest.MonkeyPatch) -> None:
    world, drafts = _six_sticks_world(monkeypatch)
    before = world.fuel
    with pytest.raises(RuntimeError, match="midway"):
        _insert_in_window(world, drafts, lambda: _raise(RuntimeError("midway")))
    assert _same_store(world.fuel, before)


def _same_store(a: FuelSnapshot, b: FuelSnapshot) -> bool:
    """Two snapshots of one store at one state: the same tables, not equal ones (`==` on numpy columns raises)."""
    return a.tables is b.tables and a.version == b.version


def _raise(exc: Exception) -> None:
    raise exc


def _insert_in_window(world: World, drafts: list[FuelDraft], then: Callable[[], None]) -> None:
    """A rod appended to the world's window's fuel draft, then ``then`` run inside the same window."""
    with world.writing(cells=True):
        _insert(drafts[-1], _rod_at(1.0))
        then()


def test_the_fuel_commits_only_after_the_cells_have(monkeypatch: pytest.MonkeyPatch) -> None:
    """A window whose cells fail to commit, as the grid freezes its copies, commits no fuel either: the fuel store's
    window is held around the grid's, never inside it (fire_solid §1.1's one rollback across both stores)."""
    world, drafts = _six_sticks_world(monkeypatch)
    before, real, calls = world.fuel, frozen, []

    def fails_second(arr: Any) -> Any:
        calls.append(1)
        if len(calls) == 2:
            raise MemoryError("planted")
        return real(arr)

    monkeypatch.setattr("simcore.core.grid.frozen", fails_second)  # the grid's freeze, as test_ownership breaks it
    with pytest.raises(MemoryError, match="planted"):
        _insert_in_window(world, drafts, lambda: as_law(world.grid, lambda grid: grid.temperature.fill(99.0)))
    assert calls, "non-vacuity: the grid froze its copies"
    assert _same_store(world.fuel, before)
