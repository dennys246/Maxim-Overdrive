"""The need registry and its laws (bodies.md §8.2, §8.4; sem_stimuli.md §4.1, §7.1; O195): registration refuses a
need or a coupling its file and module disagree on, a need law reads a per-tick effector as its mean over the law's
period and its plant inputs as the tick found them, need order and coupling order change no bit, a store past its
bounds raises, and only the store token's holder narrows the store."""

from __future__ import annotations

import dataclasses
from types import SimpleNamespace
from typing import Any, cast

import numpy as np
import pytest
import yaml

from simcore.core.body.needs.initial import initial_values
from simcore.core.body.needs.registry import NeedRegistry
from simcore.core.body.needs.run import NeedLaw, laws
from simcore.core.body.store import BodiesDraft, Points, StoreBoundExceeded
from simcore.core.config import T3
from simcore.core.fields import APPLIER, LOADER, UNITS
from simcore.core.law import STATELESS, LawInputs
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.writers import UndeclaredWriter
from tests._needs import (
    PROBE,
    Meter,
    ProbeCap,
    Sets,
    cited,
    coupling_file,
    need_file,
    probe_file,
    probe_registry,
    reading,
)

DT = T3.tick_seconds
# The archetypes these laws are handed: a test module's plant reads none of them, so one stand-in for archetype 1
ARCHETYPES: tuple[Any, ...] = (SimpleNamespace(name="probe"),)


def _refused(code: RefusalCode, call: Any) -> Refused:
    with pytest.raises(Refused) as caught:
        call()
    assert caught.value.code is code, caught.value
    return caught.value


EPS = float(np.finfo(float).eps)


def _registry(*needs: Any, couplings: Any = ()) -> NeedRegistry:
    return NeedRegistry(needs, couplings, tick_us=T3.tick_us)


def test_the_probe_registers_its_fields_in_its_file_s_order_with_their_writers():
    registry = probe_registry()
    assert [(f.name, f.container, f.writers) for f in registry.fields] == [
        ("tissue.skin", "body_points", ("tissue", LOADER)),  # the body laws' fields come first (sim_core.md §6)
        ("probe.level", "body_points", ("need/probe", LOADER, APPLIER)),
        ("probe.draw", "body_points", ("need/probe", LOADER, APPLIER)),
        ("probe.draw.sum", "body_points", ("need/probe", LOADER, APPLIER)),
        ("probe.period.ticks", "body_points", ("need/probe", LOADER, APPLIER)),
        ("probe.heat", "body_points", ("need/probe", "tissue", LOADER, APPLIER)),  # landed, reset by its target's law
        ("probe.capacity", "body_points", ("coupling/probe_coupling", LOADER, APPLIER)),
    ]
    assert registry.stores() == (("probe", "level"),)
    assert [law.name for law in laws(registry, archetypes=ARCHETYPES)] == ["need/probe", "coupling/probe_coupling"]


@pytest.mark.parametrize(
    ("need", "code", "field"),
    [
        ((lambda: need_file("probe", law="nope", cadence_s=1.0), None), RefusalCode.UNKNOWN_KIND, "law"),
        (
            (lambda: need_file("probe", law="meter", cadence_s=1.0), Meter("other")),
            RefusalCode.DANGLING_REFERENCE,
            "name",
        ),
        ((lambda: need_file("probe", law="other", cadence_s=1.0), Meter("probe")), RefusalCode.UNKNOWN_KIND, "law"),
        (
            (lambda: need_file("probe", law="meter", cadence_s=1.0, version=2), Meter("probe")),
            RefusalCode.BAD_VERSION,
            "law",
        ),
        (
            (lambda: need_file("probe", law="meter", cadence_s=1.0), Meter("probe", stores=("other",))),
            RefusalCode.DANGLING_REFERENCE,
            "stores",
        ),
        (
            (lambda: need_file("probe", law="meter", cadence_s=1.0), Meter("probe", effectors=())),
            RefusalCode.DANGLING_REFERENCE,
            "effectors",
        ),
        (
            (lambda: need_file("probe", law="meter", cadence_s=1.0), Meter("probe", plant_inputs=("other",))),
            RefusalCode.DANGLING_REFERENCE,
            "plant inputs",
        ),
        ((lambda: need_file("probe", law="meter", cadence_s=0.15), Meter("probe")), RefusalCode.OUT_OF_RANGE, None),
        (
            (lambda: need_file("probe", law="meter", cadence_s=1.0), Meter("probe", reads=("ghost.level",))),
            RefusalCode.DANGLING_REFERENCE,
            None,
        ),
    ],
    ids=["no-module", "name", "law", "version", "stores", "effectors", "plant", "cadence", "reads"],
)
def test_a_need_its_file_and_module_disagree_on_is_refused(need, code, field):
    file, module = need
    refusal = _refused(code, lambda: _registry((file(), module)))
    assert field is None or refusal.field == field, refusal


