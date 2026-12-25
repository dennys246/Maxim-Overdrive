"""The need registry (`bodies.md` §8.2, §8.4; `sim_core.md` §6): every need and coupling, registered in code, each with
its data file, and the `body_points` fields they bring to the field registry.

A **need** is its file (`body.need_files.NeedFile`) and its module: a `NeedModule` in ``core/body/needs/`` (or a test's,
never shipped, O172 R2), or none for a need whose law is ``linear``, which needs no module. A **coupling** is its file
and its `CouplingModule`. Registration refuses, before anything runs: an unknown law name; a module whose law, version
or names aren't its file's; a cadence that is not a whole number of ticks (Trust N5); a store, effector or parameter
whose unit is no quantity (Architecture N5, Trust N3); a ``linear`` store with no rate, a negative one or one in another
unit; a coupling that writes anything but a plant input or reads anything but a store (bodies.md §8.2: "it writes plant
inputs only, never an effector"); and a plant input two couplings write (O261 R1).

Needs run in **need order**, by name, then couplings by name (`sem_stimuli.md` §4.1), after the body laws, whose
fields come first. Each need brings its fields, named ``<need>.<member>``: a store per store, an effector per effector
with its running sum (the integral a cadence-N law reads and resets, §8.2), an exchange per exchange (written by its
law, landed and reset by its target's body law; a target no body law registers over that site set is refused), and a
plant input per plant input. Every consumer iterates the registry and names no need
(§8.2's "no central switch", `scripts/lint_need_names.py`).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Protocol

import numpy as np
import numpy.typing as npt

from simcore.core.body.need_files import CouplingFile, NeedFile, Range, Store, coupling_document, need_document
from simcore.core.body.spec import Archetype
from simcore.core.body.store import BODY_FIELDS, BodyField
from simcore.core.fields import APPLIER, LOADER, FieldSpec
from simcore.core.refusals import RefusalCode, Refused

LINEAR = "linear"  # the law a need needs no module for (bodies.md §8.2)
CONTAINER = "body_points"  # sim_core.md §6's container of the body's fields (boundaries.md §9.1)
SUM = "sum"  # an effector's running sum, `<need>.<effector>.sum`
PERIOD = ("period", "ticks")  # `<need>.period.ticks`: the ticks a body has lived of the law's period (O263 R1)
# Units that name no quantity, so no store, effector or parameter may carry one: a count, an index, a flag, an id or a
# table's units can't be a charge (PR 1's delta, Architecture N5, Trust N3).
NOT_QUANTITIES = frozenset(
    {"-", "flag", "id", "index", "material id", "region id", "K, quantity", "atoms", "characters", "nodes", "objects",
     "primitives", "segments", "cielab_hundredths"}
)  # fmt: skip

Array = npt.NDArray[np.float64]


def field_name(owner: str, *member: str) -> str:
    """A need's or a coupling's field: its owner's name, then the member's (a store, effector or plant input)."""
    return ".".join((owner, *member))


def law_name(need: str) -> str:
    """The law-tuple name of ``need``'s law, the declared writer of its stores (sim_core.md §6)."""
    return f"need/{need}"


def coupling_name(coupling: str) -> str:
    return f"coupling/{coupling}"


@dataclass(frozen=True)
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


@dataclass(frozen=True)
class ControlStep:
    """What a need's ANALOG stand-in controller is given for one body once the plant has stepped (`sem_stimuli.md`
    §3.1): the stand-in's parameters, its perceivable stores and declared reads, only those (O278), read-only and as
    the tick found them, one tick late as an agent reads (O277 amendment 6), and the effectors, writable within their
    ranges. It moves into Maxim unchanged at M20, so it gets nothing an NPC's controller couldn't: no band, which is
    a player's cue, and no store to write (O263 R3)."""

    stand_in: Mapping[str, Mapping[str, object]]
    ranges: Mapping[str, Range]
    stores: Mapping[str, Array]
    reads: Mapping[str, Array]
    effectors: Mapping[str, Array]


@dataclass(frozen=True)
class CouplingStep:
    """What one coupling's step is given for one body: the fields it reads, read-only, and the plant inputs it
    writes, writable."""

    dt_s: float
    file: CouplingFile
    reads: Mapping[str, Array]
    writes: Mapping[str, Array]


class NeedModule(Protocol):
    """A registered need's code (bodies.md §8.2): the names its file must give, its law and what it reads."""

    @property
    def name(self) -> str: ...
    @property
    def law(self) -> str: ...
    @property
    def version(self) -> int: ...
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


