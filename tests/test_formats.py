"""Every data format's rejection tests, generated from its schema (checklist step 3b: one schema and one reader per
format; flexibility review, Architecture 7).

Each ``Format`` in the engine is found by scanning its modules, fail closed: a format with no sample here is a failure,
so a new format gets its tests by being declared and given a valid document. For each, the walk below feeds every
field of every level each value its converter lists as bad, deletes each required field, adds an unknown key at each
level, and checks the code the refusal carries, not its words. The hand-written tests that remain elsewhere hold the
rules a schema can't state (an id used twice, a default outside its bounds, a box with min above max).
"""

from __future__ import annotations

import copy
import importlib
import json
import pkgutil
from collections.abc import Callable, Iterator, Mapping
from pathlib import Path
from typing import Any

import pytest
import yaml

import maxim_overdrive
import simcore
from simcore.core import frames
from simcore.core import schema as schema_module
from simcore.core.agent_data import (
    AGENT_STREAMS,
    THOUGHT_BUDGET,
    WORKER_LIMITS,
    StreamKeys,
    ThoughtBudget,
    WorkerLimits,
)
from simcore.core.body.need_files import COUPLING_FILE, NEED_FILE, CouplingFile, NeedFile
from simcore.core.body.reservoir import TISSUE, Reservoir
from simcore.core.body.spec import ARCHETYPE, BODY_INSTANCE, Archetype, BodyInstance
from simcore.core.chemistry import CHEMISTRY, Chemistry
from simcore.core.config import T3
from simcore.core.fields import UNITS
from simcore.core.fuel_catalogue import RECIPE, Recipe
from simcore.core.item_types import ITEM_TYPE, ITEM_TYPE_INDEX, ItemType, type_numbers
from simcore.core.limits import ACTION_LIMITS, ActionLimits
from simcore.core.materials import MATERIAL, MATERIAL_TABLE, MaterialTable
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.scene import PRIMITIVE, SCENE, Scene
from simcore.core.schema import (
    Field,
    Format,
    Identity,
    ListOf,
    MapOf,
    Nested,
    Real,
    Rgb,
    Schema,
    Tagged,
    Text,
    Vector,
    Whole,
    read_version,
    schemas_within,
)
from simcore.core.stimuli.schema import BINDING_TABLE, binding_table_from_document
from simcore.core.world_limits import WORLD_LIMITS, WorldLimits
from simcore.host.log_header import INTENT_LOG, Header
from simcore.protocol import catalogue
from simcore.protocol.tiers import RIG_PROFILE, RigProfile

ROOT = Path(__file__).resolve().parents[1]
FORMATS = ROOT / "tests" / "fixtures" / "formats"


def _yaml(rel: str) -> dict[str, Any]:
    doc: dict[str, Any] = yaml.safe_load((ROOT / rel).read_text())
    return doc


def _scene(doc: Mapping[str, object]) -> Scene:
    return Scene.from_dict(doc)  # the scene's reader reads and builds in one call


def _scene_sample() -> dict[str, Any]:
    """The alley fixture plus one primitive and one fuel object of every kind it lacks, so the walk reaches each
    tagged kind's fields (step 3b(b) review, Executor S1: the alley is all boxes, so the cylinder went unwalked)."""
    doc = _yaml("tests/fixtures/scenes/alley_box.yaml")
    post = {"kind": "cylinder", "name": "post", "material": "wood", "center_xy_m": [3.0, 2.0], "radius_m": 0.2}
    doc["primitives"].append({**post, "z_m": [0.4, 1.6]})
    rod = {"kind": "rod", "recipe": "stick_like", "region": "kindling", "axis": [1, 0, 0], "radius_m": 0.01}
    slab = {"kind": "slab", "recipe": "board_like", "region": "plank", "length_axis": [1, 0, 0], "width_m": 0.2}
    doc["fuel"] = [
        {**rod, "origin_m": [0.5, 3.0, 0.45], "length_m": 0.3},
        {**slab, "origin_m": [4.0, 3.0, 0.4], "width_axis": [0, 1, 0], "length_m": 0.5, "thickness_m": 0.02},
    ]  # one fuel object of each kind: the alley places none
    return doc


def _recipe_sample() -> dict[str, Any]:
    """The board fixture admitting a rod too, so the walk reaches both kinds' ranges."""
    doc = _yaml("tests/fixtures/fire/recipes/b_board.yaml")
    doc["kinds"]["rod"] = {"length_m": [0.05, 1.0], "radius_m": [0.002, 0.02]}
    return doc


