"""Standards check 3: guard citations (AGENTS.md, "Engineering standards").

Every rule bullet under AGENTS.md's "Engineering standards" (and its first principle) has a row, under its bold title,
in ``GUARDS`` (docs/standards_guards.md, O292), and the row names files that exist (``path``, or ``path::symbol``
where the symbol appears as a whole word outside comments, and, in a ``.py`` file, as a definition) and/or backlog
rows (``B7``), the records in docs/standards_backlog/. A row whose title matches no rule, a title listed twice and a
rule still carrying its own ``Guard:`` are refused, so each guard has one place. A rule whose only guards are
documents must also cite a backlog row: a document is not a check. The counts returned say how many rules a check
enforces, how many of those also cite a backlog row (partly checked: the check holds part of the rule, the row the
rest) and how many only review holds, so no number hides (B35).
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

from lint_agent_docs import INSTRUCTIONS
from records import BY_NAME, load_records

# Every rule in these sections must name its guard. Honesty comes first in AGENTS.md, and the lint reads it too.
STANDARDS_HEADINGS = ("## First principle: brutal honesty", "## Engineering standards")
GUARDS = "docs/standards_guards.md"
TITLE = re.compile(r"- \*\*(.+?)\*\*")
ROW = re.compile(r"^\| (.+?) \| (.+) \|$")
PATH_REF = re.compile(r"`([^`]+)`")
BACKLOG_REF = re.compile(r"\bB(\d+)\b")
COMMENT_PREFIX = {".py": "#", ".toml": "#", ".sh": "#", ".yml": "#", ".yaml": "#", ".gitignore": "#", ".gd": "#"}


def standards_bullets(instructions: str) -> tuple[list[tuple[int, str]], list[str]]:
    """Top-level bullets in every rule section, joined across continuation lines, plus the sections not found."""
    lines = instructions.splitlines()
    bullets: list[tuple[int, str]] = []
    missing: list[str] = []
    for heading in STANDARDS_HEADINGS:
        start = next((i for i, ln in enumerate(lines) if ln.strip() == heading), None)
        if start is None:
            missing.append(heading)
            continue
        section: list[tuple[int, str]] = []
        for i in range(start + 1, len(lines)):
            ln = lines[i]
            if ln.startswith("## "):
                break
            if ln.startswith("- "):
                section.append((i + 1, ln))
            elif section and ln.startswith("  ") and ln.strip():
                section[-1] = (section[-1][0], section[-1][1] + " " + ln.strip())
        if not section:
            missing.append(heading)
        bullets.extend(section)
    return bullets, missing


def _code_text(path: Path) -> str:
    """The file without comment lines or trailing comments, so a guard can't be satisfied by a remark about it."""
    prefix = COMMENT_PREFIX.get(path.suffix or path.name)
    lines = path.read_text().splitlines()
    if prefix is None:
        return "\n".join(lines)
    return "\n".join(re.split(rf"(?:^|\s){re.escape(prefix)}", ln, maxsplit=1)[0] for ln in lines)


def symbol_present(path: Path, symbol: str) -> bool:
    name = symbol.rsplit(".", maxsplit=1)[-1]
    text = _code_text(path)
    word = rf"(?<![\w-]){re.escape(name)}(?![\w-])"
    if path.suffix == ".py":
        return (
            re.search(rf"^\s*(?:def|class|async\s+def)\s+{re.escape(name)}\b|^\s*{re.escape(name)}\s*[:=]", text, re.M)
            is not None
        )
    return re.search(word, text) is not None


def _path_problem(root: Path, ref: str) -> str | None:
    path, _, symbol = ref.partition("::")
    target = root / path
    if not target.exists():
        return f"guard {path} does not exist"
    if symbol and not target.is_file():
        return f"guard {path} is a directory, so ::{symbol} can't be checked"
    if symbol and not symbol_present(target, symbol):
        return f"guard {path} has no {symbol} outside comments"
    return None


def backlog_numbers(files: Mapping[str, str]) -> list[int]:
    """Every backlog row's number, from the records under ``docs/standards_backlog/`` among ``files`` (the tracked
    files, as every check reads them). A record the reader refuses is lint_records' finding."""
    return [int(r.id[1:]) for r in load_records(files)[0] if r.family == "backlog"]


