"""Chemistry v1's physics content (fire_solid §4.1, §4.2, §5.1; fire_model §2.3): what the solid reads of each
component, RAMPs, melt and evaporation transitions, the retention cap and the truncation bound in temperature.

The format's field-by-field refusals are walked by ``tests/test_formats.py``; this module holds the rules that judge
entries together, and the closed forms the solid will read."""

from __future__ import annotations

import copy
import functools
import math
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import yaml
from hypothesis import event, given, settings
from hypothesis import strategies as st

from maxim_overdrive import data
from simcore.core.chemistry import CHEMISTRY, Chemistry, Transition
from simcore.core.fuel_catalogue import (
    MAX_TRUNCATED_TEMPERATURE_K,
    RECIPE,
    TRUNCATION_WINDOW_S,
    FuelCatalogue,
    Recipe,
)
from simcore.core.fuel_closure import Move, atoms_close, heats_close
from simcore.core.fuel_composition import ATOMIC_WEIGHTS, elemental, fractions_sum
from simcore.core.fuel_feeds import Feeds
from simcore.core.fuel_fields import PROVENANCE
from simcore.core.fuel_thermal import Ramp, RampPoints, thermal_property
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Real, schemas_within

FIRE = Path(__file__).parent / "fixtures" / "fire"
CHEM_DOC: dict[str, Any] = yaml.safe_load((FIRE / "chemistry.yaml").read_text())
STICK, BOARD = (yaml.safe_load((FIRE / "recipes" / f).read_text()) for f in ("a_stick.yaml", "b_board.yaml"))
_CITED = {"tag": "engineering", "source": "synthetic test fixture"}
_C = {"value": 1500.0, "provenance": {"value": _CITED}}  # a species' specific heat


def _no_sensible(_name: str, _t_k: float) -> float:  # moves at one temperature carry no sensible heat
    return 0.0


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
    largest = Feeds.of(_chemistry()).largest(board.components, board.bulk_density_kg_m3, board.loadings)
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
        doc["transitions"]["wax_melt_like"]["reactant"] = "cellulose_like"  # its liquid is solved from cellulose's

    chemistry = _chemistry(edit)
    error = _refused(RefusalCode.RETENTION_CAP, lambda: _catalogue(chemistry=chemistry), "skeleton's cellulose_like")
    assert error.field == "components"


# -- the truncation bound in temperature (fire_solid §4.2, O179 R2) ----------------------------------------------------


@pytest.mark.parametrize(("heat", "ok"), [(1.2e8, True), (-1.2e8, True), (1.5e8, False), (-1.5e8, False)])
def test_no_recipes_cutoffs_leave_more_than_the_temperature_bound(heat, ok):
    # Per kilogram of the object (O190 R5): the stick is all cellulose_like (w = 1), which yields char_like (w = 0.25),
    # so the least specific heat it can hold at T∞,max + δ = 298.15 K is char's 1000 J/(kg K) (cellulose's RAMP is 1300
    # there), and the bound falls at |ΔH| = 0.05 K x 1000 / (k(400 K) x 1500 s); either sign of ΔH counts.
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


# -- fire_model §9.1's per-entry refusals: bad kinetics and densities -------------------------------------------------


@pytest.mark.parametrize(
    ("table", "entry", "key", "bad", "edge"),
    [
        ("reactions", "pyrolysis_like", "a_per_s", 0.0, 1e-30),  # A ≤ 0 refused; any positive A admitted
        ("reactions", "pyrolysis_like", "e_j_mol", -1.0, 0.0),  # E < 0
        ("reactions", "pyrolysis_like", "n", -0.1, 0.0),  # n < 0
        ("components", "char_like", "density_kg_m3", 0.0, 0.05),  # a density ≤ 0 (materials' floor, 0.05)
    ],
)
def test_bad_kinetics_and_densities_are_refused_and_their_edges_admitted(table, entry, key, bad, edge):
    def write(value: float) -> Edit:
        return lambda doc: doc[table][entry].__setitem__(key, value)

    _refused(RefusalCode.OUT_OF_RANGE, lambda: _chemistry(write(bad)), f"{key} must be")
    chem = _chemistry(write(edge))
    built: object = chem.reactions[entry] if table == "reactions" else chem.components[entry]
    assert getattr(built, key) == edge


# -- fire_model §9.1's closure: atoms (fuel_closure) -------------------------------------------------------------------


def _formula(**atoms: float) -> dict[str, Any]:
    return {"kind": "formula", "atoms": atoms}


def test_a_formula_is_weighed_by_ciaaws_standard_atomic_weights():
    # CIAAW 2024's abridged table: H 1.0080, O 15.999; 84 elements have a weight, Tc, Pm, Po to Ac and Np on have none
    water = elemental(_formula(H=2, O=1))
    assert water is not None
    assert water["H"] == pytest.approx(2 * 1.0080 / (2 * 1.0080 + 15.999), rel=1e-15)
    assert math.fsum(water.values()) == pytest.approx(1.0, rel=1e-15)
    assert len(ATOMIC_WEIGHTS) == 84
    assert elemental({"kind": "solved"}) is None
    assert elemental({"kind": "mass_fractions", "fractions": {"Tc": 1.0}}) == {"Tc": 1.0}  # a fraction needs no weight

    def technetium(doc: dict[str, Any]) -> None:
        doc["species"]["water_like"]["composition"]["atoms"] = {"Tc": 1}

    _refused(RefusalCode.UNKNOWN_KIND, lambda: _chemistry(technetium), "element's symbol")


