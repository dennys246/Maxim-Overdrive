"""The bodies' digest members as rows (`sim_core.md` §9 members 6 to 9): what `simcore.core.tick_digest` hashes,
built here because only layer 6 reads the body (`sem_stimuli.md` §7.3).

Each member is its name, the key it is rehashed on (its table's ``version``, which a window that changed the table
bumps) and a function hashing it: a record member's rows and trailing counters, or member 8's array. A missing
value has a form no present one has: a
held direction and a cause are (0, 0) when absent, since a canonical direction is never (0, 0) and an ``actor_id``
starts at 1.
Member 8 is each digested ``body_points`` field of the need registry, named for it, keyed on its version: one `<f8`
array, bodies by ``actor_id`` and each body's points in site-set order (O275); which values are whose is member 7's.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from functools import partial

import numpy as np

from simcore.core.body.store import Body
from simcore.core.body.world import BodyState
from simcore.core.tick_digest import BodyMember, Hashed, Row, array_member, record_member

Rows = tuple[Sequence[Row], Row]  # the rows, then the trailing counters


def members(state: BodyState) -> tuple[BodyMember, ...]:
    """Members 6 to 9, in member order."""
    points = state.points
    return (
        ("pilots", state.pilots.version, _record("pilots", lambda: _pilots(state))),
        ("actors", state.bodies.version, _record("actors", lambda: _actors(state))),
        *((f.name, points.version(f.name), partial(_points, state, f.name)) for f in state.needs.fields if f.digested),
        ("items", state.items.version, _record("items", lambda: _items(state))),
    )


def _pilots(state: BodyState) -> Rows:
    """Member 6: each live pilot by ``actor_id``, then each actor's ready tick, then the number of live pilots."""
    live = [
        (p.actor_id, p.seq, p.region_id, p.object_id, *p.centre_mm, p.apply_tick, p.end_tick, p.restrike_ticks)
        for p in state.pilots.live.values()
    ]
    ready = [(actor_id, tick) for actor_id, tick in state.pilots.ready.items()]
    return [*live, *ready], (len(live),)


def _actor(b: Body) -> Row:
    return (
        b.actor_id, b.archetype, b.body_key, *b.pos_mm, *b.facing, *b.gaze, b.posture, b.motion, b.path_state,
        b.path_version, b.appearance_version, *b.skin_lab, *b.clothing_lab, *(b.held_dir or (0, 0)),
        list(b.waypoints), *(b.cause or (0, 0)), int(b.replanned), int(b.failed),
    )  # fmt: skip


def _actors(state: BodyState) -> Rows:
    """Member 7: the actor table's columns and its motion state, by ``actor_id``, then ``last_actor_id``."""
    return [_actor(b) for b in state.bodies.rows.values()], (state.bodies.last_actor_id,)


def _record(name: str, rows: Callable[[], Rows]) -> Callable[[], Hashed]:
    """A record member: its rows, then its trailing counters."""
    return lambda: record_member(name, *rows())


def _points(state: BodyState, field: str) -> Hashed:
    """Member 8, one field: one `<f8` array, each body's values by ``actor_id``, its points in site-set order."""
    rows = state.points.values[field]
    values = [rows[actor_id] for actor_id in sorted(rows)]
    return array_member(field, np.concatenate(values) if values else np.empty(0, dtype="<f8"))


def _items(state: BodyState) -> Rows:
    """Member 9: the item table by ``item_id``, then ``next_item_id`` and ``rested_version``."""
    items = state.items
    rows = [(i.item_id, i.type_number, i.holder, *i.pos_mm, i.charge) for i in items.rows.values()]
    return rows, (items.next_item_id, items.rested_version)
