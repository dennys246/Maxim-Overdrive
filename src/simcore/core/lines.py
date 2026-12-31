"""The network lane's and the host's lifecycle lines (`boundaries.md` §6.2): `join` and `leave`, and the agent
lifecycle records `agent_ready` and `agent_failed` (`sem_stimuli.md` §4.5, `npcs_and_sem.md` §6.6).

A line has no ``seq`` and no ``apply_us``: it is keyed ``(apply_tick, kind_rank, 0, actor_id, 0)``, so two lines of
one kind for one actor in one tick have one key, and the log's strict key order refuses the second. ``actor_id`` is
stamped by the host at the door from its own counter (`simcore.host`), never read from a payload. A join carries its
body instance inline, read through the body-instance format at the header's version: the line carries no version of
its own, so there is one source of it (PR 1 review, Wire S4; O221 R2 lets this module read the format).

Lines are not intents: they stay out of the log's ``(actor_id, seq)`` set, and a line is never a ``cause``
(delta1_determinism DD-S1).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from types import MappingProxyType
from typing import ClassVar

from simcore.core.body.spec import BodyInstance
from simcore.core.checks import identity_key, known_keys, shown, whole_number
from simcore.core.converters import WireName
from simcore.core.digest import check_digest
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.stimuli.lane_names import lane_names
from simcore.core.stimuli.schema import read_binding_table
from simcore.core.stimuli.wire import BindingTable, binding_table_document

U32 = 2**32
TICKS = 2**53

# npcs_and_sem.md §6.6's closed reasons, in its order: a reason's number in the digest is its place from 1 (O221 R3)
# Append-only: a reason's place from 1 is digest member 5's number for it (O221 R3), so a reorder moves digests.
FAILURE_REASONS = ("hung", "crashed", "protocol", "build")


def _whole(value: object, what: str, lo: int, below: int) -> int:
    n = whole_number(value, what)
    if not lo <= n < below:
        raise Refused(f"{what} must be from {lo} to {below - 1}, got {n}", code=RefusalCode.OUT_OF_RANGE, field=what)
    return n


@dataclass(frozen=True)
class _Line:
    """What every line shares: its tick and the actor it is about, and the log's key with no ``apply_us`` or ``seq``."""

    kind: ClassVar[str]
    rank: ClassVar[int]
    apply_tick: int
    actor_id: int

    def __post_init__(self) -> None:
        object.__setattr__(self, "apply_tick", _whole(self.apply_tick, "apply_tick", 1, TICKS))
        object.__setattr__(self, "actor_id", _whole(self.actor_id, "actor_id", 1, U32))  # ids start at 1 (§6.2)

    @property
    def key(self) -> tuple[int, int, int, int, int]:
        return (self.apply_tick, self.rank, 0, self.actor_id, 0)

    def document(self) -> dict[str, object]:
        return {"kind": self.kind, "apply_tick": self.apply_tick, "actor_id": self.actor_id}


LaneEntry = tuple[str, str]  # a per-NPC lane's name and its key's digest (npc_lanes.md §2)


