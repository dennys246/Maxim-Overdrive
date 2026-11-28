"""Today's four files parsed into records (records_layout §8): the migration's stage 1, and how ``migrate-branch``
reads a late branch's old files.

``migrate`` reads the lessons file, every decision log, the Known gaps file and the standards backlog, and returns the
records and the ``_header.md`` of each family directory. A value the source lacks is ``unknown``, and a title, kind,
step or status the source lacks comes from the hand file; each is listed. Nothing is invented. The migration commit
proved the parse lost nothing by regenerating today's forms byte for byte (RL11); the presentation commit removed
those forms.
"""

from __future__ import annotations

# TEMPORARY(phase1/records-build): the migration's converter, kept only so late branches can run migrate-branch;
# deleted with it (RL17) once phase1/regions-design and phase1/slice2-design have migrated and merged.
import itertools
import re
from collections.abc import Mapping
from dataclasses import dataclass

from records import BACKLOG, GAP, LESSON, Record, file_name, slugify, stated_status
from records_decisions import MigrationError
from records_decisions_build import build
from records_fields import UNKNOWN
from records_hand import Hand
from records_index import BACKLOG_FILE, GAPS_FILE, LESSONS_FILE

from simcore.core.schema import Format

DECISION_LOGS = "docs/design/decisions/"
BACKLOG_HEAD = "| ID | Rule it enforces | The check | Lands with |\n|---|---|---|---|\n"  # today's form, frozen (A7)
_LESSON_HEADING = re.compile(r"^### (\d+)\. (.*) \((\d{4}-\d{2}-\d{2})(.*)\)$")
_SECTION = re.compile(r"^## (.+)$")
_GAP_LEAD = re.compile(r"^\*\*(.+?)\*\*")
_RED_GATE = re.compile(r"red gate[^`]{0,80}`(tests/[^`\s]+::[^`\s]+)`", re.S | re.I)
GAP_KEY_CHARS = 40  # a gap's hand key: the first characters of its bullet


@dataclass(frozen=True)
class Migration:
    """What stage 1 produces: the records, each family directory's ``_header.md`` by path, and the listing."""

    records: list[Record]
    headers: dict[str, str]
    listed: list[str]


def _record(fmt: Format, family: str, root: str, raw: dict[str, object], body: str) -> Record:
    meta = fmt.read({"version": 1, **raw}, f"a migrated {fmt.name}")
    return Record(family, f"{root}{file_name(family, meta['id'], str(meta['slug']))}", meta, body)


def lessons(text: str) -> tuple[str, list[Record]]:
    """The lessons file's head and its lessons: each heading's number, title and date, its section, and its body."""
    lines = text.split("\n")
    first = next(i for i, line in enumerate(lines) if _SECTION.match(line))
    head, section, out = "\n".join(lines[:first]) + "\n", "", []
    starts = [i for i, line in enumerate(lines) if line.startswith("## ") or line.startswith("### ")] + [len(lines)]
    for start, end in itertools.pairwise(starts):
        if (m := _SECTION.match(lines[start])) and not lines[start].startswith("###"):
            section = m.group(1)
            continue
        h = _LESSON_HEADING.match(lines[start])
        if h is None:
            raise MigrationError(f"{LESSONS_FILE}:{start + 1}: a lesson heading without its date: {lines[start]}")
        body = "\n".join(lines[start + 1 : end]).strip("\n") + "\n"
        raw: dict[str, object] = {"id": int(h.group(1)), "slug": slugify(h.group(2)), "title": h.group(2)}
        raw |= {"date": h.group(3), "section": section, "amended": _heading_trail(h.group(4), start)}
        out.append(_record(LESSON, "lessons", "docs/lessons/", raw, body))
    return head, out


_REWORDED = re.compile(r"^, reworded (\d{4}-\d{2}-\d{2})$")


def _heading_trail(tail: str, line: int) -> list[dict[str, str]]:
    """A heading's tail after its date as the lesson's amended trail (RL10): lesson 11's ", reworded 2026-11-20" is a
    dated amendment, not presentation (R3's A4, W3, E7). Any other tail is refused rather than dropped."""
    if not tail:
        return []
    m = _REWORDED.match(tail)
    if m is None:
        raise MigrationError(f"{LESSONS_FILE}:{line + 1}: a heading tail the converter can't read: {tail!r}")
    return [{"date": m.group(1), "why": "reworded"}]


def _bullets(lines: list[str]) -> list[tuple[str | None, list[str]]]:
    """(group line, the bullet's lines without their marks) for each bullet, in order."""
    out: list[tuple[str | None, list[str]]] = []
    group = None
    for number, line in enumerate(lines, start=1):
        if line.startswith("- "):
            out.append((group, [line[2:]]))
        elif line.startswith("  ") and out and line.strip():
            out[-1][1].append(line[2:])
        elif line.startswith("**") and line.endswith("**"):
            group = line
        elif line:
            raise MigrationError(f"{GAPS_FILE}: line {number} of its list is not a bullet or a group: {line[:60]}")
    return out


