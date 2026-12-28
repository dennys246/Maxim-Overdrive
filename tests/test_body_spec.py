"""A body's data (bodies.md §3, §4; sem_stimuli.md §3.1): the archetype and the body instance, every refusal their
loaders owe that a schema can't state, and the shipped human's cited shoulders and reach (O194).

The generated walk in ``tests/test_formats.py`` feeds every field each value its converter refuses (a ``reach_m`` not
above zero, a unit outside the vocabulary, a missing field); this module holds the rules across fields."""

from __future__ import annotations

import copy
import math
from pathlib import Path
from typing import Any

import pytest
import yaml

from simcore.adapters.loaders import load_archetype, load_tissue
from simcore.core.body.spec import (
    ARCHETYPE,
    BODY_INSTANCE,
    SHOULDERS,
    SITE_SETS,
    UM_PER_M,
    Archetype,
    BodyInstance,
    Pose,
    Posture,
    SkinPoint,
    Thermal,
)
from simcore.core.config import T3
from simcore.core.refusals import RefusalCode, Refused

ROOT = Path(__file__).resolve().parents[1]
HUMAN = ROOT / "content" / "bodies" / "human.yaml"
PROBE = ROOT / "tests" / "fixtures" / "bodies" / "probe.yaml"
INSTANCE = ROOT / "tests" / "fixtures" / "bodies" / "instance.yaml"


def _probe() -> dict[str, Any]:
    doc: dict[str, Any] = yaml.safe_load(PROBE.read_text())
    return doc


def _posture(doc: dict[str, Any], name: str) -> dict[str, Any]:
    found: dict[str, Any] = next(p for p in doc["postures"] if p["name"] == name)
    return found


def _build(doc: dict[str, Any], tick_us: int = T3.tick_us) -> Archetype:
    return Archetype.from_document(ARCHETYPE.read(doc, "probe"), name="probe", tick_us=tick_us)


def _refused(code: RefusalCode, call: Any) -> Refused:
    with pytest.raises(Refused) as caught:
        call()
    assert caught.value.code is code, caught.value
    return caught.value


# -- the shipped human ------------------------------------------------------------------------------------------------


def test_the_human_has_sem_stimuli_s_site_sets_and_17_regions_of_58_skin_points():
    human = load_archetype(HUMAN, tick_us=T3.tick_us)
    assert tuple(human.points) == SITE_SETS
    assert (len(human.skin), len({p.region for p in human.skin})) == (58, 17)
    assert list(human.postures) == ["stand", "crouch"]
    stand = human.postures["stand"]
    assert (human.radius_um, stand.height_um, stand.step_mm) == (250_000, 1_800_000, 140)  # tile §2.1


def test_the_human_s_shoulders_and_reach_come_from_the_cited_medians():
    # O194 R2, O214 R1: ANSUR II male medians (scripts/human_archetype.py): acromial height 1,439 mm, biacromial
    # breadth 415 mm, and the arm, D34 (acromion to grip centre), 662.7 mm. The standing lean, 425 mm, is Duncan et al.
    # (1990) through a secondary source; the crouch's lean and drop are [engineering]: the Known gap names all three.
    human = load_archetype(HUMAN, tick_us=T3.tick_us)
    stand, crouch = human.postures["stand"], human.postures["crouch"]
    left, right = (stand.poses["joints"][j].at_um for j in SHOULDERS)
    assert (left, right) == ((0, 207_500, 1_439_000), (0, -207_500, 1_439_000))
    assert (stand.reach_um, crouch.reach_um) == (662_700 + 425_000, 662_700 + 300_000)
    assert crouch.poses["joints"]["shoulder_left"].at_um == (0, 207_500, 1_439_000 - 600_000)


@pytest.mark.parametrize(("posture", "in_reach"), [("stand", False), ("crouch", True)])
def test_a_floor_point_beside_the_feet_is_out_of_reach_standing_and_in_reach_crouched(posture, in_reach):
    # O194 R4, measured on the data: the point 0.3 m ahead of the feet, from the nearer shoulder. The world's reach
    # predicate, which reads these same numbers, joins with grab (5b PR 2).
    chosen = load_archetype(HUMAN, tick_us=T3.tick_us).postures[posture]
    floor = (300_000, 0, 0)
    nearest = min(math.dist(chosen.poses["joints"][j].at_um, floor) for j in SHOULDERS)
    assert (nearest <= chosen.reach_um) is in_reach


