"""The agent line's data (``data/agents/``; checklists "Formats and data", ST-S5, TB-S6): a worker's hard limits, the
home and continuation-body budgets, and the per-NPC stream names. The types and their formats;
``simcore.adapters.agent_files`` reads the files.

Every value says where it came from (TB-S6, option (b)): ``verified``, ``to_verify`` or ``engineering``. A shipped
file holds no ``to_verify`` (``tests/test_agents_worker_data.py``): the tag is the whole mechanism that keeps an
unread number out of play, since the calibration ledger is out of the plan (S-S8). Units are in the field names
(``_bytes``): the one unit vocabulary (``fields.UNITS``) has no byte, and these are not physics.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from types import MappingProxyType

from simcore.core.checks import identity_key
from simcore.core.converters import Choice
from simcore.core.fuel_fields import Citation
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Format, Identity, MapOf, Nested, Schema, Whole

TAGS = ("verified", "to_verify", "engineering")
UNVERIFIED = "to_verify"
PROVENANCE = Schema((Field("tag", Choice(TAGS)), Field("source", Citation())))

_GIB = 2**30
# A worker's hard limits (agent_channel.md §3): soft equal to hard, set before Maxim is imported. The bounds are
# the formats' sanity range, not the values: those are the files'.
RUN_SEED_LIMIT = 2**53  # boundaries.md §6.3: a run seed is a whole number below 2**53 (the streams' and workers')
WORKER_LIMITS = Format(
    "agent worker limits",
    1,
    Schema((
        Field("open_files", Whole(64, 65536), provenance=PROVENANCE),
        Field("file_size_bytes", Whole(2**20, 1024 * _GIB), provenance=PROVENANCE),
        Field("address_space_bytes", Whole(256 * 2**20, 1024 * _GIB), provenance=PROVENANCE),
    )),
)  # fmt: skip
# The two byte budgets of npcs_and_sem.md §4.7 this part needs (ATR-S10); the rest of that file's caps arrive with the
# parts that read them, each a version bump.
THOUGHT_BUDGET = Format(
    "agent thought budget",
    1,
    Schema((
        Field("agent_home_bytes", Whole(2**20, 1024 * _GIB), provenance=PROVENANCE),
        Field("continuation_body_bytes", Whole(1024, _GIB), provenance=PROVENANCE),
    )),
)  # fmt: skip
STREAM_KEY_MAX = 2**63 - 1  # a SeedSequence spawn key word: a whole number that fits in 64 bits
_STREAM = Schema((Field("key", Whole(0, STREAM_KEY_MAX), provenance=PROVENANCE),))
MAX_STREAMS = 256
# Overdrive's per-NPC streams by name (npcs_and_sem.md §3.4): each name's fixed integer, never hash(), so renaming
# nothing and adding a stream leaves every other stream's draws as they were. A name holds no ``:`` (step 3b).
AGENT_STREAMS = Format("agent streams", 1, Schema((Field("streams", MapOf(Identity(), Nested(_STREAM), MAX_STREAMS)),)))


def _tags(doc: Mapping[str, object]) -> Mapping[str, str]:
    """Each cited field's provenance tag, by field name, from a document its format has read."""
    provenance: Mapping[str, Mapping[str, str]] = doc["provenance"]  # type: ignore[assignment]  # PROVENANCE's read
    return MappingProxyType({name: record["tag"] for name, record in provenance.items()})


@dataclass(frozen=True)
class WorkerLimits:
    """A worker's hard resource limits (``data/agents/worker.yaml``; agent_channel.md §3). ``address_space_bytes``
    is set only where the OS allows it (``known_gaps/real-npcs-run-on-macos-and-linux-only.md``)."""

    open_files: int
    file_size_bytes: int
    address_space_bytes: int
    tags: Mapping[str, str] = field(default_factory=lambda: MappingProxyType({}), compare=False)

    def __post_init__(self) -> None:
        values = {
            "open_files": self.open_files,
            "file_size_bytes": self.file_size_bytes,
            "address_space_bytes": self.address_space_bytes,
        }
        WORKER_LIMITS.schema.check({**values, "provenance": _all_engineering(values)}, "worker limit")

    @classmethod
    def from_document(cls, doc: Mapping[str, object]) -> WorkerLimits:
        """The limits from a document ``WORKER_LIMITS`` has read."""
        return cls(doc["open_files"], doc["file_size_bytes"], doc["address_space_bytes"], _tags(doc))  # type: ignore[arg-type]


