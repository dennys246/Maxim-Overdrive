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
from dataclasses import dataclass
from types import MappingProxyType
from typing import ClassVar

from simcore.core.body.spec import BodyInstance
from simcore.core.checks import identity_key, known_keys, shown, whole_number
from simcore.core.refusals import RefusalCode, Refused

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


@dataclass(frozen=True)
class Join(_Line):
    """A body joins (bodies.md §6.2): its persistent ``body_key``, its archetype, the scene's spawn it enters at, its
    body instance and its binding table, which is null until ``phase1/agents`` (O184)."""

    kind: ClassVar[str] = "join"
    rank: ClassVar[int] = 0
    body_key: str
    archetype: str
    spawn: str
    instance: BodyInstance
    bindings: None = None

    def __post_init__(self) -> None:
        super().__post_init__()
        for name, value in (("body_key", self.body_key), ("archetype", self.archetype), ("spawn", self.spawn)):
            identity_key(value, name)
        if type(self.instance) is not BodyInstance:
            raise TypeError(f"a join's instance is a BodyInstance, got {type(self.instance).__name__}")
        if self.bindings is not None:
            raise Refused(
                "a join's binding table is null until phase1/agents (O184)",
                code=RefusalCode.BAD_SHAPE,
                field="bindings",
            )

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
            "bindings": None,
        }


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


def read_line(raw: object, what: str, *, body_instance_version: int | None) -> Line:
    """A line's document as its typed line, or a Refused naming what is wrong. A join's instance is read at
    ``body_instance_version``, the header's, which the instance document itself never states (Wire S4); a header
    with none predates bodies, so a join in its log is refused."""
    if not isinstance(raw, Mapping):
        raise Refused(f"{what} must be a mapping, got {shown(raw)}", code=RefusalCode.BAD_SHAPE)
    kind = raw.get("kind")
    if not isinstance(kind, str) or kind not in LINES:
        raise Refused(f"{what}: unknown line kind {shown(kind)}", code=RefusalCode.UNKNOWN_KIND, field="kind")
    doc = known_keys(raw, what, required=_KEYS[kind])
    fields = {k: v for k, v in doc.items() if k != "kind"}
    if kind == "join":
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
