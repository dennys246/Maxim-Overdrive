"""Record ids no two branches may share, and lesson citations that must resolve.

Parallel sessions add decisions and lessons on their own branches, and the owner merges them on GitHub. Two branches
can take the same next number and both pass their own gate. This check catches the collision on the first gate that
sees both, with a message that says who renumbers.

**Decisions and lessons** are records, one file each (``docs/design/decisions/<log>/``, ``docs/lessons/``;
``docs/design/records_layout.md`` §3): two records with one id in a family fail, naming both and who renumbers. A
decision family is an id **prefix across every log**. ``D`` is used by two designs (``sem_stimuli`` D1-D15 and
``world_model`` D20 onward); holding the prefix unique keeps a bare citation like "D3" unambiguous. A cross-listed
decision is one record with ``also_in``; a decision whose id is a slug (a restating or id-less row) is unique within
its log's directory, which its path already holds.

**Phase 3 items.** Every table row of ``docs/roadmap.md`` whose first cell is an ``OD-<letters><n>`` id
(``OD-I13``) is an item, and each id is defined once.

Citations of decisions and items are not resolved: Maxim's own decision ids (``D53``) and frozen pre-registrations
use the same shapes, so a bare ``D36`` can't be told apart from one of ours. A renumber's citations are the author's
to move, and a green check doesn't say the renumber is complete: a missed citation still resolves to the other
branch's record.

**Lesson citations.** A citation of a lesson number no record holds fails. The spellings read: ``lesson N``,
``Lesson N``, ``lessons N and N``, ``lessons N, N and N``, en-dash ranges ``lessons N``-to-``N`` and ``lessons N to N``
(both ends), ``lesson §N``, and the file name followed by ``§N``, ``N``, ``::N`` or ``§N, §N``. A four-digit number
after a separator ends the list, so ``lesson 24, 2026-11-20`` cites lesson 24 only. They are read in ``docs/**/*.md``
and in the ``reason=`` strings of ``tests/*.py``. Files listed in any ``freeze.sha256`` are skipped: they can never be
edited, so a renumber must leave them alone. With no lesson records, every citation is a finding: a moved directory
must not turn the check off.

The backlog's B-ids are not checked here: ``lint_guards`` already refuses a backlog row defined twice, and one rule
has one owner.
"""

from __future__ import annotations

import ast
import posixpath
import re
from collections import defaultdict
from pathlib import PurePosixPath

from records import Record, family_of, id_key, load_records

ROADMAP = "docs/roadmap.md"
_DECORATION = re.compile(r"[`*]")
_ROADMAP_ID = re.compile(r"^(OD-[A-Z]+\d+[a-z]?)$")
_ROW = re.compile(r"^\|\s*([^|]+?)\s*\|")
_GAP = r"(?:[ \t]+|[ \t]*\n[ \t]*)"  # whitespace that never crosses a blank line
_SEP_GAP = r"[ \t]*(?:\n[ \t]*)?"  # the same, but possibly none, after a list separator (an en-dash range)
CITATION = re.compile(
    rf"\b[Ll]essons?{_GAP}(?:§[ \t]*)?(\d+(?:[ \t]*(?:,|and|\u2013|-|to){_SEP_GAP}(?!\d{{4}})(?:§[ \t]*)?\d+)*)"
    rf"|lessons_maxim_in_games\.md`?(?:::|[ \t]*§?[ \t]*)(\d+(?:[ \t]*(?:,|and|\u2013){_SEP_GAP}§[ \t]*\d+)*)"
)


def family_records(files: dict[str, str], family: str) -> list[Record]:
    """The family's records among ``files``; a record the reader refuses is lint_records' finding, not this one's."""
    mine = {rel: text for rel, text in files.items() if (f := family_of(rel)) is not None and f.name == family}
    return load_records(mine)[0]


def duplicate_records(records: list[Record], family: str) -> list[str]:
    """Two records with one id in a family (records_layout §5), naming both. A decision's slug id is unique only within
    its log's directory (§5), so it is held by its path there, and only numbered ids are held across logs here."""
    by_id: dict[str, list[str]] = defaultdict(list)
    for r in records:
        if family != "decisions" or id_key(r.id)[0] == 0:
            by_id[r.id].append(r.path)
    return [
        f"{family} id {ident} is held by {len(paths)} records ({', '.join(sorted(paths))}): two branches took the same "
        f"id. On a branch, the one merged second runs `scripts/records.py renumber {ident}=<next free id>`; on main, "
        f"a fresh branch runs `renumber --merged <PR> {ident}=<next free id>` for the PR whose merge added the second "
        "(`git log --merges --first-parent --format=%s -1 --diff-filter=A -- <its path>` names it)"
        for ident, paths in sorted(by_id.items(), key=lambda kv: id_key(kv[0]))
        if len(paths) > 1
    ]


