"""The stimulus rows, binding validation, the receipt map and the apply rule (`sem_stimuli.md` §2.2, §3.2, §4.1, §6.2;
agents part 1)."""

from __future__ import annotations

from pathlib import Path

import pytest

from simcore.adapters.loaders import load_archetype
from simcore.core.body.spec import Archetype
from simcore.core.config import T3
from simcore.core.digest import digest
from simcore.core.fields import UNITS
from simcore.core.refusals import CLASSES, RefusalCode, Refused, Stage
from simcore.core.stimuli.receipts import receipt_kind
from simcore.core.stimuli.schema import (
    BINDING_TABLE,
    CORE_TEMPERATURE,
    ROWS,
    TISSUE_TEMPERATURE,
    Cadence,
    Pooling,
    StimulusRow,
    Tag,
    bindings_digest,
    read_binding_table,
    row,
    validate_bindings,
)
from simcore.core.stimuli.timing import apply_tick
from simcore.core.stimuli.wire import Binding, BindingTable, ReceiptKind, binding_table_document

ROOT = Path(__file__).resolve().parents[1]
K = ReceiptKind
C = RefusalCode


@pytest.fixture(scope="module")
def human() -> Archetype:
    return load_archetype(ROOT / "content" / "bodies" / "human.yaml", tick_us=T3.tick_us)


# -- the rows (§2.2) --------------------------------------------------------------------------------------------------


def test_v1s_rows_are_the_two_thermal_rows_frozen_as_section_2_2_states():
    assert [r.name for r in ROWS] == ["core_temperature", "tissue_temperature"]
    assert (TISSUE_TEMPERATURE.unit, TISSUE_TEMPERATURE.site_set, TISSUE_TEMPERATURE.quantum) == (
        "celsius",
        "skin",
        0.2,
    )
    assert (CORE_TEMPERATURE.unit, CORE_TEMPERATURE.site_set, CORE_TEMPERATURE.quantum) == ("celsius", "body", 0.01)
    assert all(r.valid_k == (0.0, 10_000.0) and r.cadence == "tick" for r in ROWS)
    assert all(r.unit in UNITS for r in ROWS)  # stimulus rows take units only from the one vocabulary (sim_core §6)
    assert row("core_temperature") is CORE_TEMPERATURE
    assert TISSUE_TEMPERATURE.receptors == {"thermo_skin": Pooling.AREA_MEAN, "noci_heat": Pooling.MAX}


@pytest.mark.parametrize(
    ("change", "match"),
    [
        ({"unit": "celsius_norm"}, "unit vocabulary"),  # Maxim's own unit, never the world's (§3.2)
        ({"site_set": "tail"}, "site set"),
        ({"quantum": 0.0}, "positive quantum"),
        ({"valid_k": (10.0, 10.0)}, "valid range"),
        ({"receptors": {}}, "a receptor"),
        ({"reads": ()}, "a read"),
    ],
    ids=["unit", "site-set", "quantum", "range", "receptors", "reads"],
)
def test_a_stimulus_row_refuses_each_field_outside_its_rule(change, match):
    from dataclasses import replace  # noqa: PLC0415 - one test's tool

    with pytest.raises(TypeError, match=match):
        replace(CORE_TEMPERATURE, **change)
    assert isinstance(replace(CORE_TEMPERATURE), StimulusRow)  # unchanged, it stands


def test_the_rows_vocabularies_are_closed_as_section_2_1_states():
    """§2.1: one cadence in v1; pooling per receptor class (§3.2); and the tags its `tag` row defines (O270)."""
    assert [c.value for c in Cadence] == ["tick"]
    assert {p.value for p in Pooling} == {"area_mean", "max", "single"}
    assert [t.value for t in Tag] == ["analog", "earn", "open"]
    assert {r.tag for r in ROWS} == {Tag.ANALOG}  # O270: both thermal rows, core_temperature included
    assert CORE_TEMPERATURE.receptors == {"thermo_core": Pooling.SINGLE}


# -- binding validation (§3.2) ----------------------------------------------------------------------------------------


def _table(*bindings: tuple[str, str, tuple[str, ...], str]) -> BindingTable:
    return BindingTable(tuple(Binding(*b) for b in bindings))


def test_a_table_that_fits_the_body_is_accepted(human):
    skin = human.points["skin"]
    validate_bindings(
        _table(
            ("skin_palm_temp", "tissue_temperature", (skin[0],), "thermo_skin"),
            ("skin_mean_temp", "tissue_temperature", tuple(skin), "thermo_skin"),
            ("skin_pain", "tissue_temperature", tuple(skin[:3]), "noci_heat"),
            ("core_temperature", "core_temperature", ("body",), "thermo_core"),
        ),
        human,
    )
    validate_bindings(BindingTable(()), human)  # a body with nothing bound is inert, not invalid