def test_every_posture_poses_every_point_and_shares_the_skin_s_areas_and_depths():
    human = load_archetype(HUMAN, tick_us=T3.tick_us)
    for posture in human.postures.values():
        assert {s: tuple(posture.poses[s]) for s in SITE_SETS} == dict(human.points)
        tops = [pose.at_um[2] for points in posture.poses.values() for pose in points.values()]
        assert max(tops) <= posture.height_um
    assert max(p.at_um[2] for p in human.postures["stand"].poses["skin"].values()) == 1_755_000  # the stature
    assert sum(p.area_m2 for p in human.skin) == pytest.approx(2.007, abs=0.001)  # DuBois at the medians
    assert {p.depths_m for p in human.skin} == {(0.0001, 0.0021, 0.0121)}


# -- the archetype's refusals -----------------------------------------------------------------------------------------


def test_the_human_s_heat_store_is_its_cited_mass_times_specific_heat_split_into_skin_columns_and_core():
    """bodies.md §3.1, O277 C1: 84.6 kg x 2,980 J/(kg K) is about 252 kJ/K (tile §2.1); each skin point's column is
    its area x deepest depth x skin rho c, and the core is the rest."""
    human = load_archetype(HUMAN, tick_us=T3.tick_us)
    doc = yaml.safe_load(HUMAN.read_text())
    whole = doc["mass_kg"] * doc["specific_heat_j_kg_k"]
    columns = [p.area_m2 * p.depths_m[-1] * doc["skin_rho_c_j_m3_k"] for p in human.skin]
    assert whole == pytest.approx(252_108.0)
    assert human.thermal.skin_capacity_j_k == pytest.approx(columns, rel=0, abs=0)
    assert human.thermal.core_capacity_j_k == whole - math.fsum(columns)
    assert isinstance(human.thermal, Thermal)
    assert human.thermal.skin_emissivity == 0.98
    assert {doc["provenance"][k]["tag"] for k in ("mass_kg", "specific_heat_j_kg_k")} == {"primary"}


def test_skin_columns_that_hold_the_whole_heat_store_leave_no_core_and_are_refused():
    doc = _probe()
    doc["mass_kg"] = 1.0  # 3 kJ/K against the chest column's 0.9 m2 x 12.1 mm x 3 MJ/(m3 K), about 32.7 kJ/K
    error = _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc))
    assert error.field == "mass_kg"


def test_an_archetype_with_no_skin_point_is_refused():
    """Trust S3: tissue and warmth step a body through its skin points, so a body with none would join and then
    divide by zero at its first stand-in step. Plant: drop the check (red: the archetype builds)."""
    doc = _probe()
    doc["sites"]["skin"] = []
    for posture in doc["postures"]:
        posture["poses"]["skin"] = {}
    error = _refused(RefusalCode.MISSING_FIELD, lambda: _build(doc))
    assert error.field == "skin"


@pytest.mark.parametrize(("version", "why"), [(1, "no thermal fields"), (2, "no basal metabolism")])
def test_an_old_archetype_is_refused_by_its_version_never_migrated(version, why):
    doc = _probe()
    doc["version"] = version
    error = _refused(RefusalCode.BAD_VERSION, lambda: _build(doc))
    assert why in str(error)


def test_the_probe_archetype_loads_in_micrometres_and_milliradians():
    probe = load_archetype(PROBE, tick_us=T3.tick_us)
    assert probe.skin == (SkinPoint("chest", "trunk", 0.9, (0.0001, 0.0021, 0.0121)),)
    crouch = probe.postures["crouch"]
    assert isinstance(crouch, Posture)
    assert crouch.poses["head"]["head"] == Pose((0, 0, 1_020_000), (0.0, 0.0, 1.0))
    assert (probe.gaze_yaw_mrad, probe.gaze_pitch_mrad) == ((-1000, 1000), (-500, 500))
    assert probe.postures["crouch"].poses["skin"]["chest"].at_um == (120_000, 0, 700_000)
    assert probe.params["emissivity"]["unit"] == "1"


