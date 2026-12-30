"""Standards check 3: guard citations (AGENTS.md, "Engineering standards").

Every rule bullet under AGENTS.md's "Engineering standards" (and its first principle) has a row, under its bold title,
in ``GUARDS`` (docs/standards_guards.md, O292), and the row names files that exist (``path``, or ``path::symbol`` where
the symbol appears as a whole word outside comments, and, in a ``.py`` file, as a definition) and/or backlog rows
(``B7``), the records in docs/standards_backlog/. A row whose title matches no rule, a title listed twice and a rule
still carrying its own ``Guard:`` are refused, so each guard has one place. A rule section holds only what the lint
reads (headings, paragraphs, bullet lists and quotes, owner, 2026-12-29), so no rule goes uncounted: a block, inline
form or line outside that allowlist is refused (unread_forms), and so is a rule-shaped block the lint would not read as
one (stray_rules): a top-level bullet list marked other than '-', or a heading or paragraph opening in bold anywhere but
as a top-level item's first. A rule whose only guards are documents must also cite a backlog row: a document is not a
check. The counts returned say how many rules a check enforces, how many of those also cite a backlog row (partly
checked: the check holds part of the rule, the row the rest) and how many only review holds, so no number hides (B35).
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from itertools import accumulate
from pathlib import Path
from typing import Literal

from lint_agent_docs import INSTRUCTIONS
from lint_markers import MARKDOWN
from markdown_it.token import Token
from records import BY_NAME, load_records

# Every rule in these sections must name its guard. Honesty comes first in AGENTS.md, and the lint reads it too.
STANDARDS_HEADINGS = ("## First principle: brutal honesty", "## Engineering standards")
GUARDS = "docs/standards_guards.md"
# Any spelling of an inline guard, searched in the text Markdown shows (_guard_line), so a rule can't carry one the
# table never sees.
INLINE_GUARD = re.compile(r"\bguards?\s*[:\uff1a]", re.IGNORECASE)
# A table line's cells as GitHub splits them, on every pipe a backslash doesn't escape. markdown-it drops a cell past
# the header's two, as GitHub does, so the raw line is what shows a third: a guard there is one no reader sees.
CELL = re.compile(r"(?<!\\)\|")
# An inline HTML comment, whose text an agent reads though a page shows none of it.
COMMENT = re.compile(r"<!--(.*?)-->", re.DOTALL)
UNREAD = "a rule section holds only headings, paragraphs, bullet lists and quotes: a rule anywhere else goes uncounted"
# The allowlist (owner, 2026-12-29, agents_md delta 5): what a rule section may hold, since the lint reads these and an
# agent reads every byte. Containers hold lines without being read themselves; a link may carry no title.
CONTAINERS = frozenset({"bullet_list_open", "list_item_open", "blockquote_open"})
READ_BLOCKS = CONTAINERS | {
    "bullet_list_close",
    "list_item_close",
    "blockquote_close",
    "paragraph_open",
    "paragraph_close",
    "heading_open",
    "heading_close",
    "inline",
}
READ_INLINE = frozenset(
    {
        "text",
        "code_inline",
        "softbreak",
        "hardbreak",
        "strong_open",
        "strong_close",
        "em_open",
        "em_close",
        "s_open",
        "s_close",
        "link_open",
        "link_close",
    }
)
# A line holding only container marks ('>', a bullet) and spaces holds nothing an agent reads as text.
MARKS_ONLY = re.compile(r"[\s>]*(?:[-*+](?:[\s>]*))?")
STRAY = "write a rule as a '- **Title.**' bullet, so the lint reads it"
Held = Literal["checked", "partly", "review_only"]
PATH_REF = re.compile(r"`([^`]+)`")
BACKLOG_REF = re.compile(r"\bB(\d+)\b")
COMMENT_PREFIX = {".py": "#", ".toml": "#", ".sh": "#", ".yml": "#", ".yaml": "#", ".gitignore": "#", ".gd": "#"}


def _source_lines(text: str) -> list[str]:
    """The text's lines as markdown-it counts them: a CR, an LF or a CRLF ends one, and nothing else does."""
    return text.replace("\r\n", "\n").replace("\r", "\n").split("\n")


def _line(tok: Token) -> int:
    """The first source line of a block token, counted from 1."""
    assert tok.map is not None  # every block and inline token markdown-it emits carries its lines
    return tok.map[0] + 1


