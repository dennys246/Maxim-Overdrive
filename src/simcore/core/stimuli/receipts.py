"""Layer 6's map from an intent's outcome to its receipt kind (`docs/design/sem_stimuli.md` §6.2, its one owner): what
an NPC perceives of a refusal is a target-independent kind (D15), never the refusal's code.

Stage 1 decides the kind of an intent it refuses: a malformed value is ``malformed``, a well-formed value past a
ceiling is ``limit``, and a move a later move coalesced is ``superseded``. At stage 2 only the actor's own state shows:
the held thing's refusals, which only confirm the held-thing rows; ``over_item_max``, the held item's own maximum,
as ``limit``; ``no_igniter`` as what the hand holds (``empty_handed`` with nothing in it, else ``act_not_offered``);
and ``agent_down``. Every other stage-2 refusal, ``no_regulation`` among them (§6.2: a body feels no refusal of a
pathway it lacks), reads ``accepted``, as an applied intent does: whether the target existed, was in reach or was hit
arrives as stimuli, never as a receipt. An agent that failed or died before the merge is ``agent_down`` too, the
host's call (§6.2).

Stages that never answer an agent's intent (decode, the membrane, the time authority, the handshake, a load) have
no receipt kind, and asking for one is a programming error. So do the stage-2 codes only a ``join`` is refused with,
``no_spawn`` and ``bindings_invalid``: the host logs a join, no agent exists yet to perceive its refusal, and an
``agent_failed(build)`` line follows (§3.2, §4.5).
"""

from __future__ import annotations

from collections.abc import Mapping
from types import MappingProxyType

from simcore.core.checks import shown
from simcore.core.refusals import CLASSES, RefusalCode, Stage
from simcore.core.stimuli.wire import Receipt, ReceiptKind

__all__ = ["logged_receipt", "receipt_kind"]

_K = ReceiptKind
_C = RefusalCode

# The stage-2 refusals an NPC perceives, each as what its body feels of its own hand and what it holds (§6.2).
_SELF_STATE: Mapping[RefusalCode, ReceiptKind] = MappingProxyType(
    {
        _C.HANDS_FULL: _K.HANDS_FULL,
        _C.EMPTY_HANDED: _K.EMPTY_HANDED,
        _C.ACT_NOT_OFFERED: _K.ACT_NOT_OFFERED,
        _C.ITEM_SPENT: _K.ITEM_SPENT,
        _C.OVER_ITEM_MAX: _K.LIMIT,
        _C.AGENT_DOWN: _K.AGENT_DOWN,
    }
)


# The stage-2 codes only a join is refused with: no agent's intent is, so none has a receipt kind (§4.5).
_JOIN_ONLY = frozenset({_C.NO_SPAWN, _C.BINDINGS_INVALID})


def receipt_kind(
    code: RefusalCode | str | None, stage: Stage | str | None, *, hand_empty: bool | None = None
) -> ReceiptKind:
    """The kind of an intent's receipt: ``accepted`` when it applied (``code`` and ``stage`` both None), else the
    kind its refusal maps to at the stage that gave it. A code or stage as its logged string is read as its member.
    ``hand_empty`` says what the actor held when ``no_igniter`` refused it, and is required for that code alone."""
    if code is None and stage is None:
        return _K.ACCEPTED
    if code is None or stage is None:
        raise TypeError("an applied intent has neither a code nor a stage; a refused one has both")
    return _refused(_member(RefusalCode, code), _member(Stage, stage), hand_empty)


def _member[E: (RefusalCode, Stage)](kind: type[E], value: E | str) -> E:
    try:
        return kind(value)
    except ValueError:
        raise TypeError(f"no {kind.__name__} {shown(value)}") from None  # bounded (delta review, TB N5)


def _refused(code: RefusalCode, stage: Stage, hand_empty: bool | None) -> ReceiptKind:
    if stage not in CLASSES[code].stages:
        raise TypeError(f"{code.value} is never given at {stage.value}")
    if (code is _C.NO_IGNITER) != (hand_empty is not None):
        raise TypeError("hand_empty says what the actor held when no_igniter refused it, and only then")
    if stage is Stage.SHAPE:
        return _K.MALFORMED
    if stage is Stage.VALUE:
        return _K.SUPERSEDED if code is _C.COALESCED else _K.LIMIT
    if stage is Stage.STAGE_2 and code not in _JOIN_ONLY:
        if code is _C.NO_IGNITER:
            return _K.EMPTY_HANDED if hand_empty else _K.ACT_NOT_OFFERED
        return _SELF_STATE.get(code, _K.ACCEPTED)
    raise TypeError(f"no agent's intent is refused {code.value} at {stage.value}, so it has no receipt kind")


def logged_receipt(seq: int, pid: str | None, code: RefusalCode | None, *, hand_empty: bool | None) -> Receipt:
    """The receipt of a logged intent, as its stage 2 decided it at step 1 (`npc_lanes.md` §3): ``accepted`` when it
    applied (``code`` None), else its stage-2 refusal's kind. ``hand_empty`` is what the actor held as stage 2 refused
    it, and is required for ``no_igniter`` alone."""
    stage = None if code is None else Stage.STAGE_2
    return Receipt(seq, pid, receipt_kind(code, stage, hand_empty=hand_empty if code is _C.NO_IGNITER else None))
