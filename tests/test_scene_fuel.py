"""The scene's ``fuel:`` entries (scene v3; fire_solid §1.3, §1.4, §5.2; ``simcore.core.scene_fuel``): what the scene
alone judges when it is read (a new region's name, the extent, overlap with solid primitives, exactly in µm), what
the catalogue judges when it is built (the recipe, its kinds and ranges, the ambient cap of O179 R1), and the build
itself: each entry a region with no cell and an object in the store's draft, inserted after every paint.

The generated tests (``tests/test_formats.py``) feed every field of both kinds its bad values; these hold the rules a
schema can't say."""

from __future__ import annotations

import dataclasses
import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import yaml

from maxim_overdrive import data
from simcore.adapters.loaders import read_yaml
from simcore.core import scene as scene_module
from simcore.core import topology
from simcore.core.fuel_geometry import OVERLAP_TOLERANCE_UM, ROD, Axis, Placement
from simcore.core.grid import MaterialGrid
from simcore.core.overlap import Cylinder
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.scene import SCENE, Scene, boxes_overlap, constructing
from simcore.core.scene_fuel import FuelEntry, check_ambient, check_entries, requests
from tests._fuel import BOARD, CATALOGUE, CHEMISTRY_FIXTURE, LIMITS, STICK, draft_of, empty_store
from tests._log import ROOT

MATERIALS = data.materials()
FLOOR = {"kind": "box", "name": "floor", "material": "concrete", "min_m": [0.0, 0.0, 0.0], "max_m": [1.0, 1.0, 0.2]}


def _rod(region: str = "kindling", **change: Any) -> dict[str, Any]:
    """A 30 cm stick along x, 1 cm in radius, its axis 25 cm up: clear of the floor by 4 cm, at any radius it admits."""
    rod = {"kind": "rod", "recipe": "stick_like", "region": region, "origin_m": [0.1, 0.5, 0.25], "axis": [1, 0, 0]}
    return {**rod, "length_m": 0.3, "radius_m": 0.01, **change}


def _slab(region: str = "plank", **change: Any) -> dict[str, Any]:
    """A 50 x 20 x 2 cm board lying on the floor: its thickness runs up, along x cross y."""
    slab = {"kind": "slab", "recipe": "board_like", "region": region, "origin_m": [0.2, 0.1, 0.2]}
    sizes = {"length_m": 0.5, "width_m": 0.2, "thickness_m": 0.02}
    return {**slab, "length_axis": [1, 0, 0], "width_axis": [0, 1, 0], **sizes, **change}


def _raw(*fuel: dict[str, Any], **change: Any) -> dict[str, Any]:
    raw = {"version": 3, "extent_m": [1.0, 1.0, 1.0], "primitives": [FLOOR], "spawns": [], "items": []}
    return {**raw, "fuel": list(fuel), **change}


def _code(raw: dict[str, Any]) -> RefusalCode:
    with pytest.raises(Refused) as caught:
        Scene.from_dict(raw)
    return caught.value.code


def _build(scene: Scene) -> tuple[MaterialGrid, Any]:
    """The scene built at 0.2 m into a fresh store's draft, committed: the grid and the store."""
    store = empty_store()
    with store.drafting() as draft:
        grid = scene.build(MATERIALS, dx_m=0.2, catalogue=CATALOGUE, fuel=draft)
    return grid, store


def _build_code(raw: dict[str, Any]) -> RefusalCode:
    with pytest.raises(Refused) as caught:
        _build(Scene.from_dict(raw))
    return caught.value.code


# -- reading ----------------------------------------------------------------------------------------------------------


def test_an_entry_reads_as_its_recipe_region_and_placement():
    rod, slab = Scene.from_dict(_raw(_rod(), _slab())).fuel
    docs = SCENE.read(_raw(_rod()), "scene")["fuel"]
    assert isinstance(docs, tuple)  # a ListOf reads as a tuple
    assert FuelEntry.from_document(docs[0]) == rod
    assert rod == FuelEntry("stick_like", "kindling", Placement(ROD, (0.1, 0.5, 0.25), (Axis(0, 1),), (0.3, 0.01)))
    assert slab.placement.face_axis == Axis(2, 1)
    assert slab.placement.box_um() == ((200_000, 100_000, 200_000), (700_000, 300_000, 220_000))