def test_a_need_or_a_coupling_registered_twice_is_refused():
    _refused(RefusalCode.DUPLICATE_KEY, lambda: _registry((probe_file(), None), (probe_file(), None)))
    twice = ((coupling_file(), ProbeCap()), (coupling_file(), ProbeCap()))
    _refused(RefusalCode.DUPLICATE_KEY, lambda: _registry((probe_file(), None), couplings=twice))


def test_a_module_declares_only_its_own_stores_perceivable():
    refusal = _refused(
        RefusalCode.DANGLING_REFERENCE,
        lambda: _registry((need_file("meter", law="meter", cadence_s=1.0), Meter("meter", perceivable=("draw",)))),
    )
    assert refusal.field == "perceivable"
    sensed = {
        f.name: f.perceivable
        for f in _registry((need_file("meter", law="meter", cadence_s=1.0), Meter("meter"))).fields
    }
    assert (sensed["meter.level"], sensed["meter.draw"]) == (True, False)


def test_a_parameter_that_is_not_a_quantity_is_refused():
    params = {"ambient_draw": cited(0.0, "index")}
    _refused(
        RefusalCode.OUT_OF_RANGE,
        lambda: _registry((need_file("probe", law="linear", cadence_s=1.0, params=params), None)),
    )


@pytest.mark.parametrize(
    ("cap", "match"),
    [
        (ProbeCap(writes=("probe.level",)), "writes plant inputs only"),
        (ProbeCap(reads=("probe.capacity",)), "reads stores only"),
        (ProbeCap(reads=("probe.draw",)), "reads stores only"),
    ],
    ids=["writes-a-store", "reads-a-plant-input", "reads-an-effector"],
)
def test_a_coupling_writes_plant_inputs_only_and_reads_stores_only(cap, match):
    with pytest.raises(ValueError, match=match):
        _registry((probe_file(), None), couplings=((coupling_file(), cap),))


def test_a_plant_input_takes_one_coupling_so_their_order_changes_nothing():
    other = dataclasses.replace(coupling_file(), name="probe_other")
    two = ((coupling_file(), ProbeCap()), (other, ProbeCap(name="probe_other")))
    with pytest.raises(ValueError, match="more than one coupling"):
        _registry((probe_file(), None), couplings=two)


# -- initial values (a join's stage 2) ---------------------------------------------------------------------------------


def _human() -> Any:
    from simcore.core.inputs import build  # noqa: PLC0415
    from tests._log import documents  # noqa: PLC0415 - the alley's documents load only where a body joins

    body = build(documents(), tick_us=T3.tick_us).body
    return body.archetype(body.number_of("human") or 0)


def test_a_join_s_values_start_at_the_archetype_s_or_the_instance_s():
    human = _human()
    values = initial_values(probe_registry(), human, {})
    heat = values.pop("probe.heat")  # J per m2 of each skin point's area, times its area (bodies.md §8.2)
    assert heat.tolist() == [2.0 * p.area_m2 for p in human.skin]
    assert {k: v.tolist() for k, v in values.items()} == {
        "probe.level": [10.0], "probe.draw": [1.0], "probe.draw.sum": [0.0], "probe.period.ticks": [0.0],
        "probe.capacity": [1.0],
    }  # fmt: skip
    assert initial_values(probe_registry(), _human(), {("probe", "level"): 4.0})["probe.level"].tolist() == [4.0]