@pytest.mark.parametrize(
    ("binding", "why"),
    [
        (("s", "skin_temperature", ("body",), "thermo_skin"), "names no row"),
        (("s", "tissue_temperature", ("body",), "thermo_skin"), "outside human's skin sites"),
        (("s", "core_temperature", ("head",), "thermo_core"), "outside human's body sites"),
        (("s", "core_temperature", ("body",), "thermo_skin"), "doesn't feed"),
        (("s", "tissue_temperature", ("<skin>",), "thermo_core"), "doesn't feed"),
    ],
)
def test_a_table_that_doesnt_fit_its_row_set_or_body_is_bindings_invalid(human, binding, why):
    sensor, name, sites, receptor = binding
    sites = tuple(human.points["skin"][0] if s == "<skin>" else s for s in sites)  # a real skin site of this body
    with pytest.raises(Refused, match=why) as caught:
        validate_bindings(_table((sensor, name, sites, receptor)), human)
    assert caught.value.code is C.BINDINGS_INVALID


def test_a_single_site_class_over_two_sites_is_bindings_invalid(human):
    class _TwoBodies:  # the human declares one body site; a body declaring two shows the rule
        name, points = "two", {"body": ("body", "torso")}

    with pytest.raises(Refused, match="single-site class") as caught:
        validate_bindings(_table(("s", "core_temperature", ("body", "torso"), "thermo_core")), _TwoBodies())  # type: ignore[arg-type]
    assert caught.value.code is C.BINDINGS_INVALID


def test_the_binding_table_reads_its_document_and_its_digest_is_c14n(human):
    table = _table(("core_temperature", "core_temperature", ("body",), "thermo_core"))
    doc = binding_table_document(table)
    assert read_binding_table(doc) == table
    assert bindings_digest(table) == digest(doc)
    assert bindings_digest(table) != bindings_digest(_table(("core_t", "core_temperature", ("body",), "thermo_core")))
    golden = (ROOT / "tests" / "fixtures" / "formats" / "v1" / "binding_table.json").read_text()
    import json  # noqa: PLC0415 - one test's tool

    assert read_binding_table(json.loads(golden)) == table


@pytest.mark.parametrize(
    ("doc", "code"),
    [
        ({"version": 2, "bindings": []}, C.BAD_VERSION),  # the plant: bump the version
        ({"bindings": []}, C.BAD_VERSION),  # a document with no version has none it knows
        ({"version": 1, "bindings": [], "extra": 1}, C.UNKNOWN_FIELD),
        ({"version": 1, "bindings": [{"sensor": "s", "row": "r", "sites": [{"id": "a"}]}]}, C.MISSING_FIELD),
        ({"version": 1, "bindings": [{"sensor": "s", "row": "r", "sites": [], "receptor": "x"}]}, C.BAD_SHAPE),
        ({"version": 1, "bindings": [{"sensor": "s", "row": "r", "sites": ["a"], "receptor": "x"}]}, C.BAD_SHAPE),
    ],
)
def test_the_binding_tables_document_is_refused_on_every_path(doc, code):
    with pytest.raises(Refused) as caught:
        read_binding_table(doc)
    assert caught.value.code is code, caught.value


def test_the_binding_table_is_held_by_others_since_a_join_carries_it():
    assert BINDING_TABLE.held_by_others
    assert BINDING_TABLE.version == 1


# -- receipts (§6.2) --------------------------------------------------------------------------------------------------

_ANSWERING = (Stage.SHAPE, Stage.VALUE, Stage.STAGE_2)
_EXPECTED_STAGE_2 = {
    C.HANDS_FULL: K.HANDS_FULL,
    C.EMPTY_HANDED: K.EMPTY_HANDED,
    C.ACT_NOT_OFFERED: K.ACT_NOT_OFFERED,
    C.ITEM_SPENT: K.ITEM_SPENT,
    C.OVER_ITEM_MAX: K.LIMIT,
    C.AGENT_DOWN: K.AGENT_DOWN,
}


def _expected(code: RefusalCode, stage: Stage) -> ReceiptKind:
    if stage is Stage.SHAPE:
        return K.MALFORMED
    if stage is Stage.VALUE:
        return K.SUPERSEDED if code is C.COALESCED else K.LIMIT
    return _EXPECTED_STAGE_2.get(code, K.ACCEPTED)


@pytest.mark.parametrize(
    ("code", "stage"),
    [(c, s) for c in RefusalCode for s in CLASSES[c].stages if s in _ANSWERING and c is not C.NO_IGNITER],
)
def test_every_code_an_intent_can_be_refused_with_maps_to_its_kind(code, stage):
    # Each code at each stage that answers an intent, swept: a new code lands here with no mapping to forget
    assert receipt_kind(code, stage) is _expected(code, stage)


def test_the_held_acts_and_regulate_map_as_section_6_2_says():
    assert receipt_kind(C.NO_IGNITER, Stage.STAGE_2, hand_empty=True) is K.EMPTY_HANDED
    assert receipt_kind(C.NO_IGNITER, Stage.STAGE_2, hand_empty=False) is K.ACT_NOT_OFFERED
    assert receipt_kind(C.OVER_ITEM_MAX, Stage.STAGE_2) is K.LIMIT
    assert receipt_kind(C.NO_REGULATION, Stage.STAGE_2) is K.ACCEPTED  # a body feels no pathway it lacks
    assert receipt_kind(C.OUT_OF_REACH, Stage.STAGE_2) is K.ACCEPTED  # target-dependent: never told (D15)
    assert receipt_kind(C.OUT_OF_RANGE, Stage.VALUE) is K.LIMIT  # one code, two stages, two kinds
    assert receipt_kind(C.OUT_OF_RANGE, Stage.STAGE_2) is K.ACCEPTED
    assert receipt_kind(None, None) is K.ACCEPTED