def guard_rows(table: str) -> tuple[dict[str, tuple[int, str]], list[str]]:
    """Each row of the guards table, title -> (line, guard), plus the titles listed twice."""
    rows: dict[str, tuple[int, str]] = {}
    problems: list[str] = []
    for lineno, line in enumerate(table.splitlines(), 1):
        m = ROW.match(line)
        if m is None or m.group(1) == "Rule":
            continue
        if m.group(1) in rows:
            problems.append(f"{GUARDS}:{lineno}: '{m.group(1)}' is listed twice; the first row stands")
            continue
        rows[m.group(1)] = (lineno, m.group(2))
    return rows, problems


@dataclass(frozen=True)
class GuardCounts:
    """How the rules are held: ``checked`` by a check (``partly`` of them citing a backlog row too, B35), or
    ``review_only`` by review and a backlog row."""

    checked: int = 0
    partly: int = 0
    review_only: int = 0


def _rule_problems(where: str, cited: str, root: Path, rows: set[int]) -> tuple[list[str], str | None]:
    """The findings for one rule's guard, and what holds it: "checked", "partly" (a check and a backlog row) or
    "review_only"; None when the guard names nothing."""
    paths = PATH_REF.findall(cited)
    refs = [int(b) for b in BACKLOG_REF.findall(PATH_REF.sub("", cited))]
    if not paths and not refs:
        return [f"{where}: the guard names neither a `path` nor a backlog row"], None
    problems = [f"{where}: {p}" for ref in paths if (p := _path_problem(root, ref))]
    problems += [f"{where}: backlog row B{b} is not in docs/standards_backlog/" for b in refs if b not in rows]
    if any(not p.partition("::")[0].startswith("docs/") for p in paths):
        return problems, "partly" if refs else "checked"
    if not refs:
        problems.append(f"{where}: only documents guard this rule; cite the backlog row that will check it")
    return problems, "review_only"


def _duplicate_ids(files: Mapping[str, str]) -> tuple[list[str], set[int]]:
    ids = backlog_numbers(files)
    # Branches add rows in parallel; a merge that keeps two rows with one id would let a guard cite the wrong row.
    problems = [
        f"{BY_NAME['backlog'].root}: backlog row B{b} is defined {ids.count(b)} times: the branch merged second runs "
        f"`scripts/records.py renumber B{b}=<next free id>`"
        for b in sorted(set(ids))
        if ids.count(b) > 1
    ]
    return problems, set(ids)


def check_guards(instructions: str, files: Mapping[str, str], root: Path) -> tuple[list[str], GuardCounts]:
    """Findings, plus how the rules are held. ``files`` are the tracked files, which hold the guards table and the
    backlog's records; ``root`` is where a guard's path must exist."""
    problems, ids = _duplicate_ids(files)
    bullets, missing = standards_bullets(instructions)
    problems += [f"{INSTRUCTIONS}: no '{heading}' section with rule bullets" for heading in missing]
    rows, twice = guard_rows(files.get(GUARDS, ""))
    problems += twice
    counts = {"checked": 0, "partly": 0, "review_only": 0}
    titles = set()
    for lineno, text in bullets:
        where = f"{INSTRUCTIONS}:{lineno}"
        title = TITLE.match(text)
        if "Guard:" in text:
            problems.append(f"{where}: a rule's guard belongs in {GUARDS}, under its title, not in the rule")
        if title is None or title.group(1) not in rows:
            name = "a rule with no bold title" if title is None else f"'{title.group(1)}'"
            problems.append(f"{where}: {name} has no row in {GUARDS} (cite a test, script or backlog row)")
            continue
        titles.add(title.group(1))
        row_line, cited = rows[title.group(1)]
        found, kind = _rule_problems(f"{GUARDS}:{row_line}", cited, root, ids)
        problems += found
        if kind is not None:
            counts[kind] += 1
    problems += [
        f"{GUARDS}:{line}: '{name}' matches no rule in {INSTRUCTIONS}"
        for name, (line, _) in rows.items()
        if name not in titles
    ]
    held = GuardCounts(counts["checked"] + counts["partly"], counts["partly"], counts["review_only"])
    return problems, held