@pytest.mark.parametrize(
    ("overrides", "code"),
    [
        ({("probe", "ghost"): 1.0}, RefusalCode.DANGLING_REFERENCE),
        ({("probe", "level"): 100.5}, RefusalCode.OUT_OF_RANGE),
        ({("probe", "level"): -0.5}, RefusalCode.OUT_OF_RANGE),
    ],
    ids=["unknown-store", "above", "below"],
)
def test_an_override_naming_no_store_or_outside_its_bounds_is_refused(overrides, code):
    _refused(code, lambda: initial_values(probe_registry(), _human(), overrides))


def test_an_archetype_with_no_initial_value_can_t_join():
    lonely = dataclasses.replace(_human(), name="lonely")
    refusal = _refused(RefusalCode.MISSING_FIELD, lambda: initial_values(probe_registry(), lonely, {}))
    assert "lonely" in str(refusal)


# -- the laws, stepped as the orchestrator steps them ------------------------------------------------------------------


class Store:
    """A ``StoreDraft`` over plain rows, standing in for the window's (the law reads the store through its protocol,
    sem_stimuli.md §7.3): every field writable, so a test can set an effector as ``regulate`` will (M20)."""

    def __init__(self, rows: dict[str, dict[int, np.ndarray]]) -> None:
        self.rows = rows

    def actors(self) -> tuple[int, ...]:
        return tuple(sorted({a for rows in self.rows.values() for a in rows}))

    def read(self, field: str, actor_id: int) -> np.ndarray:
        return self.rows[field][actor_id]

    def writable(self, field: str, actor_id: int) -> np.ndarray:
        return self.rows[field][actor_id]

    def has(self, field: str, actor_id: int) -> bool:
        return actor_id in self.rows[field]

    def archetype(self, actor_id: int) -> int:
        return 1

    def create(self, field: str, actor_id: int, points: int) -> np.ndarray:
        self.rows[field][actor_id] = np.zeros(points)
        return self.rows[field][actor_id]

    def book(self, term: str, actor_id: int, joules: float) -> None:
        """A store law's ledger term: these tests read none."""


def _rows(registry: NeedRegistry, actors: tuple[int, ...] = (1,)) -> dict[str, dict[int, np.ndarray]]:
    values = initial_values(registry, _human(), {})
    return {f: {a: values[f].copy() for a in actors} for f in values}


def _run(law: Any, inputs: LawInputs) -> None:
    law.step(None, DT, inputs, None)  # a store law reads no grid and keeps no state


def _step(law: Any, store: Store, tick: int) -> None:
    _run(law, LawInputs(tick=tick, store=store, held=store))


def test_a_cadence_ten_law_reads_a_per_tick_square_wave_as_its_mean_over_the_period():
    meter = Meter("probe")
    registry = _registry((need_file("probe", law="meter", cadence_s=1.0), meter))
    store = Store(_rows(registry))
    (law,) = laws(registry, archetypes=ARCHETYPES)
    for tick in range(1, 21):
        store.rows["probe.draw"][1][:] = 6.0 if tick % 2 else 0.0  # a square wave, set each tick before the laws
        _step(law, store, tick)
    # The mean of 6 and 0 is 3; ten additions of a product of 0.1 round at most 10 ulp of the sum (*derived*).
    mean = pytest.approx(3.0, rel=10 * np.finfo(float).eps, abs=0.0)
    assert [dt for dt, _, _, _ in meter.given] == [10 * DT, 10 * DT]
    assert [m for _, m, _, _ in meter.given] == [mean, mean]
    assert store.rows["probe.draw.sum"][1].tolist() == [0.0]  # reset on the cadence's tick