@pytest.mark.parametrize(
    "entry",
    [_rod(axis=[1, 1, 0]), _rod(axis=[0, 0, 0]), _slab(width_axis=[1, 0, 0]), _slab(length_axis=[0.6, 0.8, 0])],
    ids=["tilted rod", "no axis", "slab axes equal", "tilted slab"],
)
def test_an_axis_off_x_y_and_z_is_refused(entry):
    """O267: fuel objects lie along x, y or z only."""
    assert _code(_raw(entry)) is RefusalCode.BAD_AXIS


@pytest.mark.parametrize(
    ("fuel", "spawns"),
    [
        ([_rod(region="floor")], []),
        ([_rod(region="FLOOR")], []),
        ([_rod(region="runner")], [{"name": "runner", "archetype": "human", "at_m": [0.5, 0.5, 0.2]}]),
        ([_rod(), _slab(region="kindling")], []),
    ],
    ids=["a primitive's", "a primitive's under Maxim's rule", "a spawn's", "another entry's"],
)
def test_an_entrys_region_must_be_a_new_name(fuel, spawns):
    assert _code(_raw(*fuel, spawns=spawns)) is RefusalCode.NAME_TAKEN


@pytest.mark.parametrize(
    "entry",
    [
        _rod(length_m=0.95),
        _rod(axis=[-1, 0, 0]),
        _slab(origin_m=[0.2, 0.1, 0.99]),
        _rod(length_m=0.900001),
        _rod(origin_m=[0.299999, 0.5, 0.25], axis=[-1, 0, 0]),
    ],
    ids=["past x", "below 0 on x", "past z", "1 um past x", "1 um below 0 on x"],
)
def test_an_object_partly_outside_the_extent_is_refused(entry):
    """fire_solid §1.3: one partly outside the world is refused, never clipped."""
    assert _code(_raw(entry)) is RefusalCode.OUTSIDE_EXTENT


def test_the_scene_alone_judges_its_entries_and_takes_their_names():
    """``check_entries`` adds each entry's name to ``taken`` under Maxim's rule, so the next clash is found."""
    taken = {"floor"}
    entry = Scene.from_dict(_raw(_rod())).fuel[0]
    check_entries([entry], extent_m=(1.0, 1.0, 1.0), taken=taken, solids=[])
    assert taken == {"floor", "kindling"}
    with pytest.raises(Refused) as caught:
        check_entries([entry], extent_m=(1.0, 1.0, 1.0), taken=taken, solids=[])
    assert caught.value.code is RefusalCode.NAME_TAKEN


def test_an_object_reaching_exactly_to_the_extent_is_inside():
    assert Scene.from_dict(_raw(_rod(length_m=0.9))).fuel[0].placement.box_um()[1][0] == 1_000_000
    back = _rod(origin_m=[0.3, 0.5, 0.25], axis=[-1, 0, 0])
    assert Scene.from_dict(_raw(back)).fuel[0].placement.box_um()[0][0] == 0


# -- overlap with solid primitives ------------------------------------------------------------------------------------


def test_an_object_may_sink_into_a_solid_primitive_up_to_the_tolerance_and_no_further():
    """The 1 mm tolerance, exactly in µm: a board 1 mm into the floor is accepted, 1 mm and 2 µm into it refused."""
    assert OVERLAP_TOLERANCE_UM == 1000
    assert Scene.from_dict(_raw(_slab(origin_m=[0.2, 0.1, 0.199]))).fuel
    assert _code(_raw(_slab(origin_m=[0.2, 0.1, 0.198998]))) is RefusalCode.SPACE_TAKEN


def test_a_rod_through_an_upright_cylinder_is_refused_and_one_beside_it_is_not():
    post = {"kind": "cylinder", "name": "post", "material": "wood", "center_xy_m": [0.6, 0.5], "radius_m": 0.1}
    post["z_m"] = [0.2, 0.8]
    assert _code(_raw(_rod(length_m=0.45), primitives=[FLOOR, post])) is RefusalCode.SPACE_TAKEN
    # upright, 113.1 mm from the post's axis against 110 mm of radii: their boxes overlap, the cylinders don't
    beside = _rod(origin_m=[0.52, 0.42, 0.25], axis=[0, 0, 1])
    assert Scene.from_dict(_raw(beside, primitives=[FLOOR, post])).fuel
    touching = _rod(origin_m=[0.6, 0.39, 0.25], axis=[0, 0, 1])  # 110 mm apart: touching is not overlap
    assert Scene.from_dict(_raw(touching, primitives=[FLOOR, post])).fuel


