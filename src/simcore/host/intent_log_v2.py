"""Intent log v2, as it was (`docs/design/sim_core.md` §14's "Versions"): its header's migration to v3, and back.

A v2 log is read, never written (5b's). v3 (O272) adds the run seed and the stimulus producer (`npc_lanes.md` §4), a
log of before them holding neither: they migrate in as null. Its environment loses the host's ``hash_seed``, which
said nothing about a run (the workers' seed derives from the run seed, `boundaries.md` §6.3), and gains
``unidata_version``, unknown before v3; its SEM slots gain ``standing``, null, as a v2 log could not restore a body
(`npc_lanes.md` §2). A v2 header line is held to v2's one form (`to_v2`): the ``hash_seed`` the
migration drops is checked here and read back from the line as written. Its intents are record v1's, and its joins
have no ``lanes``: a migrated join opens none (`npc_lanes.md` §2).
"""

from __future__ import annotations

from collections.abc import Mapping

from simcore.core.converters import WireName

__all__ = ["ADDED", "from_v2", "to_v2"]

ADDED = ("run_seed", "producer")  # v3's members, null in a migrated v2 header
_DROPPED = "hash_seed"  # v2's environment member that v3 doesn't record
_NEW_IN_ENVIRONMENT = "unidata_version"
_NEW_IN_SEM = "standing"


def from_v2(doc: Mapping[str, object]) -> Mapping[str, object]:
    """A v2 header document as v3's, before v3's schema reads it: v3's new members and slot null, and the environment's
    ``hash_seed`` checked (a wire name or null), then dropped. A key v3 adds, present in a v2 document, is left for v3's
    schema to read, and the line-form check (`to_v2`) then refuses it."""
    environment, sem = doc.get("environment"), doc.get("sem")
    if not (isinstance(environment, Mapping) and isinstance(sem, Mapping)):
        return {**dict.fromkeys(ADDED), **doc}  # v3's schema refuses it by name
    seed = environment.get(_DROPPED)
    if seed is not None:
        WireName().convert(seed, f"environment.{_DROPPED}")
    kept = {k: v for k, v in environment.items() if k != _DROPPED}
    environment = {_NEW_IN_ENVIRONMENT: None, **kept}
    return {**dict.fromkeys(ADDED), **doc, "environment": environment, "sem": {_NEW_IN_SEM: None, **sem}}


def to_v2(doc: Mapping[str, object], written: Mapping[str, object]) -> dict[str, object]:
    """A v3 header document migrated from v2, back in v2's form, with the ``hash_seed`` its line ``written`` holds:
    the line a v2 log's header must be. A line that lacked it gains null here, so it doesn't match and is refused."""
    environment: Mapping[str, object] = doc["environment"]  # type: ignore[assignment]  # the schema's Nested
    line_environment = written.get("environment")
    seed = line_environment.get(_DROPPED) if isinstance(line_environment, Mapping) else None
    kept = {k: v for k, v in environment.items() if k != _NEW_IN_ENVIRONMENT}
    sem: Mapping[str, object] = doc["sem"]  # type: ignore[assignment]  # the schema's Nested
    rest = {k: v for k, v in doc.items() if k not in ADDED}
    slots = {k: v for k, v in sem.items() if k != _NEW_IN_SEM}
    return {**rest, "environment": {**kept, _DROPPED: seed}, "sem": slots, "version": 2}