def test_the_map_refuses_a_stage_its_code_is_never_given_at_or_one_answering_no_intent():
    with pytest.raises(TypeError, match="never given"):
        receipt_kind(C.HANDS_FULL, Stage.SHAPE)
    with pytest.raises(TypeError, match="no receipt kind"):
        receipt_kind(C.BAD_JSON, Stage.DECODE)
    with pytest.raises(TypeError, match="no receipt kind"):
        receipt_kind(C.BAD_TOKEN, Stage.HANDSHAKE)
    with pytest.raises(TypeError, match="neither"):
        receipt_kind(C.HANDS_FULL, None)
    with pytest.raises(TypeError, match="hand_empty"):
        receipt_kind(C.NO_IGNITER, Stage.STAGE_2)
    with pytest.raises(TypeError, match="hand_empty"):
        receipt_kind(C.HANDS_FULL, Stage.STAGE_2, hand_empty=True)


# -- the apply rule (§4.1, npcs_and_sem.md §9) ------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("observed", "latency_us", "applies"),
    [(5, 1, 6), (5, 100_000, 6), (5, 100_001, 7), (0, 1, 1), (5, 250_000, 8)],
)
def test_an_agent_intent_applies_after_the_tick_it_observed(observed, latency_us, applies):
    assert apply_tick(observed_tick=observed, latency_us=latency_us, tick_us=100_000) == applies


@pytest.mark.parametrize("latency_us", [0, -1])
def test_an_agent_intent_with_l_us_below_one_is_refused(latency_us):
    # The plant: without the L_us >= 1 check, L_us = 0 applies at the observed tick itself, 5 here
    with pytest.raises(Refused) as caught:
        apply_tick(observed_tick=5, latency_us=latency_us, tick_us=100_000)
    assert (caught.value.code, caught.value.field) == (C.OUT_OF_RANGE, "L_us")


def test_the_apply_rule_refuses_a_bad_observed_tick_and_a_bad_tick_size():
    for bad, code in ((-1, C.OUT_OF_RANGE), (1.5, C.NOT_INT), (True, C.NOT_INT)):
        with pytest.raises(Refused) as caught:
            apply_tick(observed_tick=bad, latency_us=1, tick_us=100_000)  # type: ignore[arg-type]
        assert caught.value.code is code
    with pytest.raises(Refused):
        apply_tick(observed_tick=1, latency_us=1.0, tick_us=100_000)  # type: ignore[arg-type]
    for tick_us in (0, -1, 1.0):
        with pytest.raises(TypeError):
            apply_tick(observed_tick=1, latency_us=1, tick_us=tick_us)  # type: ignore[arg-type]


# -- the rows' lanes (O269): a row is keyed on every law upstream of it through the store ------------------------------


def test_each_thermal_row_is_keyed_on_tissue_and_warmth_through_the_store(human):
    """O269 (A2): `core_temperature` reads warmth's core, which warmth steps from the skin row tissue writes, and
    tissue lands the exchange warmth writes, so both rows' lanes are keyed on both laws, though neither reads a cell.
    Before O269 the closure stopped at the first store law: `core_temperature` was keyed on warmth alone. Plant: drop
    ``store_reads`` from `lanes.lane_key`'s closure (red, ``{'need/warmth'}``). Dropping only warmth's module reads
    stays green, since tissue also writes the exchange warmth writes: the need law's declaration is held on the
    shipped path by the store's gate instead (`tests/test_warmth.py`)."""
    from simcore.adapters.loaders import load_need_file, load_tissue  # noqa: PLC0415 - this test's own fixtures
    from simcore.core.body.needs.registry import NeedRegistry  # noqa: PLC0415
    from simcore.core.body.needs.run import laws  # noqa: PLC0415
    from simcore.core.body.needs.warmth import Warmth  # noqa: PLC0415
    from simcore.core.body.store import SKIN  # noqa: PLC0415
    from simcore.core.body.tissue import Tissue  # noqa: PLC0415
    from simcore.core.stimuli.lanes import lane_key  # noqa: PLC0415

    registry = NeedRegistry(((load_need_file(ROOT / "data" / "needs" / "warmth.yaml"), Warmth()),), tick_us=T3.tick_us)
    reservoir = load_tissue(ROOT / "data" / "world" / "tissue.yaml")
    tuple_ = (Tissue((human,), reservoir, registry.exchanges_into(SKIN)), *laws(registry, archetypes=(human,)))
    for stimulus in (CORE_TEMPERATURE, TISSUE_TEMPERATURE):
        producers = {name for name, _ in lane_key(stimulus, tuple_).producers}  # type: ignore[arg-type]  # name, reads
        assert producers == {"tissue", "need/warmth"}, stimulus.name