def test_a_step_not_below_the_radius_is_refused_at_the_world_s_tick():
    doc = _probe()
    assert _build(doc).postures["stand"].step_mm == 140
    error = _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc, tick_us=180_000))  # 252 mm a tick
    assert error.field == "speed_m_s"
    _posture(doc, "stand")["speed_m_s"] = 0.004  # rounds to no step at all
    _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc))


def test_a_step_below_two_millimetres_is_refused_since_a_diagonal_one_walks_nowhere():
    # Physics B1 (PR 3a's review): a 1 mm step floors to (0, 0) along a diagonal, and the walk never ends.
    doc = _probe()
    _posture(doc, "stand")["speed_m_s"] = 0.01  # 1 mm a tick
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc)).field == "speed_m_s"
    _posture(doc, "stand")["speed_m_s"] = 0.02  # 2 mm: every direction advances
    assert _build(doc).postures["stand"].step_mm == 2


def test_a_step_of_exactly_the_radius_is_refused_and_one_millimetre_less_is_kept():
    # Executor S1, the edge: a step must be below the radius (tile §2.3). Proven by `<` to `<=`: this went red.
    doc = _probe()
    _posture(doc, "stand")["speed_m_s"] = 2.5  # 250 mm a tick: the radius
    _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc))
    _posture(doc, "stand")["speed_m_s"] = 2.49
    assert _build(doc).postures["stand"].step_mm == 249


@pytest.mark.parametrize(("speed", "step"), [(1.4995, 150), (1.485, 148), (1.495, 150)])
def test_a_step_rounds_half_to_even_and_never_truncates(speed, step):
    # Executor N3: 149.95 mm rounds up to 150, where truncation gives 149. Executor delta X6: 148.5 and 149.5 mm are
    # exact ties in floating point, so half to even gives 148 and 150, where half up gives 149 and truncation 149.
    doc = _probe()
    _posture(doc, "stand")["speed_m_s"] = speed
    assert _build(doc).postures["stand"].step_mm == step


@pytest.mark.parametrize("tick_us", [0, -1, True, 2.5])
def test_a_tick_that_is_not_a_positive_whole_number_is_a_caller_s_error(tick_us):
    # Trust N6: the tick comes from the caller, not the file, so it is a programming error (a TypeError, as the gate
    # lint asks of a gate's own errors), never a refusal blaming the file.
    with pytest.raises(TypeError, match="positive whole number"):
        _build(_probe(), tick_us=tick_us)


@pytest.mark.parametrize("change", ["drop", "add", "rename"])
def test_a_posture_whose_points_differ_is_refused(change):
    doc = _probe()
    poses = _posture(doc, "crouch")["poses"]["skin"]
    if change in ("drop", "rename"):
        moved = poses.pop("chest")
        if change == "rename":
            poses["back"] = moved
    else:
        poses["back"] = poses["chest"]
    assert _refused(RefusalCode.BAD_SHAPE, lambda: _build(doc)).field == "poses"


@pytest.mark.parametrize("joint", SHOULDERS)
def test_an_archetype_without_both_shoulder_sites_is_refused(joint):
    doc = _probe()
    doc["sites"]["joints"] = [j for j in doc["sites"]["joints"] if j["id"] != joint]
    for posture in doc["postures"]:
        del posture["poses"]["joints"][joint]
    assert _refused(RefusalCode.MISSING_FIELD, lambda: _build(doc)).field == "joints"


def test_a_first_posture_reaching_its_shoulders_height_is_refused():
    doc = _probe()
    _posture(doc, "stand")["reach_m"] = 1.44  # the shoulders' height
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc)).field == "reach_m"
    _posture(doc, "stand")["reach_m"] = 1.439
    assert _build(doc).postures["stand"].reach_um == 1_439_000


def test_the_postures_keep_their_authored_order_and_the_first_is_the_join_posture():
    # Wire S3: the order is the 1-based posture index and the join posture (bodies.md §3.2), so it is a list, which
    # the digest keeps. Reordered, the crouch comes first and its reach (1.0 m) is checked against its shoulders.
    doc = _probe()
    assert list(_build(doc).postures) == ["stand", "crouch"]
    doc["postures"].reverse()
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc)).field == "reach_m"  # 1.0 m, shoulders at 0.84
    _posture(doc, "crouch")["reach_m"] = 0.8
    assert list(_build(doc).postures) == ["crouch", "stand"]