def test_a_solved_composition_is_its_moves_balance():
    # volatiles = (cellulose - 0.25 char - 0.1 water) / 0.65, element by element; the melt and the boil carry the wax
    chem = _chemistry()
    given = {n: elemental(e.composition) for t in (chem.components, chem.species) for n, e in t.items()}
    moves = [Move("p", "cellulose_like", chem.reactions["pyrolysis_like"].yields, 4e5, 300.0)]
    moves += [
        Move("m", "wax_like", {"wax_liquid_like": 1.0}, 2e5, 300.0),
        Move("b", "wax_liquid_like", {"vapour_like": 1.0}, 3.5e5, 300.0),
    ]
    assert moves[0].coefficients == {
        "cellulose_like": -1.0,
        "char_like": 0.25,
        "volatiles_like": 0.65,
        "water_like": 0.1,
    }
    solved = atoms_close(given, moves)
    cellulose, char, water = (solved[n] for n in ("cellulose_like", "char_like", "water_like"))
    for element in ("C", "H", "O"):
        expected = (cellulose[element] - 0.25 * char[element] - 0.1 * water.get(element, 0.0)) / 0.65
        assert solved["volatiles_like"][element] == pytest.approx(expected, rel=1e-14)
    assert solved["vapour_like"] == solved["wax_liquid_like"] == given["wax_like"]


@pytest.mark.parametrize(("off", "ok"), [(2e-12, True), (4e-12, False)])
def test_a_move_closes_its_atoms_within_the_tolerance_its_sums_allow(off, ok):
    # ATOM_TOLERANCE = 3e-12 per kilogram: a product that moves `off` of its carbon to hydrogen leaves both unbalanced
    given = {"a": {"C": 1.0}, "b": {"C": 1.0 - off, "H": off}}
    move = [Move("reaction r", "a", {"b": 1.0}, 0.0, 300.0)]
    if ok:
        atoms_close(given, move)
    else:
        error = _refused(RefusalCode.ATOM_BALANCE, lambda: atoms_close(given, move), "C doesn't close")
        assert error.field == "composition"


def test_a_move_whose_atoms_dont_close_is_refused():
    def edit(doc: dict[str, Any]) -> None:  # formaldehyde's atoms, which cellulose's pyrolysis can't make
        doc["species"]["volatiles_like"]["composition"] = {**_formula(C=1, H=2, O=1), "provenance": {"atoms": _CITED}}

    _refused(RefusalCode.ATOM_BALANCE, lambda: _chemistry(edit), "pyrolysis_like: C doesn't close")


def test_a_solved_composition_with_a_negative_element_is_refused():
    def edit(doc: dict[str, Any]) -> None:  # 0.6 of water takes more hydrogen than cellulose holds past the char's
        doc["reactions"]["pyrolysis_like"]["yields"] = {"char_like": 0.25, "volatiles_like": 0.15, "water_like": 0.6}

    _refused(RefusalCode.ATOM_BALANCE, lambda: _chemistry(edit), "solving 'volatiles_like' leaves it -0.0665.* of H")


def test_two_solved_compositions_in_one_move_are_refused():
    def edit(doc: dict[str, Any]) -> None:
        doc["components"]["char_like"]["composition"] = {"kind": "solved"}

    _refused(RefusalCode.ATOM_BALANCE, lambda: _chemistry(edit), "char_like, volatiles_like are all solved")


def test_a_solved_composition_no_move_reaches_is_refused():
    def edit(doc: dict[str, Any]) -> None:
        doc["species"]["smoke_like"] = {"id": 9, "composition": {"kind": "solved"}, "specific_heat": _C}

    _refused(RefusalCode.ATOM_BALANCE, lambda: _chemistry(edit), "'smoke_like''s composition is solved, but no")


def test_a_reaction_never_yields_its_own_reactant():
    def edit(doc: dict[str, Any]) -> None:
        doc["reactions"]["pyrolysis_like"]["yields"] = {
            "cellulose_like": 0.25,
            "volatiles_like": 0.65,
            "water_like": 0.1,
        }

    assert _refused(RefusalCode.BAD_SHAPE, lambda: _chemistry(edit), "yields its own reactant").field == "yields"


# -- fire_model §9.1's closure: heats (fuel_closure) -------------------------------------------------------------------
# The tolerance is 0.05 K over the least specific heat at T∞,max + δ = 298.15 K, char's 1000 J/(kg K): 50 J/kg per move.
# A cycle of m moves off by δ leaves each move δ/m from the enthalpies that fit best, so it is refused past 50·m.


