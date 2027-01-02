"""The intent log's header (`docs/design/boundaries.md` §6.3, its owner; `sim_core.md` §14): its schema, the format
``INTENT_LOG`` whose version is the log's, its reader `Header`, and the world part and SEM slots a log of a simulation
records (`world_of`, `sem_of`). The log's lines and their reader are `simcore.host.intent_log`'s.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.config import SimConfig
from simcore.core.converters import Digest, Flag, Opaque, WireName
from simcore.core.intents import VOCABULARIES, VOCABULARY
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Format, ListOf, Nested, Real, Schema, Whole
from simcore.core.simulation import Simulation
from simcore.core.tick_digest import SCHEME as TICK_SCHEME
from simcore.host.intent_log_v0 import from_v0
from simcore.host.intent_log_v1 import from_v1
from simcore.protocol.messages import PROTOCOL

_INT = 2**31 - 1
TICK_MAX = 2**53 - 1
# The schemes a header may name. Each older one predates a member: raw-1 the bodies, raw-2 the debris, raw-3 the fuel
# store (member 10). A log under one reads, and replay refuses its world (``tick_digest`` among the differences).
SCHEMES = ("sha256/raw-1", "sha256/raw-2", "sha256/raw-3", TICK_SCHEME)

# -- the header (boundaries.md §6.3, as O123 rules it for v0) ------------------------------------------------------

ENTRY = Schema((Field("name", WireName()), Field("version", Whole(0, _INT)), Field("digest", Digest())))
_CONFIG = Schema(
    (
        Field("tick_us", Whole(1, TICK_MAX)),
        Field("physics_every", Whole(1, _INT)),
        Field("substep_refine", Whole(1, _INT)),
    )
)
_LAW = Schema(
    (
        Field("name", WireName()),
        Field("version", Whole(0, _INT)),
        Field("cadence", WireName()),  # compared with the simulation's identity, which names only real cadences
    )
)
# What the replay's machine is: a mismatch downgrades the replay and says so, never refuses (§6.3). None is unknown.
ENVIRONMENT = Schema(
    (
        Field("python", WireName()),
        Field("numpy", WireName()),
        Field("scipy", WireName()),
        Field("machine", WireName()),
        Field("os", WireName()),  # the OS and its maths libraries' release: Accelerate's on macOS, glibc's on Linux
        Field("cpu_features", Digest()),  # the sorted CPU features numpy dispatches on, as one digest
        Field("blas", WireName()),
        Field("blas_threads", Whole(1, 4096), nullable=True),
        Field("hash_seed", WireName(), nullable=True),
        Field("engine_sha", WireName(), nullable=True),
        Field("dirty", Flag(), nullable=True),
    )
)
# boundaries.md §6.3's SEM stimulus slots. They are their own part, carried and reported, never in the world part:
# sem_stimuli.md §5 compares them lane by lane, so adding a row isn't a mismatch (step 6c review BF1; owner,
# 2026-12-07). v1 fills `lanes` from the world's rows, null without any (O191); the rest stay null until the agent line.
_SEM_CONSTANTS = Schema(
    (
        Field("k_tolerance", Real(lo=0.0)),
        Field("k_omega_error", Real(lo=0.0)),
        Field("event_byte_budget", Whole(1, _INT)),
        Field("max_cognition_divisor", Whole(1, _INT)),
        Field("max_emitters", Whole(1, _INT)),
        Field("refresh_and_clustering", Digest()),
        Field("cutoff_floors", Digest()),
    )
)
MAX_LANES = 1024  # a header's lane entries; the writer refuses a header line past MAX_LINE_BYTES (`recorder.header_of`)
_PRODUCER = Schema((Field("law", WireName()), Field("version", Whole(0, _INT))))
LANE = Schema(
    (
        Field("name", WireName()),
        Field("derivation_version", Whole(0, _INT)),
        Field("producers", ListOf(Nested(_PRODUCER), 64)),  # sorted (law, version) pairs: the closure upstream
    )
)
SEM_SLOTS = Schema(
    (
        Field("stimulus_schema_version", Whole(0, _INT), nullable=True),
        Field("bound_frame_version", Whole(0, _INT), nullable=True),
        Field("receipt_version", Whole(0, _INT), nullable=True),
        Field("binding_vocabulary", Digest(), nullable=True),
        Field("rows", Digest(), nullable=True),  # rows by sorted name, with unit, site set and version
        Field("lanes", ListOf(Nested(LANE), MAX_LANES), nullable=True),  # each row lane's key, in name order
        Field("id_maps", Digest(), nullable=True),
        Field("constants", Nested(_SEM_CONSTANTS), nullable=True),
    )
)
EMPTY_SEM: Mapping[str, None] = MappingProxyType({f.name: None for f in SEM_SLOTS.fields})

# The header's world part: what a replay must be given exactly, or it is refused (a content mismatch). The rest,
# the SEM slots, the session part and the environment, a replay reports. The engine's build is the environment's
# engine_sha, not a world entry (step 6c review A4; owner, 2026-12-07).
WORLD_KEYS = (
    "scene", "dx_um", "config", "laws", "tick_digest", "registry", "content", "budget", "vocabulary", "protocol",
    "body_instance", "navigation",
)  # fmt: skip
# The environment entries that change a run's bits: a replay promises equal digests only where all of them match.
BIT_ENTRIES = ("machine", "os", "numpy", "scipy", "blas", "cpu_features")
HEADER = Schema(
    (
        Field("scene", Nested(ENTRY)),
        Field("dx_um", Whole(1, _INT)),  # the grid spacing in whole micrometres
        Field("config", Nested(_CONFIG)),
        Field("laws", ListOf(Nested(_LAW), 64)),  # the law tuple, in order
        Field("tick_digest", WireName()),  # the per-tick digest's scheme
        Field("registry", Digest()),  # the field registry
        Field("content", ListOf(Nested(ENTRY), 64)),  # each data file by logical name, and the recipe set as one
        Field("budget", Digest()),  # the imagination budget
        Field("vocabulary", Whole(0, _INT)),
        Field("protocol", Whole(0, _INT)),
        # v2 (5b): the body-instance format's version, which a join's inline instance is read at (§6.2, Wire S4), and
        # the navigation constants' digest; null in a log migrated from v1, which predates bodies
        Field("body_instance", Whole(0, _INT), nullable=True),
        Field("navigation", Digest(), nullable=True),
        Field("sem", Nested(SEM_SLOTS)),
        Field("root_id", Opaque(64)),  # the log's root id: every segment of one session shares it
        Field("segment", Whole(0, _INT)),  # 0 from construction; each restore opens the next
        Field("first_tick", Whole(1, TICK_MAX)),
        Field("environment", Nested(ENVIRONMENT)),
    )
)
# Held by others (a bug report carries a log); it records the simulation's ticks, so it isn't content (O123).
INTENT_LOG = Format("intent log", 2, HEADER, held_by_others=True, content=False, migrations={0: from_v0, 1: from_v1})


def _check_lanes(entries: Sequence[Mapping[str, object]] | None, what: str) -> None:
    """Refuse (``bad_shape``) a header's lanes in any form but the writer's: null without a lane, else every lane once,
    in name order, each lane's producers once each, in (law, version) order. Replay pairs lanes by name and compares
    their keys as listed, so a second spelling of either would hide a lane from it or change a key no writer changed."""
    if entries is None:
        return
    names = [str(e["name"]) for e in entries]
    if not names or names != sorted(set(names)):
        message = f"{what}: lanes are null or listed once each, in name order"
        raise Refused(message, code=RefusalCode.BAD_SHAPE, field="sem.lanes")
    for entry in entries:
        pairs = [(str(p["law"]), int(p["version"])) for p in entry["producers"]]  # type: ignore[attr-defined]
        if pairs != sorted(set(pairs)):
            message = f"{what}: lane {entry['name']}'s producers are listed once each, in (law, version) order"
            raise Refused(message, code=RefusalCode.BAD_SHAPE, field="sem.lanes")


@dataclass(frozen=True)
class Header:
    """A log's header, as ``INTENT_LOG`` reads it: build one with `Header.read` from a document."""

    doc: Mapping[str, object]

    @classmethod
    def read(cls, raw: object, what: str = "the intent log's header") -> Header:
        """``raw`` held to ``INTENT_LOG``, with the versions this reader knows checked by name: an unknown digest
        scheme, record vocabulary or protocol is ``bad_version``, as an unknown format version is. A known older one
        is read, so an older log is read whole, and its replay is refused by its world part (``WORLD_KEYS``): a
        vocabulary-0 log names ``vocabulary`` there (bodies.md §6.1)."""
        doc = INTENT_LOG.read(raw, what)
        for name, known in (("tick_digest", SCHEMES), ("vocabulary", tuple(VOCABULARIES)), ("protocol", (PROTOCOL,))):
            if doc[name] not in known:
                message = f"{what}: {name} {doc[name]}; this reader knows {', '.join(str(k) for k in known)}"
                raise Refused(message, code=RefusalCode.BAD_VERSION, field=name)
        sem: Mapping[str, Sequence[Mapping[str, object]] | None] = doc["sem"]  # type: ignore[assignment]  # a Nested
        _check_lanes(sem["lanes"], what)
        return cls(doc)

    def document(self) -> dict[str, object]:
        """The header line's document, its version included."""
        return {**self.doc, "version": INTENT_LOG.version}

    @property
    def world(self) -> Mapping[str, object]:
        """The part a replay's inputs must match exactly (``WORLD_KEYS``)."""
        return MappingProxyType({k: self.doc[k] for k in WORLD_KEYS})

    @property
    def environment(self) -> Mapping[str, object]:
        return self.doc["environment"]  # type: ignore[return-value]  # the schema's Nested

    @property
    def sem(self) -> Mapping[str, object]:
        return self.doc["sem"]  # type: ignore[return-value]  # the schema's Nested

    @property
    def lanes(self) -> tuple[str, ...]:
        """The names of the row lanes the header lists, in its order: none when its ``lanes`` slot is null."""
        entries: tuple[Mapping[str, object], ...] = self.sem["lanes"] or ()  # type: ignore[assignment]  # a ListOf
        return tuple(str(e["name"]) for e in entries)

    @property
    def vocabulary(self) -> int:
        return self.doc["vocabulary"]  # type: ignore[return-value]  # a Whole

    @property
    def body_instance(self) -> int | None:
        """The body-instance format's version a join's instance is read at; None in a log that predates bodies."""
        return self.doc["body_instance"]  # type: ignore[return-value]  # a nullable Whole

    @property
    def first_tick(self) -> int:
        return self.doc["first_tick"]  # type: ignore[return-value]  # a Whole

    @property
    def config(self) -> SimConfig:
        values: Mapping[str, int] = self.doc["config"]  # type: ignore[assignment]  # the schema's Nested of Wholes
        return SimConfig(**values)


def sem_of(simulation: Simulation) -> dict[str, object]:
    """The SEM slots of a log of ``simulation``: its row lanes' keys, null without any; the rest null (O191)."""
    lanes = [key.document() for key in simulation.lanes]
    return {**EMPTY_SEM, "lanes": lanes or None}


def world_of(simulation: Simulation) -> dict[str, object]:
    """The world part (``WORLD_KEYS``) of a log of ``simulation``: its identity (`Simulation.identity`, which only a
    simulation built from its documents has) and the vocabulary and protocol this log is written in."""
    return {**simulation.identity, "vocabulary": VOCABULARY, "protocol": PROTOCOL}