def test_a_scene_cylinder_is_judged_at_its_own_centre():
    """Its centre is x then y across its z axis (review E5: the other tests' posts sit where x equals y)."""
    post = scene_module.Cylinder((0.3, 0.7), 0.05, (0.2, 0.6), "concrete", name="post")
    assert post.solid() == Cylinder(2, (200_000, 600_000), (300_000, 700_000), 50_000)


def test_air_primitives_take_no_space_from_fuel():
    air = {"kind": "box", "material": "air", "min_m": [0.0, 0.0, 0.2], "max_m": [1.0, 1.0, 1.0]}
    assert Scene.from_dict(_raw(_rod(), primitives=[FLOOR, air])).fuel


def test_an_unnamed_solid_primitive_takes_space_too():
    unnamed = {k: v for k, v in FLOOR.items() if k != "name"}
    assert _code(_raw(_slab(origin_m=[0.2, 0.1, 0.15]), primitives=[unnamed])) is RefusalCode.SPACE_TAKEN


def _slat(across_m: float, axis: int, **change: Any) -> dict[str, Any]:
    """A concrete slat 0.2 m on its other sides, ``across_m`` thick along ``axis``, from (0.5, 0.4, 0.3)."""
    lo, hi = [0.5, 0.4, 0.3], [0.7, 0.6, 0.5]
    hi[axis] = lo[axis] + across_m
    return {"kind": "box", "name": "slat", "material": "concrete", "min_m": lo, "max_m": hi, **change}


def _post(radius_m: float = 0.05, tall_m: float = 0.2, **change: Any) -> dict[str, Any]:
    post = {"kind": "cylinder", "name": "post", "material": "wood", "center_xy_m": [0.5, 0.5], "radius_m": radius_m}
    return {**post, "z_m": [0.3, 0.3 + tall_m], **change}


_AT_2_MM = [_slat(0.002, 0), _slat(0.002, 1), _slat(0.002, 2), _post(radius_m=0.001), _post(tall_m=0.002)]


@pytest.mark.parametrize("thin", _AT_2_MM, ids=["box x", "box y", "box z", "cylinder diameter", "cylinder height"])
def test_a_solid_primitive_2_mm_across_is_refused_with_or_without_fuel(thin: dict[str, Any]):
    """fire_solid §1.3 (Ed5, owner 2026-12-24): every extent of a solid primitive exceeds 2 mm, so overlap sees fuel
    inside it. A scene with no fuel is refused too: the rule is the scene's, read before any entry."""
    for fuel in ((), (_rod(),)):
        with pytest.raises(Refused, match=f"solid primitive '{thin['name']}' is 2000 µm across") as caught:
            Scene.from_dict(_raw(*fuel, primitives=[FLOOR, thin]))
        assert (caught.value.code, caught.value.field) == (RefusalCode.OUT_OF_RANGE, "primitives")


@pytest.mark.parametrize(
    "thick",
    [_slat(0.002001, 0), _slat(0.002001, 1), _slat(0.002001, 2), _post(radius_m=0.001001), _post(tall_m=0.002001)],
    ids=["box x", "box y", "box z", "cylinder diameter", "cylinder height"],
)
def test_a_solid_primitive_a_micrometre_over_2_mm_is_read(thick: dict[str, Any]):
    assert Scene.from_dict(_raw(_rod(), primitives=[FLOOR, thick])).primitives[1].name == thick["name"]


def test_a_stick_through_a_paper_thin_slat_is_refused_by_the_slat():
    """Ed5's failure scenario: a 0.4 mm slat across the stick's path is under the tolerance, so overlap alone would
    admit the stick through it; the slat is refused before the stick is judged."""
    slat = _slat(0.0004, 0, min_m=[0.25, 0.0, 0.2], max_m=[0.2504, 1.0, 0.5])
    with pytest.raises(Refused, match="'slat' is 400 µm across") as caught:
        Scene.from_dict(_raw(_rod(), primitives=[FLOOR, slat]))
    assert caught.value.code is RefusalCode.OUT_OF_RANGE


