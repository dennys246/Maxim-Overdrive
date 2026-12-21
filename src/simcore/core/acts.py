"""Action vocabulary v1's body and held acts as typed actions, with their stage-1 checks (`bodies.md` §6.1;
`tile_and_client.md` §2.3, §3.2, §3.3).

Each act is a frozen value whose constructor is stage 1's shape check: every number a whole number (``not_int``, so
a bool, ``5500.0`` and ``1e3`` are refused), every point three of them within the wire's ``i32``, every name an
identity key. ``check`` is stage 1's value check against the world's ceilings (``ActionLimits``), which reads no
world. Stage 2, against the world as it is at apply (a body, a held item, reach), is the applier's.

A move's direction is canonicalised here (tile §2.3, T7): (dx, dy), not both zero, scaled so the larger component is
1000, by integer arithmetic. Only the canonical form is ever logged, so (1, 1) and (1000, 1000) are one record.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType
from typing import ClassVar

from simcore.core.checks import identity_key, shown, whole_number
from simcore.core.limits import ActionLimits
from simcore.core.refusals import RefusalCode, Refused

I32 = (-(2**31), 2**31 - 1)  # a point component's range: the wire's i32 (bodies.md §7.1)
DIR_SCALE = 1000  # a canonical direction's larger component (tile §2.3)


class ActionRefused(Refused):
    """An action broke a rule. Its code (and the schema field, when one is at fault) is what an agent is told; the
    message, in words, is for logs and tests. The world is unchanged."""


def whole(value: object, name: str, lo: int, hi: int) -> int:
    """``value`` as a whole number in [lo, hi], or ActionRefused: ``not_int`` for any other type, ``out_of_range``
    past the bounds, each naming ``name``."""
    try:
        n = whole_number(value, name)
    except Refused as exc:
        raise ActionRefused(str(exc), code=exc.code, field=name) from None
    if not lo <= n <= hi:
        raise ActionRefused(f"{name} must be from {lo} to {hi}, got {n}", code=RefusalCode.OUT_OF_RANGE, field=name)
    return n


def whole_vector(value: object, n: int, name: str) -> tuple[int, ...]:
    """``value`` as ``n`` whole numbers, each within the wire's ``i32``: a list or tuple of length ``n``, else
    ``bad_shape``."""
    if isinstance(value, str | bytes) or not isinstance(value, Sequence) or len(value) != n:
        raise ActionRefused(
            f"{name} must be {n} whole numbers, got {shown(value)}", code=RefusalCode.BAD_SHAPE, field=name
        )
    return tuple(whole(v, name, *I32) for v in value)


def point3(value: object, name: str = "point_mm") -> tuple[int, int, int]:
    x, y, z = whole_vector(value, 3, name)
    return x, y, z


def canonical_dir(dx: int, dy: int) -> tuple[int, int]:
    """(dx, dy) scaled so its larger component is ``DIR_SCALE``: d'_i = sign(d_i)·((2000·|d_i| + m) // (2m)), m the
    larger magnitude, so the ratio rounds half up in integers (tile §2.3). Both zero is ``out_of_range``."""
    m = max(abs(dx), abs(dy))
    if m == 0:
        raise ActionRefused("dir must not be (0, 0)", code=RefusalCode.OUT_OF_RANGE, field="dir")

    def one(d: int) -> int:
        q = (2 * DIR_SCALE * abs(d) + m) // (2 * m)
        return q if d >= 0 else -q

    return one(dx), one(dy)


class _Act:
    """What every v1 act shares: no act edits a cell at apply (a kindle's source changes cells only at the next physics
    step), and stage 1's value check, which only ``Kindle`` and ``Gaze`` have ceilings for."""

    edits_cells: ClassVar[bool] = False

    def check(self, limits: ActionLimits, *, tick_us: int) -> None:
        pass


@dataclass(frozen=True)
class Move(_Act):
    """Walk along ``dir`` every tick until replaced, or stop holding a direction (``None``) (tile §2.3, §3.1)."""

    dir: tuple[int, int] | None

    def __post_init__(self) -> None:
        if self.dir is not None:
            dx, dy = whole_vector(self.dir, 2, "dir")
            object.__setattr__(self, "dir", canonical_dir(dx, dy))


@dataclass(frozen=True)
class MoveTo(_Act):
    """Walk to ``target_mm`` (x, y) along a planned path (tile §2.3)."""

    target_mm: tuple[int, int]

    def __post_init__(self) -> None:
        x, y = whole_vector(self.target_mm, 2, "target_mm")
        object.__setattr__(self, "target_mm", (x, y))


