"""What a need's or a coupling's module is, and what each step gives it (`bodies.md` §8.2): the steps' inputs, the
modules' protocols, and the constants a module reads from its file, judged at registration (Trust S1). The registry
(`registry.py`) holds modules to their files; this module holds no registration."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol

import numpy as np
import numpy.typing as npt

from simcore.core.body.need_files import CouplingFile, NeedFile, Range, Store
from simcore.core.body.spec import Archetype
from simcore.core.refusals import RefusalCode, Refused

Array = npt.NDArray[np.float64]


@dataclass(frozen=True, kw_only=True)  # several same-typed mappings: a positional swap would type-check (AD-6)
class PlantStep:
    """What a need's plant is given for one body (each body at its own shape, `sem_stimuli.md` §7.2): its own stores,
    writable, and their specs; the plant's parameters; each effector's mean over the law's period (its running sum
    over the period), the command it obeys; its plant inputs; the registered fields it declared it reads,
    read-only, as step 3 left them; its exchanges by the file's names, writable, J per point, where a write adds
    (bodies.md §8.2); the body's archetype, its points' areas and its heat store; and the ledger terms it books.
    Neither the stand-in's parameters nor a band is here, and no effector is writable: the plant is the world's
    physics, never the NPC's (O263 R3; PR 1's Bio-faithful SF-2, SF-3)."""

    dt_s: float
    specs: Mapping[str, Store]
    params: Mapping[str, Mapping[str, object]]
    stores: Mapping[str, Array]
    means: Mapping[str, float]
    plant: Mapping[str, float]
    reads: Mapping[str, Array]
    exchanges: Mapping[str, Array]
    body: Archetype
    booked: dict[str, float]  # the `bodies` ledger's terms it moves across the body's boundary, J (bodies.md §8.2)


@dataclass(frozen=True, kw_only=True)
class ControlStep:
    """What a need's ANALOG stand-in controller is given for one body once the plant has stepped (`sem_stimuli.md`
    §3.1): the stand-in's parameters, its perceivable stores and declared reads, only those (O278), read-only and as
    the tick's step 3 left them, as an agent reads tick T's frame (O277 amendment 6, D3), and the effectors,
    writable within their ranges. It moves into Maxim unchanged at M20, so it gets nothing an NPC's controller
    couldn't: no band, which is a player's cue, and no store to write (O263 R3)."""

    stand_in: Mapping[str, Mapping[str, object]]
    ranges: Mapping[str, Range]
    stores: Mapping[str, Array]
    reads: Mapping[str, Array]
    effectors: Mapping[str, Array]


@dataclass(frozen=True, kw_only=True)
class CouplingStep:
    """What one coupling's step is given for one body: the fields it reads, read-only, and the plant inputs it
    writes, writable."""

    dt_s: float
    file: CouplingFile
    reads: Mapping[str, Array]
    writes: Mapping[str, Array]


class Identified(Protocol):
    """Whose file a module runs on: its need's or coupling's name, its law's name and the law's version, which
    registration holds the file's own to (`registry._matches`)."""

    @property
    def name(self) -> str: ...
    @property
    def law(self) -> str: ...
    @property
    def version(self) -> int: ...


class NeedModule(Identified, Protocol):
    """A registered need's code (bodies.md §8.2): the names its file must give, its law and what it reads."""

    @property
    def stores(self) -> tuple[str, ...]: ...
    @property
    def effectors(self) -> tuple[str, ...]: ...
    @property
    def plant_inputs(self) -> tuple[str, ...]: ...
    @property
    def reads(self) -> tuple[str, ...]:
        """Registered fields of body laws and other needs, by field name (bodies.md §8.2's declared reads)."""
        ...

    @property
    def perceivable(self) -> tuple[str, ...]:
        """Its stores a stimulus model, and so its stand-in, may read (O278; sem_stimuli.md §7.4): a reviewed choice."""
        ...

    def plant(self, s: PlantStep) -> None:
        """Step the stores over ``s.dt_s`` under the effectors' means: the world's physics."""
        ...

    def control(self, s: ControlStep) -> None:
        """Set the effectors from what the plant left: the ANALOG stand-in, until an agent drives them."""
        ...

    def content_j(self, stores: Mapping[str, Array], body: Archetype) -> float:
        """The heat its stores hold at ``stores``' values in a body of ``body``, J above 0 °C, the world's reference:
        what a `join` brings into the `bodies` ledger (bodies.md §8.2, O277 amendment 7); 0 if they hold none."""
        ...

    def stable_period_s(self, file: NeedFile, body: Archetype) -> float:
        """The longest period its plant steps a body of ``body`` at and stays stable, s, under every command its
        file's effector ranges allow: an exchange lands a period late, so a coupling stiffer than that oscillates
        and diverges (code round P-2). ``math.inf`` for a plant that writes no exchange."""
        ...

    def check(self, file: NeedFile) -> None:
        """Refuse, at registration, a file its law can't run on: a constant it reads missing, in another unit or
        outside the range its law is defined on, or an exchange it writes not declared (Trust S1; PR 3a's SF-2). The
        registry calls it only after it has held ``file``'s stores, effectors and plant inputs to this module's, so a
        check may read its own members by name (3b delta 3 B-1, delta 4 N-2). A store whose bounds a module's law can
        drive past is the module's to refuse here: bounds are physical impossibility only (bodies.md §8.1; O289)."""
        ...


class CouplingModule(Identified, Protocol):
    """A registered coupling's code: its law, the stores it reads and the plant inputs it writes, by field name."""

    @property
    def reads(self) -> tuple[str, ...]: ...
    @property
    def writes(self) -> tuple[str, ...]: ...

    def step(self, s: CouplingStep) -> None: ...


@dataclass(frozen=True)
class Constant:
    """A constant a need module reads from its file: its unit and the range its law is defined on; ``lo_open``
    excludes ``lo`` itself, a divisor's or a conductance's zero."""

    unit: str
    lo: float = 0.0
    hi: float = math.inf
    lo_open: bool = False


def require_constants(
    what: str, kind: str, given: Mapping[str, Mapping[str, object]], declared: Mapping[str, Constant]
) -> None:
    """Refuse a file whose ``kind`` (``params`` or ``stand_in``) lacks a constant its module reads, names one it never
    reads, or gives one in another unit or outside its range: at registration, never at a tick (Trust S1)."""
    if missing := sorted(set(declared) - set(given)):
        raise Refused(f"{what}: its {kind} lack {missing}", code=RefusalCode.MISSING_FIELD, field=kind)
    if extra := sorted(set(given) - set(declared)):
        message = f"{what}: its {kind} name {extra}, which its law never reads"
        raise Refused(message, code=RefusalCode.UNKNOWN_FIELD, field=kind)
    for name, constant in declared.items():
        unit, value = str(given[name]["unit"]), float(given[name]["value"])  # type: ignore[arg-type]  # checked
        below = value <= constant.lo if constant.lo_open else value < constant.lo
        if unit != constant.unit or below or value > constant.hi:
            low = f"({constant.lo:g}" if constant.lo_open else f"[{constant.lo:g}"
            message = f"{what}: {kind} {name} must lie in {low}, {constant.hi:g}] {constant.unit}, not {value:g} {unit}"
            raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field=name)