def test_a_posture_declared_twice_is_refused():
    doc = _probe()
    doc["postures"].append(copy.deepcopy(doc["postures"][0]))
    assert _refused(RefusalCode.DUPLICATE_KEY, lambda: _build(doc)).field == "postures"


@pytest.mark.parametrize(
    "at_m",
    [[0.0, 0.26, 1.0], [0.18, 0.18, 1.0], [0.0, 0.0, -0.01], [0.0, 0.0, 1.81]],  # out the side, the floor, the top
)
def test_a_point_outside_its_posture_s_cylinder_is_refused(at_m):
    # Physics SF2, Trust N4. Proven by deleting the check: each case went red.
    doc = _probe()
    _posture(doc, "stand")["poses"]["body"]["body"]["at_m"] = at_m
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc)).field == "at_m"


def test_a_point_on_the_cylinder_s_wall_floor_or_top_is_kept():
    doc = _probe()
    for at_m in ([0.0, 0.25, 1.0], [0.0, 0.0, 0.0], [0.0, 0.0, 1.8]):
        _posture(doc, "stand")["poses"]["body"]["body"]["at_m"] = at_m
        assert _build(doc)


def test_an_archetype_with_no_posture_or_a_repeated_point_is_refused():
    doc = _probe()
    doc["postures"] = []
    _refused(RefusalCode.MISSING_FIELD, lambda: _build(doc))
    doc = _probe()
    doc["sites"]["eyes"].append({"id": "eye"})
    assert _refused(RefusalCode.DUPLICATE_KEY, lambda: _build(doc)).field == "eyes"


def test_skin_depths_must_rise_and_normals_must_be_unit():
    doc = _probe()
    doc["sites"]["skin"][0]["depths_m"] = [0.0021, 0.0021, 0.0121]
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc)).field == "depths_m"
    doc = _probe()
    head = _posture(doc, "stand")["poses"]["head"]["head"]
    head["normal"] = [0.0, 0.0, 0.5]
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc)).field == "normal"
    head["normal"] = [0.0, 0.6, 0.8]
    assert _build(doc).postures["stand"].poses["head"]["head"].normal == pytest.approx((0.0, 0.6, 0.8))


def test_a_normal_within_the_tolerance_of_unit_length_is_rescaled_to_it():
    # Executor S4: (0, 0.6, 0.8005) is 1.0004 long, within 1e-3 of unit length, and is divided by its length.
    # Proven by dropping the division: this went red.
    doc = _probe()
    _posture(doc, "stand")["poses"]["head"]["head"]["normal"] = [0.0, 0.6, 0.8005]
    normal = _build(doc).postures["stand"].poses["head"]["head"].normal
    assert math.fsum(c * c for c in normal) == pytest.approx(1.0, abs=1e-12)


@pytest.mark.parametrize(("key", "pair"), [("yaw_rad", [0.0, 1.0]), ("pitch_rad", [-0.5, 0.0]), ("yaw_rad", [1, -1])])
def test_a_gaze_range_must_straddle_facing(key, pair):
    doc = _probe()
    doc["gaze"][key] = pair
    assert _refused(RefusalCode.OUT_OF_RANGE, lambda: _build(doc)).field == key


@pytest.mark.parametrize("name", ["human.yml", "a:b.yaml", "..yaml", "-x.yaml"])
def test_an_archetype_file_is_named_by_the_rule_a_directory_s_files_are(tmp_path, name):
    path = tmp_path / name
    path.write_text(PROBE.read_text())
    _refused(RefusalCode.BAD_NAME, lambda: load_archetype(path, tick_us=T3.tick_us))


def test_an_archetype_s_name_is_an_identity_key_of_at_most_64_characters(tmp_path):
    # Executor delta X4: past the file rule, the stem is held to identity_key's length. Proven by dropping the
    # identity_key call from loaders._stem: this went red.
    (tmp_path / ("x" * 64 + ".yaml")).write_text(PROBE.read_text())
    assert load_archetype(tmp_path / ("x" * 64 + ".yaml"), tick_us=T3.tick_us)
    path = tmp_path / ("x" * 65 + ".yaml")
    path.write_text(PROBE.read_text())
    _refused(RefusalCode.BAD_IDENTITY_KEY, lambda: load_archetype(path, tick_us=T3.tick_us))


