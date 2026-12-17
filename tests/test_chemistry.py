"""Chemistry v1's physics content (fire_solid §4.1, §4.2, §5.1; fire_model §2.3): what the solid reads of each
component, RAMPs, melt and evaporation transitions, the retention cap and the truncation bound in temperature.

The format's field-by-field refusals are walked by ``tests/test_formats.py``; this module holds the rules that judge
entries together, and the closed forms the solid will read."""

from __future__ import annotations

import copy
import functools
import math
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
import yaml

from maxim_overdrive import data
from simcore.core.chemistry import CHEMISTRY, Chemistry, Ramp, RampPoints, Transition
from simcore.core.fuel_catalogue import (
    MAX_TRUNCATED_TEMPERATURE_K,
    RECIPE,
    TRUNCATION_WINDOW_S,
    FuelCatalogue,
    Recipe,
    largest_fractions,
)
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Real

FIRE = Path(__file__).parent / "fixtures" / "fire"
CHEM_DOC: dict[str, Any] = yaml.safe_load((FIRE / "chemistry.yaml").read_text())
STICK, BOARD = (yaml.safe_load((FIRE / "recipes" / f).read_text()) for f in ("a_stick.yaml", "b_board.yaml"))
_CITED = {"tag": "engineering", "source": "synthetic test fixture"}

Edit = Callable[[dict[str, Any]], None]


def _chemistry(edit: Edit | None = None) -> Chemistry:
    doc = copy.deepcopy(CHEM_DOC)
    if edit:
        edit(doc)
    return Chemistry.from_document(CHEMISTRY.read(doc, "chemistry"))


def _recipe(doc: dict[str, Any], edit: Edit | None = None) -> Recipe:
    doc = copy.deepcopy(doc)
    if edit:
        edit(doc)
    return Recipe.from_document(RECIPE.read(doc, "recipe"))


def _catalogue(*, chemistry: Chemistry | None = None, board: Edit | None = None) -> FuelCatalogue:
    recipes = (_recipe(STICK), _recipe(BOARD, board))
    return FuelCatalogue(data.materials(), chemistry or _chemistry(), recipes, data.world_limits())


def _refused(code: RefusalCode, build: Callable[[], object], match: str | None = None) -> Refused:
    with pytest.raises(Refused, match=match) as caught:
        build()
    assert caught.value.code is code, str(caught.value)
    return caught.value


# -- RAMPs and the properties the solid reads (fire_solid §4.1) -------------------------------------------------------


@pytest.mark.parametrize(
    ("t_k", "expected"),
    [(200.0, 0.15), (330.0, 0.15), (415.0, 0.135), (500.0, 0.12), (650.0, 0.105), (700.0, 0.10), (2000.0, 0.10)],
)
def test_a_ramp_is_linear_between_its_points_and_flat_past_its_ends(t_k, expected):
    # FDS's RAMP: wax_liquid_like_k is (330, 0.15), (500, 0.12), (700, 0.10); between points the straight line
    ramp = _chemistry().ramps["wax_liquid_like_k"]
    assert ramp.value(t_k) == pytest.approx(expected, rel=1e-15, abs=1e-15)


def test_a_property_reads_its_constant_or_its_ramp():
    chem = _chemistry()
    assert set(chem.components["char_like"].properties) == {"conductivity", "specific_heat"}
    assert chem.property_at("char_like", "specific_heat", 900.0) == 1000.0
    assert chem.property_at("char_like", "conductivity", 300.0) == 0.1
    assert chem.property_at("cellulose_like", "specific_heat", 450.0) == pytest.approx(1800.0, rel=1e-15)
    assert chem.property_at("wax_liquid_like", "conductivity", 500.0) == 0.12


@pytest.mark.parametrize(
    ("points", "code"),
    [
        ([[300.0, 1.0]], RefusalCode.BAD_SHAPE),
        ([[300.0, 1.0], [300.0, 2.0]], RefusalCode.OUT_OF_RANGE),  # temperatures must rise, strictly
        ([[300.0, 1.0], [400.0, 0.0]], RefusalCode.OUT_OF_RANGE),  # the solid's matrix needs k, c > 0
        ([[300.0, 1.0], [math.inf, 1.0]], RefusalCode.NOT_FINITE),
        ([[300.0, 1.0], "x"], RefusalCode.BAD_SHAPE),
        ([[300.0 + i, 1.0] for i in range(65)], RefusalCode.OVER_BUDGET),
    ],
)
def test_a_ramps_points_are_refused_unless_they_rise_and_stay_positive(points, code):
    _refused(code, lambda: Ramp("r", "conductivity", points, {"points": _CITED}))


def test_every_value_ramp_points_lists_as_bad_is_refused_with_its_code():
    points = RampPoints(Real(lo=0.0, lo_open=True))
    for value, code in points.bad:
        _refused(code, functools.partial(points.convert, value, "points"))


def test_ramp_points_are_counted_before_any_is_read():
    # boundaries §5.4: a list past the budget is refused for its length, whatever its items are
    error = _refused(RefusalCode.OVER_BUDGET, lambda: RampPoints(Real(lo=0.0)).convert([None] * 65, "points"))
    assert "2 to 64" in str(error)


@pytest.mark.parametrize(
    ("ramp", "what"),
    [("missing_k", "no conductivity ramp"), ("cellulose_like_c", "no conductivity ramp")],
)
def test_a_property_names_a_ramp_of_its_own_quantity(ramp, what):
    # a conductivity reading a specific heat's table would mix units silently
    def edit(doc: dict[str, Any]) -> None:
        doc["components"]["char_like"]["conductivity"] = {"kind": "ramp", "ramp": ramp}

    error = _refused(RefusalCode.DANGLING_REFERENCE, lambda: _chemistry(edit), what)
    assert error.field == "conductivity"