def _log_header_sample() -> dict[str, Any]:
    """The v3 golden header with a producer (v3's, O272) and every SEM slot filled, a restored segment's standing
    per-NPC lane among its lanes, so the walk reaches their typed fields (null but lanes in the golden)."""
    doc: dict[str, Any] = json.loads((FORMATS / "v3" / "intent_log_header.json").read_text())
    digest = "sha256/c14n-1:" + "0" * 64
    doc |= {"producer": {"name": "probe", "reduce_version": 0, "events_version": 0}}
    constants: dict[str, object] = {
        "k_tolerance": 1.0,
        "k_omega_error": 1.0,
        "event_byte_budget": 1,
        "max_cognition_divisor": 1,
    }
    constants |= {"max_emitters": 1, "refresh_and_clustering": digest, "cutoff_floors": digest}
    versions = {"stimulus_schema_version": 0, "bound_frame_version": 0, "receipt_version": 0}
    slots = dict.fromkeys(("binding_vocabulary", "rows", "id_maps"), digest)
    lanes = [{"name": "probe", "derivation_version": 0, "producers": [{"law": "heat", "version": 1}]}]
    standing = [{"name": f"runner_a:{lane}", "key": digest} for lane in ("bound", "events")]  # npc_lanes.md §2
    doc["sem"] = versions | slots | {"lanes": lanes, "standing": standing, "constants": constants}
    return doc


def _item_type_sample() -> dict[str, Any]:
    """The torch offering `douse` too, with the extinguisher's consumable, so the walk reaches both acts' fields."""
    doc = _yaml("content/items/torch.yaml")
    doc["acts"].append({"kind": "douse"})
    doc["consumable"] = _yaml("content/items/extinguisher.yaml")["consumable"]
    return doc


# Every format, a valid document of it, and what builds the format's type from a read document.
SAMPLES: dict[str, tuple[Format, dict[str, Any], Callable[[Any], object]]] = {
    "material table": (MATERIAL_TABLE, _yaml("data/materials/core.yaml"), MaterialTable.from_document),
    "action limits": (ACTION_LIMITS, _yaml("data/world/actions.yaml"), ActionLimits.from_document),
    "rig profile": (RIG_PROFILE, _yaml("data/rigs/rig.yaml"), RigProfile.from_document),
    "scene": (SCENE, _scene_sample(), lambda doc: doc),
    # fire's data (6.0a): the shipped chemistry is empty, so its sample is the synthetic fixture (tests/fixtures/fire/)
    "chemistry": (CHEMISTRY, _yaml("tests/fixtures/fire/chemistry.yaml"), Chemistry.from_document),
    "recipe": (RECIPE, _recipe_sample(), Recipe.from_document),
    "world limits": (WORLD_LIMITS, _yaml("data/world/limits.yaml"), WorldLimits.from_document),
    "tissue reservoir": (TISSUE, _yaml("data/world/tissue.yaml"), Reservoir.from_document),
    # the log's header (6c, O123): its first line, the one document of the log a schema reads whole
    "intent log": (INTENT_LOG, _log_header_sample(), Header),
    # 5b's data (bodies.md §5.1, O176): item types and their numbers
    "item type": (ITEM_TYPE, _item_type_sample(), lambda doc: ItemType.from_document(doc, name="sample", number=1)),
    "item type index": (ITEM_TYPE_INDEX, _yaml("content/items/type_index.yaml"), type_numbers),
    # 5b's bodies and needs (bodies.md §3, §4, §8.2): the probe archetype is small, so the walk stays fast
    "body archetype": (
        ARCHETYPE,
        _yaml("tests/fixtures/bodies/probe.yaml"),
        lambda doc: Archetype.from_document(doc, name="probe", tick_us=T3.tick_us),
    ),
    "body instance": (
        BODY_INSTANCE,
        _yaml("tests/fixtures/bodies/instance.yaml"),
        lambda d: BodyInstance.read({"version": 1, **d}),
    ),
    "need file": (
        NEED_FILE,
        _yaml("tests/fixtures/needs/probe.yaml"),
        lambda doc: NeedFile.from_document(doc, name="probe"),
    ),
    # agents part 2 (ST-S5): data/agents/'s three files
    "agent worker limits": (WORKER_LIMITS, _yaml("data/agents/worker.yaml"), WorkerLimits.from_document),
    "agent thought budget": (THOUGHT_BUDGET, _yaml("data/agents/thought_budget.yaml"), ThoughtBudget.from_document),
    "agent streams": (AGENT_STREAMS, _yaml("data/agents/streams.yaml"), StreamKeys.from_document),
    # agents part 1 (sem_stimuli.md §3.2): a join carries its binding table inline, so others hold it
    "binding table": (
        BINDING_TABLE,
        json.loads((ROOT / "tests" / "fixtures" / "formats" / "v1" / "binding_table.json").read_text()),
        binding_table_from_document,
    ),
    "coupling file": (
        COUPLING_FILE,
        _yaml("tests/fixtures/needs/couplings/probe_coupling.yaml"),
        lambda doc: CouplingFile.from_document(doc, name="probe_coupling"),
    ),
}