def gaps(text: str, hand: Hand) -> tuple[str, list[Record], list[str]]:
    """The Known gaps file's head and its gaps: a title from the bold lead or the hand file, the red gate when the
    prose names one, and the kind and the closing step only from the hand file."""
    lines = text.split("\n")
    first = next((i for i, line in enumerate(lines) if line.startswith("**") and line.endswith("**")), None)
    if first is None:
        raise MigrationError(f"{GAPS_FILE}: no group line, so not today's form (a generated file, say)")
    head, out, listed = "\n".join(lines[:first]) + "\n", [], []
    for _group, body_lines in _bullets(lines[first:]):
        body = "\n".join(body_lines) + "\n"
        key = body[:GAP_KEY_CHARS]
        lead = _GAP_LEAD.match(body)
        title = lead.group(1).strip().rstrip(",:;").strip() if lead else hand.titles.get(f"gap:{key}")
        if title is None:
            raise MigrationError(f"the gap beginning {key!r} has no bold lead and no hand title")
        if lead is None:
            listed.append(f"hand title: gap {key!r}: {title}")
        gate = _RED_GATE.search(body)
        slug = slugify(title)
        raw: dict[str, object] = {"id": slug, "slug": slug, "title": title, "date": UNKNOWN}
        raw |= {"kind": hand.kinds.get(slug, UNKNOWN), "gate": gate.group(1) if gate else hand.gates.get(slug, UNKNOWN)}
        listed += [
            f"hand {name}: gap {slug}: {given[slug]}"
            for name, given in (
                ("kind", hand.kinds),
                ("gate", {} if gate else hand.gates),
                ("closes_at", hand.closes_at),
            )
            if slug in given
        ]
        raw |= {"closes_at": hand.closes_at.get(slug, UNKNOWN)}
        out.append(_record(GAP, "gaps", "docs/known_gaps/", raw, body))
    return head, out, listed


def backlog(text: str, hand: Hand) -> tuple[str, list[Record], list[str]]:
    """The backlog's head and its rows: id, rule, check and lands-with cells, and the status its prose states, or,
    where the prose states none, the one the hand file gives (each listed). A hand status for a row whose prose
    states one is refused: the prose is the owner until the presentation commit."""
    head, sep, table = text.partition(BACKLOG_HEAD)
    if not sep:
        raise MigrationError(f"{BACKLOG_FILE}: no table headed as today's")
    out, listed = [], []
    for line in table.split("\n")[:-1]:
        cells = line[2:-2].split(" | ")
        if not (line.startswith("| B") and line.endswith(" |") and len(cells) in (3, 4)):
            raise MigrationError(f"{BACKLOG_FILE}: a row that is not three or four cells: {line[:60]}")
        ident, rule, check = cells[:3]
        lands_with = cells[3] if len(cells) == 4 else None
        status, done_in = stated_status(check, lands_with)
        if ident in hand.statuses and status != UNKNOWN:
            raise MigrationError(f"{BACKLOG_FILE}: the hand file gives {ident} a status, but its prose states {status}")
        if ident in hand.statuses:
            status, done_in = hand.statuses[ident], hand.done_in.get(ident)
            listed.append(f"hand status: backlog {ident}: {status}" + (f", done in {done_in}" if done_in else ""))
        raw: dict[str, object] = {"id": ident, "slug": slugify(rule), "title": rule, "date": UNKNOWN, "rule": rule}
        raw |= {"lands_with": lands_with or UNKNOWN, "status": status}
        if done_in:
            raw["done_in"] = done_in
        out.append(_record(BACKLOG, "backlog", "docs/standards_backlog/", raw, check + "\n"))
    return head, out, listed


def migrate(files: Mapping[str, str], hand: Hand) -> Migration:
    """Today's four files, as records and headers, with the listing of every hand title and unknown field."""
    logs = {
        rel[len(DECISION_LOGS) : -3]: text
        for rel, text in files.items()
        if rel.startswith(DECISION_LOGS) and rel.endswith(".md") and "/" not in rel[len(DECISION_LOGS) :]
    }
    lesson_head, lesson_records = lessons(files[LESSONS_FILE])
    gap_head, gap_records, gap_listed = gaps(files[GAPS_FILE], hand)
    backlog_head, backlog_records, backlog_listed = backlog(files[BACKLOG_FILE], hand)
    decision_heads, decision_records, decision_listed = build(logs, hand)
    records = [*lesson_records, *decision_records, *gap_records, *backlog_records]
    headers = {
        "docs/lessons/_header.md": lesson_head,
        "docs/known_gaps/_header.md": gap_head,
        "docs/standards_backlog/_header.md": backlog_head,
        **decision_heads,
    }
    unknown = [
        f"unknown: {r.path}: {k}" for r in records if r.family != "decisions" for k, v in r.meta.items() if v == UNKNOWN
    ]
    return Migration(records, headers, [*decision_listed, *gap_listed, *backlog_listed, *unknown])