# -- transitions (fire_model §2.3) -------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("change", "field", "kind"),
    [
        ({"reactant": "volatiles_like"}, "reactant", "no component"),  # a species doesn't melt
        ({"product": "vapour_like"}, "product", "no component"),  # a melt makes a liquid, a component
    ],
)
def test_a_melt_moves_a_component_to_a_component(change, field, kind):
    def edit(doc: dict[str, Any]) -> None:
        doc["transitions"]["wax_melt_like"].update(change)

    assert _refused(RefusalCode.DANGLING_REFERENCE, lambda: _chemistry(edit), kind).field == field


def test_an_evaporation_moves_a_component_to_a_species():
    def edit(doc: dict[str, Any]) -> None:
        doc["transitions"]["wax_boil_like"]["product"] = "char_like"

    assert _refused(RefusalCode.DANGLING_REFERENCE, lambda: _chemistry(edit), "no species").field == "product"


def test_a_component_melts_at_one_temperature():
    def edit(doc: dict[str, Any]) -> None:
        doc["transitions"]["wax_melt_again"] = {**doc["transitions"]["wax_melt_like"], "t_k": 340.0}

    assert _refused(RefusalCode.BAD_SHAPE, lambda: _chemistry(edit), "two melts of wax_like").field == "reactant"


def test_a_transition_moves_its_reactant_somewhere_else():
    error = _refused(
        RefusalCode.BAD_SHAPE,
        lambda: Transition(
            "t", "melt", "wax_like", "wax_like", 330.0, 2e5, dict.fromkeys(("t_k", "latent_heat_j_kg"), _CITED)
        ),
        "to itself",
    )
    assert error.field == "product"


def test_a_reaction_and_a_transition_are_never_one_name():
    def edit(doc: dict[str, Any]) -> None:
        doc["transitions"]["pyrolysis_like"] = doc["transitions"].pop("wax_melt_like")

    _refused(RefusalCode.NAME_IN_TWO_NAMESPACES, lambda: _chemistry(edit), "are one name")


def test_a_melts_liquid_can_hold_all_its_solids_share():
    # the board's wax loading (50 of 775.86 + 50 kg/m3 of bulk) reaches its liquid whole, through the melt
    board = _recipe(BOARD)
    largest = largest_fractions(board, board.loadings, _chemistry())
    assert largest["wax_liquid_like"] == largest["wax_like"] == pytest.approx(50.0 / (775.8620689655172 + 50.0))


# -- the retention cap (fire_model §2.3) -------------------------------------------------------------------------------


@pytest.mark.parametrize(("most", "ok"), [(390.0, True), (391.0, False)])
def test_melted_loadings_must_fit_the_void(most, ok):
    # The board's void is 0.5; wax is 900 kg/m3 solid and 780 liquid. At 390 kg/m3 of bulk the liquid fills 390/780 =
    # 0.5 exactly; at 391 it is past the void while the solid (0.434) still fits, so only the cap refuses it.
    def edit(doc: dict[str, Any]) -> None:
        doc["variants"]["wax_loading"]["max_kg_m3"] = most

    if ok:
        _catalogue(board=edit)
    else:
        error = _refused(RefusalCode.RETENTION_CAP, lambda: _catalogue(board=edit), "melted loadings")
        assert error.field == "loadings"


def test_a_skeleton_that_melts_drips_so_it_is_refused():
    # dripping is deferred (fire_model §2.3), so nothing may melt out of the skeleton that holds an object's shape
    def edit(doc: dict[str, Any]) -> None:
        doc["transitions"]["cellulose_melt_like"] = {
            **doc["transitions"]["wax_melt_like"],
            "reactant": "cellulose_like",
        }

    chemistry = _chemistry(edit)
    error = _refused(RefusalCode.RETENTION_CAP, lambda: _catalogue(chemistry=chemistry), "skeleton's cellulose_like")
    assert error.field == "components"


# -- the truncation bound in temperature (fire_solid §4.2, O179 R2) ----------------------------------------------------


@pytest.mark.parametrize(("heat", "ok"), [(1.2e8, True), (-1.2e8, True), (1.5e8, False), (-1.5e8, False)])
def test_no_recipes_cutoffs_leave_more_than_the_temperature_bound(heat, ok):
    # The stick is all cellulose_like (w = 1), which yields char_like (w = 0.25): the smallest specific heat it can
    # hold at T∞,max + δ = 298.15 K is char's 1000 J/(kg K) (cellulose's RAMP is 1300 there). So the bound falls at
    # |ΔH| = 0.05 K x 1000 / (k(400 K) x 1500 s); either sign of ΔH counts.
    chem = _chemistry()
    k = chem.reactions["pyrolysis_like"].rate_per_s(400.0)
    threshold = MAX_TRUNCATED_TEMPERATURE_K * 1000.0 / (k * TRUNCATION_WINDOW_S)
    assert 1.2e8 < threshold < 1.5e8  # 1.28e8: each case is on its side, and with c = 1300 1.5e8 would pass

    def edit(doc: dict[str, Any]) -> None:
        doc["reactions"]["pyrolysis_like"]["heat_of_reaction_j_kg"] = heat

    if ok:
        _catalogue(chemistry=_chemistry(edit))
    else:
        error = _refused(RefusalCode.CUTOFF_TRUNCATES, lambda: _catalogue(chemistry=_chemistry(edit)), "K of heat")
        assert error.field == "t_cut_k"