def _read_and_build(name: str, doc: object) -> object:
    fmt, _, build = SAMPLES[name]
    if fmt is SCENE:
        return _scene(doc)  # type: ignore[arg-type]
    return build(fmt.read(doc, name))


def _declared_formats() -> dict[str, Format]:
    found: dict[str, Format] = {}
    packages = [(simcore.__path__, "simcore."), (maxim_overdrive.__path__, "maxim_overdrive.")]
    for info in (i for path, prefix in packages for i in pkgutil.walk_packages(path, prefix)):
        if info.name.startswith("simcore.adapters.sem"):
            continue  # imports maxim optionally; it declares no format
        module = importlib.import_module(info.name)
        found |= {v.name: v for v in vars(module).values() if isinstance(v, Format)}
    return found


def test_every_declared_format_has_a_sample_and_every_sample_builds():
    assert set(_declared_formats()) == set(SAMPLES)
    for name, (fmt, doc, _) in SAMPLES.items():
        assert doc["version"] == fmt.version, name
        _read_and_build(name, doc)


def test_every_unit_a_format_annotates_is_in_the_one_vocabulary():
    # O176 R1, O214 R3: one closed vocabulary, every format's fields included. Proven by restoring chemistry's
    # ambient_cap_c to units="C": this went red.
    annotated = {
        (fmt.name, f.name, f.units)
        for fmt in _declared_formats().values()
        for s in schemas_within(fmt.schema)
        for f in s.fields
        if f.units is not None
    }
    assert {a for a in annotated if a[2] not in UNITS} == set()


def test_the_wire_and_the_frames_take_their_units_from_the_one_vocabulary():
    # O214 R3: the catalogue's list and the frame quantities' units are spellings of fields.UNITS, never their own.
    # Proven by planting "boolean" as breached's unit: this went red.
    assert set(catalogue.UNITS) <= set(UNITS)
    assert set(frames.QUANTITIES.values()) <= set(UNITS)


# -- the walk: every field path of a format over its sample -----------------------------------------------------------

Case = tuple[str, Callable[[dict[str, Any]], None], RefusalCode]
VISITED: set[tuple[int, str]] = set()  # (a Tagged converter, a kind) the walk descended into


def _set(path: tuple[object, ...], value: object) -> Callable[[dict[str, Any]], None]:
    def edit(doc: dict[str, Any]) -> None:
        target: Any = doc
        for step in path[:-1]:
            target = target[step]
        target[path[-1]] = value

    return edit


def _drop(path: tuple[object, ...]) -> Callable[[dict[str, Any]], None]:
    def edit(doc: dict[str, Any]) -> None:
        target: Any = doc
        for step in path[:-1]:
            target = target[step]
        del target[path[-1]]

    return edit


def _inner(convert: object, value: Any, path: tuple[object, ...]) -> Iterator[tuple[Schema, Any, tuple[object, ...]]]:
    """The schemas nested in one field, with the sample's value at each and its path."""
    if isinstance(convert, Nested):
        yield convert.schema, value, path
    elif isinstance(convert, Tagged) and isinstance(value, Mapping):
        kind = value.get(convert.tag, convert.default)
        VISITED.add((id(convert), kind))
        yield convert.schemas[kind], value, path
    elif isinstance(convert, ListOf) and value:
        for i, item in enumerate(value):  # every item, so each kind of a tagged list is reached
            yield from _inner(convert.item, item, (*path, i))
    elif isinstance(convert, MapOf) and value:
        keys = list(value)
        yield convert.value.schema, value[keys[0]], (*path, keys[0])
        for key in keys[1:]:  # a later entry only where it takes a kind no earlier one did, so each kind is reached
            if _new_kinds(convert.value.schema, value[key]):
                yield convert.value.schema, value[key], (*path, key)