@dataclass(frozen=True)
class ThoughtBudget:
    """The byte budgets a worker's home and a continuation body are held to (``data/agents/thought_budget.yaml``;
    npcs_and_sem.md §4.7, ATR-S10)."""

    agent_home_bytes: int
    continuation_body_bytes: int
    tags: Mapping[str, str] = field(default_factory=lambda: MappingProxyType({}), compare=False)

    def __post_init__(self) -> None:
        values = {"agent_home_bytes": self.agent_home_bytes, "continuation_body_bytes": self.continuation_body_bytes}
        THOUGHT_BUDGET.schema.check({**values, "provenance": _all_engineering(values)}, "thought budget")
        if self.continuation_body_bytes > self.agent_home_bytes:
            raise Refused(
                f"a continuation body ({self.continuation_body_bytes} bytes) must fit in the agent home "
                f"({self.agent_home_bytes} bytes)",
                code=RefusalCode.OUT_OF_RANGE,
            )

    @classmethod
    def from_document(cls, doc: Mapping[str, object]) -> ThoughtBudget:
        """The budget from a document ``THOUGHT_BUDGET`` has read."""
        return cls(doc["agent_home_bytes"], doc["continuation_body_bytes"], _tags(doc))  # type: ignore[arg-type]


@dataclass(frozen=True)
class StreamKeys:
    """Overdrive's per-NPC stream names and their fixed keys (``data/agents/streams.yaml``; npcs_and_sem.md §3.4).
    Two names never share a key, or two streams would draw the same numbers."""

    keys: Mapping[str, int]
    tags: Mapping[str, str] = field(default_factory=lambda: MappingProxyType({}), compare=False)

    def __post_init__(self) -> None:
        keys = {identity_key(n, "a stream name"): _stream_key(k, n) for n, k in self.keys.items()}
        seen: dict[object, str] = {}
        for name in sorted(keys):
            if (other := seen.setdefault(keys[name], name)) != name:
                raise Refused(f"streams {other} and {name} share key {keys[name]}", code=RefusalCode.DUPLICATE_ID)
        object.__setattr__(self, "keys", MappingProxyType(keys))

    def key(self, stream: str) -> int:
        """``stream``'s fixed key, or a Refused naming a stream the file doesn't list."""
        if type(stream) is not str or stream not in self.keys:
            raise Refused(f"no stream named {identity_key(stream, 'a stream name')}", code=RefusalCode.UNKNOWN_KIND)
        return self.keys[stream]

    @classmethod
    def from_document(cls, doc: Mapping[str, object]) -> StreamKeys:
        """The keys from a document ``AGENT_STREAMS`` has read."""
        streams: Mapping[str, Mapping[str, object]] = doc["streams"]  # type: ignore[assignment]  # a MapOf read
        keys = {name: entry["key"] for name, entry in streams.items()}
        tags = {name: _tags(entry)["key"] for name, entry in streams.items()}
        return cls(keys, MappingProxyType(tags))  # type: ignore[arg-type]  # Whole's read: an int


@dataclass(frozen=True)
class AgentData:
    """``data/agents/`` as one value, with the rules across its files: a worker's file-size limit stands above its
    home budget (agent_channel.md §3), so the budget, once enforced (ATR-S10; part 2 ships its values only), refuses an
    over-budget write before the limit does."""

    limits: WorkerLimits
    budget: ThoughtBudget
    streams: StreamKeys

    def __post_init__(self) -> None:
        if self.limits.file_size_bytes <= self.budget.agent_home_bytes:
            raise Refused(
                f"the worker's file-size limit ({self.limits.file_size_bytes} bytes) must stand above its home budget "
                f"({self.budget.agent_home_bytes} bytes)",
                code=RefusalCode.OUT_OF_RANGE,
            )

    def unverified(self) -> tuple[str, ...]:
        """Every value tagged ``to_verify``, as ``file.field`` (TB-S6): a shipped file has none."""
        groups = {"worker": self.limits.tags, "thought_budget": self.budget.tags, "streams": self.streams.tags}
        return tuple(sorted(f"{g}.{n}" for g, tags in groups.items() for n, tag in tags.items() if tag == UNVERIFIED))


def _all_engineering(values: Mapping[str, object]) -> Mapping[str, object]:
    """A provenance record for a hand-built value's check: its fields are read by the same rules, its tags apart."""
    return {n: {"tag": "engineering", "source": "a hand-built value"} for n in values}


def _stream_key(key: object, name: str) -> int:
    """A hand-built stream key held to the file's rule (a whole number in a 64-bit spawn-key word)."""
    read: int = _STREAM.check({"key": key, "provenance": _all_engineering({"key": key})}, f"stream {name}")["key"]  # type: ignore[assignment]
    return read
