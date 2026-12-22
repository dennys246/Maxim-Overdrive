"""Intent log v1, as it was (`docs/design/sim_core.md` §14's "Versions"): its header's migration to v2, and back.

A v1 log is read, never written (O191's v1 was 5a's). v2 adds two world members, the body-instance format's version
and the navigation constants' digest (`boundaries.md` §6.3), which a v1 log predates: they migrate in as null, so its
replay is refused by its world part, and its vocabulary 0 names the refusal (`bodies.md` §6.1). Its header line is
held to v1's one form (`to_v1`); its record lines are record v0's, read as written (`simcore.core.intents`).
"""

from __future__ import annotations

from collections.abc import Mapping

__all__ = ["ADDED", "from_v1", "to_v1"]

ADDED = ("body_instance", "navigation")  # v2's world members, null in a migrated v1 header


def from_v1(doc: Mapping[str, object]) -> Mapping[str, object]:
    """A v1 header document as v2's, before v2's schema reads it: v2's new members null. A key v2 adds, present in a
    v1 document, is left for v2's schema to read, and the line-form check (`to_v1`) then refuses it."""
    return {**dict.fromkeys(ADDED), **doc}


def to_v1(doc: Mapping[str, object]) -> dict[str, object]:
    """A v2 header document migrated from v1, back in v1's form: the line a v1 log's header must be."""
    return {**{k: v for k, v in doc.items() if k not in ADDED}, "version": 1}