def _new_kinds(schema: Schema, entry: Any) -> bool:
    """Whether ``entry`` takes a kind of one of ``schema``'s own tagged fields that the walk hasn't descended into."""
    tagged = [(f.convert, entry[f.name]) for f in schema.fields if isinstance(f.convert, Tagged) and f.name in entry]
    return any((id(c), v.get(c.tag, c.default)) not in VISITED for c, v in tagged if isinstance(v, Mapping))


def _cases(schema: Schema, doc: Mapping[str, Any], path: tuple[object, ...] = ()) -> Iterator[Case]:
    where = "/".join(map(str, path)) or "top"
    yield f"{where}: an unknown key", _set((*path, "zz_unknown"), 1), RefusalCode.UNKNOWN_FIELD
    for key in schema.reserved:
        yield f"{where}: reserved {key}", _set((*path, key), []), RefusalCode.UNKNOWN_FIELD
    for f in schema.fields:
        here = (*path, f.name)
        if f.required:
            yield f"{where}: no {f.name}", _drop(here), RefusalCode.MISSING_FIELD
        for value, code in (b for b in f.convert.bad if not (f.nullable and b[0] is None)):  # null is a value there
            yield f"{where}: {f.name} = {value!r}", _set(here, value), code
        if isinstance(f.convert, ListOf | MapOf):
            too_many = [doc[f.name][0]] * (f.convert.max_items + 1) if isinstance(f.convert, ListOf) else None
            if too_many is not None and doc.get(f.name):
                yield f"{where}: too many {f.name}", _set(here, too_many), RefusalCode.OVER_BUDGET
        if f.name in doc:
            for inner, value, inner_path in _inner(f.convert, doc[f.name], here):
                yield from _cases(inner, value, inner_path)


def _all_cases() -> list[tuple[str, str, Callable[[dict[str, Any]], None], RefusalCode]]:
    out = []
    for name, (fmt, doc, _) in SAMPLES.items():
        out += [(name, label, edit, code) for label, edit, code in _cases(fmt.schema, doc)]
    return out


CASES = _all_cases()


@pytest.mark.parametrize(("name", "label", "edit", "code"), CASES, ids=[f"{c[0]}: {c[1]}" for c in CASES])
def test_every_field_of_every_format_refuses_what_its_schema_refuses(name, label, edit, code):
    doc = copy.deepcopy(SAMPLES[name][1])
    edit(doc)
    with pytest.raises(Refused) as caught:
        _read_and_build(name, doc)
    assert caught.value.code is code, (label, str(caught.value))


def test_the_walk_reaches_every_level_of_every_format():
    """A walk that stopped at the top would pass the test above; this counts what it reached (measure fuzz reach)."""
    reached = {(c[0], c[1].split(":")[0]) for c in CASES}
    assert ("material table", "materials/air") in reached
    assert {("action limits", "kindle"), ("action limits", "strike"), ("action limits", "gaze")} <= reached
    assert {("scene", "spawns/0"), ("scene", "items/0"), ("scene", "primitives/0"), ("scene", "fuel/1")} <= reached
    assert len(CASES) > 250
    tagged = {id(c): c for fmt, _, _ in SAMPLES.values() for f in _walk_fields(fmt.schema) for c in _tagged(f.convert)}
    missing = {(t.tag, k) for i, t in tagged.items() for k in t.schemas if (i, k) not in VISITED}
    assert tagged
    assert not missing, f"no sample reaches these kinds, so their fields go unwalked: {missing}"


@pytest.mark.parametrize("name", sorted(SAMPLES))
def test_every_optional_field_left_out_takes_its_default(name):
    fmt, sample, _ = SAMPLES[name]
    optional = [f for f in fmt.schema.fields if not f.required and f.name in sample]
    for f in optional:
        doc = copy.deepcopy(sample)
        del doc[f.name]
        assert fmt.read(doc, name)[f.name] == f.default
        _read_and_build(name, doc)


