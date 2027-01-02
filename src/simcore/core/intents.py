"""The action vocabulary: typed actions, stage-1 parsing and the log record (boundaries §2.2 ``intents``, §5.3, §6.2).

Stage 1 is typed parsing with no world: shape, finiteness and ceilings, so it can run wherever input arrives (an NPC's
tool call through the SEM membrane today, a client's intent at the protocol layer later). Stage 2, the world check at
apply (the region exists, the point is on it, something is burning), is the applier's (``simcore.core.applier``).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass
from types import MappingProxyType
from typing import Any, ClassVar

from simcore.core import acts
from simcore.core.acts import ActionRefused
from simcore.core.checks import MAX_PID_BYTES, finite_real, finite_vector, identity_key, known_keys, shown, whole_number
from simcore.core.imagination import Imagine
from simcore.core.limits import ActionLimits
from simcore.core.lines import LINES, Line, read_line
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.scene import primitives_from_data

# Keys a caller adds to a call itself, which parsing passes over: Maxim's orchestrator-actor tool passes
# target=<Entity> (what the actor acts ON). The membrane judges it (simcore.adapters.sem.bridge); parsing only lets it
# through, so it is never mistaken for an unknown parameter.
CALL_KEYS = frozenset({"target"})


def _within(name: str, value: float, lo: float, hi: float) -> None:
    if not lo <= value <= hi:
        message = f"{name} must be between {lo:g} and {hi:g}, got {value:g}"
        raise ActionRefused(message, code=RefusalCode.OUT_OF_RANGE, field=name)


def _typed(action: object, values: Mapping[str, object]) -> None:
    """A hand-built action's numbers become finite floats, or the action is refused: it never reaches the physics."""
    for name, value in values.items():
        try:
            object.__setattr__(action, name, finite_real(value, name))
        except ValueError:
            message = f"{name} must be a finite number, got {shown(value)}"
            raise ActionRefused(message, code=RefusalCode.NOT_FINITE, field=name) from None


@dataclass(frozen=True)
class Strike:
    edits_cells: ClassVar[bool] = True  # a strike's load resolves in its record's tick: the tick's window copies cells
    energy_j: float
    sigma_m: float
    point_m: tuple[float, float, float] | None  # None: the region's centroid, found when the action applies

    def __post_init__(self) -> None:
        _typed(self, {"energy_j": self.energy_j, "sigma_m": self.sigma_m})
        if self.point_m is not None:
            try:
                x, y, z = finite_vector(self.point_m, 3, "point_m")
            except Refused as exc:  # its own code: a NaN is not_finite here as in every reader, a pair is bad_shape
                message = f"point_m must be 3 finite numbers, got {shown(self.point_m)}"
                raise ActionRefused(message, code=exc.code, field="point_m") from None
            object.__setattr__(self, "point_m", (x, y, z))

    def check(self, limits: ActionLimits, *, tick_us: int) -> None:
        _within("energy_j", self.energy_j, 0.0, limits.max_energy_j)
        _within("sigma_m", self.sigma_m, limits.min_sigma_m, limits.max_sigma_m)


# TEMPORARY(phase1/torch-pilot): vocabulary v0's region-aimed `ignite` and `douse` stay for in-process submit-and-step
# hosts only (the spikes; O221 R4): the simulation applies them, but the log's reader and recorder admit them only at
# vocabulary 0, so no v1 log carries one. 6.1b removes sphere sources, and these two with them.
# v0 `ignite`'s radius bounds, frozen with the vocabulary (O224 R4): actions.yaml v1's, before v2 kept only kindle's.
V0_IGNITE_RADIUS_M = (0.3, 3.0)


@dataclass(frozen=True)
class Ignite:
    edits_cells: ClassVar[bool] = False  # a fire changes no cell until the next physics step
    power_w: float
    radius_m: float

    def __post_init__(self) -> None:
        _typed(self, {"power_w": self.power_w, "radius_m": self.radius_m})

    def check(self, limits: ActionLimits, *, tick_us: int) -> None:
        _within("power_w", self.power_w, 0.0, limits.max_power_w)
        _within("radius_m", self.radius_m, *V0_IGNITE_RADIUS_M)