def check_decisions(files: dict[str, str]) -> list[str]:
    return duplicate_records(family_records(files, "decisions"), "decisions")


def roadmap_items(text: str) -> list[tuple[str, int, str]]:
    """(id, line number, row) of each Phase 3 item in the roadmap's text: a table row whose first cell is an
    ``OD-<letters><n>`` id."""
    out = []
    for number, line in enumerate(text.splitlines(), start=1):
        m = _ROW.match(line)
        cell = _ROADMAP_ID.match(_DECORATION.sub("", m.group(1)).strip()) if m else None
        if cell is not None:
            out.append((cell.group(1), number, line))
    return out


def check_roadmap_ids(files: dict[str, str]) -> list[str]:
    """Phase 3 items (``OD-I13``) are numbered in parallel by branches too: each is one row of the roadmap."""
    seen: dict[str, list[int]] = defaultdict(list)
    for ident, number, _ in roadmap_items(files.get(ROADMAP, "")):
        seen[ident].append(number)
    return [
        f"{ROADMAP}: item {ident} is defined {len(lines)} times (lines {', '.join(map(str, lines))}): two branches "
        "took the same id; the one merged second renumbers its own item and its own citations"
        for ident, lines in sorted(seen.items())
        if len(lines) > 1
    ]


def cited_lessons(text: str) -> list[tuple[int, int]]:
    """(lesson number, line) for every citation in the text; a range cites both ends."""
    out: list[tuple[int, int]] = []
    for m in CITATION.finditer(text):
        line = text.count("\n", 0, m.start()) + 1
        numbers = m.group(1) or m.group(2)
        out.extend((int(n), line) for n in re.findall(r"\d+", numbers))
    return out


def _reason_strings(source: str) -> list[tuple[str, int]]:
    """The constant ``reason=`` strings of a test module, with their lines."""
    tree = ast.parse(source)  # a syntax error fails the lint loudly, as ruff and pytest also report it
    out: list[tuple[str, int]] = []
    for node in ast.walk(tree):
        if (
            isinstance(node, ast.keyword)
            and node.arg == "reason"
            and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, str)
        ):
            out.append((node.value.value, node.value.lineno))
    return out


def frozen_files(files: dict[str, str]) -> set[str]:
    """Every file a ``freeze.sha256`` manifest lists, as a repository path."""
    frozen: set[str] = set()
    for rel, text in files.items():
        if PurePosixPath(rel).name != "freeze.sha256":
            continue
        base = PurePosixPath(rel).parent
        for line in text.splitlines():
            parts = line.split()
            if len(parts) == 2 and not line.startswith("#") and ":" not in parts[1]:
                frozen.add(posixpath.normpath(str(base / parts[1])))
    return frozen


def _citations(files: dict[str, str]) -> list[tuple[int, str, int]]:
    """(lesson, file, line) for every citation in scope."""
    frozen = frozen_files(files)
    out: list[tuple[int, str, int]] = []
    for rel in sorted(files):
        if rel in frozen:
            continue
        if rel.startswith("docs/") and rel.endswith(".md"):
            out.extend((n, rel, line) for n, line in cited_lessons(files[rel]))
        elif rel.startswith("tests/") and rel.endswith(".py"):
            for text, start in _reason_strings(files[rel]):
                out.extend((n, rel, start + line - 1) for n, line in cited_lessons(text))
    return out


def check_lessons(files: dict[str, str]) -> list[str]:
    records = family_records(files, "lessons")
    return duplicate_records(records, "lessons") + _unresolved(files, {int(r.id) for r in records})


def _unresolved(files: dict[str, str], known: set[int]) -> list[str]:
    problems = []
    for n, rel, line in _citations(files):
        if n not in known:
            problems.append(
                f"{rel}:{line}: cites lesson {n}, which no lesson has: cite an existing lesson, or add the lesson in "
                "the same branch"
            )
    return problems


def check_ids(files: dict[str, str]) -> list[str]:
    """Every finding: decision and roadmap ids taken twice, lessons numbered twice, and citations that don't resolve."""
    return check_decisions(files) + check_roadmap_ids(files) + check_lessons(files)