class CouplingModule(Protocol):
    """A registered coupling's code: its law, the stores it reads and the plant inputs it writes, by field name."""

    @property
    def name(self) -> str: ...
    @property
    def law(self) -> str: ...
    @property
    def version(self) -> int: ...
    @property
    def reads(self) -> tuple[str, ...]: ...
    @property
    def writes(self) -> tuple[str, ...]: ...

    def step(self, s: CouplingStep) -> None: ...


@dataclass(frozen=True)
class Linear:
    """The ``linear`` law (bodies.md §8.2): each store falls at its own ``rate`` a second, from data, and stops at its
    lower bound (a sink stops at an empty store). It needs no module, so its names are its file's."""

    file: NeedFile

    @property
    def name(self) -> str:
        return self.file.name

    @property
    def law(self) -> str:
        return LINEAR

    @property
    def version(self) -> int:
        return 1

    @property
    def stores(self) -> tuple[str, ...]:
        return tuple(self.file.stores)

    @property
    def effectors(self) -> tuple[str, ...]:
        return tuple(self.file.effectors)

    @property
    def plant_inputs(self) -> tuple[str, ...]:
        return self.file.plant_inputs

    @property
    def reads(self) -> tuple[str, ...]:
        return ()

    @property
    def perceivable(self) -> tuple[str, ...]:
        return ()  # a linear store is a test's or a resource's: none is sensed until a review says so

    def plant(self, s: PlantStep) -> None:
        for name, store in s.stores.items():
            spec = s.specs[name]
            rate = float(spec.params["rate"]["value"])  # type: ignore[arg-type]  # a parameter's value is a float
            np.maximum(store - rate * s.dt_s, spec.bounds.lo, out=store)

    def content_j(self, stores: Mapping[str, Array], body: Archetype) -> float:
        """A linear store is a quantity, not heat."""
        return 0.0

    def control(self, s: ControlStep) -> None:
        """``linear`` has no controller: its effectors keep their join's values until an agent sets them."""


@dataclass(frozen=True)
class Need:
    """A registered need: its file, its module and its cadence in whole ticks."""

    file: NeedFile
    module: NeedModule
    every: int

    @property
    def name(self) -> str:
        return self.file.name


@dataclass(frozen=True)
class Coupling:
    file: CouplingFile
    module: CouplingModule
    every: int

    @property
    def name(self) -> str:
        return self.file.name


class NeedRegistry:
    """The registered needs in need order and couplings by name (bodies.md §8.2), each checked against its file, and
    the fields they bring. Built from what a simulation is given (sim_core.md §6): the shipped needs, or a test's."""

    def __init__(
        self,
        needs: Sequence[tuple[NeedFile, NeedModule | None]] = (),
        couplings: Sequence[tuple[CouplingFile, CouplingModule]] = (),
        *,
        tick_us: int,
        body: Sequence[BodyField] = BODY_FIELDS,
    ) -> None:
        self.tick_us = tick_us  # a cadence in whole ticks holds only at the tick it was judged at
        self.body = tuple(body)  # the body laws' fields, in their laws' tuple order: an exchange's targets
        self.needs = tuple(sorted((_need(f, m, tick_us) for f, m in needs), key=lambda n: n.name))
        self.couplings = tuple(sorted((_coupling(f, m, tick_us) for f, m in couplings), key=lambda c: c.name))
        _unique([n.name for n in self.needs], "need")
        _unique([c.name for c in self.couplings], "coupling")
        targets = {b.spec.name: b for b in self.body}
        _unique([*targets], "body law field")
        need_fields = (spec for need in self.needs for spec in _need_fields(need, self.couplings, targets))
        self.fields = (*(b.spec for b in self.body), *need_fields)
        known = {f.name for f in self.fields}
        for need in self.needs:
            _check_reads(need.name, need.module.reads, known)
        for coupling in self.couplings:
            _check_coupling(coupling, self.needs)
        _one_writer_each(self.couplings)

    def document(self) -> dict[str, object]:
        """Every need and coupling file as plain data, for the header's registry digest (boundaries.md §6.3): a run
        whose files differ in any parameter is refused at replay, never found at its first moved tick."""
        return {
            "needs": [need_document(n.file) for n in self.needs],
            "couplings": [coupling_document(c.file) for c in self.couplings],
        }

    def exchanges_into(self, target: str) -> tuple[str, ...]:
        """The exchange fields that target the body law field ``target``, in code-point order: the order its law
        lands them in (bodies.md §8.2)."""
        return tuple(
            sorted(field_name(n.name, x) for n in self.needs for x, e in n.file.exchanges.items() if e.target == target)
        )

    def store(self, need: str, store: str) -> Store:
        """A registered store's declaration."""
        return next(n for n in self.needs if n.name == need).file.stores[store]

    def stores(self) -> tuple[tuple[str, str], ...]:
        """Every store as (need, store), in need order then the file's: `welcome`'s store list (bodies.md §7.1)."""
        return tuple((n.name, s) for n in self.needs for s in n.file.stores)


