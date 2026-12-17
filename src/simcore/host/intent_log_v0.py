"""Intent log v0, as it was (`docs/design/sim_core.md` §14's "Versions"; O191): what a v0 log's lines are, frozen, and
its header's migration to v1.

A v0 log is read, never written. Each of its lines is checked in its own version's one form: its header line is the line
the migrated header writes, migrated back (`header_line`), and its tick lines are read by v0's tick schema and gain null
lanes. A v0 header's SEM slots were reserved and always null (O123): v1 renames ``vocabulary`` to
``binding_vocabulary`` (`boundaries.md` §6.3) and refuses a v0 header that fills any slot (``bad_shape``), since no v0
writer could.
"""

from __future__ import annotations

from collections.abc import Mapping

from simcore.core.converters import Choice, WireName
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Schema, Whole

__all__ = ["TICK_V0", "from_v0", "to_v0"]

_RENAMED = (("vocabulary", "binding_vocabulary"),)  # v0's SEM slot name, v1's

TICK_V0 = Schema(
    (
        Field("kind", Choice(("tick_digest",))),
        Field("tick", Whole(1, 2**53 - 1)),
        Field("status", Choice(("published", "unpublished", "rolled_back"))),
        Field("digest", WireName(), nullable=True),
        Field("raised", WireName(), nullable=True),
    )
)


def from_v0(doc: Mapping[str, object]) -> Mapping[str, object]:
    """A v0 header document as v1's, before v1's schema reads it: its SEM slots renamed, each refused unless null.
    A part that isn't a mapping is left for the schema to refuse."""
    sem = doc.get("sem")
    if not isinstance(sem, Mapping):
        return doc
    filled = sorted(str(k) for k, v in sem.items() if v is not None)
    if filled:
        message = f"a v0 log's SEM slots are null, got {', '.join(filled)}"
        raise Refused(message, code=RefusalCode.BAD_SHAPE, field="sem")
    renamed = dict(sem)
    for old, new in _RENAMED:
        if old in renamed:
            renamed[new] = renamed.pop(old)
    return {**doc, "sem": renamed}


def to_v0(doc: Mapping[str, object]) -> dict[str, object]:
    """A v1 header document migrated from v0, back in v0's form: the line a v0 log's header must be."""
    sem = dict(doc["sem"])  # type: ignore[call-overload]  # the schema's Nested
    for old, new in _RENAMED:
        sem[old] = sem.pop(new)
    return {**doc, "sem": sem, "version": 0}