def _shown(children: list[Token], *, raw: bool = False) -> str:
    """The text Markdown shows for an inline run: entities and escapes as the parser decodes them, code spans in
    backticks, emphasis, strikethrough and link marks dropped, format characters (a zero-width space, a soft hyphen)
    dropped, and each line break a newline, so a newline counts the source lines a match sits below its block's first,
    except a break inside a code span, which markdown-it folds into a space, or, without ``raw``, inside an image, whose
    text is dropped (X4-4). HTML (a comment, a tag) shows nothing; with ``raw``, a comment's text and an image's alt
    text count too, as an agent reading the file's bytes sees them. Not lint_markers._inline_text, which keeps raw HTML
    and drops code, since a marker quoted in code is allowed: each reads for its own check."""
    text = []
    for child in children:
        if child.type == "text":
            text.append(child.content)
        elif child.type == "code_inline":
            text.append(f"`{child.content}`")
        elif child.type in ("softbreak", "hardbreak"):
            text.append("\n")
        elif child.type == "html_inline":
            inner = COMMENT.fullmatch(child.content) if raw else None
            text.append(inner.group(1) if inner else "\n" * child.content.count("\n"))
        elif child.type == "image" and raw:
            text.append(_shown(child.children or [], raw=raw))
    return "".join(c for c in "".join(text) if unicodedata.category(c) != "Cf")


def _title(inline: Token) -> str | None:
    """A rule's bold title: the shown text of the bold run its paragraph opens with, to the close that matches it (a
    bold run inside it is part of it), or None if it opens otherwise."""
    children = [c for c in inline.children or [] if c.type != "text" or c.content]
    if not children or children[0].type != "strong_open":
        return None
    depths = accumulate({"strong_open": 1, "strong_close": -1}.get(c.type, 0) for c in children)
    close = next(i for i, depth in enumerate(depths) if depth == 0)  # markdown-it closes every bold run it opens
    return _shown(children[1:close]).strip()


@dataclass
class Section:
    """A rule section: its block tokens, and the source lines it spans (0-based, as markdown-it counts them), more
    than one span when its heading appears twice."""

    tokens: list[Token] = field(default_factory=list)
    spans: list[range] = field(default_factory=list)


def _sections(instructions: str) -> dict[str, Section]:
    """Each rule section Markdown shows, from its heading to the next top-level heading of level one or two (one
    inside a blockquote or a list item ends nothing). Code and HTML blocks are tokens of their own: standards_rules
    reads no rule in one, and unread_forms refuses them."""
    tokens = MARKDOWN.parse(instructions)
    sections: dict[str, Section] = {}
    current: Section | None = None
    for i, tok in enumerate(tokens):
        if tok.type == "heading_open" and tok.level == 0 and tok.tag in ("h1", "h2"):
            assert tok.map is not None  # a heading carries its lines
            if current is not None:
                current.spans[-1] = range(current.spans[-1].start, tok.map[0])
            heading = f"## {tokens[i + 1].content}"
            current = (
                sections.setdefault(heading, Section()) if tok.tag == "h2" and heading in STANDARDS_HEADINGS else None
            )
            if current is not None:
                current.spans.append(range(tok.map[1], len(_source_lines(instructions))))
        elif current is not None:
            current.tokens.append(tok)
    return sections


def _rules(section: list[Token]) -> Iterator[tuple[int, str | None]]:
    """Each top-level '-' bullet of a section: its first line, and its title (None when its first paragraph opens
    with no bold run, or it has no paragraph first)."""
    dash = False
    for i, tok in enumerate(section):
        if tok.type in ("bullet_list_open", "ordered_list_open") and tok.level == 0:
            dash = tok.type == "bullet_list_open" and tok.markup == "-"
        elif dash and tok.type == "list_item_open" and tok.level == 1:
            opens = section[i + 1].type == "paragraph_open"
            yield _line(tok), _title(section[i + 2]) if opens else None


def standards_rules(instructions: str) -> tuple[list[tuple[int, str | None]], list[str]]:
    """Every rule in the rule sections, as (line, title), plus the sections not found or holding no rule."""
    sections = _sections(instructions)
    rules: list[tuple[int, str | None]] = []
    missing: list[str] = []
    for heading in STANDARDS_HEADINGS:
        found = list(_rules(sections[heading].tokens)) if heading in sections else []
        if not found:
            missing.append(heading)
        rules.extend(found)
    return rules, missing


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