def _reaction(reactant: str, yields: dict[str, float], heat: float, t_k: float) -> dict[str, Any]:
    """pyrolysis_like's kinetics on ``reactant``, with ``heat`` given at ``t_k``."""
    reaction: dict[str, Any] = copy.deepcopy(CHEM_DOC["reactions"]["pyrolysis_like"])
    reaction.update(reactant=reactant, yields=yields, heat_of_reaction_j_kg=heat, heat_reference_k=t_k)
    return reaction


@pytest.mark.parametrize(("off", "ok"), [(90.0, True), (110.0, False)])
def test_a_reaction_and_transition_cycle_with_net_heat_is_refused(off, ok):
    # the wax melts for 2e5 J/kg; a reaction freezing it back must give that back, within 2 x 50 J/kg
    def edit(doc: dict[str, Any]) -> None:
        doc["reactions"]["freeze_like"] = _reaction("wax_liquid_like", {"wax_like": 1.0}, -2e5 + off, 330.0)

    if ok:
        _chemistry(edit)
    else:
        error = _refused(RefusalCode.HEAT_BALANCE, lambda: _chemistry(edit), "freeze_like, transition wax_melt_like")
        assert error.field == "heat_of_reaction_j_kg"


@pytest.mark.parametrize(("off", "ok"), [(140.0, True), (160.0, False)])
def test_a_hess_cycle_that_does_not_close_is_refused(off, ok):
    # two routes from cellulose to pyrolysis_like's products: directly (4e5 J/kg), or drying to an intermediate (1.5e5)
    # and cracking it (2.5e5 + off); three moves, so refused past 150 J/kg
    def edit(doc: dict[str, Any]) -> None:
        doc["components"]["dry_like"] = {**doc["components"]["char_like"], "id": 5, "composition": {"kind": "solved"}}
        doc["reactions"]["dry_like_r"] = _reaction("cellulose_like", {"dry_like": 1.0}, 1.5e5, 600.0)
        products = doc["reactions"]["pyrolysis_like"]["yields"]
        doc["reactions"]["crack_like"] = _reaction("dry_like", products, 2.5e5 + off, 600.0)

    if ok:
        _chemistry(edit)
    else:
        _refused(RefusalCode.HEAT_BALANCE, lambda: _chemistry(edit), "carries net heat")


@pytest.mark.parametrize(("split", "ok"), [(1e-7, True), (1e-9, False)])
def test_a_hess_solve_conditioned_past_its_bound_is_refused(split, ok):
    # Two reactions on x whose yields differ by `split` (condition number 2.31/split, measured), beside a closed cycle
    # u -> v -> u, so the set has a cycle and its residual could move with the yields. The bound is
    # 50 J/kg / (1e-12 x ||b||, 5.66e5 J/kg) = 8.8e7, so 1e-7 (2.3e7) passes and 1e-9 (2.3e9) can't tell a cycle from a
    # closure
    pair = [
        Move("reaction a", "x", {"y": 1.0}, 4e5, 300.0),
        Move("reaction b", "x", {"y": 1.0 - split, "z": split}, 4e5, 300.0),
    ]
    cycle = [Move("reaction c", "u", {"v": 1.0}, 1e3, 300.0), Move("reaction d", "v", {"u": 1.0}, -1e3, 300.0)]
    if ok:
        heats_close(pair + cycle, 50.0, _no_sensible)
    else:
        error = _refused(
            RefusalCode.HEAT_BALANCE, lambda: heats_close(pair + cycle, 50.0, _no_sensible), "condition number"
        )
        assert error.field == "yields"


def test_a_set_with_no_cycle_is_never_refused_for_its_conditioning():
    # Physics P4: with no cycle the solve is exact and its residual can't move, however close two moves' yields are
    split = 1e-9
    heats_close(
        [
            Move("reaction a", "x", {"y": 1.0}, 4e5, 300.0),
            Move("reaction b", "x", {"y": 1 - split, "z": split}, 4e5, 300.0),
        ],
        50.0,
        _no_sensible,
    )


def test_a_hess_solve_that_fails_is_refused_with_the_gates_one_type(monkeypatch):
    def diverge(*_: object, **__: object) -> None:
        raise np.linalg.LinAlgError("SVD did not converge")

    monkeypatch.setattr(np.linalg, "svd", diverge)  # the module fuel_closure calls through
    error = _refused(RefusalCode.HEAT_BALANCE, _chemistry, "the Hess solve failed")
    assert isinstance(error.__cause__, np.linalg.LinAlgError)
    heats_close([], 50.0, _no_sensible)  # no moves, nothing to solve


# -- thresholds and compositions are cited (fire_model §9.1, fire_solid §5.1) ------------------------------------------