def _need(file: NeedFile, module: NeedModule | None, tick_us: int) -> Need:
    what, law = f"need {file.name}", file.law
    if module is None:
        if law["name"] != LINEAR:
            message = f"{what}: law {law['name']!r} is no registered need law (only {LINEAR!r} needs no module)"
            raise Refused(message, code=RefusalCode.UNKNOWN_KIND, field="law")
        module = Linear(file)
        _linear_rates(what, file)
    _matches(what, file.name, file.law, module)
    if stray := sorted(set(module.perceivable) - set(file.stores)):
        message = f"{what}: declares {stray} perceivable, which are none of its stores"
        raise Refused(message, code=RefusalCode.DANGLING_REFERENCE, field="perceivable")
    for kind, mine, theirs in (
        ("store", module.stores, tuple(file.stores)),
        ("effector", module.effectors, tuple(file.effectors)),
        ("plant input", module.plant_inputs, file.plant_inputs),
    ):
        if set(mine) != set(theirs):
            message = f"{what}: its file's {kind}s {sorted(theirs)} are not its module's {sorted(mine)}"
            raise Refused(message, code=RefusalCode.DANGLING_REFERENCE, field=f"{kind}s")
    _quantities(what, file)
    return Need(file, module, _ticks(what, law, tick_us))


def _linear_rates(what: str, file: NeedFile) -> None:
    """The ``linear`` law's parameters, checked by the law that reads them: each store's ``rate``, in its unit a
    second and not below zero (a store falls toward its lower bound and never rises past its upper one). Refused at
    registration, never at a tick (PR 3a's review, Trust SF-2: a missing rate raised inside the window every tick)."""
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


def _coupling(file: CouplingFile, module: CouplingModule, tick_us: int) -> Coupling:
    what = f"coupling {file.name}"
    _matches(what, file.name, file.law, module)
    for name, param in file.params.items():
        _quantity(f"{what}: parameter {name}", str(param["unit"]))
    return Coupling(file, module, _ticks(what, file.law, tick_us))


def _matches(what: str, name: str, law: Mapping[str, object], module: NeedModule | CouplingModule) -> None:
    """The file is the module's: its name, its law's name (an unknown one refused) and its law's version."""
    if module.name != name:
        raise Refused(f"{what}: its module is {module.name!r}'s", code=RefusalCode.DANGLING_REFERENCE, field="name")
    if law["name"] != module.law:
        message = f"{what}: law {law['name']!r} is no registered law of its module (it has {module.law!r})"
        raise Refused(message, code=RefusalCode.UNKNOWN_KIND, field="law")
    if law["version"] != module.version:
        message = f"{what}: law version {law['version']} is not its module's {module.version}"
        raise Refused(message, code=RefusalCode.BAD_VERSION, field="law")


def _ticks(what: str, law: Mapping[str, object], tick_us: int) -> int:
    """A law's cadence as whole ticks (bodies.md §8.2), judged in whole microseconds: 1.5 ticks is refused."""
    cadence_us = round(float(law["cadence_s"]) * 1_000_000)  # type: ignore[arg-type]  # the format read a float
    if cadence_us % tick_us or abs(cadence_us - float(law["cadence_s"]) * 1_000_000) > 0.5:  # type: ignore[arg-type]
        message = f"{what}: a cadence of {law['cadence_s']} s is not a whole number of {tick_us} us ticks"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="cadence_s")
    return cadence_us // tick_us


def _quantities(what: str, file: NeedFile) -> None:
    for name, store in file.stores.items():
        _quantity(f"{what}: store {name}", store.unit)
        for param, value in store.params.items():
            _quantity(f"{what}: store {name}'s {param}", str(value["unit"]))
    for name, effector in file.effectors.items():
        _quantity(f"{what}: effector {name}", effector.unit)
    for section in (file.params, file.stand_in):
        for name, value in section.items():
            _quantity(f"{what}: parameter {name}", str(value["unit"]))


def _quantity(what: str, unit: str) -> None:
    if unit in NOT_QUANTITIES:
        raise Refused(f"{what}: {unit!r} names no quantity", code=RefusalCode.OUT_OF_RANGE, field="unit")


