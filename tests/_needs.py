"""The test-only need and coupling (bodies.md §8.2, §8.4; O172 R2): modules that live in tests, never in shipped code,
registered in the `NeedRegistry` a test passes at construction. ``probe`` is the `linear` law over the fixture's
store; ``probe_cap`` caps its plant input from its store. ``meter`` and ``wave`` are modules the law tests drive
directly: a cadence-N need that records the means it was given, and one that reads another need's store."""

from __future__ import annotations

import dataclasses
import math
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from simcore.adapters.loaders import load_coupling_file, load_need_file
from simcore.core.body.need_files import NEED_FILE, CouplingFile, NeedFile
from simcore.core.body.needs.module import Array, ControlStep, CouplingStep, NeedModule, PlantStep
from simcore.core.body.needs.registry import NeedRegistry
from simcore.core.body.spec import Archetype
from simcore.core.config import T3

ROOT = Path(__file__).resolve().parents[1]
PROBE = ROOT / "tests" / "fixtures" / "needs" / "probe.yaml"
COUPLING = ROOT / "tests" / "fixtures" / "needs" / "couplings" / "probe_coupling.yaml"


def probe_file() -> NeedFile:
    return load_need_file(PROBE)


def coupling_file() -> CouplingFile:
    return load_coupling_file(COUPLING)


def cited(value: float, unit: str) -> dict[str, Any]:
    """A need file's parameter with the provenance record every value in one carries (world_model §1.1, O281)."""
    return {"value": value, "unit": unit, "provenance": {"value": {"tag": "engineering", "source": "a test's choice"}}}


def need_file(name: str, *, law: str, cadence_s: float, version: int = 1, **changes: Any) -> NeedFile:
    """The probe's file renamed, under ``law`` at ``cadence_s``, with top-level ``changes`` to its document."""
    doc: dict[str, Any] = yaml.safe_load(PROBE.read_text())
    doc.update(law={"name": law, "version": version, "cadence_s": cadence_s}, **changes)
    return NeedFile.from_document(NEED_FILE.read(doc, name), name=name)


@dataclass(frozen=True)
class ProbeCap:
    """``probe_cap``: the plant input ``probe.capacity`` is ``gain`` times the store's fill, read as the need laws
    left it."""

    name: str = "probe_coupling"
    law: str = "probe_cap"
    version: int = 1
    reads: tuple[str, ...] = ("probe.level",)
    writes: tuple[str, ...] = ("probe.capacity",)

    def step(self, s: CouplingStep) -> None:
        gain = float(s.file.params["gain"]["value"])  # type: ignore[arg-type]  # a parameter's value is a float
        s.writes["probe.capacity"][:] = gain * s.reads["probe.level"] / 100.0


@dataclass(frozen=True)
class Meter:
    """A need whose law records what each step is given: its period, its effector's mean and its plant input."""

    name: str
    law: str = "meter"
    version: int = 1
    stores: tuple[str, ...] = ("level",)
    effectors: tuple[str, ...] = ("draw",)
    plant_inputs: tuple[str, ...] = ("capacity",)
    reads: tuple[str, ...] = ()
    perceivable: tuple[str, ...] = ("level",)
    given: list[tuple[float, float, float, tuple[float, ...]]] = field(default_factory=list, compare=False)

    def plant(self, s: PlantStep) -> None:
        reads = tuple(float(v[0]) for v in s.reads.values())
        self.given.append((s.dt_s, s.means["draw"], s.plant["capacity"], reads))

    def control(self, s: ControlStep) -> None:
        """No stand-in: the effector keeps its join's value."""

    def content_j(self, stores: Mapping[str, Array], body: Archetype) -> float:
        """A test's level holds no heat."""
        return 0.0

    def stable_period_s(self, file: Any, body: Archetype) -> float:
        """A test's exchange is no coupling a period could destabilise."""
        return math.inf

    def check(self, file: Any) -> None:
        """A test's law reads no constant."""


@dataclass(frozen=True)
class SetsAndReads(Meter):
    """A `Meter` that also sets its own store to ``value`` once it has recorded its step, so a need law that ran
    before another moves what that other would read if it read the draft (O263 R1)."""

    value: float = 0.0

    def plant(self, s: PlantStep) -> None:
        super().plant(s)
        s.stores["level"][:] = self.value


@dataclass(frozen=True)
class Sets:
    """A need whose law sets its store to ``value``: past its bounds, it is the engine error §8.2 raises on."""

    name: str
    value: float
    law: str = "meter"
    version: int = 1
    stores: tuple[str, ...] = ("level",)
    effectors: tuple[str, ...] = ("draw",)
    plant_inputs: tuple[str, ...] = ("capacity",)
    reads: tuple[str, ...] = ()
    perceivable: tuple[str, ...] = ()

    def plant(self, s: PlantStep) -> None:
        s.stores["level"][:] = self.value

    def control(self, s: ControlStep) -> None:
        """No stand-in."""

    def content_j(self, stores: Mapping[str, Array], body: Archetype) -> float:
        """A test's level holds no heat."""
        return 0.0

    def stable_period_s(self, file: Any, body: Archetype) -> float:
        """A test's exchange is no coupling a period could destabilise."""
        return math.inf

    def check(self, file: Any) -> None:
        """A test's law reads no constant."""


@dataclass(frozen=True)
class Steers(Meter):
    """A `Meter` whose stand-in sets ``draw`` to ``command`` and records the store it saw; with ``writes_store`` it
    tries to write the store instead, which a stand-in is never handed writable (O263 R3)."""

    command: float = 2.0
    writes_store: bool = False
    saw: list[float] = field(default_factory=list, compare=False)

    def plant(self, s: PlantStep) -> None:
        super().plant(s)
        s.stores["level"][:] = s.stores["level"] - 1.0

    def control(self, s: ControlStep) -> None:
        self.saw.append(float(s.stores["level"][0]))
        if self.writes_store:
            s.stores["level"][:] = 0.0
        s.effectors["draw"][:] = self.command


def module(kind: type[Any], name: str, **values: Any) -> NeedModule:
    made: NeedModule = kind(name=name, **values)
    return made


def reading(meter: Meter, reads: tuple[str, ...]) -> Meter:
    return dataclasses.replace(meter, reads=reads)


def probe_registry(*, coupled: bool = True, tick_us: int = T3.tick_us) -> NeedRegistry:
    """The test-only need, ``linear`` over the fixture, with its coupling when ``coupled``."""
    couplings = ((coupling_file(), ProbeCap()),) if coupled else ()
    return NeedRegistry(((probe_file(), None),), couplings, tick_us=tick_us)