def test_a_plant_input_is_read_as_the_tick_found_it_and_a_joiner_s_as_its_join_set_it():
    """Two stores that differ (Executor S1, PR 3a's review): actor 1 was there when the tick began, actor 2 joined
    in it; the store as the tick found it (`PointsDraft.found`) holds both, the joiner at its join's values, and the
    draft has moved both since (O263 R1)."""
    meter = Meter("probe")
    registry = _registry((need_file("probe", law="meter", cadence_s=0.1), meter))
    held = Store(_rows(registry, actors=(1, 2)))
    held.rows["probe.capacity"][1][:] = 0.25
    held.rows["probe.capacity"][2][:] = 0.5  # the joiner's, as its join set it
    draft = Store(_rows(registry, actors=(1, 2)))
    draft.rows["probe.capacity"][1][:] = 0.75  # as if a coupling had moved them earlier in the tick
    draft.rows["probe.capacity"][2][:] = 0.9
    (law,) = laws(registry, archetypes=ARCHETYPES)
    _run(law, LawInputs(tick=1, store=draft, held=held))
    assert [given[2] for given in meter.given] == [0.25, 0.5]


def test_a_coupling_steps_only_on_its_cadence_s_ticks():
    """Executor N1 (PR 3a's review): the coupling's 1 s cadence is ten ticks, so between them its plant input keeps
    the value its last step wrote, whatever the store does meanwhile."""
    registry = probe_registry()
    store = Store(_rows(registry))
    coupling = next(law for law in laws(registry, archetypes=ARCHETYPES) if law.name == "coupling/probe_coupling")
    store.rows["probe.level"][1][:] = 40.0
    seen = []
    for tick in range(1, 21):
        _step(coupling, store, tick)
        seen.append(float(store.rows["probe.capacity"][1][0]))
    assert seen[:9] == [1.0] * 9  # the default until its first cadence tick
    assert seen[9:] == [0.5 * 40.0 / 100.0] * 11  # gain times the fill, held to tick 20, its next


def test_the_linear_law_drains_at_its_rate_and_stops_at_empty():
    registry = probe_registry(coupled=False)
    store = Store(_rows(registry))
    (law,) = laws(registry, archetypes=ARCHETYPES)
    for tick in range(1, 11):
        _step(law, store, tick)
    # One step and the bar's own rounding: test_need_run.py's STEP_ERROR_G twice.
    assert store.rows["probe.level"][1].tolist() == [pytest.approx(9.9, rel=0.0, abs=12 * EPS)]
    for tick in range(11, 1201):  # 120 s at 0.1 g/s from 9.9 g: past empty by 21 s
        _step(law, store, tick)
    assert store.rows["probe.level"][1].tolist() == [0.0]


@pytest.mark.parametrize("value", [100.5, -0.5])
def test_a_law_that_leaves_a_store_outside_its_bounds_raises(value):
    registry = _registry((need_file("probe", law="meter", cadence_s=0.1), Sets("probe", value)))
    (law,) = laws(registry, archetypes=ARCHETYPES)
    with pytest.raises(StoreBoundExceeded, match="left \\[0, 100\\]"):
        _step(law, Store(_rows(registry)), 1)


def _two_needs() -> tuple[NeedRegistry, Meter, Meter]:
    """``alpha`` and ``beta``, each reading the other's store, at one tick's cadence."""
    alpha = reading(Meter("alpha"), ("beta.level",))
    beta = reading(Meter("beta"), ("alpha.level",))
    alpha_file = need_file("alpha", law="meter", cadence_s=0.1)
    beta_file = need_file("beta", law="meter", cadence_s=0.1)
    return _registry((alpha_file, alpha), (beta_file, beta)), alpha, beta


