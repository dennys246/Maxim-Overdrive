"""The intent log's header (`docs/design/boundaries.md` §6.3, its owner; `sim_core.md` §14): its schema, the format
``INTENT_LOG`` whose version is the log's, its reader `Header`, and the world part and SEM slots a log of a simulation
records (`world_of`, `sem_of`). The log's lines and their reader are `simcore.host.intent_log`'s.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from types import MappingProxyType

from simcore.core.checks import RUN_SEED_LIMIT
from simcore.core.config import SimConfig
from simcore.core.converters import Digest, Flag, Opaque, WireName
from simcore.core.intents import VOCABULARIES, VOCABULARY
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Format, ListOf, Nested, Real, Schema, Whole
from simcore.core.simulation import Simulation
from simcore.core.stimuli.lane_names import NpcLaneName, lane_names
from simcore.core.stimuli.schema import STIMULUS_SCHEMA_VERSION
from simcore.core.stimuli.wire import BOUND_FRAME_VERSION, RECEIPT_VERSION
from simcore.core.tick_digest import SCHEME as TICK_SCHEME
from simcore.host.intent_log_v0 import from_v0
from simcore.host.intent_log_v1 import from_v1
from simcore.host.intent_log_v2 import from_v2
from simcore.protocol.messages import PROTOCOL

_INT = 2**31 - 1
TICK_MAX = 2**53 - 1
RUN_SEED_MAX = RUN_SEED_LIMIT - 1  # Whole's bound is inclusive: a run seed is below 2**53 (boundaries.md §6.3; O272)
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
        Field("unidata_version", WireName(), nullable=True),  # the Unicode tables NFC and identity keys rely on (v3)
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
# The stimulus producer a world is built with (`npc_lanes.md` §4): its name and the versions of what it computes.
PRODUCER = Schema(
    (Field("name", WireName()), Field("reduce_version", Whole(0, _INT)), Field("events_version", Whole(0, _INT)))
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
# A per-NPC lane standing when a restored segment opened (`npc_lanes.md` §2), as its join carried it.
STANDING = Schema((Field("name", NpcLaneName()), Field("key", Digest())))
SEM_SLOTS = Schema(
    (
        Field("stimulus_schema_version", Whole(0, _INT), nullable=True),
        Field("bound_frame_version", Whole(0, _INT), nullable=True),
        Field("receipt_version", Whole(0, _INT), nullable=True),
        Field("binding_vocabulary", Digest(), nullable=True),
        Field("rows", Digest(), nullable=True),  # rows by sorted name, with unit, site set and version
        Field("lanes", ListOf(Nested(LANE), MAX_LANES), nullable=True),  # each row lane's key, in name order
        Field("standing", ListOf(Nested(STANDING), MAX_LANES), nullable=True),  # v3: a restore's per-NPC lanes
        Field("id_maps", Digest(), nullable=True),
        Field("constants", Nested(_SEM_CONSTANTS), nullable=True),
    )
)
EMPTY_SEM: Mapping[str, None] = MappingProxyType({f.name: None for f in SEM_SLOTS.fields})
# The SEM formats' versions this world writes (boundaries.md §6.3; sem_stimuli.md §5). A header naming a later one
# is refused by name, as an unknown digest scheme is (W11, D-BIO-4; part 1's EX-5); an earlier one, a log written
# before a bump, reads, and a replay reports it, while the lane keys holding it refuse any bound lane (BF1; code
# review, Wire S-5: refusing every other value would orphan each log at a bump). Null is a log that predates them.
SEM_VERSIONS: Mapping[str, int] = MappingProxyType(
    {
        "stimulus_schema_version": STIMULUS_SCHEMA_VERSION,
        "bound_frame_version": BOUND_FRAME_VERSION,
        "receipt_version": RECEIPT_VERSION,
    }
)

# The header's world part: what a replay must be given exactly, or it is refused (a content mismatch). The rest,
# the SEM slots, the session part and the environment, a replay reports. The engine's build is the environment's
# engine_sha, not a world entry (step 6c review A4; owner, 2026-12-07).
WORLD_KEYS = (
    "scene", "dx_um", "config", "laws", "tick_digest", "registry", "content", "budget", "vocabulary", "protocol",
    "body_instance", "navigation", "producer",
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
        # v3 (O272): the stimulus producer, null for a world built without one (npc_lanes.md §4) and in a migrated log
        Field("producer", Nested(PRODUCER), nullable=True),
        Field("sem", Nested(SEM_SLOTS)),
        Field("root_id", Opaque(64)),  # the log's root id: every segment of one session shares it
        Field("run_seed", Whole(0, RUN_SEED_MAX), nullable=True),  # v3: every NPC stream's seed; null before v3
        Field("segment", Whole(0, _INT)),  # 0 from construction; each restore opens the next
        Field("first_tick", Whole(1, TICK_MAX)),
        Field("environment", Nested(ENVIRONMENT)),
    )
)
# Held by others (a bug report carries a log); it records the simulation's ticks, so it isn't content (O123).
INTENT_LOG = Format(
    "intent log", 3, HEADER, held_by_others=True, content=False, migrations={0: from_v0, 1: from_v1, 2: from_v2}
)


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


def _names(entries: object) -> tuple[str, ...]:
    """The names a lane slot lists, in its order: none when it is null."""
    listed: Sequence[Mapping[str, object]] = entries or ()  # type: ignore[assignment]  # a nullable ListOf
    return tuple(str(e["name"]) for e in listed)


def _check_standing(entries: Sequence[Mapping[str, object]] | None, what: str) -> None:
    """Refuse (``bad_shape``) standing lanes in any form but the writer's: null without one, else each standing body's
    two lanes, as its join opened them, each once and all in name order (`npc_lanes.md` §2), which need not keep a
    body's two together: ``npc1:events`` sorts after ``npc10:bound`` (code review, Wire B-2)."""
    names = _names(entries)
    bodies = {name.rpartition(":")[0] for name in names}
    if entries is not None and (not names or names != tuple(sorted(n for b in bodies for n in lane_names(b)))):
        message = f"{what}: standing lanes are null or each standing body's two, in name order"
        raise Refused(message, code=RefusalCode.BAD_SHAPE, field="sem.standing")