def _unique(names: list[str], kind: str) -> None:
    if len(set(names)) != len(names):
        raise Refused(f"a {kind} is registered twice: {sorted(names)}", code=RefusalCode.DUPLICATE_KEY, field=kind)


def _need_fields(need: Need, couplings: Sequence[Coupling], targets: Mapping[str, BodyField]) -> tuple[FieldSpec, ...]:
    """A need's fields, in its file's order: stores, then each effector and its running sum, then the ticks of the
    period a body has lived (O263 R1), then exchanges, then plant inputs. A
    store and an effector are the need law's (and the join's, and the save's loader's); an exchange is the need
    law's, its target's law's, which lands and resets it, the join's and the loader's; a plant input is the
    couplings' that declare it (bodies.md §8.2), the join's and the loader's."""
    law, f = law_name(need.name), need.file
    built = (LOADER, APPLIER)  # the save's loader restores each; a join sets it from its archetype (fields.WRITERS)

    def spec(member: tuple[str, ...], unit: str, writers: tuple[str, ...], *, sensed: bool = False) -> FieldSpec:
        name = field_name(need.name, *member)
        return FieldSpec(name, "float64", unit, CONTAINER, True, True, writers, perceivable=sensed)

    sensed = set(need.module.perceivable)
    out = [spec((s,), store.unit, (law, *built), sensed=s in sensed) for s, store in f.stores.items()]
    for e, effector in f.effectors.items():
        out.append(spec((e,), effector.unit, (law, *built)))  # the stand-in sets it; regulate joins at M20
        out.append(spec((e, SUM), effector.unit, (law, *built)))  # the law adds each tick and resets at its cadence
    out.append(spec(PERIOD, "ticks", (law, *built)))  # one more each tick lived; reset with the sums
    for x, exchange in f.exchanges.items():
        target = _target(need.name, x, exchange.target, exchange.site_set, targets)
        out.append(spec((x,), "J", (law, target.law, *built)))
    for p in f.plant_inputs:
        name = field_name(need.name, p)
        writers = tuple(coupling_name(c.name) for c in couplings if name in c.module.writes)
        out.append(spec((p,), "1", (*writers, *built)))
    return tuple(out)


def _target(need: str, name: str, target: str, site_set: str, targets: Mapping[str, BodyField]) -> BodyField:
    """An exchange's target: a registered body law's field over the exchange's site set (bodies.md §8.2), or refused.
    The set is ``skin``, the one whose points carry an area, since an initial is J per m² of each point's (§8.2)."""
    if site_set != "skin":
        message = f"need {need}: exchange {name} is over {site_set!r}; an exchange's initial is per m2 of skin area"
        raise Refused(message, code=RefusalCode.OUT_OF_RANGE, field="exchanges")
    found = targets.get(target)
    if found is None or found.site_set != site_set:
        message = f"need {need}: exchange {name} targets {target!r} over {site_set!r}, which no body law registers"
        raise Refused(message, code=RefusalCode.DANGLING_REFERENCE, field="exchanges")
    return found


def _check_reads(owner: str, reads: Sequence[str], known: set[str]) -> None:
    if missing := sorted(set(reads) - known):
        message = f"{owner} reads {missing}, which no registered need or body law declares"
        raise Refused(message, code=RefusalCode.DANGLING_REFERENCE, field="reads")


def _check_coupling(coupling: Coupling, needs: Sequence[Need]) -> None:
    """A coupling writes plant inputs only (bodies.md §8.2) and reads stores only, so no coupling reads another's
    output and their order changes nothing: anything else is a programming error."""
    plant = {field_name(n.name, p) for n in needs for p in n.file.plant_inputs}
    if wrong := sorted(set(coupling.module.writes) - plant):
        message = f"coupling {coupling.name} writes {wrong}: a coupling writes plant inputs only, never an effector"
        raise ValueError(message)
    stores = {field_name(n.name, s) for n in needs for s in n.file.stores}
    if wrong := sorted(set(coupling.module.reads) - stores):
        raise ValueError(f"coupling {coupling.name} reads {wrong}: a coupling reads stores only")


def _one_writer_each(couplings: Sequence[Coupling]) -> None:
    """One coupling per plant input: two would make the input depend on their order (bodies.md §8.2)."""
    writers: dict[str, list[str]] = {}
    for coupling in couplings:
        for name in coupling.module.writes:
            writers.setdefault(name, []).append(coupling.name)
    if shared := {name: names for name, names in sorted(writers.items()) if len(names) > 1}:
        raise ValueError(f"plant inputs {shared} each have more than one coupling; a plant input has one")