@dataclass(frozen=True)
class Extinguish:
    """Vocabulary v0's region-aimed `douse` (O221 R4's marker above)."""

    edits_cells: ClassVar[bool] = False

    def check(self, limits: ActionLimits, *, tick_us: int) -> None:
        pass


# `Imagine` is stage 1's typed spec (``simcore.core.imagination.parse``): imagined geometry has its own gate, budget
# and refusal type, so it lives beside the validator it shares with stage 2. v1's body and held acts are `acts`'.
V1Act = acts.BodyAct | acts.HeldAct
Action = Strike | Imagine | Ignite | Extinguish | V1Act

# The affordances an NPC's tool can call through the SEM membrane today: v1's other kinds reach NPCs through
# `phase1/agents`, and `ignite` and `extinguish` left the bridge with vocabulary v1 (bodies.md §6.1).
AFFORDANCE_OF: Mapping[type, str] = MappingProxyType({Strike: "strike"})

_ALLOWED_PARAMS: Mapping[str, frozenset[str]] = MappingProxyType(
    {"strike": frozenset({"energy_j", "sigma_m", "point_m"})}
    | {kind: frozenset(params) for kind, params in acts.PARAMS.values()}
)
_ACT_OF: Mapping[str, type[V1Act]] = MappingProxyType({kind: t for t, (kind, _) in acts.PARAMS.items()})


def _real(params: Mapping[str, Any], name: str, default: float | None = None) -> float:
    if name not in params or params[name] is None:
        if default is None:
            raise ActionRefused(f"{name} is required", code=RefusalCode.MISSING_FIELD, field=name)
        return default
    try:
        return finite_real(params[name], name)
    except ValueError:  # reported, with the parameter's name, as the refusal
        message = f"{name} must be a finite number, got {shown(params[name])}"
        raise ActionRefused(message, code=RefusalCode.NOT_FINITE, field=name) from None


def _v1_act(kind: str, params: Mapping[str, Any]) -> V1Act:
    """A v1 act built by its own typed constructor from ``params``, which must name every parameter its kind takes."""
    names = acts.PARAMS[_ACT_OF[kind]][1]
    missing = [n for n in names if n not in params]
    if missing:
        raise ActionRefused(f"{missing[0]} is required", code=RefusalCode.MISSING_FIELD, field=missing[0])
    return _ACT_OF[kind](**{n: params[n] for n in names})


def parse_action(affordance: object, params: object, limits: ActionLimits, *, tick_us: int) -> Action:
    """Untrusted (affordance, params) as a typed action inside ``limits``, or ActionRefused saying why.

    ``params`` is JSON-shaped: a mapping of names to numbers, lists or None, as an LLM's tool call or a client's
    intent gives it. Numbers must be real numbers; numeric strings such as "1000" are refused, deliberately, so a
    value is never guessed. It reads nothing from the world, so it can run wherever input arrives, before the
    world-dependent checks in ``simcore.core.applier``. ``tick_us`` is the world's tick, which a ceiling in seconds
    is judged against for an act that counts ticks (`kindle`).
    """
    if not isinstance(params, Mapping):
        raise ActionRefused("params must be a mapping of names to values", code=RefusalCode.BAD_SHAPE)
    allowed = _ALLOWED_PARAMS.get(affordance) if isinstance(affordance, str) else None
    if allowed is None:
        raise ActionRefused(f"unknown affordance {shown(affordance)}", code=RefusalCode.UNKNOWN_KIND)
    unknown = sorted(shown(k) for k in params if k not in allowed and k not in CALL_KEYS)
    if unknown:
        message = f"unknown parameter(s) for {affordance}: {', '.join(unknown[:8])}"
        raise ActionRefused(message, code=RefusalCode.UNKNOWN_FIELD)
    action: Action
    if affordance == "strike":
        action = Strike(
            _real(params, "energy_j"), _real(params, "sigma_m", limits.default_sigma_m), params.get("point_m")
        )
    else:
        action = _v1_act(str(affordance), params)
    action.check(limits, tick_us=tick_us)
    return action