def test_every_temperature_the_chemistry_file_holds_carries_its_closed_provenance():
    kelvin = [f.name for s in schemas_within(CHEMISTRY.schema) for f in s.fields if f.units in ("K", "celsius")]
    assert sorted(kelvin) == ["ambient_cap_c", "heat_reference_k", "margin_k", "t_cut_k", "t_k"]
    temperatures = [f for s in schemas_within(CHEMISTRY.schema) for f in s.fields if f.units in ("K", "celsius")]
    assert all(f.provenance is PROVENANCE for f in temperatures)
    sites = [
        ("cutoff", None, "ambient_cap_c"),
        ("reactions", "pyrolysis_like", "t_cut_k"),
        ("reactions", "pyrolysis_like", "heat_reference_k"),
        ("transitions", "wax_melt_like", "t_k"),
    ]
    for table, entry, key in sites:
        for record, code in (
            (None, RefusalCode.MISSING_FIELD),
            ({"tag": "memory", "source": "x"}, RefusalCode.UNKNOWN_KIND),
        ):

            def edit(
                doc: dict[str, Any], table: str = table, entry: str | None = entry, key: str = key, record: Any = record
            ) -> None:
                cited = (doc[table] if entry is None else doc[table][entry])["provenance"]
                if record is None:
                    del cited[key]
                else:
                    cited[key] = record

            _refused(code, functools.partial(_chemistry, edit))


def test_a_given_composition_is_cited():
    def edit(doc: dict[str, Any]) -> None:
        del doc["components"]["char_like"]["composition"]["provenance"]

    _refused(RefusalCode.MISSING_FIELD, lambda: _chemistry(edit), "provenance")
    fractions_sum({"kind": "solved"}, "x")  # a solved composition has no sum to hold
    _refused(RefusalCode.OUT_OF_RANGE, lambda: fractions_sum({"kind": "mass_fractions", "fractions": {"C": 0.5}}, "x"))


# -- the loader never crashes (fire_model §9.1: every refusal is the gate's one type) ----------------------------------


def _paths(node: object, prefix: tuple[str, ...] = ()) -> list[tuple[str, ...]]:
    """Every key path in ``node``, containers included, so an edit can replace a whole table or one number."""
    if not isinstance(node, dict):
        return []
    return [p for k, v in node.items() for p in ((*prefix, k), *_paths(v, (*prefix, k)))]


_PATHS = _paths(CHEM_DOC)
_JUNK = st.recursive(
    st.none() | st.booleans() | st.integers() | st.floats() | st.text(max_size=8),
    lambda inner: st.lists(inner, max_size=3) | st.dictionaries(st.text(max_size=8), inner, max_size=3),
    max_leaves=8,
)
# Mostly small numeric edits, so a good file stays well formed and reaches the closure checks behind its fields
_FACTOR = st.sampled_from([0.0, -1.0, 0.5, 1.0 + 1e-9, 2.0, 1e30]) | st.floats(-3.0, 3.0)
_GENERIC_EDIT = st.tuples(
    st.sampled_from(_PATHS), st.sampled_from(["scale", "scale", "scale", "drop", "junk"]), _JUNK, _FACTOR
)
# pyrolysis_like yields a solved species: shifting its yields reaches a solve at a tiny yield (Trust DT3)
_OPEN_YIELDS = [p for p in _PATHS if p[-1] == "yields" and "provenance" not in p]
_TINY = st.sampled_from([1.0 - 1e-13, 1.0 - 1e-7, 1.0 - 6e-7, 1e-9]) | st.floats(0.0, 1.0)
_EDIT = _GENERIC_EDIT | st.tuples(st.sampled_from(_OPEN_YIELDS), st.just("shift"), st.none(), _TINY)


def _apply(doc: dict[str, Any], path: tuple[str, ...], how: str, junk: object, factor: float) -> None:
    *parents, key = path
    node: Any = doc
    for parent in parents:
        if not isinstance(node, dict) or parent not in node:
            return  # an earlier edit removed it
        node = node[parent]
    if not isinstance(node, dict) or key not in node:
        return
    if how == "shift":  # move a share of one yield to another, keeping their sum (Trust T6: reaches tiny yields)
        _shift(node[key], factor)
    elif how == "drop":
        del node[key]
    elif how == "junk":
        node[key] = junk
    elif type(node[key]) is int and how == "round":
        node[key] = max(1, round(node[key] * factor))  # a count stays a count
    elif type(node[key]) in (int, float):
        node[key] = node[key] * factor
    elif isinstance(node[key], list) and all(type(v) in (int, float) for v in node[key]):
        node[key] = [v * factor for v in node[key]]  # a range: both ends together


def _shift(yields: object, share: float) -> None:
    if not isinstance(yields, dict) or len(yields) < 2:
        return
    if all(type(v) in (int, float) for v in yields.values()):  # a junk edit may have left one that isn't (Trust RT3)
        a, b = sorted(yields)[:2]  # the second gives a share to the first: pyrolysis's solved volatiles shrink
        moved = yields[b] * share
        yields[a], yields[b] = yields[a] + moved, yields[b] - moved


