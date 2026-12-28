"""The shared records, one file per record (``docs/design/records_layout.md``), and the command that keeps them.

This module owns the record format (§4): ``read_record`` is its one reader, and ``record_text`` its one writer.
A record file begins with a line that is exactly ``---``; its front matter ends at the next such line, and the rest
is the body, which may hold ``---`` lines of its own. The front matter is parsed by the loaders' strict YAML grammar
(``simcore.adapters.loaders.read_yaml_text``) and held to its family's ``Format`` (``simcore.core.schema``): unknown
keys, unknown versions, unquoted dates and unbuildable values are refused, by name.

Four families (§2, RL3), each in its own directory (§3):

- lessons, ``docs/lessons/<n>-<slug>.md``;
- decisions, ``docs/design/decisions/<design>/<id>-<slug>.md`` (``<slug>.md`` when the id is a slug, §5);
- Known gaps, ``docs/known_gaps/<slug>.md``, whose id is its slug;
- standards backlog rows, ``docs/standards_backlog/<id>-<slug>.md``.

Each directory also holds ``_header.md``, the hand-written head of its generated file (§6), which is not a record.

Run: ``python scripts/records.py index`` (regenerate every generated file), ``renumber <old>=<new> ...`` (§5), and
``claimed [<series> ...]`` or ``next-id <series>`` (who holds each id, and the next free one, before minting).
"""

from __future__ import annotations

import os
import re
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import yaml
from records_fields import (
    NUMBERED_ID,
    UNKNOWN,
    Day,
    Line,
    LogName,
    OrUnknown,
    RecordId,
    Slug,
    Strings,
)

from simcore.adapters.loaders import read_yaml_text
from simcore.core.converters import Choice
from simcore.core.refusals import RefusalCode, Refused
from simcore.core.schema import Field, Format, ListOf, Nested, Schema

FENCE = "---"
HEADER = "_header.md"

# The lessons file's section headings today, plus the section for lessons beyond Maxim (RL7), in the file's order.
LESSON_SECTIONS = (
    "World and physics",
    "Perception and the body",
    "Acting, refusals and learning",
    "Time",
    "Working with Maxim",
    "Game and general engineering",
)
GAP_KINDS = ("physics", "performance", "trust boundary")  # RL6
QUALIFIERS = ("provisional", "re-ruled")  # a ruling's standing beside its id today (§4): D12, PH2-S2
BACKLOG_STATUSES = ("open", "done in part", "done")


# -- the four formats (§4), each at version 1 ----------------------------------------------------------------------

_LINE = Line()
RELATIONS = ("supersedes", "amends", "confirms", "corrects")  # held by the later ruling (§4)
_AMENDED = ListOf(Nested(Schema((Field("date", Day()), Field("why", _LINE)))), max_items=256)
_EXTERNAL = ListOf(Nested(Schema((Field("path", _LINE), Field("ruling", _LINE)))), max_items=16)
# Each log's own owner-section cell, with the document it was written against (owner's ruling on W3, 2026-11-28): a
# cross-listed decision's cells differ per log, and a bare "§8" read in another log's table would cite the wrong design.
_OWNER_SECTIONS = ListOf(
    Nested(Schema((Field("log", LogName()), Field("path", _LINE), Field("cell", _LINE)))), max_items=16
)


# A path the ruling moved (O292): records never change, so a path an older record cites resolves through the moves
# the decisions that moved it hold, and a rename never strands a citation.
_MOVES = ListOf(Nested(Schema((Field("from", _LINE), Field("to", _LINE)))), max_items=16)


# A cross-listed decision's ruling as another log worded it, where the wording differs from the record's body (the
# R3 fold of A3 and W1): those wordings carry content the first log's lacks, and a decision never changes after merge.
_WORDINGS = ListOf(Nested(Schema((Field("log", LogName()), Field("ruling", Line(max_chars=8000))))), max_items=16)


def _common(family: str) -> tuple[Field, ...]:
    return (
        Field("id", RecordId(family)),
        Field("slug", Slug()),
        Field("title", _LINE),
        Field("date", OrUnknown(Day())),
    )