def test_a_cylinder_is_judged_on_its_diameter_in_whole_micrometres():
    """A radius of 1000.4 um rounds to 1000, a 2000 um diameter, refused; 1001 um reads (delta 2, Pe2 and Ee4: the
    radius is rounded before it is doubled, as overlap judges it)."""
    with pytest.raises(Refused, match="'post' is 2000 µm across"):
        Scene.from_dict(_raw(primitives=[FLOOR, _post(radius_m=0.0010004)]))
    assert Scene.from_dict(_raw(primitives=[FLOOR, _post(radius_m=0.001001)])).primitives[1].name == "post"


def test_an_unnamed_thin_solid_is_named_by_its_kind_and_thin_air_is_read():
    unnamed = {k: v for k, v in _post(radius_m=0.001).items() if k != "name"}
    with pytest.raises(Refused, match="solid primitive 'cylinder' is 2000 µm across"):
        Scene.from_dict(_raw(primitives=[FLOOR, unnamed]))
    assert Scene.from_dict(_raw(_rod(), primitives=[FLOOR, _slat(0.0004, 0, material="air")])).fuel


# -- building ---------------------------------------------------------------------------------------------------------


def test_each_entry_becomes_a_region_with_no_cell_and_an_object_in_entry_order():
    grid, store = _build(Scene.from_dict(_raw(_rod(), _slab(), ambient_c=15.0)))
    objects = store.tables.objects
    assert objects["object_id"].tolist() == [1, 2]
    assert objects["recipe_id"].tolist() == [STICK.id, BOARD.id]
    assert objects["region_id"].tolist() == [grid.regions["kindling"].id, grid.regions["plank"].id]
    assert not np.isin(grid.field("region_id"), objects["region_id"]).any()  # an object owns no cell
    assert grid.regions["plank"].footprint.bounds_m == ((0.2, 0.1, 0.2), (0.7, 0.3, 0.22))
    assert set(store.tables.nodes["t_k"].tolist()) == {15.0 + 273.15}  # nodes start at the scene's ambient


def test_a_refused_entry_leaves_the_store_unchanged():
    """fire_solid §1.4: a refusal on a later entry leaves the tables as they were: the store's window, around the
    build as construction holds it, commits nothing when the build raises."""
    store = empty_store()
    scene = Scene.from_dict(_raw(_rod(), _slab(), _rod(region="twin", origin_m=[0.1, 0.5, 0.255])))
    with pytest.raises(Refused) as caught, store.drafting() as draft:
        scene.build(MATERIALS, dx_m=0.2, catalogue=CATALOGUE, fuel=draft)
    assert caught.value.code is RefusalCode.SPACE_TAKEN  # the third overlaps the first: the store's own check
    t = store.tables
    assert (t.objects_count, t.segments_count, t.nodes_count, t.next_object_id, store.version) == (0, 0, 0, 1, 0)


@pytest.mark.parametrize(
    ("entry", "code"),
    [
        (_rod(recipe="no_such_recipe"), RefusalCode.UNKNOWN_RECIPE),
        (_rod(recipe="board_like"), RefusalCode.KIND_NOT_ADMITTED),
        (_rod(radius_m=0.021), RefusalCode.OUT_OF_RANGE),
        (_rod(length_m=0.049), RefusalCode.OUT_OF_RANGE),
        (_slab(thickness_m=0.0049), RefusalCode.OUT_OF_RANGE),
        (_slab(width_m=0.51), RefusalCode.OUT_OF_RANGE),
    ],
    ids=["unknown recipe", "kind not admitted", "radius over", "length under", "thickness under", "width over"],
)
def test_the_catalogue_judges_each_entry_when_the_scene_is_built(entry, code):
    """Ranges refuse, never clamp (fire_solid §5.2). The stick admits a rod of 5 cm to 1 m and 2 to 20 mm in radius;
    the board a slab 10 cm to 2 m long, 5 to 50 cm wide and 5 to 50 mm thick."""
    assert _build_code(_raw(entry)) is code


def test_a_size_on_its_ranges_bound_is_admitted():
    _, store = _build(Scene.from_dict(_raw(_rod(radius_m=0.02, length_m=0.05), _slab(thickness_m=0.005))))
    assert store.tables.objects_count == 2