@dataclass(frozen=True)
class Join(_Line):
    """A body joins (bodies.md §6.2): its persistent ``body_key``, its archetype, the scene's spawn it enters at, its
    body instance, its binding table or null (O184; `sem_stimuli.md` §3.2, which stage 2 validates), and ``lanes``,
    its two per-NPC lanes' names and keys (`npc_lanes.md` §2). The writer stamps ``lanes`` from its world, as the host
    stamps ``actor_id``; they are None in a join read from a log before v3, which carries none and opens none (§2)."""

    kind: ClassVar[str] = "join"
    rank: ClassVar[int] = 0
    body_key: str
    archetype: str
    spawn: str
    instance: BodyInstance
    bindings: BindingTable | None = None
    lanes: tuple[LaneEntry, ...] | None = None

    def __post_init__(self) -> None:
        super().__post_init__()
        WireName().convert(self.body_key, "body_key")  # its lanes' names hold it, so stage 1 holds it (O297)
        for name, value in (("archetype", self.archetype), ("spawn", self.spawn)):
            identity_key(value, name)
        if type(self.instance) is not BodyInstance:
            raise TypeError(f"a join's instance is a BodyInstance, got {type(self.instance).__name__}")
        if self.bindings is not None and type(self.bindings) is not BindingTable:
            raise TypeError(f"a join's bindings are a BindingTable or None, got {type(self.bindings).__name__}")
        if self.lanes is not None:
            object.__setattr__(self, "lanes", _lanes(self.lanes, self.body_key))

    def stamped(self, lanes: tuple[LaneEntry, ...]) -> Join:
        """This join with its lanes, as its writer stamps them (`npc_lanes.md` §2)."""
        return replace(self, lanes=lanes)

    def document(self) -> dict[str, object]:
        instance = {
            "skin_lab": dict(zip("lab", self.instance.skin_lab, strict=True)),
            "clothing_lab": dict(zip("lab", self.instance.clothing_lab, strict=True)),
            "initial_stores": [
                {"need": need, "store": store, "value": value}
                for (need, store), value in self.instance.initial_stores.items()
            ],
        }
        return {
            **super().document(),
            "body_key": self.body_key,
            "archetype": self.archetype,
            "spawn": self.spawn,
            "instance": instance,
            "bindings": None if self.bindings is None else binding_table_document(self.bindings),
            **({} if self.lanes is None else {"lanes": [{"name": n, "key": k} for n, k in self.lanes]}),
        }


def _lanes(lanes: object, body_key: str) -> tuple[LaneEntry, ...]:
    """``lanes`` as a join holds them, or a Refused: exactly the body's two lanes in name order (``bad_shape``), its
    ``body_key`` a wire name (``bad_identity_key``, `npc_lanes.md` §2), each key a digest."""
    names = lane_names(body_key)
    entries = tuple(lanes) if isinstance(lanes, (tuple, list)) else ()
    if tuple(e[0] if isinstance(e, tuple) and len(e) == 2 else None for e in entries) != names:
        raise Refused(f"a join's lanes are {list(names)}, in that order", code=RefusalCode.BAD_SHAPE, field="lanes")
    return tuple((name, check_digest(key, f"lane {name}'s key")) for name, key in entries)


@dataclass(frozen=True)
class Leave(_Line):
    """A body leaves (bodies.md §6.2): it is freed and drops what it held at its feet."""

    kind: ClassVar[str] = "leave"
    rank: ClassVar[int] = 3


@dataclass(frozen=True)
class AgentReady(_Line):
    """The host's record that an actor's agent worker is ready, at its start and each restart (sem_stimuli.md §4.5).
    ``npc`` is the actor's ``body_key`` (npcs_and_sem.md §6.6; O201 R3)."""

    kind: ClassVar[str] = "agent_ready"
    rank: ClassVar[int] = 1
    npc: str

    def __post_init__(self) -> None:
        super().__post_init__()
        identity_key(self.npc, "npc")

    @property
    def reason_number(self) -> int:
        return 0

    def document(self) -> dict[str, object]:
        return {**super().document(), "npc": self.npc}


@dataclass(frozen=True)
class AgentFailed(_Line):
    """The host's record that an actor's agent failed, with one of npcs_and_sem.md §6.6's closed reasons."""

    kind: ClassVar[str] = "agent_failed"
    rank: ClassVar[int] = 2
    npc: str
    reason: str

    def __post_init__(self) -> None:
        super().__post_init__()
        identity_key(self.npc, "npc")
        if self.reason not in FAILURE_REASONS:
            raise Refused(f"unknown failure reason {shown(self.reason)}", code=RefusalCode.OUT_OF_RANGE, field="reason")

    @property
    def reason_number(self) -> int:
        """The reason's place in ``FAILURE_REASONS`` from 1, as digest member 5 carries it (O221 R3)."""
        return FAILURE_REASONS.index(self.reason) + 1

    def document(self) -> dict[str, object]:
        return {**super().document(), "npc": self.npc, "reason": self.reason}