# -- the log record (boundaries.md §6.2, the record's and the ordering key's owner) ------------------------------------

# A record's kind for each typed action. v0's region-aimed `douse` and v1's held `douse` share the word; which one a
# log line holds is its vocabulary's (`VOCABULARIES`).
RECORD_KIND_OF: Mapping[type, str] = MappingProxyType(
    {Ignite: "ignite", Strike: "strike", Extinguish: "douse", Imagine: "imagine"}
    | {t: kind for t, (kind, _) in acts.PARAMS.items()}
)

# kind_rank, closed: boundaries.md §6.2 owns the values. Lines rank before intents (`lines`), moves, posture and gaze
# at 20, every other act at 30, and `ignite` (vocabulary v0 only) at 30. Host commands rank after every world action
# (§6.2, 40); none has a record kind yet (O123): `advance` is the log's tick lines, and save, load and the admin edit
# have no payload type.
KIND_RANK: Mapping[str, int] = MappingProxyType(
    {line.kind: line.rank for line in LINES.values()}
    | {"move": 20, "move_to": 20, "posture": 20, "gaze": 20}
    | dict.fromkeys(("kindle", "strike", "douse", "imagine", "grab", "drop", "regulate", "ignite"), 30)
)
HOST_COMMAND_RANK = 40

# The record kinds each action vocabulary has (tile_and_client.md §3.2; bodies.md §6.1). A log reader admits a kind
# only in a vocabulary that has it (owner sections D1), apart from the rank table above.
VOCABULARIES: Mapping[int, frozenset[str]] = MappingProxyType(
    {
        0: frozenset({"ignite", "strike", "douse", "imagine"}),
        1: frozenset({*LINES, *(kind for kind, _ in acts.PARAMS.values()), "strike", "imagine"}),
    }
)
VOCABULARY = 1  # the vocabulary this engine writes

# A record's schema_version (boundaries.md §6.2): v1 lets a point-aimed kind's target be null; v2 lets an agent's
# intent carry its Maxim invocation pid (`invocation`), held to the pid's grammar (agent_channel.md §9; O272).
RECORD_VERSION = 2
_RECORD_VERSIONS = (0, 1, 2)  # what a log may hold: each log's lines are read as written, at their own version
_HEX = frozenset("0123456789abcdef")
_U32 = 2**32
_TICKS = 2**53  # ticks and microseconds stay below 2**53, the wire and the log's integer limit (strict_json)


def _bounded(value: object, what: str, below: int, *, minimum: int = 0) -> int:
    n = whole_number(value, what)
    if not minimum <= n < below:
        raise Refused(f"{what} must be from {minimum} to {below - 1}, got {n}", code=RefusalCode.OUT_OF_RANGE)
    return n