def _check_sem_versions(sem: Mapping[str, object], what: str) -> None:
    """Refuse (``bad_version``, naming the slot) a SEM format version later than this reader's; null predates it."""
    for name, known in SEM_VERSIONS.items():
        if sem[name] is not None and sem[name] > known:  # type: ignore[operator]  # Whole read it: an int
            message = f"{what}: sem.{name} {sem[name]}; this reader knows {known}"
            raise Refused(message, code=RefusalCode.BAD_VERSION, field=f"sem.{name}")


@dataclass(frozen=True)
class Forms:
    """A log's record-line forms: ``record_version``, every intent's (a vocabulary-0 log's record v0, then record v1
    until log v3 brought record v2, O272), and ``joins_carry_lanes``, whether its joins carry their per-NPC lanes
    (from v3, `npc_lanes.md` §2)."""

    record_version: int
    joins_carry_lanes: bool


@dataclass(frozen=True)
class Header:
    """A log's header, as ``INTENT_LOG`` reads it: build one with `Header.read` from a document."""

    doc: Mapping[str, object]
    written: int = 3  # the log version its line was written at: an older log's lines keep their own forms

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
        _check_sem_versions(sem, what)
        _check_lanes(sem["lanes"], what)
        _check_standing(sem["standing"], what)
        return cls(doc, raw["version"])  # type: ignore[index]  # INTENT_LOG read a mapping with a known version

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
        return _names(self.sem["lanes"])

    @property
    def standing(self) -> tuple[str, ...]:
        """The per-NPC lanes standing when a restored segment opened, by name (`npc_lanes.md` §2): none at segment 0."""
        return _names(self.sem["standing"])

    @property
    def forms(self) -> Forms:
        """The forms this log's record lines take, by the version it was written at (sim_core.md §14)."""
        return Forms(0 if self.vocabulary == 0 else 1 if self.written < 3 else 2, self.written >= 3)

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
    """The SEM slots of a log of ``simulation``: the SEM formats' versions it was written at (``SEM_VERSIONS``), its
    row lanes' keys and, restored, the per-NPC lanes standing in it, by name, null without any (O191); the rest null
    until their sources land."""
    lanes = [key.document() for key in simulation.lanes.rows]
    standing = [{"name": name, "key": key} for name, key in simulation.lanes.standing_npcs]
    return {**EMPTY_SEM, **SEM_VERSIONS, "lanes": lanes or None, "standing": standing or None}


def world_of(simulation: Simulation) -> dict[str, object]:
    """The world part (``WORLD_KEYS``) of a log of ``simulation``: its identity (`Simulation.identity`, which only a
    simulation built from its documents has) and the vocabulary and protocol this log is written in."""
    return {**simulation.identity, "vocabulary": VOCABULARY, "protocol": PROTOCOL}
