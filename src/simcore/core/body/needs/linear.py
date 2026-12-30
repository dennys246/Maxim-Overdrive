"""The ``linear`` need law (`bodies.md` §8.2): the one law a need needs no module for, so its names are its file's."""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np

from simcore.core.body.need_files import NeedFile
from simcore.core.body.needs.module import Array, ControlStep, PlantStep
from simcore.core.body.spec import Archetype
from simcore.core.refusals import RefusalCode, Refused

LINEAR = "linear"  # the law a need needs no module for (bodies.md §8.2)


@dataclass(frozen=True, kw_only=True)
class Linear:
    """The ``linear`` law: each store falls at its own ``rate`` a second, from data, and stops at its lower bound (a
    sink stops at an empty store). It declares what its file names, as a shipped module declares its own (`of`)."""

    name: str
    stores: tuple[str, ...]
    effectors: tuple[str, ...]
    plant_inputs: tuple[str, ...]
    law: str = LINEAR
    version: int = 1
    reads: tuple[str, ...] = ()
    # A linear store is a test's or a resource's: none is sensed until a review says so.
    perceivable: tuple[str, ...] = ()

    @classmethod
    def of(cls, file: NeedFile) -> Linear:
        """The law over ``file``'s names."""
        return cls(
            name=file.name, stores=tuple(file.stores), effectors=tuple(file.effectors), plant_inputs=file.plant_inputs
        )

    def plant(self, s: PlantStep) -> None:
        for name, store in s.stores.items():
            spec = s.specs[name]
            rate = float(spec.params["rate"]["value"])  # type: ignore[arg-type]  # a parameter's value is a float
            np.maximum(store - rate * s.dt_s, spec.bounds.lo, out=store)

    def content_j(self, stores: Mapping[str, Array], body: Archetype) -> float:
        """A linear store is a quantity, not heat."""
        return 0.0

    def stable_period_s(self, file: NeedFile, body: Archetype) -> float:
        """A linear store writes no exchange."""
        return math.inf

    def check(self, file: NeedFile) -> None:
        """The law's parameters, checked by the law that reads them: each store's ``rate``, in its unit a second and
        not below zero (a store falls toward its lower bound and never rises past its upper one). Refused at
        registration, never at a tick (PR 3a's review, Trust SF-2: a missing rate raised inside the window every
        tick)."""
        what = f"need {file.name}"
        for name, store in file.stores.items():
            rate = store.params.get("rate")
            if rate is None:
                raise Refused(
                    f"{what}: store {name} gives the linear law no rate", code=RefusalCode.MISSING_FIELD, field="rate"
                )
            unit, value = str(rate["unit"]), float(rate["value"])  # type: ignore[arg-type]  # a checked parameter
            if unit != f"{store.unit}/s" or value < 0.0:
                message = f"{what}: store {name}'s rate must be at least 0 {store.unit}/s, not {value:g} {unit}"
                raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="rate")

    def control(self, s: ControlStep) -> None:
        """``linear`` has no controller: its effectors keep their join's values until an agent sets them."""