def test_a_scene_with_fuel_needs_the_catalogue_and_the_draft_and_one_without_needs_neither():
    scene = Scene.from_dict(_raw(_rod()))
    with pytest.raises(TypeError, match="fuel catalogue"):
        scene.build(MATERIALS, dx_m=0.2)
    with pytest.raises(TypeError, match="fuel catalogue"):
        scene.build(MATERIALS, dx_m=0.2, catalogue=CATALOGUE)
    assert "floor" in Scene.from_dict(_raw()).build(MATERIALS, dx_m=0.2).regions


def test_each_primitive_is_masked_as_it_is_painted_and_fuel_inserts_last(monkeypatch):
    """Construction never holds every primitive's full-grid mask at once (review F1: a tuple of them took 520 MB at
    400 boxes); every fuel object is named after every primitive's region (§1.4, O216: review D2)."""
    events: list[str] = []

    def logged(event: str, real: Any) -> Any:
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            events.append(event)
            return real(*args, **kwargs)

        return wrapper

    monkeypatch.setattr(scene_module.Box, "mask", logged("mask", scene_module.Box.mask))
    monkeypatch.setattr(MaterialGrid, "paint", logged("paint", MaterialGrid.paint))
    monkeypatch.setattr(MaterialGrid, "name_object", logged("insert", MaterialGrid.name_object))
    shelf = {"kind": "box", "name": "shelf", "material": "concrete", "min_m": [0.0, 0.8, 0.2], "max_m": [1.0, 1.0, 0.4]}
    grid, _ = _build(Scene.from_dict(_raw(_rod(), _slab(), primitives=[FLOOR, shelf])))
    assert events == ["mask", "paint", "mask", "paint", "insert", "insert"]
    assert min(grid.regions[f].id for f in ("kindling", "plank")) > max(grid.regions[p].id for p in ("floor", "shelf"))


def test_a_cell_edit_after_a_fuel_insert_in_one_batch_is_refused():
    """Topology holds §1.4's order itself, not only the scene's request order (review A5)."""
    entry = Scene.from_dict(_raw(_rod())).fuel[0]
    (insert,) = requests([entry], CATALOGUE, ambient_c=20.0)
    grid = MaterialGrid.empty((1.0, 1.0, 1.0), MATERIALS, dx_m=0.2, ambient_c=20.0)
    draft = draft_of(empty_store())
    late = topology.Paint(np.ones(grid.shape, dtype=np.bool_), "concrete")
    with pytest.raises(TypeError, match="inserts come last"), constructing(grid):
        topology.apply(grid, [insert, late], fuel=draft)
    assert "kindling" not in grid.regions  # the window rolled back


def test_entries_past_the_object_limit_are_refused_before_anything_is_painted(monkeypatch):
    painted: list[object] = []
    monkeypatch.setattr(MaterialGrid, "paint", lambda *a, **k: painted.append(a))
    store = empty_store(dataclasses.replace(LIMITS, max_objects=1))
    scene = Scene.from_dict(_raw(_rod(), _slab()))
    with pytest.raises(Refused) as caught:
        scene.build(MATERIALS, dx_m=0.2, catalogue=CATALOGUE, fuel=draft_of(store))
    assert caught.value.code is RefusalCode.WORLD_LIMIT_OBJECTS
    assert painted == []


@pytest.mark.parametrize(
    ("spell", "value"),
    [
        (lambda z: _rod(origin_m=[0.1, 0.5, z]), 0.41),
        (lambda r: _rod(radius_m=r), 0.01),
        (lambda length: _rod(length_m=length), 0.3),
    ],
    ids=["origin", "radius", "length"],
)
def test_two_spellings_of_one_placement_store_the_same_bytes(spell: Callable[[float], dict[str, Any]], value: float):
    """A placement holds whole micrometres (review D4, Pd1), so every table built from it is the same bytes: the
    digest will hash them."""
    spellings = (value, float(np.nextafter(value, 1.0)))  # two floats one µm rounds alike
    assert spellings[0] != spellings[1]
    a, b = (_build(Scene.from_dict(_raw(spell(v))))[1].tables for v in spellings)
    for table in ("objects", "segments", "nodes"):
        left, right = getattr(a, table), getattr(b, table)
        assert left.keys() == right.keys()
        for column in left:
            assert left[column].tobytes() == right[column].tobytes(), (table, column)
    assert a.area_m2 == b.area_m2