Line = Join | Leave | AgentReady | AgentFailed
Lifecycle = AgentReady | AgentFailed
LINES: Mapping[str, type[Line]] = MappingProxyType({t.kind: t for t in (Join, Leave, AgentReady, AgentFailed)})
_KEYS: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {
        "join": ("kind", "apply_tick", "actor_id", "body_key", "archetype", "spawn", "instance", "bindings"),
        "leave": ("kind", "apply_tick", "actor_id"),
        "agent_ready": ("kind", "apply_tick", "actor_id", "npc"),
        "agent_failed": ("kind", "apply_tick", "actor_id", "npc", "reason"),
    }
)


def read_line(raw: object, what: str, *, body_instance_version: int | None, lanes: bool) -> Line:
    """A line's document as its typed line, or a Refused naming what is wrong. A join's instance is read at
    ``body_instance_version``, the header's, which the instance document itself never states (Wire S4); a header
    with none predates bodies, so a join in its log is refused. A join carries ``lanes`` exactly when ``lanes``, its
    log's version having them (v3; `npc_lanes.md` §2), and its binding table through the table's own format."""
    if not isinstance(raw, Mapping):
        raise Refused(f"{what} must be a mapping, got {shown(raw)}", code=RefusalCode.BAD_SHAPE)
    kind = raw.get("kind")
    if not isinstance(kind, str) or kind not in LINES:
        raise Refused(f"{what}: unknown line kind {shown(kind)}", code=RefusalCode.UNKNOWN_KIND, field="kind")
    keys = (*_KEYS[kind], "lanes") if kind == "join" and lanes else _KEYS[kind]
    doc = known_keys(raw, what, required=keys)
    fields = {k: v for k, v in doc.items() if k != "kind"}
    if kind == "join":
        fields.update(_join_fields(doc, what, laned=lanes))
        if body_instance_version is None:
            message = f"{what}: a join in a log whose header names no body-instance version"
            raise Refused(message, code=RefusalCode.BAD_VERSION, field="body_instance")
        instance = doc["instance"]
        if isinstance(instance, Mapping) and "version" in instance:
            message = f"{what}: a join's instance takes its version from the header, never its own"
            raise Refused(message, code=RefusalCode.UNKNOWN_FIELD, field="instance")
        versioned = {**instance, "version": body_instance_version} if isinstance(instance, Mapping) else instance
        fields["instance"] = BodyInstance.read(versioned, f"{what}.instance")
    return LINES[kind](**fields)  # type: ignore[arg-type]  # each type checks its own fields


def _join_fields(doc: Mapping[str, object], what: str, *, laned: bool) -> dict[str, object]:
    """A join's binding table, read through its format (null stays null; before v3, ``laned`` false, it is null, O184),
    and its lanes as ``(name, key)`` pairs."""
    fields: dict[str, object] = {}
    if not laned:
        _named_before_v3(doc["body_key"], what)
    if doc["bindings"] is not None and not laned:  # a v2 writer logged none (code review, Architecture NIT)
        message = f"{what}: a join's binding table is null in a log before v3 (O184)"
        raise Refused(message, code=RefusalCode.BAD_SHAPE, field="bindings")
    if doc["bindings"] is not None:
        fields["bindings"] = read_binding_table(doc["bindings"])
    if "lanes" in doc:
        raw = doc["lanes"]
        if not isinstance(raw, list):
            raise Refused(f"{what}: a join's lanes are a list, got {shown(raw)}", code=RefusalCode.BAD_SHAPE)
        entries = [known_keys(e, f"{what}.lanes", required=("name", "key")) for e in raw]
        fields["lanes"] = tuple((e["name"], e["key"]) for e in entries)
    return fields


def _named_before_v3(body_key: object, what: str) -> None:
    """Refuse (``bad_identity_key``) a join from a log before v3 whose ``body_key`` no lane can name, saying so: this
    engine opens its lanes on replay, so it is refused by name, never replayed into a rollback (O297)."""
    try:
        WireName().convert(body_key, "body_key")
    except Refused as refused:
        message = f"{what}: a join in a log before v3 whose body_key no lane can name ({refused})"
        raise Refused(message, code=RefusalCode.BAD_IDENTITY_KEY, field="body_key") from None