def _closed_doc() -> dict[str, Any]:
    """The fixture with every composition it can give given (the volatiles' as their solved mass fractions), a reaction
    freezing the wax back, and a second route to pyrolysis_like's products, all closing: a small edit to an atom
    count, a yield or a heat breaks a balance, so the search reaches both closure checks."""
    doc = copy.deepcopy(CHEM_DOC)
    _freeze_and_route(doc)
    chem = _chemistry(_freeze_and_route)
    given = {n: elemental(e.composition) for t in (chem.components, chem.species) for n, e in t.items()}
    moves = [
        Move(n, r.reactant, r.yields, r.heat_of_reaction_j_kg, r.heat_reference_k)
        for n, r in sorted(chem.reactions.items())
    ]
    moves += [
        Move(n, t.reactant, {t.product: 1.0}, t.latent_heat_j_kg, t.t_k) for n, t in sorted(chem.transitions.items())
    ]
    volatiles = dict(atoms_close(given, moves)["volatiles_like"])
    doc["species"]["volatiles_like"]["composition"] = {"kind": "mass_fractions", "fractions": volatiles}
    doc["species"]["volatiles_like"]["composition"]["provenance"] = {"fractions": _CITED}
    return doc


def _freeze_and_route(doc: dict[str, Any]) -> None:
    doc["reactions"]["freeze_like"] = _reaction("wax_liquid_like", {"wax_like": 1.0}, -2e5, 330.0)
    doc["components"]["dry_like"] = {**doc["components"]["char_like"], "id": 5, "composition": {"kind": "solved"}}
    doc["reactions"]["dry_like_r"] = _reaction("cellulose_like", {"dry_like": 1.0}, 1.5e5, 600.0)
    doc["reactions"]["crack_like"] = _reaction("dry_like", doc["reactions"]["pyrolysis_like"]["yields"], 2.5e5, 600.0)


_CLOSED = _closed_doc()
# The numbers the closure reads that no earlier check holds: atom counts and heats (a yield or a fraction edited alone
# breaks its sum, refused before the closure), by positive factors that keep each field in range
_CLOSURE_KEYS = ("atoms", "heat_of_reaction_j_kg", "latent_heat_j_kg")
_CLOSED_PATHS = [p for p in _paths(_CLOSED) if "provenance" not in p and any(k in p for k in _CLOSURE_KEYS)]
_NEAR_ONE = st.sampled_from([1.0 + 1e-9, 1.0 - 1e-9, 0.5, 2.0]) | st.floats(0.1, 3.0)
_CLOSED_YIELDS = [p for p in _paths(_CLOSED) if p[-1] == "yields" and "provenance" not in p]
_SHARE = st.sampled_from([1.0 - 1e-13, 1.0 - 1e-6, 1e-9, -0.1]) | st.floats(0.0, 1.0)
_CLOSED_EDIT = st.tuples(st.sampled_from(_CLOSED_PATHS), st.just("scale"), st.none(), _NEAR_ONE) | st.tuples(
    st.sampled_from(_CLOSED_YIELDS), st.just("shift"), st.none(), _SHARE
)


@settings(max_examples=300, deadline=None)
@given(closed=st.booleans(), edits=st.data())
def test_the_chemistry_loader_builds_or_refuses_any_edit_of_a_good_file_never_crashes(closed, edits):
    # A plain ValueError, KeyError, TypeError, ZeroDivisionError or LinAlgError fails the test: every refusal is coded
    doc = copy.deepcopy(_CLOSED if closed else CHEM_DOC)
    edits = edits.draw(st.lists(_CLOSED_EDIT if closed else _EDIT, min_size=1, max_size=3))
    for edit in edits:
        _apply(doc, *edit)
    try:
        Chemistry.from_document(CHEMISTRY.read(doc, "chemistry"))
        event("built")
    except Refused as refused:
        event(
            f"refused {refused.code.value}" + (" (a solve's precision)" if "solves it only to" in str(refused) else "")
        )


_RECIPE_PATHS = [(i, p) for i, doc in enumerate((STICK, BOARD)) for p in _paths(doc) if "provenance" not in p]


def _at(doc: object, path: tuple[str, ...]) -> object:
    for key in path:
        doc = doc[key]  # type: ignore[index]
    return doc


# Half of them a numeric field scaled near 1, so a recipe stays well formed and reaches the catalogue's own checks
_RECIPE_NUMBERS = [
    (i, p) for i, p in _RECIPE_PATHS if p != ("version",) and isinstance(_at((STICK, BOARD)[i], p), (int, float, list))
]
# Each a number scaled within a few times either way: the file fuzz (test_validation) and each format's own tests reach
# the field checks, so these keep the recipes well formed and reach the catalogue's checks behind them
_SCALE = _NEAR_ONE | st.floats(0.3, 3.0)
_RECIPE_EDIT = st.tuples(st.sampled_from(_RECIPE_NUMBERS), st.just("round"), st.none(), _SCALE)
# The chemistry beneath, edited as its kinetics, heats and thermal values scaled: the cutoff bounds and node sizes
_CHEM_NUMBERS = [p for p in _PATHS if p[0] != "version" and "provenance" not in p and type(_at(CHEM_DOC, p)) is float]
_CHEM_NEAR = st.tuples(st.sampled_from(_CHEM_NUMBERS), st.just("scale"), st.none(), _SCALE | st.floats(10.0, 1e3))