@pytest.mark.parametrize("name", sorted(SAMPLES))
@pytest.mark.parametrize("version", [None, True, 0.0, "1", -1, "missing", "next"])
def test_every_format_refuses_a_version_it_does_not_know(name, version):
    fmt, sample, _ = SAMPLES[name]
    doc = copy.deepcopy(sample)
    if version == "missing":
        del doc["version"]
    else:
        doc["version"] = fmt.version + 1 if version == "next" else version
    with pytest.raises(Refused) as caught:
        _read_and_build(name, doc)
    assert caught.value.code is RefusalCode.BAD_VERSION


@pytest.mark.parametrize("raw", [None, [], "version: 1", 3])
def test_a_document_that_is_not_a_mapping_has_no_version(raw):
    with pytest.raises(Refused) as caught:
        read_version(raw, "doc")
    assert caught.value.code is RefusalCode.BAD_SHAPE


# -- the schema's own rules -------------------------------------------------------------------------------------------


def test_content_stores_time_in_seconds_never_ticks():
    with pytest.raises(TypeError, match="never ticks"):
        Format("doc", 1, Schema((Field("hold_ticks", Whole(0, 10)),)))
    mapped = MapOf(Identity(), Nested(Schema((Field("hold_ticks", Whole(0, 10)),))), 4)  # a table such as materials
    with pytest.raises(TypeError, match="never ticks"):
        Format("doc", 1, Schema((Field("rows", mapped),)))
    deep = Schema((Field("items", ListOf(Nested(Schema((Field("hold_ticks", Whole(0, 10)),))), 4)),))
    with pytest.raises(TypeError, match="never ticks"):  # however deep it is nested
        Format("doc", 1, deep)
    tagged = Tagged("kind", "", {"a": Schema((Field("delay_ticks", Whole(0, 9)),))})
    with pytest.raises(TypeError, match="never ticks"):
        Format("doc", 1, Schema((Field("event", tagged),)))


def test_a_schema_cannot_name_a_field_twice():
    with pytest.raises(TypeError, match="twice"):
        Schema((Field("a", Real()), Field("a", Real())))


def _walk_fields(s: Schema) -> Iterator[Field]:
    """Every field in ``s`` and the schemas it nests: the core's own walk (``schemas_within``), the tick rule's too."""
    for nested in schemas_within(s):
        yield from nested.fields


def _tagged(convert: object) -> list[Tagged]:
    if isinstance(convert, Tagged):
        return [convert]
    if isinstance(convert, ListOf):
        return _tagged(convert.item)
    return []


def test_only_content_is_held_to_the_tick_rule():
    """A format that records the simulation (the intent log, O123) carries its integer ticks; content never does."""
    record = Schema((Field("apply_tick", Whole(0, 10)),))
    assert Format("log", 0, record, content=False).content is False
    with pytest.raises(TypeError, match="never ticks"):
        Format("log", 0, record)  # content is the default
    for fmt, _, _ in SAMPLES.values():  # every data file, scene and rig is content
        if fmt.name != "intent log":
            assert fmt.content, fmt.name


def test_the_tick_rule_reads_words_not_letters():
    Format("doc", 1, Schema((Field("stick_length_m", Real()),)))  # "tick" inside a word is not a tick count
    with pytest.raises(TypeError, match="never ticks"):
        Format("doc", 1, Schema((Field("delay_ticks", Whole(0, 9)),)))


def test_no_shipped_content_format_has_a_field_counted_in_ticks():
    for fmt, _, _ in (s for s in SAMPLES.values() if s[0].content):
        assert not [f.name for f in _walk_fields(fmt.schema) if "tick" in f.name], fmt.name


@pytest.mark.parametrize(
    ("convert", "value", "rule"),
    [
        (Real(lo=0.0), -1.0, "at least 0"),
        (Real(lo=0.0, lo_open=True), 0.0, "above 0"),
        (Real(hi=1.0), 2.0, "at most 1"),
        (Real(lo=0.0, hi=1.0), 2.0, "at least 0 and at most 1"),
        (Vector(2, 1.0, positive=True), [0.0, 0.5], "above 0 and within 1"),
        (Whole(0, 3), 4, "from 0 to 3"),
    ],
)
def test_a_bound_names_its_rule(convert, value, rule):
    with pytest.raises(Refused, match=rule) as caught:
        convert.convert(value, "x")
    assert caught.value.code is RefusalCode.OUT_OF_RANGE


