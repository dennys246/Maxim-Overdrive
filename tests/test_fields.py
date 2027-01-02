"""The field registry (sim_core.md §6): its committed artifact, its writers and its inputs agree with the code."""

import importlib.util
from pathlib import Path
from typing import get_args

import pytest

from simcore.core import fields, physics, topology

ARTIFACT = Path(__file__).resolve().parents[1] / "docs" / "generated" / "fields.md"


def test_the_committed_artifact_is_the_registry_byte_for_byte():
    # Regenerate with: PYTHONPATH=src python -c 'from simcore.core.fields import render; print(render(), end="")'
    assert ARTIFACT.read_bytes() == fields.render().encode()


def test_every_field_takes_its_units_from_the_one_vocabulary():
    # sim_core.md §6, O176: one closed unit vocabulary. Proven by planting a field in "kelvin": this went red.
    assert {spec.units for spec in fields.FIELDS} <= set(fields.UNITS)
    assert all(name == name.strip() and meaning for name, meaning in fields.UNITS.items())


def test_the_law_names_are_the_law_tuple_in_order():
    assert tuple(law.name for law in physics.DEFAULT_LAWS) == fields.LAW_NAMES


def test_every_declared_writer_is_a_known_writer_and_named_once_per_field():
    for spec in fields.FIELDS:
        assert set(spec.writers) <= set(fields.WRITERS), spec.name
        assert len(set(spec.writers)) == len(spec.writers), spec.name
    assert len({spec.name for spec in fields.FIELDS}) == len(fields.FIELDS)


def test_every_field_lists_its_writers_laws_first_in_tuple_order():
    order = {name: i for i, name in enumerate(fields.WRITERS)}
    for spec in fields.FIELDS:
        assert [order[w] for w in spec.writers] == sorted(order[w] for w in spec.writers), spec.name


def test_every_input_kind_has_one_resolver_and_it_is_a_law():
    # §5.1: one resolver per input kind. Each kind is listed once, so it can't name two resolvers.
    names = [i.name for i in fields.INPUTS]
    assert len(set(names)) == len(names)
    assert all(i.resolver in fields.LAW_NAMES for i in fields.INPUTS)


def test_every_input_names_a_known_appender_and_it_is_a_core_module():
    """PR 3 review S2 (Architecture): the appender was a bare string, so a typo passed every test."""
    assert all(i.appenders and set(i.appenders) <= set(fields.APPENDERS) for i in fields.INPUTS)
    assert all(set(i.enders) <= set(fields.ENDERS) for i in fields.INPUTS)
    for module in {*fields.APPENDERS, *fields.ENDERS}:
        assert importlib.util.find_spec(f"simcore.core.{module}") is not None, module


def test_every_law_writes_only_fields_that_declare_it():
    for law in physics.DEFAULT_LAWS:
        assert law.writes, law.name  # each law in the tuple writes something
        assert all(law.name in fields.writers_of(f) for f in law.writes), law.name


def test_an_unknown_field_has_no_writers():
    with pytest.raises(KeyError):
        fields.writers_of("pressure")


def test_topology_writes_the_fuel_tables_and_contact_alone_stays_reserved():
    # fire_solid §1.1: reserved at 6.0a; at 6.0b's digest commit Topology becomes the tables' one runtime writer (its
    # token, `FuelDraft.append`) and a checkpoint's loader restores them, and `fuel_pending` retired (A2). `contact`,
    # derived (F15), is neither saved nor digested, and stays reserved until contact (PR (6)). None is a cell field.
    tables = [spec for spec in fields.FIELDS if spec.container == "fuel table"]
    assert [s.name for s in tables] == ["fuel_objects", "fuel_segments", "fuel_nodes", "fuel_contact"]
    stored, (contact,) = tables[:3], tables[3:]
    assert all(
        (s.writers, s.saved, s.digested, s.reserved) == (("topology", "loader"), True, True, False) for s in stored
    )
    assert (contact.writers, contact.saved, contact.digested, contact.reserved) == ((), False, False, True)
    assert not set(fields.cell_fields()) & set(tables)
    assert all(spec.writers for spec in fields.FIELDS if not spec.reserved)


def test_the_sem_seams_are_reserved_and_every_reserved_field_is_named_here():
    # sem_stimuli.md §7.1 (the SEM 5a half, DP-F-N1): contact's exchange and the radiant emitters, reserved with no
    # writer; the exchange is carried from contact's tick to the solid's physics step, so saved and digested (sim_core
    # §5.1; code round BF-3), the emitters rebuilt each tick; and no field is reserved that this test doesn't name.
    seams = {s.name: s for s in fields.FIELDS if s.name in ("contact_exchange", "radiant_emitters")}
    assert all(s.reserved and s.writers == () for s in seams.values())
    exchange, emitters = seams["contact_exchange"], seams["radiant_emitters"]
    assert (exchange.saved, exchange.digested, emitters.saved, emitters.digested) == (True, True, False, False)
    assert (seams["contact_exchange"].units, seams["radiant_emitters"].units) == ("J", "W")
    assert not set(fields.cell_fields()) & set(seams.values())
    assert {s.name for s in fields.FIELDS if s.reserved} == {"fuel_contact"} | set(seams)


def test_only_the_laws_the_registry_lists_may_request_world_edits_and_only_of_known_kinds():
    """O195: Topology writes on a law's behalf only for the kinds `REQUESTS` lists; every kind is one Topology has."""
    assert set(fields.REQUESTS) <= set(fields.LAW_NAMES)
    assert all(set(kinds) <= set(fields.REQUEST_KINDS) for kinds in fields.REQUESTS.values())
    assert fields.requests_of("damage.thermal") == ("destroy",)
    assert fields.requests_of("heat") == ()


def test_each_request_type_has_one_kind_the_registry_names_and_an_unknown_type_is_refused():
    """Delta round X3 (A N2, W N-4): `topology.KINDS` maps the `Request` union onto `REQUEST_KINDS`, one to one, and
    `kind_of` refuses a type with no kind. Plants: misspell a kind, or count any other type as `name_region` (red)."""
    assert set(topology.KINDS) == set(get_args(topology.Request))
    assert sorted(topology.KINDS.values()) == sorted(fields.REQUEST_KINDS)
    with pytest.raises(TypeError, match="no request type"):
        topology.kind_of(object())  # type: ignore[arg-type]