@dataclass(frozen=True)
class LogRecord:
    """One intent record, with boundaries.md §6.2's fields and its ordering key: ``params`` is the typed action and
    ``target`` the region it acts on (an imagined object's name, for ``imagine``), or None for a kind aimed at a
    point (record v1).

    The last four fields have defaults so that a submit-and-step host (the SEM port, the slice) builds a record as it
    always did: the current version, no ``invocation`` (a player's, and every agent's until Maxim's G17 builds
    ``PhysicalEventId``; any other value is refused, ``not_a_pid``), issued in the tick it applies at, having observed
    the frame the tick before it was issued published. A host that tracks observation (5b's lanes) passes both ticks."""

    apply_tick: int
    apply_us: int
    actor_id: int
    seq: int
    kind: str
    target: str | None
    params: Action
    schema_version: int = RECORD_VERSION
    observed_tick: int | None = None  # None: the tick before issued_tick
    issued_tick: int | None = None  # None: apply_tick
    invocation: str | None = None

    def __post_init__(self) -> None:
        # Each is stored back as a plain int, so a numpy integer can't reach the key or the log line.
        apply = _bounded(self.apply_tick, "apply_tick", _TICKS, minimum=1)  # tick 0 is construction (sim_core.md §3)
        object.__setattr__(self, "apply_tick", apply)
        object.__setattr__(self, "apply_us", _bounded(self.apply_us, "apply_us", _TICKS))  # step holds it in its tick
        object.__setattr__(self, "actor_id", _bounded(self.actor_id, "actor_id", _U32))  # integer keys (§6.2, D-N2)
        object.__setattr__(self, "seq", _bounded(self.seq, "seq", _U32))
        given = apply if self.issued_tick is None else self.issued_tick
        issued = _bounded(given, "issued_tick", apply + 1, minimum=1)  # a frame, tick 0's at least, came before it
        observed = issued - 1 if self.observed_tick is None else _bounded(self.observed_tick, "observed_tick", issued)
        object.__setattr__(self, "issued_tick", issued)  # observed < issued <= applied: a frame precedes its intent
        object.__setattr__(self, "observed_tick", observed)
        _check_version(self.schema_version, "schema_version")
        if self.invocation is not None:
            check_pid(self.invocation, self.schema_version)
        if not isinstance(self.kind, str) or self.kind not in KIND_RANK or self.kind in LINES:
            raise Refused(f"unknown record kind {shown(self.kind)}", code=RefusalCode.UNKNOWN_KIND)
        if RECORD_KIND_OF.get(type(self.params)) != self.kind:
            raise Refused(f"a {self.kind} record's params must be its typed action", code=RefusalCode.BAD_SHAPE)
        self._check_target()

    def _check_target(self) -> None:
        """A kind aimed at a point has a null target, which only record v1 allows; every other kind names its region."""
        if type(self.params) in acts.PARAMS:
            if self.schema_version < 1:
                message = f"a {self.kind} record is record v1's: version {self.schema_version} has no such kind"
                raise Refused(message, code=RefusalCode.BAD_SHAPE)
            if self.target is not None:
                message = f"a {self.kind} record is aimed at a point: its target is null"
                raise Refused(message, code=RefusalCode.BAD_SHAPE)
            return
        identity_key(self.target, "target")
        if isinstance(self.params, Imagine) and self.target != self.params.name:  # the region it would create
            raise Refused(
                "an imagine record's target is the name of the object it imagines", code=RefusalCode.BAD_SHAPE
            )

    @property
    def kind_rank(self) -> int:
        return KIND_RANK[self.kind]

    @property
    def key(self) -> tuple[int, int, int, int, int]:
        """The log's one ordering key (boundaries.md §6.2): (apply_tick, kind_rank, apply_us, actor_id, seq)."""
        return (self.apply_tick, self.kind_rank, self.apply_us, self.actor_id, self.seq)

    @property
    def intent(self) -> tuple[int, int]:
        """The intent's id, ``(actor_id, seq)``, which its receipt carries (boundaries.md §6.1)."""
        return (self.actor_id, self.seq)


Record = LogRecord | Line  # what a tick's batch holds: intents, and the network lane's and the host's lines


def check_pid(pid: object, version: int) -> None:
    """Refuse (``not_a_pid``) an intent's ``invocation`` unless its record is v2 or later and it is a pid in its join
    form, ``{agent_id}:{session_id}:{seq}`` (agent_channel.md §9): at most 128 bytes, an agent id a log can name, a
    session id of 32 lowercase hex digits, and a seq of ASCII digits with no sign or leading zero, below 2**53. Which
    agent and session it must name is the channel's check, before logging; the log holds its grammar."""
    if version < 2:
        raise Refused(f"invocation is record v2's: version {version} has none", code=RefusalCode.NOT_A_PID)
    parts = pid.split(":") if type(pid) is str and pid.isascii() and len(pid) <= MAX_PID_BYTES else []
    if len(parts) != 3 or not _pid_parts(*parts):
        raise Refused(f"invocation {shown(pid)} is not a pid (agent_channel.md §9)", code=RefusalCode.NOT_A_PID)