def test_positions_become_whole_micrometres():
    doc = _probe()
    _posture(doc, "stand")["poses"]["body"]["body"]["at_m"] = [0.0000004, 0.0, 1.0000006]
    assert _build(doc).postures["stand"].poses["body"]["body"].at_um == (0, 0, UM_PER_M + 1)


# -- the body instance ------------------------------------------------------------------------------------------------


def _instance() -> dict[str, Any]:
    doc: dict[str, Any] = yaml.safe_load(INSTANCE.read_text())
    return doc


def test_a_body_instance_reads_its_appearance_and_initial_stores():
    body = BodyInstance.read(_instance())
    assert (body.skin_lab, body.clothing_lab) == ((6500, 1200, 1800), (3000, -500, -2000))
    assert dict(body.initial_stores) == {("probe", "level"): 5.0}


@pytest.mark.parametrize("key", ["scars", "regulation"])
def test_an_authored_scar_and_agent_regulation_are_refused_as_reserved(key):
    # bodies.md §4 (O94): scars come only from a damage law; sem_stimuli.md §3.1: regulation is reserved now.
    doc = {**_instance(), key: []}
    error = _refused(RefusalCode.UNKNOWN_FIELD, lambda: BODY_INSTANCE.read(doc, "instance"))
    assert error.field == key


@pytest.mark.parametrize(
    "bad",
    [
        {"skin_lab": {"l": 1e300, "a": "x", "b": None}},
        {"initial_stores": [{"need": "a:b", "store": 7, "value": float("nan")}]},
        {"version": 2},
    ],
)
def test_a_body_instance_is_only_ever_built_from_a_document_its_format_read(bad):
    # Trust S1: a join carries the instance inline, from a log others hold, so the type reads its own document and
    # there is no builder to hand an unread one. Its values above were accepted by the old builder (measured).
    with pytest.raises(Refused):
        BodyInstance.read({**_instance(), **bad})


def test_initial_stores_are_held_in_need_and_store_order_whatever_the_document_s_order():
    # Executor delta X3: sorted, so a reordered join builds the same body. Proven by dropping the sort: this went red.
    doc = copy.deepcopy(_instance())
    doc["initial_stores"] = [
        {"need": "probe", "store": "level", "value": 5.0},
        {"need": "probe", "store": "aux", "value": 1.0},
        {"need": "air", "store": "level", "value": 2.0},
    ]
    keys = [("air", "level"), ("probe", "aux"), ("probe", "level")]
    assert list(BodyInstance.read(doc).initial_stores) == keys


def test_an_initial_store_given_twice_is_refused():
    doc = copy.deepcopy(_instance())
    doc["initial_stores"].append({**doc["initial_stores"][0], "value": 6.0})
    assert _refused(RefusalCode.DUPLICATE_KEY, lambda: BodyInstance.read(doc)).field == "initial_stores"


# -- the tissue reservoir (bodies.md §8.2; O277 C4) --------------------------------------------------------------------

TISSUE_FILE = Path(__file__).resolve().parents[1] / "data" / "world" / "tissue.yaml"


def test_the_shipped_tissue_reservoir_loads_at_its_values():
    reservoir = load_tissue(TISSUE_FILE)
    assert (reservoir.air_k, reservoir.h_c_w_m2_k) == (293.15, 3.4)


@pytest.mark.parametrize(
    ("change", "code", "field"),
    [
        ({"version": 2}, RefusalCode.BAD_VERSION, None),
        ({"air_k": 400.0}, RefusalCode.OUT_OF_RANGE, "air_k"),  # no body stands in boiling air
        ({"h_c_w_m2_k": 0.0}, RefusalCode.OUT_OF_RANGE, "h_c_w_m2_k"),  # a skin that exchanges nothing by convection
        ({"spare": 1.0}, RefusalCode.UNKNOWN_FIELD, "spare"),
    ],
)
def test_a_tissue_reservoir_outside_its_format_is_refused(tmp_path, change, code, field):
    doc = yaml.safe_load(TISSUE_FILE.read_text())
    for key, value in change.items():
        doc[key] = {**doc[key], "value": value} if isinstance(doc.get(key), dict) else value
    path = tmp_path / "tissue.yaml"
    path.write_text(yaml.safe_dump(doc))
    with pytest.raises(Refused) as refused:
        load_tissue(path)
    assert refused.value.code is code
    if field is not None:
        assert field in str(refused.value)