@settings(max_examples=300, deadline=None)
@given(recipe_edits=st.lists(_RECIPE_EDIT, min_size=1, max_size=3), chem_edits=st.lists(_CHEM_NEAR, max_size=1))
def test_the_catalogue_builds_or_refuses_any_edit_of_good_recipes_never_crashes(recipe_edits, chem_edits):
    # Trust T6: the catalogue's own checks (limits, loadings, retention, nodes, cutoffs) under edits of its recipes and,
    # at times, of the chemistry beneath them; every refusal is coded
    docs, chem_doc = [copy.deepcopy(STICK), copy.deepcopy(BOARD)], copy.deepcopy(CHEM_DOC)
    for (i, path), how, junk, factor in recipe_edits:
        _apply(docs[i], path, how, junk, factor)
    for edit in chem_edits:
        _apply(chem_doc, *edit)
    try:
        chem = Chemistry.from_document(CHEMISTRY.read(chem_doc, "chemistry"))
        recipes = tuple(Recipe.from_document(RECIPE.read(d, "recipe")) for d in docs)
        FuelCatalogue(data.materials(), chem, recipes, data.world_limits())
        event("built")
    except Refused as refused:
        event(f"refused {refused.code.value}")


@pytest.mark.parametrize(("quantity", "most"), [("conductivity", 1e3), ("specific_heat", 1e5)])
def test_a_constant_thermal_property_is_held_to_its_quantitys_bounds(quantity, most):
    prop = thermal_property(quantity)
    cited = {"tag": "engineering", "source": "synthetic test fixture"}
    assert prop.convert({"value": most, "provenance": {"value": cited}}, quantity)["value"] == most
    with pytest.raises(Refused) as caught:
        prop.convert({"value": most * 1.01, "provenance": {"value": cited}}, quantity)
    assert caught.value.code is RefusalCode.OUT_OF_RANGE


@pytest.mark.parametrize(("y", "ok"), [(1e-3, True), (6.1e-7, True), (5.9e-7, False), (1e-13, False), (5e-324, False)])
def test_a_solved_composition_is_held_to_an_authored_ones_precision(y, ok):
    # Trust T1, Executor E1: a move closes to 3e-12 per kg, so a product solved at yield y is known to 3e-12 / y; past
    # an authored value's 5e-6 (a yield below 6e-7) it is refused, as is the subnormal yield that once made it infinite
    moves = [Move("reaction r", "a", {"b": 1.0 - y, "t": y}, 0.0, 300.0)]
    given: dict[str, Mapping[str, float] | None] = {"a": {"C": 1.0}, "b": {"C": 1.0}, "t": None}
    if ok:
        assert atoms_close(given, moves)["t"] == pytest.approx({"C": 1.0})
    else:
        _refused(RefusalCode.ATOM_BALANCE, lambda: atoms_close(given, moves), "solves it only to")


@pytest.mark.parametrize(("value", "ok"), [(100.0, True), (99.9, False), (2.13, False)])
@pytest.mark.parametrize("as_ramp", [False, True])
def test_a_specific_heat_is_at_least_the_material_tables_floor(value, ok, as_ramp):
    # Trust T3, Physics P9: 2.13 is FDS's kJ/(kg K) for a J/(kg K) field; below 100 the first node could be infinite
    def edit(doc: dict[str, Any]) -> None:
        if as_ramp:
            doc["ramps"]["cellulose_like_c"]["points"][0][1] = value
        else:
            doc["components"]["char_like"]["specific_heat"]["value"] = value

    if ok:
        _chemistry(edit)
    else:
        _refused(RefusalCode.OUT_OF_RANGE, lambda: _chemistry(edit))


def test_a_ramps_values_are_held_to_its_quantitys_bounds():
    # Trust T4, Executor E5: a conductivity RAMP at 5e4 was admitted though a constant 5e4 is refused
    def edit(doc: dict[str, Any]) -> None:
        doc["ramps"]["wax_liquid_like_k"]["points"][0][1] = 5e4

    _refused(RefusalCode.OUT_OF_RANGE, lambda: _chemistry(edit), "points.0. value|points\\[0\\] value")


# -- Kirchhoff: each heat at its own temperature (Physics P1; owner, 2026-12-17, O190) --------------------------------


@pytest.mark.parametrize("t_k", [600.0, 500.0])
def test_a_route_through_the_melt_and_the_boil_closes_with_its_sensible_heats(t_k):
    # Physics P1's case: wax melts at 330 K (2e5) and its liquid boils at 600 K (3.5e5); a direct reaction from wax to
    # vapour at t_k must carry what the two moves do plus each phase's ∫c dT between them, 604,000 J/kg at 600 K. The
    # sum of the latent heats alone, 550,000, is off by 54 kJ/kg and refused at either temperature.
    chem = _chemistry()
    s = chem.sensible_j_kg
    closes = 2e5 + 3.5e5 + s("wax_liquid_like", 330.0, 600.0) + s("vapour_like", 600.0, t_k) - s("wax_like", 330.0, t_k)
    if t_k == 600.0:
        assert closes == 604_000.0

    def direct(heat: float) -> Edit:
        return lambda doc: doc["reactions"].__setitem__(
            "sublime_like", _reaction("wax_like", {"vapour_like": 1.0}, heat, t_k)
        )

    _chemistry(direct(closes))
    _refused(RefusalCode.HEAT_BALANCE, lambda: _chemistry(direct(5.5e5)), "carries net heat")


