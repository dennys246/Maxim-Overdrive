"""The bodies (`sim_core.md` §2's `Bodies`; `tile_and_client.md` §2.2; `bodies.md` §2): one row per actor with a
body, its motion state, and ``last_actor_id``.

A row holds the actor table's columns but ``held``, which the item table decides (`bodies.md` §5.2), and everything
that decides a later tick: a held direction, a path's waypoints and target, and the ``cause`` of the intent driving it
(the efference copy, tile §3.1). Rows run in ascending ``actor_id``. The table changes only through a draft that
`Simulation` commits after the tick's window has, as `simcore.core.items` does; its writers are the applier's join,
leave and body acts and the motion step (`boundaries.md` §6.4). ``body_points`` fields join with the need registry
(5b PR 3), so this PR's rows have none.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from types import MappingProxyType

IDLE, HELD, PATH = 0, 1, 2  # `motion` (tile §2.2)
NO_PATH, WALKING, ARRIVED, BLOCKED = 0, 1, 2, 3  # `path_state`
FACING_SCALE = 1000  # facing is a unit vector times 1000 (tile §2.2)
U16 = 2**16

Point2 = tuple[int, int]


@dataclass(frozen=True)
class Body:
    """One actor's body. ``archetype`` and ``posture`` are 1-based, into the world's archetype list (by name) and
    that archetype's postures; ``facing`` is set from movement and kept when stopped; ``gaze`` is yaw and pitch from
    ``facing`` in milliradians; ``path_version`` wraps at 2¹⁶, as ``appearance_version`` does, which starts at 1."""

    actor_id: int
    archetype: int
    body_key: str
    pos_mm: tuple[int, int, int]
    facing: Point2
    gaze: Point2
    posture: int
    motion: int
    path_state: int
    path_version: int
    appearance_version: int
    skin_lab: tuple[int, int, int]
    clothing_lab: tuple[int, int, int]
    held_dir: Point2 | None = None  # the canonical direction a `move` holds (tile §2.3)
    waypoints: tuple[Point2, ...] = ()  # a path's remaining waypoints, the last its target or the node nearest it
    cause: tuple[int, int] | None = None  # the (actor_id, seq) of the intent driving the motion (tile §3.1)
    replanned: bool = False  # the motion step replanned this path once; a second block leaves it blocked (tile §2.3)
    failed: bool = False  # its agent failed and hasn't readied since: halted, its acts refused (O224 R2)


class BodiesDraft:
    """The bodies as the open window's writers change them. Only `Bodies.draft` makes one."""

    def __init__(self, rows: Mapping[int, Body], last_actor_id: int) -> None:
        self.rows = dict(rows)
        self.last_actor_id = last_actor_id

    def set(self, body: Body, **changes: object) -> Body:
        new = replace(body, **changes)  # type: ignore[arg-type]  # the fields are Body's
        self.rows[body.actor_id] = new
        return new


class Bodies:
    """The bodies at rest: read-only rows by ``actor_id`` and ``last_actor_id``, which a join raises to its id, applied
    or refused, and which seeds the host's id counter at construction and restore (boundaries.md §6.2). ``version``
    counts the windows that changed either, the key their digest member is rehashed on (sim_core §9)."""

    def __init__(self, rows: Mapping[int, Body] | None = None, *, last_actor_id: int = 0) -> None:
        self._rows: Mapping[int, Body] = MappingProxyType(dict(sorted((rows or {}).items())))
        self._last, self._version = last_actor_id, 0

    @property
    def rows(self) -> Mapping[int, Body]:
        return self._rows

    @property
    def last_actor_id(self) -> int:
        return self._last

    @property
    def version(self) -> int:
        return self._version

    def draft(self) -> BodiesDraft:
        return BodiesDraft(self._rows, self._last)

    def commit(self, draft: BodiesDraft) -> None:
        rows = dict(sorted(draft.rows.items()))
        if (rows, draft.last_actor_id) != (dict(self._rows), self._last):
            self._rows, self._last = MappingProxyType(rows), draft.last_actor_id
            self._version += 1
