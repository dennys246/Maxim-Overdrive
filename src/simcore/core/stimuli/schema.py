"""The stimulus rows and a binding table's validation against a body (`docs/design/sem_stimuli.md` §2 and §3.2 own
both): the one place each row is declared, its unit, site set, cadence, valid range and quantum among it.

A row is a physical quantity or a sensed state at declared sites, never a verdict (§2.1). v1's rows are the two the
body's plant laws write (§2.2): ``tissue_temperature`` at each skin point's column node, and ``core_temperature`` at
the core. Both are provisional (O288, O289): the evaporative cap and the viability law each re-derive their quanta,
and a moved quantum is a new row identity, so it bumps the row's ``derivation_version`` and moves its lanes.
``tests/test_warmth.py`` derives the quanta from the nodes' errors and reads them from here, so the derivation and
the rows can't disagree (`checklists.md`, the first row reading a `body_points` field).

A binding table is validated when its ``join`` is applied (§3.2): every row it names exists, its sites lie in the
row's site set on this body, and its receptor is one the row feeds. An invalid table is refused ``bindings_invalid``.
The worker checks only what it alone sees: Maxim's sensor names, units, ranges, no mean on a pain path.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType
from typing import NoReturn

from simcore.core.body.needs.registry import field_name
from simcore.core.body.needs.warmth import CORE, CORE_TOP_K, Warmth
from simcore.core.body.spec import SITE_SETS, Archetype
from simcore.core.body.store import SKIN
from simcore.core.body.tissue import SKIN_TOP_K
from simcore.core.digest import digest
from simcore.core.fields import UNITS
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Format, Identity, ListOf, Nested, Schema
from simcore.core.stimuli.wire import (
    BINDING_TABLE_VERSION,
    MAX_BINDINGS,
    Binding,
    BindingTable,
    binding_table_document,
)

__all__ = [
    "BINDING_TABLE",
    "CORE_TEMPERATURE",
    "ROWS",
    "STIMULUS_SCHEMA_VERSION",
    "TISSUE_TEMPERATURE",
    "Cadence",
    "Pooling",
    "StimulusRow",
    "Tag",
    "binding_table_from_document",
    "bindings_digest",
    "read_binding_table",
    "row",
    "validate_bindings",
]

STIMULUS_SCHEMA_VERSION = 1  # removing or renaming a row bumps it; adding one doesn't (§5)


class Cadence(StrEnum):
    TICK = "tick"  # read every tick from the fields the last physics step held (§2.2)


class Pooling(StrEnum):
    """How a binding over more than one site pools them: fixed by its receptor class, never by the table (§3.2)."""

    AREA_MEAN = "area_mean"
    MAX = "max"
    SINGLE = "single"  # a class with one site to read: a binding of it names exactly one


class Tag(StrEnum):
    """How faithful a row is (`sem_stimuli.md` §2.1's `tag`, its one owner): ANALOG a simplification standing in for
    a real mechanism, EARN a stopgap until a named upstream item, OPEN unanswered. Closing a tag bumps the row's
    ``derivation_version``."""

    ANALOG = "analog"
    EARN = "earn"
    OPEN = "open"


@dataclass(frozen=True)
class StimulusRow:
    """One row (§2.1). Identity: name, unit, site set, cadence and validity (range and quantum); the rest isn't."""

    name: str
    unit: str
    site_set: str
    cadence: Cadence
    valid_k: tuple[float, float]  # physical validity, kelvin, both ends inclusive
    quantum: float  # in ``unit``: a lane counts each value in quanta, ties to even (§5)
    receptors: Mapping[str, Pooling]
    tag: Tag
    reads: tuple[str, ...]  # the perceivable registered fields its model opens (§7.4)
    derivation_version: int = 1
    notes: tuple[str, ...] = field(default=(), compare=False)

    def __post_init__(self) -> None:
        if self.unit not in UNITS:
            raise TypeError(f"row {self.name}: unit {self.unit!r} is outside the unit vocabulary (sim_core.md §6)")
        if self.site_set not in SITE_SETS:
            raise TypeError(f"row {self.name}: no site set {self.site_set!r}")
        if not (self.quantum > 0 and self.valid_k[0] < self.valid_k[1]) or not self.receptors or not self.reads:
            raise TypeError(f"row {self.name}: a positive quantum, a valid range, a receptor and a read")
        object.__setattr__(self, "receptors", MappingProxyType(dict(self.receptors)))


TISSUE_TEMPERATURE = StimulusRow(
    name="tissue_temperature",
    unit="celsius",
    site_set="skin",
    cadence=Cadence.TICK,
    valid_k=(0.0, SKIN_TOP_K),
    quantum=0.2,  # O278 amendment 3: its half covers the skin node's worst lag error (O288 may move it)
    receptors={"thermo_skin": Pooling.AREA_MEAN, "noci_heat": Pooling.MAX},
    tag=Tag.ANALOG,  # one node per column, read at its mean depth: known gap tissue-temperature-reads-a-slow-skin-node
    reads=(SKIN,),
)
CORE_TEMPERATURE = StimulusRow(
    name="core_temperature",
    unit="celsius",
    site_set="body",
    cadence=Cadence.TICK,
    valid_k=(0.0, CORE_TOP_K),
    quantum=0.01,  # O278 amendment 3: its half covers the core node's worst lag error
    receptors={"thermo_core": Pooling.SINGLE},  # central thermoreceptors: one site, no pooling (O270)
    tag=Tag.ANALOG,  # one lumped node standing for an interior whose temperature varies by region (O270)
    reads=(field_name(Warmth.name, CORE),),  # warmth's core store, its sole producer, named by its module (§8.2)
)

ROWS: tuple[StimulusRow, ...] = (CORE_TEMPERATURE, TISSUE_TEMPERATURE)  # by name
_BY_NAME: Mapping[str, StimulusRow] = MappingProxyType({r.name: r for r in ROWS})


def row(name: str) -> StimulusRow:
    """The row named ``name``, or a KeyError."""
    return _BY_NAME[name]


def validate_bindings(table: BindingTable, archetype: Archetype) -> None:
    """Refuse ``table`` for a body of ``archetype``, ``bindings_invalid``, naming the first binding at fault (§3.2):
    a row v1 doesn't have, a site its row's site set lacks on this body, a receptor its row doesn't feed, or a
    single-site class over more than one site. A mean never spans depths: each v1 skin site is one column node."""
    for b in table.bindings:
        r = _BY_NAME.get(b.row)
        if r is None:
            _refuse(b.sensor, f"names no row {b.row}")
        if stray := [s for s in b.sites if s not in archetype.points[r.site_set]]:
            _refuse(b.sensor, f"names {stray}, outside {archetype.name}'s {r.site_set} sites")
        pooling = r.receptors.get(b.receptor)
        if pooling is None:
            _refuse(b.sensor, f"names receptor {b.receptor}, which row {r.name} doesn't feed ({sorted(r.receptors)})")
        if pooling is Pooling.SINGLE and len(b.sites) != 1:
            _refuse(b.sensor, f"pools {len(b.sites)} sites for {b.receptor}, a single-site class")


def _refuse(sensor: str, why: str) -> NoReturn:
    raise Refused(f"binding {sensor} {why}", code=RefusalCode.BINDINGS_INVALID)


# -- the binding table's document (§3.2): a join carries it inline in the intent log, so others hold it ---------------

_SITE = Schema((Field("id", Identity()),))  # a site as an archetype lists one (`body.spec`)
_BINDING = Schema(
    (
        Field("sensor", Identity()),
        Field("row", Identity()),
        Field("sites", ListOf(Nested(_SITE), MAX_BINDINGS)),
        Field("receptor", Identity()),
    )
)
BINDING_TABLE = Format(
    "binding table",
    BINDING_TABLE_VERSION,
    Schema((Field("bindings", ListOf(Nested(_BINDING), MAX_BINDINGS)),)),
    held_by_others=True,  # a join carries it inline (boundaries.md §6.2), read at the header's version as its body is
)


def read_binding_table(raw: object) -> BindingTable:
    """A binding table from its document, through ``BINDING_TABLE``, or a Refused naming what is wrong with it."""
    return binding_table_from_document(BINDING_TABLE.read(raw, "a binding table"))


def binding_table_from_document(doc: Mapping[str, object]) -> BindingTable:
    """The table from a document ``BINDING_TABLE`` has read."""
    entries: tuple[Mapping[str, object], ...] = doc["bindings"]  # type: ignore[assignment]  # ListOf's read
    return BindingTable(tuple(_binding(e) for e in entries))


def _binding(doc: Mapping[str, object]) -> Binding:
    sites: tuple[Mapping[str, str], ...] = doc["sites"]  # type: ignore[assignment]  # ListOf's read
    return Binding(doc["sensor"], doc["row"], tuple(s["id"] for s in sites), doc["receptor"])  # type: ignore[arg-type]


def bindings_digest(table: BindingTable) -> str:
    """The table's digest, which ``load`` and every `BoundFrame` carry (§3.2): its document in c14n-1."""
    return digest(binding_table_document(table))