def test_a_ramps_integral_is_exact_and_flat_past_its_ends():
    ramp = Ramp("c", "specific_heat", ((300.0, 1300.0), (600.0, 2300.0)), {"points": _CITED})
    assert ramp.integral(300.0, 600.0) == 300.0 * (1300.0 + 2300.0) / 2  # a trapezoid
    assert ramp.integral(300.0, 450.0) == 150.0 * (1300.0 + 1800.0) / 2  # part of one
    assert ramp.integral(200.0, 300.0) == 1300.0 * 100.0  # flat below the first point
    assert ramp.integral(600.0, 700.0) == 2300.0 * 100.0  # and above the last
    assert ramp.integral(700.0, 200.0) == -ramp.integral(200.0, 700.0)
    assert ramp.integral(450.0, 450.0) == 0.0


def test_a_constant_specific_heats_sensible_heat_is_c_times_the_rise():
    chem = _chemistry()
    assert chem.sensible_j_kg("char_like", 300.0, 400.0) == 1000.0 * 100.0
    assert chem.sensible_j_kg("water_like", 400.0, 300.0) == -1900.0 * 100.0
    assert chem.property_at("vapour_like", "specific_heat", 600.0) == 1600.0 + 400.0 * 300.0 / 600.0


@pytest.mark.parametrize(("ramp", "quantity"), [("no_such_ramp", None), ("wax_liquid_like_k", "conductivity")])
def test_a_species_specific_heat_names_a_specific_heat_ramp(ramp, quantity):
    def edit(doc: dict[str, Any]) -> None:
        doc["species"]["vapour_like"]["specific_heat"] = {"kind": "ramp", "ramp": ramp}

    found = _refused(RefusalCode.DANGLING_REFERENCE, lambda: _chemistry(edit), "species vapour_like")
    assert found.field == "specific_heat", quantity


# -- error carried down chained solves (Trust DT1) and the best move, whatever its name (Physics DP1) ----------------


def _chain(depth: int) -> tuple[dict[str, Mapping[str, float] | None], list[Move]]:
    """Trust DT1's chain: s is given a hair under 1 (within its sum's tolerance); each x_i is solved from x_(i-1) at
    yield 0.5, so each solve doubles the error it inherits."""
    given: dict[str, Mapping[str, float] | None] = {"a": {"C": 1.0}, "t": {"C": 1.0}, "s": {"C": 1.0 - 1e-12}}
    given |= {f"x{i:02d}": None for i in range(depth)}
    moves = [Move("m00", "a", {"s": 0.5, "x00": 0.5}, 0.0, 300.0)]
    moves += [Move(f"m{i:02d}", f"x{i - 1:02d}", {"t": 0.5, f"x{i:02d}": 0.5}, 0.0, 300.0) for i in range(1, depth)]
    return given, moves


@pytest.mark.parametrize(("depth", "ok"), [(15, True), (25, False)])
def test_error_carried_down_a_chain_of_solves_is_counted(depth, ok):
    # the bound at step i is about 6e-12 x 2^i: 2e-7 at the 15th solve, past 5e-6 by the 21st. Before the bound was
    # carried, a chain of 45 built with x44 = {C: 18.6}
    given, moves = _chain(depth)
    if ok:
        assert atoms_close(given, moves)[f"x{depth - 1:02d}"]["C"] == pytest.approx(1.0, abs=1e-6)
    else:
        _refused(RefusalCode.ATOM_BALANCE, lambda: atoms_close(given, moves), "solves it only to")


def test_a_solve_that_reads_a_coarse_solve_inherits_its_error():
    # one solve at yield 6.1e-7 is known to 4.9e-6, within an authored value's 5e-6; a second reading it at the same
    # yield would be known only to 8, and is refused (Trust DT1 built it as w = {C: 8.4e6})
    y = 6.1e-7
    given: dict[str, Mapping[str, float] | None] = {"a": {"C": 1.0}, "b": {"C": 1.0}, "z": None, "w": None}
    moves = [Move("m1", "a", {"b": 1 - y, "z": y}, 0.0, 300.0), Move("m2", "z", {"b": 1 - y, "w": y}, 0.0, 300.0)]
    _refused(RefusalCode.ATOM_BALANCE, lambda: atoms_close(given, moves), "w'.s yield")


@pytest.mark.parametrize("trace_first", [True, False])
def test_a_name_is_solved_from_the_move_that_knows_it_best_whatever_the_order(trace_first):
    # Physics DP1: s is yielded at 1e-7 by one move (known only to 3e-5) and at 0.5 by another; the second solves it,
    # whichever comes first, as a file's reaction names once decided
    given: dict[str, Mapping[str, float] | None] = {n: {"C": 1.0} for n in "abcd"} | {"s": None}
    trace = Move("trace", "a", {"b": 1 - 1e-7, "s": 1e-7}, 0.0, 300.0)
    big = Move("big", "c", {"d": 0.5, "s": 0.5}, 0.0, 300.0)
    moves = [trace, big] if trace_first else [big, trace]
    assert atoms_close(given, moves)["s"] == pytest.approx({"C": 1.0})