def _pid_parts(agent_id: str, session_id: str, seq: str) -> bool:
    agent = 0 < len(agent_id) <= 64 and agent_id.strip() == agent_id and all(0x20 <= ord(c) <= 0x7E for c in agent_id)
    session = len(session_id) == 32 and set(session_id) <= _HEX
    number = seq.isdigit() and seq.isascii() and (seq == "0" or not seq.startswith("0")) and int(seq) < _TICKS
    return agent and session and number


def _check_version(version: object, what: str) -> None:
    if type(version) is not int or version not in _RECORD_VERSIONS:
        message = f"{what} must be one of {list(_RECORD_VERSIONS)}, got {shown(version)}"
        raise Refused(message, code=RefusalCode.BAD_VERSION, field="schema_version")


# -- a record as a log line's document (sim_core.md §14) ---------------------------------------------------------------

_FIELDS = (
    "schema_version", "kind", "actor_id", "seq", "observed_tick", "issued_tick", "apply_tick", "apply_us", "target",
    "params", "invocation",
)  # fmt: skip
_V0_PARAMS: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {"strike": ("energy_j", "sigma_m", "point_m"), "ignite": ("power_w", "radius_m"), "douse": ()}
)


def record_document(record: Record) -> dict[str, object]:
    """``record`` as its log line's document: an intent's every field, with ``params`` as the typed action's canonical
    values, or a line's own document (`lines`)."""
    if isinstance(record, LogRecord):
        return asdict(record)  # params, a dataclass, becomes its fields' document too
    return record.document()


def _action(kind: str, raw: object, what: str, vocabulary: int) -> Action:
    """A logged action rebuilt by its own typed constructor, the one stage 1 builds it with, so the reader accepts
    exactly what a writer could log; stage 2 re-checks it against the world when the record applies. Which typed
    form a kind has is its vocabulary's: v0's `douse` names a region, v1's a point."""
    if kind == "imagine":
        p = known_keys(raw, what, required=("name", "origin_m", "primitives"))
        return Imagine(p["name"], p["origin_m"], primitives_from_data(p["primitives"]))  # type: ignore[arg-type]
    if vocabulary == 0 or kind == "strike":
        p = known_keys(raw, what, required=_V0_PARAMS[kind])
        if kind == "strike":
            return Strike(p["energy_j"], p["sigma_m"], p["point_m"])  # type: ignore[arg-type]  # each checked as built
        if kind == "ignite":
            return Ignite(p["power_w"], p["radius_m"])  # type: ignore[arg-type]
        return Extinguish()
    names = acts.PARAMS[_ACT_OF[kind]][1]
    return _v1_act(kind, known_keys(raw, what, required=names))


def read_record(
    raw: object, what: str, *, vocabulary: int, body_instance_version: int | None, join_lanes: bool
) -> Record:  # fmt: skip
    """A log line's document as a typed record, or a Refused naming what is wrong: the kind first, which must be in
    the log's ``vocabulary`` (a `join` in a vocabulary-0 log is refused by name, never a KeyError), then a line's
    fields or an intent's version, action and rules (``LogRecord``). A join's instance is read at the header's
    ``body_instance_version``; it carries its lanes exactly when ``join_lanes`` (a log from v3)."""
    if not isinstance(raw, Mapping):
        raise Refused(f"{what} must be a mapping, got {shown(raw)}", code=RefusalCode.BAD_SHAPE)
    kind = raw.get("kind")
    if not isinstance(kind, str) or kind not in VOCABULARIES.get(vocabulary, frozenset()):
        message = f"{what}: record kind {shown(kind)} is not in vocabulary {shown(vocabulary)}"
        raise Refused(message, code=RefusalCode.UNKNOWN_KIND, field="kind")
    if kind in LINES:
        return read_line(raw, what, body_instance_version=body_instance_version, lanes=join_lanes)
    doc = known_keys(raw, what, required=_FIELDS)
    _check_version(doc["schema_version"], f"{what}.schema_version")
    fields = {name: doc[name] for name in _FIELDS if name != "params"}
    return LogRecord(params=_action(kind, doc["params"], f"{what}.params", vocabulary), **fields)  # type: ignore[arg-type]
