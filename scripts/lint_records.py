"""Standards check 10: the shared records (``docs/design/records_layout.md`` §7).

``check_records`` refuses:

- a record ``records.read_record`` refuses, or whose file name disagrees with its ``id`` and ``slug``;
- a change §4 doesn't allow, compared with the base: a decision changed or deleted; a lesson deleted, or changed
  outside its body, title and section, or changed without a new ``amended`` entry, or with its trail cut; a backlog
  row deleted or changed outside its body, ``lands_with``, ``status`` and ``done_in``; any record's id or slug
  changed. A duplicate's rename is allowed while the base holds two records with that id and the branch leaves
  one (§5);
- once the base holds records (the migration has landed), an ``unknown`` or an ``amended_by_external`` in a record
  the base doesn't hold;
- a lesson cited in a line added under ``docs/maxim_upstream/`` that the base doesn't hold (§5);
- a generated file that differs from its regeneration, naming what to edit: its record, or its ``_header.md`` (§6);
- a relation naming an unknown decision, path, section or external ruling, and a cycle among relations;
- a record over its family's word budget (§6, RL4).

The comparison is refused during an uncommitted merge, when the working tree holds ``main``'s incoming lines as if
they were the branch's (RL12).
"""

from __future__ import annotations

import argparse
import os
import re
import sys
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from lint_ids import cited_lessons, frozen_files
from lint_repo import tracked_text_files
from records import BY_NAME, Record, load_records, stated_status, words
from records_fields import UNKNOWN
from records_git import Git
from records_index import edit_found, generate, headers_of, logs_of

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = "docs/maxim_upstream/"
# What the comparison reads at the base: the record directories, the lessons file and the upstream drafts.
BASE_PATHS = (
    "docs/lessons/",
    "docs/design/decisions/",
    "docs/known_gaps/",
    "docs/standards_backlog/",
    "docs/maxim_upstream/",
    "docs/lessons_maxim_in_games.md",
)
LESSON_CHANGES = {"body", "title", "section", "amended"}
BACKLOG_CHANGES = {"body", "lands_with", "status", "done_in"}
_SECTION_OF = re.compile(r"^(?P<path>\S+?)(?: §(?P<section>[\w.]+))?$")


@dataclass(frozen=True)
class Base:
    """What the comparison reads at the base: its files (records, generated files, upstream drafts, lessons)."""

    files: Mapping[str, str]


def _by_path(records: list[Record]) -> dict[str, Record]:
    return {r.path: r for r in records}


def _fields(record: Record) -> dict[str, object]:
    """A record's comparable content: its front matter and its body."""
    return {**record.meta, "body": record.body}


def _changed(old: Record, new: Record) -> set[str]:
    before, after = _fields(old), _fields(new)
    return {k for k in before.keys() | after.keys() if before.get(k) != after.get(k)}


def _lesson_change(old: Record, new: Record, changed: set[str]) -> list[str]:
    if changed - LESSON_CHANGES:
        return [
            f"{new.path}: a lesson may change only its body, title and section, not {sorted(changed - LESSON_CHANGES)}"
        ]
    trail_old, trail_new = old.maps("amended"), new.maps("amended")
    if trail_new[: len(trail_old)] != trail_old:
        return [f"{new.path}: a lesson's amended trail only grows; the branch cut or rewrote it"]
    if changed - {"amended"} and len(trail_new) == len(trail_old):
        return [f"{new.path}: a lesson changed without a new amended entry (a date and a one-line why)"]
    return []


def _change_problems(old: Record, new: Record) -> list[str]:
    """What §4 refuses in one record changed since the base."""
    changed = _changed(old, new)
    if not changed:
        return []
    if new.family == "decisions":
        return [f"{new.path}: a decision never changes; a new ruling is a new record (records_layout §4)"]
    if new.family == "lessons":
        return _lesson_change(old, new, changed)
    if new.family == "backlog" and changed - BACKLOG_CHANGES:
        return [f"{new.path}: a backlog row may change only its body, lands_with, status and done_in"]
    return []


def _duplicate_fix(old: Record, base: list[Record], branch: list[Record]) -> bool:
    """The one rename allowed (§5): the base holds two records with this id in its family, and the branch one."""

    def count(records: list[Record]) -> int:
        return sum(1 for r in records if r.family == old.family and r.id == old.id)

    return count(base) == 2 and count(branch) == 1


def changes(base: list[Record], branch: list[Record]) -> list[str]:
    """Every change §4 refuses between the base's records and the branch's, and what only the migration may write."""
    now, problems = _by_path(branch), []
    migrated = bool(base)
    for old in base:
        new = now.get(old.path)
        if new is None and old.family not in ("gaps",) and not _duplicate_fix(old, base, branch):
            problems.append(f"{old.path}: a {BY_NAME[old.family].format.name} is never deleted or renamed (§4)")
        elif new is not None:
            problems += _change_problems(old, new)
            problems += [f"{new.path}: {k} became unknown; only the migration writes unknown (§4)" for k, v in
                         new.meta.items() if v == UNKNOWN and old.meta.get(k) != UNKNOWN]  # fmt: skip
    was = {r.path for r in base}
    for new in branch:
        if migrated and new.path not in was:
            problems += [f"{new.path}: {k} is unknown, but only a migrated record may hold unknown" for k, v in
                         new.meta.items() if v == UNKNOWN]  # fmt: skip
            if new.family == "decisions" and new.maps("amended_by_external"):
                problems.append(
                    f"{new.path}: only the migration writes amended_by_external; a later ruling is a record"
                )
    return problems