def test_a_route_one_solve_opens_displaces_a_coarser_solve():
    # Trust RT1: s is first solvable from a trace (known to 3e-6, within 5e-6), but once p is solved a route knows it
    # to 1.2e-11; solving the single best each time takes that route, so t, read through s at 0.5, is known well
    given: dict[str, Mapping[str, float] | None] = {"g": {"C": 1.0}, "v": {"C": 1.0}, "q": {"C": 1.0}}
    given |= {"p": None, "s": None, "t": None}
    moves = [
        Move("trace", "g", {"v": 1 - 1e-6, "s": 1e-6}, 0.0, 300.0),
        Move("make_p", "q", {"p": 1.0}, 0.0, 300.0),
        Move("route", "p", {"v": 0.5, "s": 0.5}, 0.0, 300.0),
        Move("from_s", "s", {"v": 0.5, "t": 0.5}, 0.0, 300.0),
    ]
    assert atoms_close(given, moves)["t"] == pytest.approx({"C": 1.0})


# Trust RT2: a graph from the reviewer's fuzz (seed 3), every number within its tolerance, whose closure depended
# on the order its moves came in while each move was held to the bare ATOM_TOLERANCE
_TIED_GIVEN = {
    "n0": {"C": 0.6000000000000081, "H": 0.39999999900000544, "O": 1.0000000000000135e-09},
    "n1": {"C": 0.599999999999927, "H": 0.39999999899995137, "O": 9.999999999998785e-10},
    "n2": {"C": 0.6000000000001051, "H": 0.39999999900007005, "O": 1.0000000000001752e-09},
    "n3": None,
    "n4": None,
    "n5": None,
    "n6": {"C": 0.6000000000003715, "H": 0.39999999900024763, "O": 1.0000000000006192e-09},
    "n7": None,
    "n8": {"C": 0.6000000000004448, "H": 0.39999999900029654, "O": 1.0000000000007414e-09},
    "n9": {"C": 0.6000000000002771, "H": 0.39999999900018474, "O": 1.0000000000004618e-09},
}
_TIED_MOVES: list[tuple[str, dict[str, float]]] = [
    (
        "n4",
        {"n8": 0.0029403116278867254, "n6": 0.5833664895356929, "n3": 0.06469939207060885, "n0": 0.3489938067658094},
    ),
    ("n7", {"n2": 0.9999999999995559}),
    (
        "n8",
        {
            "n5": 1.1936261529205189e-05,
            "n2": 0.9334998718936371,
            "n7": 0.0007902116261969689,
            "n0": 0.06569798021863678,
        },
    ),
    ("n1", {"n2": 0.9732535860852217, "n8": 0.00010246166837918793, "n9": 0.026643952246420563}),
    ("n3", {"n5": 0.01707969680793954, "n9": 0.956447534718373, "n2": 0.026472768473675478}),
    ("n7", {"n8": 0.14328425471314457, "n1": 0.1900537023452519, "n3": 0.4005039915739948, "n5": 0.26615805136755755}),
    ("n6", {"n9": 0.9936331847109875, "n2": 0.0063668152890137344}),
    ("n7", {"n0": 0.9999999999991804}),
    ("n4", {"n9": 0.5011603748945672, "n7": 0.49883962510541885}),
    ("n9", {"n0": 0.05458104413502745, "n1": 0.00012159575652180517, "n6": 0.9452973601084712}),
    ("n6", {"n9": 0.9595521337897025, "n2": 0.040447866210299895}),
]
_TIED_PERMUTED = [0, 7, 2, 10, 5, 4, 6, 3, 9, 8, 1]


@pytest.mark.parametrize("permuted", [False, True])
def test_which_tied_move_solves_a_name_cannot_decide_whether_a_file_loads(permuted):
    # each move closes to ATOM_TOLERANCE plus the error its solved names carry, so either order builds; with the bare
    # tolerance one order was refused ("C doesn't close") and the other built
    moves = [Move(f"m{i}", r, ys, 0.0, 300.0) for i, (r, ys) in enumerate(_TIED_MOVES)]
    order = [moves[i] for i in _TIED_PERMUTED] if permuted else moves
    solved = atoms_close(_TIED_GIVEN, order)
    assert set(solved) == set(_TIED_GIVEN)


def test_a_shift_after_a_junk_yield_leaves_the_file_to_the_loader():
    # Trust RT3: a junk edit on a pyrolysis yield, then a shift, made the fuzz's own helper raise TypeError at random
    doc = copy.deepcopy(CHEM_DOC)
    yields = ("reactions", "pyrolysis_like", "yields")
    _apply(doc, (*yields, "char_like"), "junk", "x", 1.0)
    _apply(doc, yields, "shift", None, 0.5)
    _refused(RefusalCode.NOT_FINITE, lambda: Chemistry.from_document(CHEMISTRY.read(doc, "chemistry")))