def test_a_need_reads_another_need_s_store_as_the_tick_found_it_whatever_the_order():
    registry, _, _ = _two_needs()
    seen = []
    for order in (laws(registry, archetypes=ARCHETYPES), tuple(reversed(laws(registry, archetypes=ARCHETYPES)))):
        registry, alpha, beta = _two_needs()
        rows = _rows(registry)
        held = Store({f: {a: v.copy() for a, v in r.items()} for f, r in rows.items()})
        draft = Store(rows)
        draft.rows["alpha.level"][1][:] = 3.0  # as if alpha's law had moved it earlier in the tick
        draft.rows["beta.level"][1][:] = 4.0
        by_name = {law.name: law for law in laws(registry, archetypes=ARCHETYPES)}
        for name in (o.name for o in order):  # this order's sequence, over this run's laws
            _run(by_name[name], LawInputs(tick=1, store=draft, held=held))
        seen.append((alpha.given, beta.given))
    assert seen[0] == seen[1] == ([(DT, 1.0, 1.0, (10.0,))], [(DT, 1.0, 1.0, (10.0,))])


def test_every_field_a_need_registry_assembles_has_a_unit_of_the_closed_vocabulary():
    """Delta Architecture S2 (PR 3a): `test_fields` holds the engine's own fields to `fields.UNITS`; a need's fields,
    stores, effectors, sums, period and plant inputs, are assembled by its registry, so they are held here."""
    registry, _, _ = _two_needs()
    for reg in (probe_registry(), registry):
        assert {f.name: f.units for f in reg.fields if f.units not in UNITS} == {}


def test_need_laws_are_need_laws_and_name_their_need():
    registry = probe_registry()
    need_law = laws(registry, archetypes=ARCHETYPES)[0]
    assert isinstance(need_law, NeedLaw)
    assert need_law.writes == ("probe.level", "probe.draw", "probe.draw.sum", "probe.period.ticks", "probe.heat")


# -- the store's window (O195) -----------------------------------------------------------------------------------------


def _draft() -> Any:
    registry = probe_registry()
    points = Points({f.name: {} for f in registry.fields})
    bodies = BodiesDraft({a: cast(Any, SimpleNamespace(archetype=1)) for a in (1, 2)}, 2)
    draft = points.draft({f.name: f.writers for f in registry.fields}, bodies=bodies)
    draft.add(1, initial_values(registry, _human(), {}), joined_j=0.0)
    return draft


def test_only_the_store_token_s_holder_narrows_the_store():
    draft = _draft()
    with pytest.raises(UndeclaredWriter, match="store token"), draft.narrow(object(), "need/probe", reads=()):
        pass
    with pytest.raises(UndeclaredWriter, match="not a declared writer"):
        draft.writable("probe.level", 1)  # not narrowed: no writer


def test_the_store_narrows_to_one_writer_at_a_time():
    from simcore.core import physics  # noqa: PLC0415 - the token's holder, only to show the store honours it

    draft = _draft()
    token = physics._STORE_TOKEN
    with draft.narrow(token, "need/probe", reads=()), pytest.raises(UndeclaredWriter, match="narrowed already"):
        draft.narrow(token, "need/probe", reads=()).__enter__()


def test_a_store_law_refuses_prepared_inputs_and_a_step_without_the_store():
    """A per-tick law takes no ``prepare`` and steps only with the store's window and the store as the tick found
    it (``LawInputs``' per-tick contract); either missing raises rather than step on nothing."""
    need, coupling = laws(probe_registry(), archetypes=ARCHETYPES)
    with pytest.raises(RuntimeError, match="no prepared inputs"):
        need.prepare(None, STATELESS, None)  # type: ignore[arg-type]
    for law in (need, coupling):
        with pytest.raises(RuntimeError, match="store's window"):
            law.step(None, DT, LawInputs(tick=1), STATELESS)  # type: ignore[arg-type]


def test_a_narrowed_law_writes_its_own_fields_only_and_keeps_no_array_past_its_step():
    from simcore.core import physics  # noqa: PLC0415 - the token's holder, only to show the store honours it

    draft = _draft()
    with draft.narrow(physics._STORE_TOKEN, "need/probe", reads=("probe.level",)):
        level = draft.writable("probe.level", 1)
        assert draft.writable("probe.level", 1) is level  # asked twice, one array: no write is lost
        level[:] = 5.0
        with pytest.raises(UndeclaredWriter, match="not a declared writer"):
            draft.writable("probe.capacity", 1)  # the coupling's
    assert not level.flags.writeable
    assert draft.read("probe.level", 1).tolist() == [5.0]