LESSON = Format(
    "lesson",
    1,
    Schema(
        (
            *_common("lessons"),
            Field("section", OrUnknown(Choice(LESSON_SECTIONS))),
            Field("amended", _AMENDED),
        )
    ),
)
DECISION = Format(
    "decision",
    1,
    Schema(
        (
            *_common("decisions"),
            Field("who", OrUnknown(_LINE)),
            Field("owner_section", OrUnknown(_OWNER_SECTIONS)),
            *(Field(rel, Strings(RecordId("decisions")), required=False, default=()) for rel in RELATIONS),
            Field("amended_by_external", _EXTERNAL, required=False, default=()),
            Field("qualifier", Choice(QUALIFIERS), required=False),
            Field("also_in", Strings(LogName(), max_items=16), required=False, default=()),
            Field("restates", Strings(_LINE), required=False, default=()),
            Field("wordings", _WORDINGS, required=False, default=()),
            Field("moves", _MOVES, required=False, default=()),
        )
    ),
)
GAP = Format(
    "known gap",
    1,
    Schema(
        (
            *_common("gaps"),
            Field("kind", OrUnknown(Choice(GAP_KINDS))),
            Field("gate", OrUnknown(_LINE)),  # a test id, or "none: <reason>"
            Field("closes_at", OrUnknown(_LINE)),  # a named step, or "unscheduled: <reason>"
        )
    ),
)
BACKLOG = Format(
    "backlog row",
    1,
    Schema(
        (
            *_common("backlog"),
            Field("rule", OrUnknown(_LINE)),
            Field("lands_with", OrUnknown(_LINE)),
            Field("status", OrUnknown(Choice(BACKLOG_STATUSES))),
            Field("done_in", OrUnknown(_LINE), required=False),
        )
    ),
)


@dataclass(frozen=True)
class Family:
    """A record family: where its records live, its format, and its per-record word budget (§6, RL4)."""

    name: str
    root: str
    format: Format
    budget_words: int
    per_log: bool = False  # decisions: one directory per log under the root


FAMILIES = (
    Family("lessons", "docs/lessons/", LESSON, 500),
    Family("decisions", "docs/design/decisions/", DECISION, 400, per_log=True),
    Family("gaps", "docs/known_gaps/", GAP, 400),
    Family("backlog", "docs/standards_backlog/", BACKLOG, 600),
)
BY_NAME = {f.name: f for f in FAMILIES}


@dataclass(frozen=True)
class Record:
    """One record: its family, its repository path, its front matter as its format read it, and its body."""

    family: str
    path: str
    meta: Mapping[str, object]
    body: str

    @property
    def id(self) -> str:
        return str(self.meta["id"])

    @property
    def slug(self) -> str:
        return str(self.meta["slug"])

    @property
    def title(self) -> str:
        return str(self.meta["title"])

    def strings(self, key: str) -> tuple[str, ...]:
        """A list field's values as text (a relation's ids, ``also_in``, ``restates``)."""
        value = self.meta[key]
        return tuple(str(v) for v in value) if isinstance(value, tuple) else ()

    def maps(self, key: str) -> tuple[Mapping[str, object], ...]:
        """A list-of-mappings field's entries (``amended``, ``amended_by_external``)."""
        value = self.meta[key]
        return tuple(v for v in value if isinstance(v, Mapping)) if isinstance(value, tuple) else ()

    @property
    def log(self) -> str:
        """A decision's log, the directory that holds it; empty for the other families."""
        return Path(self.path).parent.name if BY_NAME[self.family].per_log else ""


def family_of(rel: str) -> Family | None:
    """The family a repository path is a record of, or None (a generated file, a ``_header.md``, anything else)."""
    for family in FAMILIES:
        if not rel.startswith(family.root) or not rel.endswith(".md"):
            continue
        parts = rel[len(family.root) :].split("/")
        if len(parts) == (2 if family.per_log else 1) and parts[-1] != HEADER:
            return family
    return None


def file_name(family: str, ident: object, slug: str) -> str:
    """The file name a record with this id and slug must have (§3): a slug id names the file alone."""
    return f"{slug}.md" if str(ident) == slug else f"{ident}-{slug}.md"


def id_of_file(rel: str) -> tuple[str, int, str] | None:
    """The numbered id a record file's name gives, as (counter, number, id), the inverse of ``file_name``: a lesson's
    counter is ``lesson``, a backlog row's ``B``, a decision's its prefix (``O``, ``PH2-S``). None for a Known gap
    (its id is its slug), a decision whose id is a slug, or a path that isn't a record. A slug is lowercase, so the
    longest head that is a numbered id is the id: ``PH2-S2-a-slug`` is PH2-S2, not PH2."""
    family = family_of(rel)
    if family is None or family.name == "gaps":
        return None
    stem = Path(rel).name.removesuffix(".md")
    if family.name == "lessons":
        number = stem.split("-", 1)[0]
        return ("lesson", int(number), number) if number.isdigit() and "-" in stem else None
    heads = [stem[:i] for i, c in enumerate(stem) if c == "-" and NUMBERED_ID.fullmatch(stem[:i])]
    m = NUMBERED_ID.fullmatch(heads[-1]) if heads else None
    return (m.group(1), int(m.group(2)), heads[-1]) if m else None


def split_record(rel: str, text: str) -> tuple[str, str]:
    """(front matter, body): the front matter is between the first line, exactly ``---``, and the next such line."""
    lines = text.split("\n")
    if lines[0] != FENCE:
        raise Refused(f"{rel}: a record begins with a line that is exactly {FENCE}", code=RefusalCode.BAD_SHAPE)
    end = next((i for i in range(1, len(lines)) if lines[i] == FENCE), None)
    if end is None:
        raise Refused(f"{rel}: the front matter never ends (no second {FENCE} line)", code=RefusalCode.BAD_SHAPE)
    return "\n".join(lines[1:end]), "\n".join(lines[end + 1 :])