def _table_rows(tokens: list[Token]) -> Iterator[tuple[int, bool, list[Token]]]:
    """Each table row Markdown shows: its line, whether it is a body row, and its cells' inline runs."""
    body = False
    for i, tok in enumerate(tokens):
        if tok.type in ("thead_open", "tbody_open"):
            body = tok.type == "tbody_open"
        elif tok.type == "tr_open":
            close = next(j for j in range(i, len(tokens)) if tokens[j].type == "tr_close")
            yield _line(tok), body, [t for t in tokens[i:close] if t.type == "inline"]


def _pipe_lines(tokens: list[Token]) -> Iterator[int]:
    """Lines of a top-level paragraph that open with a pipe: a reader sees them as text, not as a row of a table."""
    for tok in tokens:
        if tok.type == "inline" and tok.level == 1:
            lines = _shown(tok.children or []).split("\n")
            yield from (_line(tok) + n for n, ln in enumerate(lines) if ln.startswith("|"))


def guard_rows(table: str) -> tuple[dict[str, tuple[int, str]], list[str]]:
    """Each body row of the guards table, title -> (line, guard), plus findings: a title listed twice, a line a reader
    sees as anything but a row of two cells, a struck-through row and a second table. Markdown decides what is a row
    (markdown-it, as lint_markers reads documents), so a fence or a comment hides one and a row with a comment in a cell
    is still a row."""
    tokens = MARKDOWN.parse(table)
    source = _source_lines(table)
    rows: dict[str, tuple[int, str]] = {}
    problems = [f"{GUARDS}:{n}: not a row of two cells, '| rule | guard |'" for n in _pipe_lines(tokens)]
    tables = [_line(t) for t in tokens if t.type == "table_open"]
    problems += [f"{GUARDS}:{n}: a second table; every guard row belongs in the first" for n in tables[1:]]
    for line, body, cells in _table_rows(tokens):
        if (
            len(cells) != 2
            or len(CELL.split(source[line - 1].strip().lstrip("> \t").removeprefix("|").removesuffix("|"))) != 2
        ):
            problems.append(f"{GUARDS}:{line}: not a row of two cells, '| rule | guard |'")
            continue
        if any(c.type == "s_open" for cell in cells for c in cell.children or []):
            problems.append(f"{GUARDS}:{line}: a struck-through row reads as removed; delete it instead")
            continue
        title, guard = (_shown(c.children or []).strip() for c in cells)
        if body and title in rows:
            problems.append(f"{GUARDS}:{line}: '{title}' is listed twice; the first row stands")
        elif body:
            rows[title] = (line, guard)
    return rows, problems


def _is_stray(section: list[Token], i: int) -> bool:
    """Whether block token ``i`` of a section is shaped like a rule that standards_rules would not read: a top-level
    bullet list marked other than '-' (an ordered list is outside the allowlist, unread_forms), a heading opening in
    bold, or a paragraph opening in bold anywhere but as a top-level item's first (alone, in a blockquote, in a nested
    item, or later in a rule)."""
    tok = section[i]
    if tok.type == "bullet_list_open":
        return tok.level == 0 and tok.markup != "-"
    if tok.type == "heading_open":
        return _title(section[i + 1]) is not None
    if tok.type == "paragraph_open":
        first_of_item = i > 0 and section[i - 1].type == "list_item_open" and section[i - 1].level == 1
        return not first_of_item and _title(section[i + 1]) is not None
    return False


def stray_rules(instructions: str) -> list[str]:
    """Blocks in a rule section shaped like a rule that standards_rules would not read (_is_stray), so no rule drops
    out of the count without a finding."""
    lines = [
        _line(section[i])
        for section in (sec.tokens for sec in _sections(instructions).values())
        for i in range(len(section))
        if _is_stray(section, i)
    ]
    return [f"{INSTRUCTIONS}:{n}: {STRAY}" for n in lines]


def _unread_blocks(tokens: list[Token]) -> Iterator[int]:
    """The first line of each block outside READ_BLOCKS, once: what it holds (a table's cells, a list's items) is
    part of it, so nothing inside is reported again."""
    inside = 0  # how deep inside a refused block the walk is
    for tok in tokens:
        if inside:
            inside += tok.nesting
        elif tok.type not in READ_BLOCKS:
            yield _line(tok)
            inside = max(tok.nesting, 0)