def test_a_map_counts_its_entries_before_reading_them():
    m = MapOf(Text(), Nested(Schema(())), max_items=1)
    with pytest.raises(Refused) as caught:
        m.convert({"a": {}, "b": {}}, "x")
    assert caught.value.code is RefusalCode.OVER_BUDGET
    assert m.convert({"a": {}}, "x") == {"a": {}}


def test_a_tagged_mapping_reads_its_default_kind_and_keeps_its_tag():
    t = Tagged("kind", "a", {"a": Schema((Field("n", Whole(0, 9)),)), "b": Schema(())})
    assert dict(t.convert({"n": 3}, "x")) == {"n": 3, "kind": "a"}
    assert dict(t.convert({"kind": "b"}, "x")) == {"kind": "b"}
    with pytest.raises(Refused) as caught:
        t.convert({"kind": ["a"]}, "x")  # a list is not hashed
    assert caught.value.code is RefusalCode.UNKNOWN_KIND


def test_an_identity_converter_is_the_identity_key_rule():
    assert Identity().convert("crate_7", "x") == "crate_7"


# -- versions and migrations (checklist step 3b: only for formats other people hold) ----------------------------------


def _held(**kwargs: Any) -> Format:
    return Format("save", 2, Schema((Field("n", Whole(0, 99)),)), held_by_others=True, **kwargs)


def test_a_format_other_people_hold_migrates_an_old_document_step_by_step():
    seen: list[int] = []

    def v0(doc: Mapping[str, object]) -> Mapping[str, object]:
        seen.append(0)
        return {"version": 0, "count": doc["count"]}

    def v1(doc: Mapping[str, object]) -> Mapping[str, object]:
        seen.append(int(doc["version"]))  # type: ignore[call-overload]  # the migration before set it
        return {"n": doc["count"]}

    fmt = _held(migrations={0: v0, 1: v1})
    assert dict(fmt.read({"version": 0, "count": 5}, "save")) == {"n": 5}
    assert seen == [0, 1]
    assert dict(fmt.read({"version": 2, "n": 7}, "save")) == {"n": 7}


def test_a_version_with_no_migration_is_refused_not_guessed():
    fmt = _held(migrations={1: lambda doc: {"n": doc["count"]}})
    with pytest.raises(Refused, match="version must be 2, got 0") as caught:
        fmt.read({"version": 0, "count": 5}, "save")
    assert caught.value.code is RefusalCode.BAD_VERSION


def test_a_repo_only_format_cannot_register_a_migration():
    with pytest.raises(TypeError, match="never migrate"):
        Format("scene", 2, Schema(()), migrations={1: dict})


@pytest.mark.parametrize("version", [2, 3, -1])
def test_a_migration_or_refusal_must_name_an_older_version(version):
    with pytest.raises(TypeError, match="at or past"):
        _held(refused={version: "gone"})


def test_only_the_intent_log_and_what_it_carries_are_held_by_others_and_only_the_log_migrates():
    """The intent log (6c) is the first format other people hold; v1 (the SEM 5a half, O191) migrates v0, the first
    migration, v2 (5b) migrates v1, and v3 (O272) v2; saves (step 9) and bug reports come next. The body instance (5b)
    rides inside a join line, so it is held by others too, with no older version to migrate yet; it is read at the
    header's version, not its own inline one (boundaries.md §6.2; Wire S4). A join's binding table (agents part 1)
    carries and is read at its own version (O268). Each repo-only format refuses an old version instead (scene v0 to
    v2, action limits v0 and v1, rig v0), with a test."""
    held = [f.name for f, _, _ in SAMPLES.values() if f.held_by_others]
    assert held == ["intent log", "body instance", "binding table"]
    assert (INTENT_LOG.version, set(INTENT_LOG.migrations)) == (3, {0, 1, 2})
    for fmt, _, _ in SAMPLES.values():
        assert fmt is INTENT_LOG or not fmt.migrations, fmt.name
    assert set(SCENE.refused) == {0, 1, 2}
    assert set(ACTION_LIMITS.refused) == {0, 1}
    assert set(RIG_PROFILE.refused) == {0}


def test_the_schema_module_reads_no_files():
    assert "yaml" not in vars(schema_module)
    assert "Path" not in vars(schema_module)