def read_meta(family: Family, rel: str, text: str) -> Mapping[str, object]:
    """A record file's front matter, held to its family's format; the file name is not judged here."""
    front, _ = split_record(rel, text)
    return family.format.read(read_yaml_text(front, rel), rel)


def read_record(rel: str, text: str) -> Record:
    """The record in ``text``, read from repository path ``rel``, or a Refused that names the file and the fault.

    The family comes from the path; the front matter is held to the family's format; the file name must equal the
    one its ``id`` and ``slug`` give, and a Known gap's id must be its slug."""
    family = family_of(rel)
    if family is None:
        raise Refused(f"{rel}: not in a record directory (records_layout §3)", code=RefusalCode.BAD_NAME)
    meta, body = read_meta(family, rel, text), split_record(rel, text)[1]
    if family.name == "gaps" and meta["id"] != meta["slug"]:
        raise Refused(f"{rel}: a Known gap's id is its slug", code=RefusalCode.BAD_NAME)
    want = file_name(family.name, meta["id"], str(meta["slug"]))
    if Path(rel).name != want:
        raise Refused(f"{rel}: its id and slug name the file {want}", code=RefusalCode.BAD_NAME)
    return Record(family.name, rel, meta, body)


def plain(value: object) -> object:
    """A read value as YAML can dump it: mappings to dicts without their absent (None) optional keys, tuples to
    lists."""
    if isinstance(value, Mapping):
        return {k: plain(v) for k, v in value.items() if v is not None}
    if isinstance(value, tuple | list):
        return [plain(v) for v in value]
    return value


def record_text(record: Record) -> str:
    """The file text of a record, the inverse of ``read_record``: fields in the format's order, an optional field
    left out when it holds its default, so a record reads back equal."""
    fields = BY_NAME[record.family].format.schema.fields
    front: dict[str, object] = {"version": BY_NAME[record.family].format.version}
    front |= {f.name: plain(record.meta[f.name]) for f in fields if f.required or record.meta[f.name] != f.default}
    dumped = yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=10**6, default_flow_style=False)
    return f"{FENCE}\n{dumped}{FENCE}\n{record.body}"


def id_key(ident: object) -> tuple[int, str, int, str]:
    """Id order (§5): by prefix, then number, then letter suffix; slug ids after the numbered ones, by slug."""
    if isinstance(ident, int) or str(ident).isdigit():  # a lesson's number, as an int or as Record.id's text
        return (0, "", int(str(ident)), "")
    m = NUMBERED_ID.fullmatch(str(ident))
    return (0, m.group(1), int(m.group(2)), m.group(3)) if m else (1, str(ident), 0, "")


def load_records(files: Mapping[str, str]) -> tuple[list[Record], list[str]]:
    """Every record among ``files`` (repository path to text), and a finding for each one the reader refuses."""
    records: list[Record] = []
    problems: list[str] = []
    for rel in sorted(files):
        if family_of(rel) is None:
            continue
        try:
            records.append(read_record(rel, files[rel]))
        except Refused as exc:
            problems.append(f"{exc} (records_layout §4)")
    return records, problems


_DONE = re.compile(r"^\*\*(done in part|done)\*\*(.*)$", re.S)


def stated_status(check: str, lands_with: str | None) -> tuple[str, str | None]:
    """A backlog row's status as its prose states it, and where it was done: the one reading of that prose, which
    ``lint_records.stated_in_prose`` refuses wherever it states a status (§4).

    A cell (Lands with, then the check) opening with a bold **done in part** is done in part; with a bold **done**
    that is limited to a scope ("**done** for enumerations"), done in part too; with a bare bold **done**, done. Where
    is the first parenthesis after the mark, or the Lands-with cell when the mark opens the check. A Lands-with cell
    that opens with "open" is open. Anything else states nothing: ``unknown``."""
    for cell in (lands_with or "", check):
        m = _DONE.match(cell)
        if m is None:
            continue
        rest = m.group(2)
        status = "done in part" if m.group(1) == "done in part" or rest.startswith(" for ") else "done"
        where = re.match(r"[^(]*\(([^)]+)\)", rest)
        return status, where.group(1) if where else (lands_with if cell is check else None)
    if lands_with is not None and re.match(r"open\b", lands_with):
        return "open", None
    return UNKNOWN, None


def words(text: str) -> int:
    return len(text.split())


if __name__ == "__main__":
    import records_cli  # the commands import this module, so they load once it has

    # the caller's directory and environment: the commands work on the repository they are run in
    sys.exit(records_cli.main(sys.argv[1:], cwd=Path.cwd(), env=os.environ))