# -- the ambient cap (O179 R1) ----------------------------------------------------------------------------------------


def test_an_ambient_above_the_chemistrys_cap_is_refused_and_one_at_it_is_not():
    cap = CHEMISTRY_FIXTURE.cutoff.ambient_cap_c
    check_ambient(cap, CHEMISTRY_FIXTURE)
    with pytest.raises(Refused) as caught:
        check_ambient(np.nextafter(cap, np.inf), CHEMISTRY_FIXTURE)
    assert caught.value.code is RefusalCode.OUT_OF_RANGE
    assert caught.value.field == "ambient_c"


@pytest.mark.parametrize("fuel", [[_rod()], []], ids=["with fuel", "without fuel"])
def test_a_scene_built_with_the_catalogue_is_built_only_under_the_cap(fuel):
    """Held to the cap whether or not it has fuel (review T3): imagined fuel may land in it later."""
    warm = _raw(*fuel, ambient_c=CHEMISTRY_FIXTURE.cutoff.ambient_cap_c + 1.0)
    assert _build_code(warm) is RefusalCode.OUT_OF_RANGE


# -- known gaps, each a strict red gate --------------------------------------------------------------------------------


@pytest.mark.xfail(
    strict=True,
    raises=Refused,
    reason="Known gap `imagined-fuel-has-no-present-geometry-to-be-judged-against` (question 2): fuel is judged "
    "against solid primitives as authored, so a stick in a doorway carved by air is refused; S1's present geometry "
    "flips it",
)
def test_a_stick_laid_in_a_doorway_carved_by_air_is_admitted():
    wall = {"kind": "box", "name": "wall", "material": "concrete", "min_m": [0.0, 0.4, 0.2], "max_m": [1.0, 0.6, 1.0]}
    door = {"kind": "box", "material": "air", "min_m": [0.4, 0.4, 0.2], "max_m": [0.6, 0.6, 1.0]}
    stick = _rod(origin_m=[0.5, 0.4, 0.25], axis=[0, 1, 0], length_m=0.2)  # across the doorway, inside its air
    assert Scene.from_dict(_raw(stick, primitives=[FLOOR, wall, door])).fuel


@pytest.mark.xfail(
    strict=True,
    raises=Refused,
    reason="Known gap `fuel-objects-lie-along-x-y-or-z-only` (O267): a leaning rod is refused bad_axis until the "
    "first content needs one or subcell_solids' pose leaves identity (D32)",
)
def test_a_leaning_stick_enters_the_scene():
    leaning = _rod(axis=[1, 0, 1], length_m=0.2)
    _, store = _build(Scene.from_dict(_raw(leaning)))
    assert store.tables.objects_count == 1


# -- the carve tripwire (O280, the owner's (A), 2026-12-24) ------------------------------------------------------------

SCENE_ROOTS = ("content", "data", "tests/fixtures")
SEALED_DIRS = frozenset({"labels", "runs"})  # never walked into (the sealed set's rule), so never read


def _scene_files(roots: list[Path]) -> list[Path]:
    """Every scene file under ``roots``: a YAML file in a ``scenes/`` directory, or named ``scene.yaml``."""
    found = []
    for root in roots:
        for here, dirs, files in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in SEALED_DIRS)
            at = Path(here)
            found += [at / f for f in files if f.endswith(".yaml") and (f == "scene.yaml" or at.name == "scenes")]
    return sorted(found)


def _carves_holding_fuel(path: Path) -> list[str]:
    """Each fuel entry within a carve's footprint, grown by the tolerance: an air primitive painted after a solid it
    cuts, named or not (an unnamed solid takes fuel's space too). A scene older than v3 places no fuel, so only the
    current version is built."""
    raw = read_yaml(path)
    if not isinstance(raw, dict) or raw.get("version") != SCENE.version:
        return []
    scene, grow = Scene.from_dict(raw), OVERLAP_TOLERANCE_UM / 1e6
    out = []
    for i, solid in enumerate(scene.primitives):
        carves = [
            a for a in scene.primitives[i + 1 :] if a.material == "air" and boxes_overlap(a.bounds_m, solid.bounds_m)
        ]
        for air in carves if solid.material != "air" else []:
            (lo, hi) = air.bounds_m
            grown = ((lo[0] - grow, lo[1] - grow, lo[2] - grow), (hi[0] + grow, hi[1] + grow, hi[2] + grow))
            out += [f"{path.name}: {f.region} in a carve of {solid.name or solid.kind}" for f in scene.fuel
                    if boxes_overlap(grown, f.placement.footprint.bounds_m)]  # fmt: skip
    return out


