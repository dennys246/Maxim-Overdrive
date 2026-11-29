"""The migration's hand file (records_layout §4, §8; owner's ruling on A5, 2026-11-28): what today's files lack and
the converter must not invent, given by hand and listed in the migration commit.

It holds titles for rows and gaps with no bold lead (or whose lead only repeats the row's id cell); the paths that
restated names and owner-section abbreviations stand for; Known gaps' kinds, provable ``none`` gates and closing
steps; and the statuses of backlog rows whose prose states none, each set only where the tree proves it (owner,
2026-11-28). It lives at ``HAND_FILE``, beside the only code that reads it, because every ``migrate-branch`` run
re-parses a late branch's old files through it. It is deleted together with ``migrate-branch`` once no branch older
than the migration remains.
"""

from __future__ import annotations

# TEMPORARY(phase1/records-build): the migration's converter, kept only so late branches can run migrate-branch;
# deleted with it (RL17) once phase1/regions-design and phase1/slice2-design have migrated and merged.
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

from records_decisions import MigrationError
from records_fields import Line

from simcore.adapters.loaders import read_yaml
from simcore.core.schema import Field, Format, ListOf, Nested, Schema

HAND_FILE = "scripts/records_hand.yaml"
SECTIONS = ("titles", "aliases", "documents", "kinds", "gates", "closes_at", "statuses", "done_in")


@dataclass(frozen=True)
class Hand:
    """The hand file, read: each section a mapping from its key to the value given by hand."""

    titles: Mapping[str, str]
    aliases: Mapping[str, str]
    kinds: Mapping[str, str]
    closes_at: Mapping[str, str]
    documents: Mapping[str, str] = field(default_factory=dict)  # a cell's leading name (``IG``) to its design's path
    gates: Mapping[str, str] = field(default_factory=dict)  # a gap's ``none: <reason>`` where its prose names none
    statuses: Mapping[str, str] = field(default_factory=dict)  # a backlog row's status where its prose states none
    done_in: Mapping[str, str] = field(default_factory=dict)


_PAIRS = ListOf(Nested(Schema((Field("key", Line(max_chars=200)), Field("value", Line())))), max_items=512)
HAND = Format(
    "records migration hand file",
    1,
    Schema(tuple(Field(name, _PAIRS, required=False, default=()) for name in SECTIONS)),
)


def read_hand(raw: object) -> Hand:
    """The hand file, read by its format, as a ``Hand``; a key given twice is refused by name."""
    doc = HAND.read(raw, "the migration's hand file")
    out: dict[str, dict[str, str]] = {}
    for name in SECTIONS:
        entries = doc[name]
        pairs = (
            [(str(p["key"]), str(p["value"])) for p in entries if isinstance(p, Mapping)]
            if isinstance(entries, tuple)
            else []
        )
        keys = [k for k, _ in pairs]
        twice = sorted({k for k in keys if keys.count(k) > 1})
        if twice:
            raise MigrationError(f"the hand file's {name} names {twice[0]!r} twice")
        out[name] = dict(pairs)
    orphan = sorted(set(out["done_in"]) - set(out["statuses"]))
    if orphan:
        raise MigrationError(f"the hand file gives {orphan[0]} a done_in but no status")
    return Hand(**out)


def load_hand(path: Path) -> Hand:
    """The hand file at ``path``, through the loaders' strict YAML gate."""
    return read_hand(read_yaml(path))