def _base_lessons(base: Base) -> set[int]:
    records, _ = load_records(base.files)
    ids = {int(r.id) for r in records if r.family == "lessons"}
    return ids or {
        int(n) for n in re.findall(r"^### (\d+)\.", base.files.get("docs/lessons_maxim_in_games.md", ""), re.M)
    }


def upstream_citations(files: Mapping[str, str], base: Base) -> list[str]:
    """A lesson may be cited under ``docs/maxim_upstream/`` only once it is on the base (§5)."""
    known, problems = _base_lessons(base), []
    for rel in sorted(files):
        if not (rel.startswith(UPSTREAM) and rel.endswith(".md")):
            continue
        before = {n for n, _ in cited_lessons(base.files.get(rel, ""))}
        for n, line in cited_lessons(files[rel]):
            if n not in before and n not in known:
                problems.append(f"{rel}:{line}: cites lesson {n}, which is not on the base; cite it once it merges")
    return problems


HAND_EDIT = "a hand edit. Move it into its record or _header.md, then run `scripts/records.py index`"


def generated(files: Mapping[str, str], records: list[Record]) -> list[str]:
    """Every generated file must equal its regeneration. One that differs is stale (run ``index``) when nothing but
    ``index`` wrote it, and holds a hand edit otherwise (``records_index.edit_found``, the one rule ``index`` refuses
    by too)."""
    out, problems = generate(records, headers_of(files))
    known = [out]  # outside a merge any unsealed body is an edit; the generations only choose the message
    for path, text in sorted(out.items()):
        have = files.get(path)
        if have is None:
            problems.append(f"{path} is missing: run `scripts/records.py index`")
        elif have != text:
            edit = edit_found(path, have, known, merging=False)
            how = f"it {edit}: {HAND_EDIT}" if edit else "it is stale: run `scripts/records.py index`"
            problems.append(f"{path} differs from its regeneration: {how}")
    return problems


def _section_exists(text: str, section: str) -> bool:
    return re.search(rf"^#{{1,6}} {re.escape(section)}(?:[.\s]|$)", text, re.M) is not None


def moved_paths(decisions: list[Record]) -> dict[str, str]:
    """Every path a decision moved, old to new (records_layout §4, ``moves``)."""
    return {str(m["from"]): str(m["to"]) for r in decisions for m in r.maps("moves")}


def resolve(path: str, files: Mapping[str, str], moved: Mapping[str, str]) -> str:
    """``path`` as the tree holds it now: followed through the moves while the tree lacks it, at most once each."""
    for _ in range(len(moved)):
        if path in files or path not in moved:
            break
        path = moved[path]
    return path


def _move_problems(decisions: list[Record], files: Mapping[str, str], moved: Mapping[str, str]) -> list[str]:
    """A move is real: its old path is gone from the tree and its new path is in it, or moved on by a later ruling."""
    return [
        f"{r.path}: moves {m['from']} to {m['to']}, but "
        + (f"{m['from']} is still in the tree" if m["from"] in files else f"{m['to']} is no file in the tree")
        for r in decisions
        for m in r.maps("moves")
        if m["from"] in files or resolve(str(m["to"]), files, moved) not in files
    ]


def _relation_targets(r: Record, ids: set[str], files: Mapping[str, str], moved: Mapping[str, str]) -> list[str]:
    problems = [
        f"{r.path}: {rel} names {t}, which no decision record holds"
        for rel in ("supersedes", "amends", "confirms", "corrects")
        for t in r.strings(rel)
        if t not in ids
    ]
    for entry in r.strings("restates"):
        m = _SECTION_OF.match(entry)
        if entry in ids:
            continue
        path = resolve(m.group("path"), files, moved) if m else ""
        if m is None or path not in files:
            problems.append(f"{r.path}: restates {entry}, which is neither a decision id nor a repository path")
        elif m.group("section") and not _section_exists(files[path], m.group("section")):
            problems.append(f"{r.path}: restates {entry}, but {m.group('path')} has no section §{m.group('section')}")
    for e in r.maps("amended_by_external"):
        text = files.get(str(e["path"]))
        if text is None or not re.search(rf"^\| {re.escape(str(e['ruling']))} \|", text, re.M):
            problems.append(
                f"{r.path}: amended_by_external names ruling {e['ruling']} of {e['path']}, which doesn't exist"
            )
    return problems