def test_no_committed_scene_lays_fuel_in_a_carve():
    """Known gap `imagined-fuel-has-no-present-geometry-to-be-judged-against`, question 2: scene fuel is judged against
    solids as authored, so fuel in a carved doorway is refused. No committed scene carves today; this fails the day one
    lays fuel in a carve, before content ships a scene the rule would wrongly refuse or that would need S1's fix."""
    files = _scene_files([ROOT / r for r in SCENE_ROOTS])
    assert {"alley_box.yaml", "scene.yaml"} <= {f.name for f in files}  # the walk reaches the scenes it must
    assert [hit for f in files for hit in _carves_holding_fuel(f)] == []


WALL = {"kind": "box", "name": "wall", "material": "concrete", "min_m": [0.0, 0.4, 0.2], "max_m": [1.0, 0.6, 1.0]}
DOOR = {"kind": "box", "material": "air", "min_m": [0.4, 0.4, 0.2], "max_m": [0.6, 0.6, 1.0]}
ACROSS: dict[str, Any] = {"origin_m": [0.5, 0.2, 0.25], "axis": [0, 1, 0]}  # a stick running toward the doorway along y


def _planted(tmp_path: Path) -> list[str]:
    """Scenes planted under a ``content/scenes`` of ``tmp_path``, each named for what it holds, and the hits."""
    unnamed_wall = {k: v for k, v in WALL.items() if k != "name"}
    # an unnamed base and a later solid block over it (allowed: only a named solid is protected), the stick 0.5 mm
    # into the block: no air carves anything, so nothing is in a carve
    base = {"kind": "box", "material": "concrete", "min_m": [0.0, 0.0, 0.2], "max_m": [1.0, 1.0, 0.3]}
    block = {"kind": "box", "material": "concrete", "min_m": [0.4, 0.4, 0.25], "max_m": [0.6, 0.6, 0.5]}
    room = {"kind": "box", "material": "air", "min_m": [0.0, 0.0, 0.2], "max_m": [1.0, 0.6, 1.0]}
    plants = {
        "aired": _raw(_rod(**ACROSS, length_m=0.2005), primitives=[FLOOR, room, DOOR]),  # air after air carves nothing
        "before": _raw(_rod(**ACROSS, length_m=0.2005), primitives=[FLOOR, DOOR, WALL]),  # the wall paints over it
        "carved": _raw(_rod(**ACROSS, length_m=0.2005), primitives=[FLOOR, WALL, DOOR]),  # 0.5 mm into the doorway
        "clear": _raw(_rod(origin_m=[0.1, 0.1, 0.25]), primitives=[FLOOR, WALL, DOOR]),
        "near": _raw(_rod(**ACROSS, length_m=0.1995), primitives=[FLOOR, WALL, DOOR]),  # 0.5 mm short: the growth
        "stacked": _raw(_rod(**{**ACROSS, "origin_m": [0.5, 0.2, 0.31]}, length_m=0.2005), primitives=[base, block]),
        "unnamed": _raw(_rod(**ACROSS, length_m=0.2005), primitives=[FLOOR, unnamed_wall, DOOR]),
    }
    scenes = tmp_path / "content" / "scenes"
    scenes.mkdir(parents=True)
    for name, raw in plants.items():
        (scenes / f"{name}.yaml").write_text(yaml.safe_dump(raw))
    files = _scene_files([tmp_path / "content"])
    assert [f.stem for f in files] == sorted(plants)
    return [hit for f in files for hit in _carves_holding_fuel(f)]


def test_the_carve_tripwire_names_a_planted_scene(tmp_path):
    """The planted carves are found (in the doorway, 0.5 mm short of it, and in a doorway of an unnamed wall). No carve
    is: air after air, air a later wall paints over, a later solid over an unnamed one, a stick clear of every carve."""
    assert _planted(tmp_path) == [
        "carved.yaml: kindling in a carve of wall",
        "near.yaml: kindling in a carve of wall",
        "unnamed.yaml: kindling in a carve of box",
    ]
