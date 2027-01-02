"""The refusal codes: one closed vocabulary for every refusal the engine gives (WT-S1; boundaries §5.4), and each
code's class, which this module owns (O118): the stages that produce it, what each stage replies and whether the
refused input is in the intent log. ``render`` makes the committed artifact, `docs/generated/refusals.md`.

Anything agent-facing (a modulator's error, later a receipt) answers with a code, never exception text, since
``checks.shown`` bounds an echo but doesn't scrub it. The message stays on the exception for logs and tests.

The enum is append-only: a code's value is its wire spelling and part of the intent log, so a code is never
renamed, reused, removed or moved (``tests/test_refusals.py`` pins every value in order; a code's place is its
number in the tick digest, listed in ``docs/generated/digest_numbers.md``). Codes are listed before they have a
producer, so bodies (5) and fire (6) add producers, not codes; each such code's class names the step that brings its
producer, and a test holds the class to the tree: a built code has a producer in ``src/``, a planned one none.
A code whose check is gone is ``RETIRED``, not removed: its value stays reserved, and nothing in ``src/`` produces it
(``cutoff_truncates``, whose truncation bounds the validity floor replaced, O197 R6).
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType


class RefusalCode(StrEnum):
    # decode: the protocol layer (tile §3.4, step 7)
    BAD_JSON = "bad_json"
    UNKNOWN_KIND = "unknown_kind"
    UNKNOWN_FIELD = "unknown_field"
    BUSY = "busy"
    # stage 1 (step 7)
    NOT_INT = "not_int"
    BAD_SHAPE = "bad_shape"
    OUT_OF_RANGE = "out_of_range"
    OUTSIDE_EXTENT = "outside_extent"
    RATE_LIMITED = "rate_limited"
    COALESCED = "coalesced"
    # stage 2: fire (step 6)
    OUT_OF_REACH = "out_of_reach"
    NOT_ON_SURFACE = "not_on_surface"
    AMBIGUOUS_POINT = "ambiguous_point"
    REGION_GONE = "region_gone"
    NO_IGNITER = "no_igniter"
    OVER_ITEM_MAX = "over_item_max"
    PILOT_LIVE = "pilot_live"
    RESTRIKE_WAIT = "restrike_wait"
    # stage 2: bodies (step 5)
    NO_BODY = "no_body"
    NO_PATH = "no_path"
    UNREACHABLE = "unreachable"
    # produced today (step 3b part b): the format gates, stage 1 and 2 of today's actions, imagined objects
    MISSING_FIELD = "missing_field"
    NOT_FINITE = "not_finite"
    BAD_VERSION = "bad_version"
    BAD_IDENTITY_KEY = "bad_identity_key"
    BAD_NAME = "bad_name"
    NO_REGION = "no_region"
    NOT_SOLID = "not_solid"
    NOT_ON_REGION = "not_on_region"
    NOT_BURNING = "not_burning"
    WRONG_TARGET = "wrong_target"
    NAMESAKE = "namesake"
    NAME_TAKEN = "name_taken"
    UNKNOWN_MATERIAL = "unknown_material"
    OVER_BUDGET = "over_budget"
    SPACE_TAKEN = "space_taken"
    TOO_SMALL = "too_small"
    DUPLICATE_KEY = "duplicate_key"
    # step 7: guest text (engine.text.player_text, O61), and the handshake and time authority (boundaries §5.3)
    BAD_TEXT = "bad_text"
    BAD_TOKEN = "bad_token"
    TOKEN_IN_USE = "token_in_use"
    HOST_ONLY = "host_only"
    # the handshake's order (boundaries §5.3): no hello within the deadline, another message first, or a second hello
    HELLO_FIRST = "hello_first"
    # step 6.0a: the fuel catalogue's cross-file refusals (fire_solid §5.1)
    DANGLING_REFERENCE = "dangling_reference"
    NAME_IN_TWO_NAMESPACES = "name_in_two_namespaces"
    DUPLICATE_ID = "duplicate_id"
    VARIANT_BOUNDS = "variant_bounds"
    RANGE_EXCEEDS_LIMITS = "range_exceeds_limits"
    JOINT_LOADING = "joint_loading"
    # step 6c: a record's `invocation` that is not a Maxim invocation pid (boundaries §6.2): until G17's
    # PhysicalEventId exists, every non-null value
    NOT_A_PID = "not_a_pid"
    # step 6c: a replay given other inputs than its log was recorded with (boundaries §6.3: refused, loudly)
    CONTENT_MISMATCH = "content_mismatch"
    # chemistry v1's truncation bounds (O179); retired with them by the validity floor (O197 R6), produced by nothing
    CUTOFF_TRUNCATES = "cutoff_truncates"
    # chemistry v1: a recipe whose melt the object can't hold, a skeleton that melts or loadings past the void once
    # melted (fire_model §2.3: dripping is deferred)
    RETENTION_CAP = "retention_cap"
    # chemistry v1 (fire_model §9.1): a move whose elements don't close, or a composition no move can solve
    ATOM_BALANCE = "atom_balance"
    # chemistry v1 (fire_model §9.1): a cycle of moves with net heat, or a Hess solve too ill-conditioned to tell
    HEAT_BALANCE = "heat_balance"
    # chemistry v1 (fire_solid §1.2): a recipe whose node rule can't reach through its thickest admitted part
    NODE_COUNT = "node_count"
    # step 5b (bodies.md §6.3): a held thing's capability and the body's own checks, each a stage-2 refusal
    HANDS_FULL = "hands_full"
    NO_ITEM = "no_item"
    EMPTY_HANDED = "empty_handed"
    ACT_NOT_OFFERED = "act_not_offered"
    ITEM_SPENT = "item_spent"
    NO_REGULATION = "no_regulation"
    # step 5b PR (2) (O221 R5): a join naming a spawn the scene lacks, or one for another archetype
    NO_SPAWN = "no_spawn"
    # O224 R2: an act from an actor whose agent failed and hasn't readied since
    AGENT_DOWN = "agent_down"
    # agents part 1 (sem_stimuli.md §3.2): a join whose binding table doesn't fit its row set or its body
    BINDINGS_INVALID = "bindings_invalid"
    # step 6.0b (fire_solid §5.3): a fuel entry or spec naming no recipe, a kind its recipe doesn't admit, an axis off
    # x, y or z (O267)
    UNKNOWN_RECIPE = "unknown_recipe"
    KIND_NOT_ADMITTED = "kind_not_admitted"
    BAD_AXIS = "bad_axis"
    # step 6.0b (fire_solid §1.3, §5.3): the world's fuel limits, judged before allocation, and the object-id counter
    WORLD_LIMIT_OBJECTS = "world_limit_objects"
    WORLD_LIMIT_SEGMENTS = "world_limit_segments"
    WORLD_LIMIT_NODES = "world_limit_nodes"
    WORLD_LIMIT_AREA = "world_limit_area"
    WORLD_LIMIT_CONTACT = "world_limit_contact"
    OBJECT_IDS_EXHAUSTED = "object_ids_exhausted"
    # step 6.0b (fire_solid §2, O215): an act or a reading on a region with no cells and a fuel object's row; acts and
    # readings stay on cells until subcell_solids S3
    OBJECT_ONLY_REGION = "object_only_region"


class Refused(ValueError):
    """A refusal with its code. ``field``, when given, is a name we wrote (a schema field, or a call key such as
    ``target``), never input, so ``agent_text`` stays inside the closed vocabulary: a code, or a code and that name."""

    def __init__(self, message: str, *, code: RefusalCode, field: str | None = None) -> None:
        super().__init__(message)
        self.code = RefusalCode(code)  # a bare string that is not a code is a programming error: ValueError here
        self.field = field

    @property
    def agent_text(self) -> str:
        return agent_text(self.code, self.field)


def agent_text(code: RefusalCode, field: str | None = None) -> str:
    """What an agent is told of a refusal: its code, and the name we wrote (a schema field, a call key) at fault."""
    return code.value if field is None else f"{code.value} ({field})"


# -- each code's class (O118; tile §3.4's table, moved here) -----------------------------------------------------------


class Stage(StrEnum):
    """Where a refusal is given, in check order; a stage fixes the reply and whether the input is logged (`STAGES`)."""

    DECODE = "decode"
    SHAPE = "stage 1, shape"  # stage 1 refusing a malformed value: not a whole number, a missing field
    VALUE = "stage 1, value"  # stage 1 refusing a well-formed value: past a ceiling, outside the extent
    MEMBRANE = "membrane"  # the SEM bridge judging an NPC's call before any record exists
    STAGE_2 = "stage 2"  # at apply, against the world as it is: the record is logged, its refusal derived
    AUTHORITY = "time authority"
    HANDSHAKE = "handshake"
    LOAD = "load"  # a data file, scene, catalogue or log refused before anything runs on it


@dataclass(frozen=True)
class StageClass:
    reply: str  # what answers the refused input
    logged: bool  # whether the refused input is an intent log record (a stage-2 refusal depends on world state)


STAGES: Mapping[Stage, StageClass] = MappingProxyType(
    {
        Stage.DECODE: StageClass("`error`", False),
        Stage.SHAPE: StageClass("`error`", False),
        Stage.VALUE: StageClass("`intent_result`", False),
        Stage.MEMBRANE: StageClass("the modulator's result", False),
        Stage.STAGE_2: StageClass("`intent_result`", True),
        Stage.AUTHORITY: StageClass("`time_decision`", True),
        Stage.HANDSHAKE: StageClass("`error`, then a close (`client_rendering.md` §4.3)", False),
        Stage.LOAD: StageClass("none: what was being loaded is refused", False),
    }
)

BUILT = "built"  # a code some code in src/ produces today
RETIRED = "retired"  # a code whose check is gone: kept, since codes are append-only, and produced by nothing


@dataclass(frozen=True)
class RefusalClass:
    """A code's stages, in check order, and the step whose code first produces it (``BUILT`` once one does, ``RETIRED``
    once its check is gone)."""

    stages: tuple[Stage, ...]
    producer: str = BUILT


def _c(*stages: Stage, producer: str = BUILT) -> RefusalClass:
    return RefusalClass(stages, producer)


_D, _S, _V, _M, _2, _A, _H, _L = Stage  # in Stage's order

CLASSES: Mapping[RefusalCode, RefusalClass] = MappingProxyType(
    {
        RefusalCode.BAD_JSON: _c(_D),
        RefusalCode.UNKNOWN_KIND: _c(_D, _S, _M, _L),
        RefusalCode.UNKNOWN_FIELD: _c(_D, _S, _L),
        RefusalCode.BUSY: _c(_D),
        RefusalCode.NOT_INT: _c(_S, _L),
        RefusalCode.BAD_SHAPE: _c(_S, _H, _L),
        RefusalCode.OUT_OF_RANGE: _c(_V, _2, _L),  # stage 2 re-checks a record's action against the world's limits
        RefusalCode.OUTSIDE_EXTENT: _c(_V, _L),
        RefusalCode.RATE_LIMITED: _c(_V, producer="the client protocol layer's flood guards (tile §3.4)"),
        RefusalCode.COALESCED: _c(_V, producer="step 5b (`move`, `move_to`)"),
        RefusalCode.OUT_OF_REACH: _c(_2),
        RefusalCode.NOT_ON_SURFACE: _c(_2),
        RefusalCode.AMBIGUOUS_POINT: _c(_2),
        RefusalCode.REGION_GONE: _c(_2),
        RefusalCode.NO_IGNITER: _c(_2),
        RefusalCode.OVER_ITEM_MAX: _c(_2),
        RefusalCode.PILOT_LIVE: _c(_2),
        RefusalCode.RESTRIKE_WAIT: _c(_2),
        RefusalCode.NO_BODY: _c(_2),
        RefusalCode.NO_PATH: _c(_2),
        RefusalCode.UNREACHABLE: _c(_2),
        RefusalCode.MISSING_FIELD: _c(_S, _L),
        RefusalCode.NOT_FINITE: _c(_S, _L),
        RefusalCode.BAD_VERSION: _c(_D, _L),
        RefusalCode.BAD_IDENTITY_KEY: _c(_S, _L),
        RefusalCode.BAD_NAME: _c(_S, _L),
        RefusalCode.NO_REGION: _c(_M, _2),
        RefusalCode.NOT_SOLID: _c(_M, _2),
        RefusalCode.NOT_ON_REGION: _c(_2),
        RefusalCode.NOT_BURNING: _c(_2),
        RefusalCode.WRONG_TARGET: _c(_M),
        RefusalCode.NAMESAKE: _c(_M),
        RefusalCode.NAME_TAKEN: _c(_2, _L),
        RefusalCode.UNKNOWN_MATERIAL: _c(_2, _L),
        RefusalCode.OVER_BUDGET: _c(_S, _2, _L),  # stage 1 counts an imagined object's parts; stage 2 its extent
        RefusalCode.SPACE_TAKEN: _c(_2, _L),
        RefusalCode.TOO_SMALL: _c(_2, _L),
        RefusalCode.DUPLICATE_KEY: _c(_L),
        RefusalCode.BAD_TEXT: _c(_S, _L),
        RefusalCode.BAD_TOKEN: _c(_H),
        RefusalCode.TOKEN_IN_USE: _c(_H),
        RefusalCode.HOST_ONLY: _c(_A),
        RefusalCode.HELLO_FIRST: _c(_H),
        RefusalCode.DANGLING_REFERENCE: _c(_L),
        RefusalCode.NAME_IN_TWO_NAMESPACES: _c(_L),
        RefusalCode.DUPLICATE_ID: _c(_2, _L),  # a join's id not above the world's last_actor_id (bodies.md §6.2)
        RefusalCode.VARIANT_BOUNDS: _c(_L),
        RefusalCode.RANGE_EXCEEDS_LIMITS: _c(_L),
        RefusalCode.JOINT_LOADING: _c(_L),
        RefusalCode.NOT_A_PID: _c(_S, _L),  # a record built at the door, or read from a log
        RefusalCode.CONTENT_MISMATCH: _c(_L),
        RefusalCode.CUTOFF_TRUNCATES: _c(_L, producer=RETIRED),  # O197 R6: the validity floor replaced its bounds
        RefusalCode.RETENTION_CAP: _c(_L),
        RefusalCode.ATOM_BALANCE: _c(_L),
        RefusalCode.HEAT_BALANCE: _c(_L),
        RefusalCode.NODE_COUNT: _c(_L),
        RefusalCode.HANDS_FULL: _c(_2),
        RefusalCode.NO_ITEM: _c(_2),
        RefusalCode.EMPTY_HANDED: _c(_2),
        RefusalCode.ACT_NOT_OFFERED: _c(_2),
        RefusalCode.ITEM_SPENT: _c(_2),
        RefusalCode.NO_REGULATION: _c(_2),
        RefusalCode.NO_SPAWN: _c(_2),
        RefusalCode.AGENT_DOWN: _c(_2),
        RefusalCode.BINDINGS_INVALID: _c(_2),  # the join's stage 2 (sem_stimuli.md §3.2)
        RefusalCode.UNKNOWN_RECIPE: _c(_L),
        RefusalCode.KIND_NOT_ADMITTED: _c(_L),
        RefusalCode.BAD_AXIS: _c(_L),
        RefusalCode.WORLD_LIMIT_OBJECTS: _c(_L),
        RefusalCode.WORLD_LIMIT_SEGMENTS: _c(_L),
        RefusalCode.WORLD_LIMIT_NODES: _c(_L),
        RefusalCode.WORLD_LIMIT_AREA: _c(_L),
        RefusalCode.WORLD_LIMIT_CONTACT: _c(_L, producer="step 6.0b PR (6), contact (fire_solid §3.2)"),
        RefusalCode.OBJECT_IDS_EXHAUSTED: _c(_L),
        RefusalCode.OBJECT_ONLY_REGION: _c(_M, _2),  # the membrane's builders and stage 2 (fire_solid §2)
    }
)


def logged(code: RefusalCode) -> bool:
    """Whether a refusal with ``code`` can leave its input in the intent log: some stage that produces it logs."""
    return any(STAGES[s].logged for s in CLASSES[code].stages)


def render() -> str:
    """The class table as the committed artifact `docs/generated/refusals.md`, which owns the ``refusal.codes``
    contract (`docs/design/contracts.md`): its marker lists every code in enum order."""
    codes = " ".join(c.value for c in RefusalCode)
    lines = [
        "# Refusal codes and their classes (generated)",
        "",
        "Generated from `src/simcore/core/refusals.py` by `simcore.core.refusals.render()`; `tests/test_refusals.py`",
        "compares it byte for byte. Edit the code, never this file. Codes are append-only; a stage fixes the reply",
        "and whether the refused input is logged. A producer is `built` (code in `src/` produces it), `retired` (its",
        "check is gone and nothing produces it; the code stays reserved) or the step that brings its producer.",
        "",
        "## 1. The codes",
        "",
        f"<!-- contract: refusal.codes: {codes} -->",
        "| Code | Stages, in check order | Producer |",
        "|---|---|---|",
    ]
    for code, cls in CLASSES.items():
        lines.append(f"| `{code.value}` | {', '.join(s.value for s in cls.stages)} | {cls.producer} |")
    lines += ["", "## 2. The stages", "", "| Stage | Reply | Logged |", "|---|---|---|"]
    lines += [f"| {s.value} | {c.reply} | {'yes' if c.logged else 'no'} |" for s, c in STAGES.items()]
    return "\n".join(lines) + "\n"