def relations(records: list[Record], files: Mapping[str, str]) -> list[str]:
    """Every relation names something that exists, and no ruling reaches itself through them."""
    decisions = [r for r in records if r.family == "decisions"]
    ids = {r.id for r in decisions}
    moved = moved_paths(decisions)
    problems = _move_problems(decisions, files, moved) + [
        p for r in decisions for p in _relation_targets(r, ids, files, moved) + _owner_sections(r, files, moved)
    ]
    edges: dict[str, set[str]] = defaultdict(set)
    for r in decisions:
        for rel in ("supersedes", "amends", "confirms", "corrects", "restates"):
            edges[r.id] |= {t for t in r.strings(rel) if t in ids}
    return problems + [f"decision {c} reaches itself through its relations" for c in _cycles(edges)]


def _owner_sections(record: Record, files: Mapping[str, str], moved: Mapping[str, str]) -> list[str]:
    """Each owner-section entry (RL16) is one of the record's own logs and names a document that exists (R3's A2),
    and each wording is one of its other logs' (DA2): a stray entry never renders, and a decision never changes."""
    out = []
    for entry in record.maps("owner_section"):
        if entry["log"] not in logs_of(record):
            out.append(f"{record.path}: owner_section names log {entry['log']}, which doesn't list this decision")
        if resolve(str(entry["path"]), files, moved) not in files:
            out.append(f"{record.path}: owner_section's path {entry['path']} is no file in the tree")
    worded = [str(w["log"]) for w in record.maps("wordings")]
    for log in worded:  # another log's wording, once each (R3's DA2): an entry under its own log hides the body
        if log not in record.strings("also_in") or worded.count(log) > 1:
            out.append(f"{record.path}: wordings names log {log}, which isn't one of its other logs or is named twice")
    return out


def stated_in_prose(records: list[Record]) -> list[str]:
    """From the presentation commit a backlog row's status is its field alone (§4, "One owner per fact"; R3's E1):
    prose that states one, in the check or the lands-with cell, would be a second owner nothing holds to the first."""
    out = []
    for r in records:
        if r.family != "backlog":
            continue
        lands_with = None if r.meta["lands_with"] == UNKNOWN else str(r.meta["lands_with"])
        said, _ = stated_status(r.body.rstrip("\n"), lands_with)
        if said != UNKNOWN:
            out.append(f"{r.path}: its prose states the status ({said}); set the status field and say it nowhere else")
    return out


def _cycles(edges: Mapping[str, set[str]]) -> list[str]:
    """The ids on a cycle, each reported once: a node from which a walk returns to itself."""
    found = []
    for start in sorted(edges):
        seen, stack = set(), list(edges[start])
        while stack:
            node = stack.pop()
            if node == start:
                found.append(start)
                break
            if node not in seen:
                seen.add(node)
                stack.extend(edges.get(node, ()))
    return found


def budgets(records: list[Record]) -> list[str]:
    return [
        f"{r.path}: {words(r.body)} words; a {r.family[:-1] if r.family != 'backlog' else 'backlog row'} record's "
        f"budget is {BY_NAME[r.family].budget_words} (records_layout §6)"
        for r in records
        if words(r.body) > BY_NAME[r.family].budget_words
    ]


def check_records(files: Mapping[str, str], *, base: Base | None, merging: bool) -> list[str]:
    """Every finding over the tree's records, compared with ``base`` (None: nothing to compare yet)."""
    frozen = frozen_files(dict(files))
    live = {k: v for k, v in files.items() if k not in frozen}
    records, problems = load_records(live)
    problems += stated_in_prose(records) + generated(files, records) + relations(records, files)
    problems += budgets(records)
    if base is None:
        return problems
    if merging:
        return [
            *problems,
            "records: the change check refuses to run during an uncommitted merge: commit it first (RL12)",
        ]
    base_records, _ = load_records(base.files)
    return problems + changes(base_records, records) + upstream_citations(files, base)


def main(argv: list[str] | None = None, root: Path = ROOT) -> int:
    """``python scripts/lint_records.py [--base REF]``: the check alone, against the merge base with REF (default
    ``origin/main``, as the gate's), exit 1 on any finding. The gate runs it through ``lint_standards.py``."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", default="origin/main", help="the ref whose merge base the changes are compared with")
    args = parser.parse_args(argv)
    git = Git(root, os.environ)  # the gate's own environment: it reads the repository it is run in
    files = tracked_text_files(root)
    if not git.ok("rev-parse", "--verify", "-q", f"{args.base}^{{commit}}"):
        print(f"lint_records: --base {args.base} is not a commit here; fetch it", file=sys.stderr)
        return 1
    base = Base(git.files_at(git.merge_base(args.base), BASE_PATHS))
    return report(check_records(files, base=base, merging=git.merging()))


def report(problems: list[str]) -> int:
    """Print the findings and the verdict; the exit code."""
    for p in problems:
        print(p, file=sys.stderr)
    print(f"lint_records: {'FAIL' if problems else 'PASS'} ({len(problems)} finding(s))")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
