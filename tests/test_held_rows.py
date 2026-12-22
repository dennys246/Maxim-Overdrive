"""The held-thing rows (sem_stimuli.md §2.2, O174): ``held_type`` and ``held_charged`` reflect step 1's drop and grab
of the same tick, the flag is 0 exactly when the act would be refused as spent, and no row carries a charge level (the
leak rule), swept over every shipped item type and every charge it can hold."""

from __future__ import annotations

from functools import cache
from typing import Any

from simcore.core import fields
from simcore.core.body.held_rows import held_rows, pays
from simcore.core.config import T3
from simcore.core.inputs import build
from simcore.core.item_types import MAX_ACTS
from simcore.core.items import Item
from simcore.core.simulation import Simulation
from tests._log import documents, session, start


@cache
def _content() -> Any:
    return build(documents(), tick_us=T3.tick_us).body  # one build: a sweep reads it thousands of times


def _rows_of(sim: Simulation, actor_id: int) -> tuple[int, tuple[int, ...]]:
    bodies = sim.checkpoint().bodies
    held = next((i for i in bodies.items.values() if i.holder == actor_id), None)  # type: ignore[attr-defined]
    return held_rows(bodies.content, held)  # type: ignore[attr-defined]


def test_the_rows_are_registered_perceivable_and_neither_saved_nor_digested():
    rows = {f.name: f for f in fields.FIELDS if f.container == "held rows"}
    assert [(f.name, f.units, f.perceivable, f.saved, f.digested) for f in rows.values()] == [
        ("held_type", "index", True, False, False),
        ("held_charged", "flag", True, False, False),
    ]


def test_an_empty_hand_feels_nothing():
    assert held_rows(_content(), None) == (0, (0,) * MAX_ACTS)


def _sweep() -> list[tuple[str, int, int]]:
    content = _content()
    cases = []
    for number, kind in content.item_types.types.items():
        capacity = kind.consumable.capacity if kind.consumable is not None else 0
        cases += [(kind.name, number, charge) for charge in range(capacity + 1)]
    return cases


def test_the_sweep_reaches_a_spent_and_a_paying_charge_of_a_consumable():
    types = _content().item_types.types
    flags = {pays(types[n], c) for _, n, c in _sweep() if types[n].consumable}
    assert flags == {True, False}


def test_the_flag_is_one_exactly_when_the_charge_pays_an_act_and_never_a_level():
    """Every charge of every shipped type, the spent boundary included (a sample once missed it)."""
    content = _content()
    for name, number, charge in _sweep():
        kind = content.item_types.types[number]
        held_type, charged = held_rows(content, Item(1, number, 1, (0, 0, 0), charge))
        assert (held_type, len(charged)) == (number, MAX_ACTS)
        assert set(charged) <= {0, 1}, (name, charge, charged)  # the leak rule: a flag, never grams left
        paying = int(kind.consumable is None or charge >= kind.consumable.per_act)  # item_spent's rule, restated
        assert charged == (paying,) * len(kind.acts) + (0,) * (MAX_ACTS - len(kind.acts)), (name, charge)


def test_the_rows_follow_a_drop_and_a_grab_in_their_own_ticks():
    sim, script = start(), session()
    seen = {}
    for tick in range(1, 22):
        sim.step(script.get(tick, []))
        seen[tick] = _rows_of(sim, 1)
    types = _content().item_types.numbers
    assert seen[19] == (types["torch"], (1, 0, 0))  # joined holding its torch, which has no consumable
    assert seen[20] == (0, (0, 0, 0))  # dropped this tick
    assert seen[21] == (types["extinguisher"], (1, 0, 0))  # grabbed this tick, full