def _unread_inline(inline: Token) -> Iterator[int]:
    """The line of each inline form the lint doesn't read (an image, inline HTML, a comment, a link's title), on the
    line it opens on (a code span's folded break aside, X4-4)."""
    line = _line(inline)
    for child in inline.children or []:
        if child.type not in READ_INLINE or child.attrGet("title") is not None:
            yield line
        line += child.content.count("\n") + (child.type in ("softbreak", "hardbreak"))


def _unread_lines(section: Section, source: list[str]) -> Iterator[int]:
    """Lines of a section no block holds, holding more than container marks: a link-reference definition, which
    makes no token, is one. A container's own lines count only through the blocks inside it."""
    held = {n for tok in section.tokens if tok.map and tok.type not in CONTAINERS for n in range(*tok.map)}
    for span in section.spans:
        yield from (n + 1 for n in span if n not in held and not MARKS_ONLY.fullmatch(source[n]))


def unread_forms(instructions: str) -> list[str]:
    """What a rule section holds outside the allowlist (READ_BLOCKS, READ_INLINE, and no line outside a block). A
    reader of the rendered page doesn't see what a comment, a fence or a link's title holds, but an agent reads the
    file's bytes, so a rule written there would bind every agent with no guard row asked of it (agents_md delta 4,
    Trust F2; the owner ruled the allowlist in, delta 5)."""
    source = _source_lines(instructions)
    lines: list[int] = []
    for section in _sections(instructions).values():
        lines.extend(_unread_blocks(section.tokens))
        lines.extend(n for tok in section.tokens if tok.type == "inline" for n in _unread_inline(tok))
        lines.extend(_unread_lines(section, source))
    return [f"{INSTRUCTIONS}:{n}: {UNREAD}" for n in sorted(set(lines))]


def _guard_line(inline: Token) -> int | None:
    """The line an inline guard sits on, searched without code marks or format characters in the shown text and then
    in what an agent reads (a comment's text and alt text too), so no spelling, line break or comment hides one."""
    for raw in (False, True):  # the shown text, where a comment splits nothing, then what an agent reads
        text = _shown(inline.children or [], raw=raw).replace("`", "")
        found = INLINE_GUARD.search(text)  # \s matches a line break, so a split guard is found
        if found is not None:
            return _line(inline) + text.count("\n", 0, found.start())
    return None


def inline_guards(instructions: str) -> list[str]:
    """Lines in a rule section where a rule carries its own guard: each guard belongs in the table, under its title."""
    lines = [
        line
        for section in (sec.tokens for sec in _sections(instructions).values())
        for tok in section
        if tok.type == "inline" and (line := _guard_line(tok)) is not None
    ]
    return [f"{INSTRUCTIONS}:{n}: a rule's guard belongs in {GUARDS}, under its title, not in the rule" for n in lines]


@dataclass(frozen=True)
class GuardCounts:
    """How the rules are held: ``checked`` by a check (``partly`` of them citing a backlog row too, B35), or
    ``review_only`` by review and a backlog row."""

    checked: int = 0
    partly: int = 0
    review_only: int = 0


def _rule_problems(where: str, cited: str, root: Path, rows: set[int]) -> tuple[list[str], Held | None]:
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
    rules, missing = standards_rules(instructions)
    problems += [f"{INSTRUCTIONS}: no '{heading}' section with rule bullets" for heading in missing]
    rows, twice = guard_rows(files.get(GUARDS, ""))
    problems += twice + stray_rules(instructions) + unread_forms(instructions) + inline_guards(instructions)
    # "checked" here counts the rules a check alone holds; GuardCounts.checked adds the partly checked ones.
    counts: dict[Held, int] = {"checked": 0, "partly": 0, "review_only": 0}
    titles: set[str] = set()
    for lineno, title in rules:
        where = f"{INSTRUCTIONS}:{lineno}"
        if title is not None and title in titles:
            problems.append(f"{where}: a second rule titled '{title}'; each rule needs its own title and row")
            continue
        if title is None or title not in rows:
            name = "a rule with no bold title" if title is None else f"'{title}'"
            problems.append(f"{where}: {name} has no row in {GUARDS} (cite a test, script or backlog row)")
            continue
        titles.add(title)
        row_line, cited = rows[title]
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
