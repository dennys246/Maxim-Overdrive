"""Lane names (`docs/design/npc_lanes.md` §2, their one owner): a row lane's is a `WireName`; a joined body's two are
``<body_key>:bound`` and ``<body_key>:events``. Only a per-NPC lane's name holds a ``:``, so the two never collide.

The host's log reader and writer name lanes and never compute one, so this rule sits apart from `npc_lanes`, the
digests and the producer seam, as `wire` sits apart from what it carries.
"""

from __future__ import annotations

from dataclasses import dataclass

from simcore.core.converters import WireName
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Bad

__all__ = ["BOUND", "EVENTS", "LaneName", "NpcLaneName", "lane_names", "per_npc"]

BOUND, EVENTS = "bound", "events"  # a per-NPC lane's suffix, after its body key and a `:` (§2)


@dataclass(frozen=True)
class LaneName:
    """A lane's name on the wire: a row lane's, a `WireName`, or a per-NPC lane's, ``<body_key>:bound`` or
    ``<body_key>:events`` with the body key a `WireName` (§2). Anything else is refused ``bad_identity_key``."""

    def convert(self, value: object, what: str) -> str:
        if not (isinstance(value, str) and ":" in value):
            return WireName().convert(value, what)
        key, _, suffix = value.rpartition(":")
        if suffix not in (BOUND, EVENTS):
            raise Refused(f"{what} must end :{BOUND} or :{EVENTS} after a body key", code=RefusalCode.BAD_IDENTITY_KEY)
        return f"{WireName().convert(key, what)}:{suffix}"

    @property
    def bad(self) -> Bad:
        return ((7, RefusalCode.BAD_IDENTITY_KEY), ("", RefusalCode.BAD_IDENTITY_KEY),
                ("a:b", RefusalCode.BAD_IDENTITY_KEY), ("a:b:bound", RefusalCode.BAD_IDENTITY_KEY),
                (":bound", RefusalCode.BAD_IDENTITY_KEY), ("café:events", RefusalCode.BAD_IDENTITY_KEY),
                ("x" * 65 + ":bound", RefusalCode.BAD_IDENTITY_KEY))  # fmt: skip


@dataclass(frozen=True)
class NpcLaneName:
    """A per-NPC lane's name alone (`LaneName`'s second form): a row lane's is refused ``bad_identity_key``."""

    def convert(self, value: object, what: str) -> str:
        name = LaneName().convert(value, what)
        if not per_npc(name):
            message = f"{what} must name a per-NPC lane, <body_key>:{BOUND} or :{EVENTS}"
            raise Refused(message, code=RefusalCode.BAD_IDENTITY_KEY)
        return name

    @property
    def bad(self) -> Bad:
        return (*LaneName().bad, ("probe", RefusalCode.BAD_IDENTITY_KEY))


def per_npc(name: str) -> bool:
    """Whether a lane name `LaneName` accepted is a per-NPC lane's, not a row lane's."""
    return ":" in name


def lane_names(body_key: str) -> tuple[str, str]:
    """A joined body's two lanes, in name order: ``<body_key>:bound`` and ``<body_key>:events`` (§2)."""
    key = WireName().convert(body_key, "a joined body's key")
    return f"{key}:{BOUND}", f"{key}:{EVENTS}"