@dataclass(frozen=True)
class Kindle(_Act):
    """Light a pilot at ``point_mm`` for ``duration_ticks`` with the held igniter (tile §3.2)."""

    point_mm: tuple[int, int, int]
    duration_ticks: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "point_mm", point3(self.point_mm))
        object.__setattr__(self, "duration_ticks", whole(self.duration_ticks, "duration_ticks", 1, I32[1]))

    def check(self, limits: ActionLimits, *, tick_us: int) -> None:
        if self.duration_ticks * tick_us > round(limits.max_duration_s * 1_000_000):
            message = f"duration_ticks {self.duration_ticks} is past the ceiling's {limits.max_duration_s:g} s"
            raise ActionRefused(message, code=RefusalCode.OUT_OF_RANGE, field="duration_ticks")


@dataclass(frozen=True)
class Douse(_Act):
    """Spend one act of the held extinguisher at ``point_mm`` (bodies.md §5.3; O221 R6)."""

    point_mm: tuple[int, int, int]

    def __post_init__(self) -> None:
        object.__setattr__(self, "point_mm", point3(self.point_mm))


@dataclass(frozen=True)
class Grab(_Act):
    """Take the resting item at ``point_mm`` into the empty hands (bodies.md §5.2)."""

    point_mm: tuple[int, int, int]

    def __post_init__(self) -> None:
        object.__setattr__(self, "point_mm", point3(self.point_mm))


@dataclass(frozen=True)
class Drop(_Act):
    """Let go of the held item at ``point_mm``, to rest below it (bodies.md §5.2)."""

    point_mm: tuple[int, int, int]

    def __post_init__(self) -> None:
        object.__setattr__(self, "point_mm", point3(self.point_mm))


@dataclass(frozen=True)
class Posture(_Act):
    """Take the archetype's posture ``name`` (bodies.md §3.2)."""

    name: str

    def __post_init__(self) -> None:
        try:
            identity_key(self.name, "name")
        except Refused as exc:
            raise ActionRefused(str(exc), code=exc.code, field="name") from None


@dataclass(frozen=True)
class Gaze(_Act):
    """Look ``yaw_mrad`` and ``pitch_mrad`` from ``facing`` (bodies.md §3.3)."""

    yaw_mrad: int
    pitch_mrad: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "yaw_mrad", whole(self.yaw_mrad, "yaw_mrad", *I32))
        object.__setattr__(self, "pitch_mrad", whole(self.pitch_mrad, "pitch_mrad", *I32))

    def check(self, limits: ActionLimits, *, tick_us: int) -> None:
        for name, value, ceiling in (
            ("yaw_mrad", self.yaw_mrad, limits.max_yaw_mrad),
            ("pitch_mrad", self.pitch_mrad, limits.max_pitch_mrad),
        ):
            if abs(value) > ceiling:
                message = f"{name} {value} is past the ceiling's {ceiling}"
                raise ActionRefused(message, code=RefusalCode.OUT_OF_RANGE, field=name)


@dataclass(frozen=True)
class Regulate(_Act):
    """Set ``need``'s ``effector`` to ``value`` at its declared scale (bodies.md §6.1, §8.2): refused ``no_regulation``
    at stage 2 until a body declares agent regulation."""

    need: str
    effector: str
    value: int

    def __post_init__(self) -> None:
        for name, value in (("need", self.need), ("effector", self.effector)):
            try:
                identity_key(value, name)
            except Refused as exc:
                raise ActionRefused(str(exc), code=exc.code, field=name) from None
        object.__setattr__(self, "value", whole(self.value, "value", *I32))


BodyAct = Move | MoveTo | Posture | Gaze | Grab | Drop | Regulate  # need a body (bodies.md §6.1)
HeldAct = Kindle | Douse  # need a body holding an item that offers them (§5.3)
V1_ACTS = (Move, MoveTo, Kindle, Douse, Posture, Gaze, Grab, Drop, Regulate)  # every act v1 adds, for isinstance

# Each v1 act's record kind and its parameters, in the record's order (tile §3.3; bodies.md §6.1).
PARAMS: Mapping[type, tuple[str, tuple[str, ...]]] = MappingProxyType(
    {
        Move: ("move", ("dir",)),
        MoveTo: ("move_to", ("target_mm",)),
        Kindle: ("kindle", ("point_mm", "duration_ticks")),
        Douse: ("douse", ("point_mm",)),
        Posture: ("posture", ("name",)),
        Gaze: ("gaze", ("yaw_mrad", "pitch_mrad")),
        Grab: ("grab", ("point_mm",)),
        Drop: ("drop", ("point_mm",)),
        Regulate: ("regulate", ("need", "effector", "value")),
    }
)