def test_a_constructor_runs_the_readers_rules_on_what_it_is_handed():
    """``Schema.check`` is how a validating constructor applies a format's field rules: the same converters, no keys."""
    colour = Schema((Field("rgb", Rgb()), Field("note", Text(), required=False, nullable=True)))
    assert dict(colour.check({"rgb": [1, 2, 3], "note": None}, "c")) == {"rgb": (1, 2, 3), "note": None}
    with pytest.raises(Refused) as caught:
        colour.check({"rgb": [1, 2, 300], "note": None}, "c")
    assert caught.value.code is RefusalCode.OUT_OF_RANGE
    assert set(colour.by_name) == {"rgb", "note"}


def test_a_tagged_mapping_refuses_its_own_bad_values():
    for value, code in PRIMITIVE.bad:
        with pytest.raises(Refused) as caught:
            PRIMITIVE.convert(value, "p")
        assert caught.value.code is code


def test_the_material_tables_lookup_arrays_are_generated_from_the_schema():
    table = MaterialTable.from_document(MATERIAL_TABLE.read(SAMPLES["material table"][1], "t"))
    marked = {f.name: f.lookup for f in MATERIAL.fields if f.lookup is not None}
    assert set(table.lookups) == set(marked)
    for name, fill in marked.items():
        array = table.lookups[name]
        assert not array.flags.writeable
        for m in table.by_name.values():
            want = getattr(m, name)
            assert array[m.id] == (fill if want is None else want), (name, m.name)
    assert table.conductivity is table.lookups["conductivity_w_mk"]


# -- each format's schema, pinned -------------------------------------------------------------------------------------
# The walk derives its cases from the schema, so it proves the reader keeps the schema, never that the schema is right:
# a field made optional loses its "missing" case and the walk stays green (step 3b(b) review, Executor S1, measured).
# Every format's fields, with their rules, are therefore pinned in a committed file; a change to one is a reviewed diff
# of tests/fixtures/formats/schemas.txt. A change to which documents read needs a version bump and its refusal test;
# a change to an annotation alone (a unit's spelling) doesn't. `Unit()` prints no words, so fields.UNITS may only
# grow: removing a word narrows every Unit() format with no line here moving, a format change of each (Wire delta N2).

SNAPSHOT = ROOT / "tests" / "fixtures" / "formats" / "schemas.txt"


def _describe(schema: Schema, prefix: str) -> list[str]:
    lines = [f"{prefix} reserved {sorted(schema.reserved)}"] if schema.reserved else []
    for f in schema.fields:
        flags = "required" if f.required else f"optional, default {f.default!r}"
        flags += ", nullable" if f.nullable else ""
        flags += f", lookup {f.lookup!r}" if f.lookup is not None else ""
        flags += f", units {f.units}" if f.units is not None else ""
        flags += ", provenance" if f.provenance else ""
        c = f.convert
        inner = c.item if isinstance(c, ListOf) else c.value if isinstance(c, MapOf) else c
        lines.append(f"{prefix}.{f.name}: {type(c).__name__} {_rule(c)} ({flags})")
        if isinstance(inner, Nested):
            lines += _describe(inner.schema, f"{prefix}.{f.name}")
        elif isinstance(inner, Tagged):
            for kind, s in sorted(inner.schemas.items()):
                lines += _describe(s, f"{prefix}.{f.name}[{inner.tag}={kind}]")
    return lines


def _rule(c: object) -> str:
    if isinstance(c, ListOf | MapOf):
        return f"max {c.max_items}"
    if isinstance(c, Nested | Tagged):
        return ""
    return repr(c)


def _snapshot() -> str:
    out = []
    for name, (fmt, _, _) in sorted(SAMPLES.items()):
        refused = {v: "refused" for v in fmt.refused}
        out.append(f"{name} v{fmt.version} held_by_others={fmt.held_by_others} content={fmt.content} old={refused}")
        out += _describe(fmt.schema, f"  {name}")
    return "\n".join(out) + "\n"


def test_every_formats_schema_is_the_one_committed():
    assert _snapshot() == SNAPSHOT.read_text(), "a format's schema changed: review it, then regenerate schemas.txt"


def test_a_list_too_long_to_count_is_over_budget_not_a_crash():
    """Trust T1-N1: len(range(10**20)) raises OverflowError."""
    with pytest.raises(Refused) as caught:
        ListOf(Nested(Schema(())), max_items=4).convert(range(10**20), "x")
    assert caught.value.code is RefusalCode.OVER_BUDGET