def test_the_store_as_found_holds_a_joiner_drops_a_leaver_and_keeps_still_while_the_draft_moves():
    """`PointsDraft.found` (O263 R1, delta Architecture S1): taken after the joins and leaves, before any law writes,
    and unmoved by a law's write afterwards (the draft copies a row on its first write)."""
    from simcore.core import physics  # noqa: PLC0415 - the token's holder, only to show the store honours it

    registry = probe_registry()
    draft = _draft()
    draft.add(2, initial_values(registry, _human(), {}), joined_j=0.0)
    draft.remove(1)
    found = draft.found()
    assert found.actors() == (2,)
    with draft.narrow(physics._STORE_TOKEN, "need/probe", reads=("probe.level",)):
        draft.writable("probe.level", 2)[:] = 5.0
    assert draft.read("probe.level", 2).tolist() == [5.0]
    assert found.read("probe.level", 2).tolist() == [10.0]  # the join's value


def test_a_join_sets_every_field_once():
    draft = _draft()
    with pytest.raises(ValueError, match="missing"):
        draft.add(2, {"probe.level": np.zeros(1)}, joined_j=0.0)


def test_a_law_tuple_lets_only_a_per_tick_law_write_body_points_and_only_as_the_registry_declares():
    from simcore.core.fields import FIELDS  # noqa: PLC0415
    from simcore.core.law import Cadence  # noqa: PLC0415
    from simcore.core.physics import check_laws  # noqa: PLC0415

    registry = probe_registry()
    assembled = (*FIELDS, *registry.fields)
    check_laws(laws(registry, archetypes=ARCHETYPES), assembled)
    need_law = laws(registry, archetypes=ARCHETYPES)[0]
    with pytest.raises(ValueError, match="outside the cells only a per-tick law writes body_points"):
        check_laws((_Cadenced(need_law, Cadence.PER_PHYSICS_STEP),), assembled)
    undeclared = [dataclasses.replace(f, writers=(APPLIER,)) if f.name == "probe.level" else f for f in registry.fields]
    with pytest.raises(ValueError, match="the field registry declares"):
        check_laws((need_law,), (*FIELDS, *undeclared))


@dataclasses.dataclass(frozen=True)
class _Cadenced:
    """A store law at another cadence."""

    law: Any
    cadence: Any

    def __getattr__(self, name: str) -> Any:
        return getattr(self.law, name)


@pytest.mark.parametrize(
    ("rate", "code"),
    [
        (None, RefusalCode.MISSING_FIELD),
        (cited(-0.1, "g/s"), RefusalCode.OUT_OF_RANGE),
        (cited(0.1, "K"), RefusalCode.OUT_OF_RANGE),
        (cited(0.1, "g/min"), RefusalCode.OUT_OF_RANGE),
    ],
)
def test_the_linear_law_refuses_a_store_rate_missing_below_zero_or_in_another_unit_at_registration(rate, code):
    """Trust SF-2 (PR 3a's review): each refused before any tick, where a missing rate raised every tick and a
    negative one ran a store past its upper bound; the probe's own rate, 0.1 g/s, and zero register."""
    doc = yaml.safe_load(PROBE.read_text())
    stores = doc["stores"]
    if rate is None:
        del stores["level"]["params"]["rate"]
    else:
        stores["level"]["params"]["rate"] = rate
    refusal = _refused(code, lambda: _registry((need_file("probe", law="linear", cadence_s=1.0, stores=stores), None)))
    assert refusal.field == "rate"
    stores["level"]["params"]["rate"] = cited(0.0, "g/s")
    assert _registry((need_file("probe", law="linear", cadence_s=1.0, stores=stores), None)).needs
