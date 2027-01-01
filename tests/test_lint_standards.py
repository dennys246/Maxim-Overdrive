"""scripts/lint_standards.py: the checks behind the no-band-aid exemption, guard citations and the coverage ratchet."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

from tests._gitutil import git
from tests.conftest import ALL_TIERS

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str):
    """A script module by file, registered by name so the modules it imports (its siblings) resolve as they do when
    scripts/lint_standards.py runs."""
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


markers = _load("lint_markers")
_load("records_fields")  # records imports it by name
_load("records")  # lint_guards and lint_ids read the record files through it
agent_docs = _load("lint_agent_docs")  # lint_guards reads its file name from it
guards = _load("lint_guards")
sizes = _load("lint_sizes")
ratchet = _load("lint_coverage")
gitfiles = _load("lint_repo")
_load("lint_inputs")  # lint_standards imports these siblings by name
_load("gate_row")
_load("gate_rows_bodies")
_load("gate_rows_fuel")
_load("gate_rows")
_load("gate_rows_agents")  # lint_gates merges the agent line's rows (agents part 2)
_load("lint_gates")
_load("lint_contracts")
_load("lint_ids")
_load("lint_paths")
_load("lint_need_names")
_load("records_index")
_load("records_git")
_load("lint_records")
_load("lint_digest_numbers")
lint = _load("lint_standards")

ROADMAP = """\
## Phase 0: Foundations (done)
## Phase 1: The first visible tile (next)
- Temporary: src/a.py clamps glow until HDR lands.
## Phase 2: Physics breadth (later; in parallel with Phase 3)
- Temporary: src/a.py and src/b.py.
## Standing rules
- src/c.py is mentioned here, outside any phase.
"""


def test_the_roadmap_phases_parse():
    sections = markers.phase_sections(ROADMAP)
    assert {n: status for n, (status, _) in sections.items()} == {0: "done", 1: "next", 2: "later"}
    assert "src/c.py" not in sections[2][1]  # a non-phase heading ends the section
    real = markers.phase_sections((ROOT / "docs/roadmap.md").read_text())
    assert real[0][0] == "done"
    assert real[1][0] == "next"


# -- TEMPORARY markers and pragmas ------------------------------------------------------------------------------------


@pytest.mark.parametrize(
    "line",
    [
        "x = 1  # TEMPORARY(phase2): air only conducts; remove when convection lands",
        "# TEMPORARY(phase1/scene): crate hard-coded until the YAML loader exists",
        "// TEMPORARY(phase1): shader clamps glow until HDR tonemapping is set up",
        "if x:  # pragma: no cover - only reachable on Windows, which CI does not run",
        "# pragma: no cover: the branch needs a GPU that tests do not have",
    ],
)
def test_a_well_formed_marker_passes(line):
    assert markers.check_markers({"src/a.py": line}, ROADMAP) == []


@pytest.mark.parametrize(
    ("rel", "line", "complaint"),
    [
        ("src/a.py", "# TEMPORARY(soon): fix later please", "must cite a roadmap phase"),
        ("src/a.py", "# TEMPORARY(phase9): a phase that does not exist", "lacks"),
        ("src/a.py", "# TEMPORARY(phase0): a phase that is already done", "is done"),
        ("src/a.py", "# TEMPORARY(phase2)", "needs ': <why"),
        ("src/a.py", "# TEMPORARY(phase2): eh", "needs ': <why"),
        ("src/a.py", "# temporary (phase0): lower case and a space still count", "is done"),
        ("src/z.py", "# TEMPORARY(phase2): the roadmap does not list this file", "list src/z.py under Phase 2"),
        ("src/c.py", "# TEMPORARY(phase2): listed only outside the phase section", "list src/c.py under Phase 2"),
        ("src/a.py", "x  # pragma: no cover", "needs a reason"),
        ("src/a.py", "x  # pragma: no cover - meh", "needs a reason"),
        ("src/a.py", "# Temporary (phase0): mixed case still counts when it cites a phase", "is done"),
        ("a.py", "# TEMPORARY(phase2): listed only as part of a longer path, src/a.py", "list a.py under Phase 2"),
    ],
)
def test_a_bad_marker_is_reported(rel, line, complaint):
    problems = markers.check_markers({rel: line}, ROADMAP)
    assert any(complaint in p for p in problems), problems
    assert all(p.startswith(f"{rel}:1:") for p in problems)


def test_prose_about_temporary_things_is_not_a_marker():
    assert markers.check_markers({"docs/x.md": "A temporary (two-turn) fire, TEMPORARILY (sic) lit."}, ROADMAP) == []


def test_exempt_files_may_mention_markers():
    line = "# TEMPORARY(soon): x  # pragma: no cover"
    assert (
        markers.check_markers(
            {"tests/test_lint_standards.py": line, "scripts/lint_standards.py": line, "scripts/lint_markers.py": line},
            ROADMAP,
        )
        == []
    )


@pytest.mark.parametrize(
    "text",
    [
        "A review quotes `TEMPORARY(phaseN)` and `# pragma: no cover` as syntax.",
        "A double-backtick span ``TEMPORARY(phaseN) with a ` inside`` is code too.",
        "A span that wraps `TEMPORARY(phaseN):\n<why>` across a line is one span, as CommonMark renders it.",
        "```python\nx = 1  # TEMPORARY(soon)\n# pragma: no cover\n```",
        "~~~~\n```\nTEMPORARY(soon) inside a longer fence a shorter one cannot close\n~~~~",
        "````\n```\nTEMPORARY(soon) after a shorter run of the same character, which doesn't close\n````",
        "```\n``` y\nTEMPORARY(soon) after a closer with trailing text, which doesn't close\n```",
        "```\n~~~\nTEMPORARY(soon) after tildes, which don't close a backtick fence\n```",
        "   ```\nTEMPORARY(soon) in a fence indented three spaces\n   ```",
        "Prose.\n\n    TEMPORARY(soon) in an indented code block",
        "```\nTEMPORARY(soon) a\u2028b, a line separator inside a closed fence\n```\n",
        "- a\n  ```\n  TEMPORARY(soon) in a fence its list item closes\n\u00a0\n",  # NBSP is text, not blank
        "> ```\n> TEMPORARY(soon) in a fence inside a blockquote\n> ```",
        "- item\n  ```\n  TEMPORARY(soon) in a fence its list item closes\nafter",
        "> ```\n> TEMPORARY(soon) in a fence its blockquote closes\n\nafter",
    ],
)
def test_markdown_code_is_a_quotation_not_a_marker(text):
    assert markers.check_markers({"docs/design/reviews/r.md": text}, ROADMAP) == []


@pytest.mark.parametrize(
    ("text", "line"),
    [
        ("Prose: TEMPORARY(phase2): a real reason, but documents hold no markers.", 1),
        ("x  # pragma: no cover - a reason, in a document", 1),
        ("```\nquoted\n```\nTEMPORARY(soon): after the fence closes", 4),
        ("A paragraph\nthat wraps, then TEMPORARY(soon): reported at the paragraph's first line", 1),
        ("A paragraph with a hard break  \nTEMPORARY(soon) right after it", 1),
        ("<div>\rTEMPORARY(soon) in HTML, after an old Mac line ending\r</div>", 2),
        ("<div>\r\nTEMPORARY(soon) in HTML, after a Windows line ending\r\n</div>", 2),
        ('Raw HTML <a title="TEMPORARY(soon)">counts</a> as text', 1),
        ("- a `b\n- TEMPORARY(soon): x c`", 2),
        ("| a | b |\n|---|---|\n| `x | TEMPORARY(soon) |\n| y` | z |", 3),
        ("``TEMPORARY(soon)` has no closing run of two", 1),
        ("`TEMPORARY(soon)`` has no closing run of one", 1),
        ("``a` TEMPORARY(soon) with unequal runs", 1),
        ("Use \\`TEMPORARY(soon)` where the opener is escaped", 1),
        ("    ```\nTEMPORARY(soon) after a fence indented four spaces, which is not a fence", 2),
        ("``` a`b\nTEMPORARY(soon) after a backtick info string, which is not a fence", 1),
        ("<div>\n`TEMPORARY(soon)` inside an HTML block, which renders raw\n</div>", 2),
        ("[a link TEMPORARY(soon)](https://example.com)", 1),
        ("![TEMPORARY(soon): alt text](x.png)", 1),
        ("- a `b\n  c` d\n  TEMPORARY(soon) after a code span that wraps", 1),
        ("> a <span\n> title=x> b\n> TEMPORARY(soon) after inline HTML that wraps", 1),
        ("a ![b\nc](i.png)\nTEMPORARY(soon) after an image whose alt text wraps", 1),
        ("`TEMPORARY(x)` quoted first\nthen TEMPORARY(soon) in prose", 1),
        ("x[^1]\n\n[^1]: TEMPORARY(soon)", 3),  # a link definition to CommonMark, a visible footnote on GitHub
        ('x [a][1]\n\n[1]: https://example.com "pragma: no cover in a definition title"', 3),
        ("> x\n>\n> [^1]: TEMPORARY(soon)", 3),  # a container's lines are not covered: only leaf blocks are
        ("a`x`TEMPORARY(soon) right after a code span", 1),
        ("A marker split TEMPORARY\n(soon): across a soft break", 1),
        ("<div>\na\u2028b\nTEMPORARY(soon) after a line separator, which is not a line break\n</div>", 3),
        ("intro\n&#84;EMPORARY(soon) spelt with an entity falls back to the paragraph's first line", 1),
        ("<div>\nTEMPORARY(soon) in an HTML block\n</div>", 2),
    ],
)
def test_markdown_prose_is_still_checked(text, line):
    problems = markers.check_markers({"docs/x.md": text}, ROADMAP)
    assert problems, text
    assert all(p.startswith(f"docs/x.md:{line}: a document holds no band-aid markers") for p in problems), problems


def test_review_documents_get_no_exemption():
    problems = markers.check_markers({"docs/design/reviews/r.md": "| x | TEMPORARY(sim-clock) in a table |"}, ROADMAP)
    assert problems, "a directory exemption for reviews would hide this"


def test_a_fence_in_a_list_item_ends_with_the_item():
    text = "- item\n  ```\n  code\nTEMPORARY(soon): a visible paragraph\n```"
    assert markers.check_markers({"docs/x.md": text}, ROADMAP) == [
        f"docs/x.md:4: {markers.DOC_FINDING}",
        "docs/x.md:5: this code fence is never closed, so nothing after it is checked",
    ]


@pytest.mark.parametrize(
    ("text", "line"),
    [
        ("prose\n```\nTEMPORARY(soon)\n", 2),
        ("prose\n```", 2),
        ("````\ncode\n```", 1),
        ("```\ncode\n``` y", 1),
        ("```\ncode\n~~~", 1),
        ("```\nx\n    ```", 1),
        ("- item\n  ```\n  code\n  TEMPORARY(soon) meant as prose", 2),
        ("> ```\n> code\n> TEMPORARY(soon) meant as prose", 1),
        ("> - a\n>   ```\n>   x\n>   TEMPORARY(soon)", 2),
        ("- ```\n  code opened on the bullet's line", 1),
        ("10. ```\n    code opened on an ordered item's line", 1),
        ("> ```\n> code\n> TEMPORARY(soon) x\n", 1),  # real files end with a newline
        ("> ```\n> code\n\n", 1),
        (">```\n>code\n", 1),
        ("> - a\n>   ```\n>   x\n", 2),
        (">-\t```\n>\t  code\n>\t  TEMPORARY(soon): a tab after the list marker\n", 1),
        ("```\nx\n\n\n", 1),  # trailing blank lines are still inside the open fence
        ("> ```\n> x\n   \n", 1),  # a whitespace-only last line is blank
        ("> ```\n> x\n\t\n", 1),
    ],
)
def test_an_unclosed_fence_is_reported_where_it_opens(text, line):
    problems = markers.check_markers({"docs/x.md": text}, ROADMAP)
    assert problems == [f"docs/x.md:{line}: this code fence is never closed, so nothing after it is checked"]


def test_two_findings_on_one_line_are_one_finding_and_the_wording_matches_agents_md():
    problems = markers.check_markers({"docs/x.md": "TEMPORARY(a): x, and TEMPORARY(b): y"}, ROADMAP)
    assert problems == [
        "docs/x.md:1: a document holds no band-aid markers or pragmas: quote one in a Markdown code span or code "
        "block, and defer a finding with no code to mark as a backlog row or a known gap"
    ]
    agents_md = " ".join((ROOT / "AGENTS.md").read_text().split())  # the rule's words, however AGENTS.md wraps
    assert "quotes them in a Markdown code span or code block" in agents_md


def test_backticks_in_code_files_do_not_hide_a_marker():
    problems = markers.check_markers({"src/a.py": "s = '`'  # TEMPORARY(soon): x `y`"}, ROADMAP)
    assert any("must cite a roadmap phase" in p for p in problems), problems


def test_the_repository_documents_need_no_marker_exemption():
    assert not {rel for rel in markers.MARKER_EXEMPT if rel.endswith(".md")}
    files = gitfiles.tracked_text_files(ROOT)
    docs = {rel: text for rel, text in files.items() if rel.endswith(".md")}
    assert markers.check_markers(docs, (ROOT / "docs/roadmap.md").read_text()) == []


@pytest.mark.parametrize(
    "rel", ["docs/design/reviews/x/architecture.md", "docs/design/research/y/sem.md", "docs/plans/reviews/z.md"]
)
def test_review_and_research_records_may_quote_markers(rel):
    # A record quotes a marker in code, like any document; it has no directory exemption (merge of PR #3, O21).
    assert markers.check_markers({rel: "the `TEMPORARY(phase1)` marker in actions.yaml"}, ROADMAP) == []
    assert markers.check_markers({rel: "the TEMPORARY(phase1) marker in actions.yaml"}, ROADMAP) != []
    # a design document itself is not a record, so a marker there is still checked
    assert markers.check_markers({"docs/design/world_v2.md": "TEMPORARY(phase1)"}, ROADMAP) != []


# -- guard citations --------------------------------------------------------------------------------------------------

STANDARDS = """\
# AGENTS.md

## Engineering standards

- **Rule one.** Text that wraps
  onto a second line.
- **Rule two.** Two.
- **Rule three.** No guard at all.
- **Rule four.** Four.
- **Rule five.**
- **Rule six.**
- **Rule seven.**
- **Rule eight.**
- **Rule nine.**
- **Rule ten.**
- **Rule eleven.**
- **Rule twelve.** Guard: B1
- no title here

## Next section

- not a rule. No guard needed.

## First principle: brutal honesty

- **Honest rule.**
- **Unguarded honest rule.** Nothing checks it.
"""

GUARD_TABLE = """\
| Rule | Guard |
|---|---|
| Rule one. | `scripts/lint_guards.py::check_guards` |
| Rule two. | B1, `tests` |
| Rule four. | `nope/missing.py` |
| Rule five. | `scripts/lint_standards.py::no_such_symbol` |
| Rule six. | B99 |
| Rule seven. | someone remembers |
| Rule eight. | `docs/code_review.md` |
| Rule nine. | `tests::anything` |
| Rule ten. | `pyproject.toml::markers`, `docs/code_review.md` |
| Rule eleven. | `scripts/lint_standards.py::re` |
| Rule twelve. | B1 |
| Honest rule. | B1 |
| Rule one. | B1 |
| No such rule. | B1 |
"""


def _row(n: int, slug: str) -> dict[str, str]:
    """A backlog record (records_layout §4), as the tracked files hold it."""
    front = (f"---\nversion: 1\nid: B{n}\nslug: {slug}\ntitle: A rule\ndate: unknown\nrule: A rule\n"
             "lands_with: open\nstatus: open\n---\n")  # fmt: skip
    return {f"docs/standards_backlog/B{n}-{slug}.md": front + "The check.\n"}


def _guards(*rows: str) -> dict[str, str]:
    """The guards table (docs/standards_guards.md) holding ``rows``, each 'title | guard'."""
    return {"docs/standards_guards.md": "| Rule | Guard |\n|---|---|\n" + "".join(f"| {r} |\n" for r in rows)}


BACKLOG = _row(1, "something")
TWICE = {**BACKLOG, **_row(1, "other")}
HG = _guards("H. | B1", "R. | B1")


def test_a_backlog_id_defined_twice_is_reported():
    instructions = "## First principle: brutal honesty\n\n- **H.**\n\n## Engineering standards\n\n- **R.**"
    problems, _ = guards.check_guards(instructions, {**TWICE, **HG}, ROOT)
    assert problems == [
        "docs/standards_backlog/: backlog row B1 is defined 2 times: the branch merged second runs "
        "`scripts/records.py renumber B1=<next free id>`"
    ]
    problems, _ = guards.check_guards("# no standards section\n", TWICE, ROOT)
    assert any(p.startswith("docs/standards_backlog/: backlog row B1 is defined 2 times") for p in problems)


def test_guard_citations_are_joined_from_the_table_and_checked():
    files = {**BACKLOG, "docs/standards_guards.md": GUARD_TABLE}
    problems, held = guards.check_guards(STANDARDS, files, ROOT)
    g = "docs/standards_guards.md"
    assert sorted(problems) == sorted(
        [
            "AGENTS.md:8: 'Rule three.' has no row in docs/standards_guards.md (cite a test, script or backlog row)",
            f"{g}:5: guard nope/missing.py does not exist",
            f"{g}:6: guard scripts/lint_standards.py has no no_such_symbol outside comments",
            f"{g}:7: backlog row B99 is not in docs/standards_backlog/",
            f"{g}:8: the guard names neither a `path` nor a backlog row",
            f"{g}:9: only documents guard this rule; cite the backlog row that will check it",
            f"{g}:10: guard tests is a directory, so ::anything can't be checked",
            f"{g}:12: guard scripts/lint_standards.py has no re outside comments",  # imported, not defined
            "AGENTS.md:17: a rule's guard belongs in docs/standards_guards.md, under its title, not in the rule",
            "AGENTS.md:18: a rule with no bold title has no row in docs/standards_guards.md (cite a test, script or "
            "backlog row)",
            f"{g}:15: 'Rule one.' is listed twice; the first row stands",
            f"{g}:16: 'No such rule.' matches no rule in AGENTS.md",
            # the honesty section is read like the standards
            "AGENTS.md:27: 'Unguarded honest rule.' has no row in docs/standards_guards.md (cite a test, script or "
            "backlog row)",
        ]
    )
    # Rules one, two (a directory is a real guard), four, five, nine, ten, eleven cite non-document paths, and two
    # cites a backlog row too, so it is partly checked (B35); six, eight, twelve and the honest rule cite only a
    # backlog row or a document. Three, seven, the untitled rule and the unguarded honest rule never reach the count.
    assert held == guards.GuardCounts(checked=7, partly=1, review_only=4)


def test_a_rule_whose_row_is_deleted_fails():
    """The lint fails when a rule loses its guard: here its row (O292)."""
    instructions = "## First principle: brutal honesty\n\n- **H.**\n\n## Engineering standards\n\n- **R.**"
    assert guards.check_guards(instructions, {**BACKLOG, **HG}, ROOT) == ([], guards.GuardCounts(review_only=2))
    problems, _ = guards.check_guards(instructions, {**BACKLOG, **_guards("H. | B1")}, ROOT)
    assert problems == ["AGENTS.md:7: 'R.' has no row in docs/standards_guards.md (cite a test, script or backlog row)"]


def test_every_rule_in_the_repository_has_one_guard_row_and_every_row_one_rule():
    """The gate's lint runs this too; holding the real table here makes a deleted or orphan row fail the tests."""
    files = gitfiles.tracked_text_files(ROOT)
    problems, held = guards.check_guards(files["AGENTS.md"], files, ROOT)
    assert problems == []
    assert held.checked > 0
    assert held.review_only > 0


HONESTY = "## First principle: brutal honesty\n\n- **H.**\n\n"


def _held(instructions: str, *rows: str) -> list[str]:
    """The findings for ``instructions`` with a guards table of ``rows``, each 'title | guard'."""
    problems: list[str] = guards.check_guards(instructions, {**BACKLOG, **_guards(*rows)}, ROOT)[0]
    return problems


def test_a_second_rule_with_a_title_already_used_is_refused():
    """Two bullets would otherwise share one row and one guard, both counted (agents_md delta 1)."""
    problems = _held(HONESTY + "## Engineering standards\n\n- **H.** Another rule.\n", "H. | B1")
    assert problems == ["AGENTS.md:7: a second rule titled 'H.'; each rule needs its own title and row"]


@pytest.mark.parametrize(
    "spelling",
    [
        "Guard: B1",
        "Guard : B1",
        "guard: B1",
        "Guards: B1",
        "Guard\uff1a B1",
        "**Guard**: B1",
        "Guard\\: B1",
        "Guard&#58; B1",
        "Guard&#x3A; B1",
        "Guard\u200b: B1",
        "Guard&#8203;: B1",
        "Guard&shy;: B1",
        "`Guard`: B1",
        "Guard`:` B1",
        "[Guard](x): B1",
        "Guard\n  : B1",
    ],
)
def test_an_inline_guard_in_any_spelling_is_refused(spelling):
    problems = _held(HONESTY + f"## Engineering standards\n\n- **R.** Text. {spelling}\n", "H. | B1", "R. | B1")
    assert problems == [
        "AGENTS.md:7: a rule's guard belongs in docs/standards_guards.md, under its title, not in the rule"
    ]


@pytest.mark.parametrize(
    "spelling",
    [
        "Guard <!-- x -->: B1",
        "<!-- Guard: B1 -->",  # an agent reads a comment's text (agents_md delta 4, N1)
        "Guard<span></span>: B1",
        "<b>Guard</b>: B1",
        "![Guard: B1](x.png)",  # and an image's alt text
    ],
)
def test_an_inline_guard_in_a_form_the_lint_does_not_read_is_refused_and_so_is_the_form(spelling):
    """The guard is found however it is hidden, and the form hiding it is outside the allowlist (the owner, delta 5)."""
    problems = _held(HONESTY + f"## Engineering standards\n\n- **R.** Text. {spelling}\n", "H. | B1", "R. | B1")
    assert problems == [
        f"AGENTS.md:7: {UNREAD}",
        "AGENTS.md:7: a rule's guard belongs in docs/standards_guards.md, under its title, not in the rule",
    ]


def test_an_inline_guard_on_a_lazy_continuation_line_is_refused():
    """Markdown shows an unindented line after a bullet inside it, so its guard is the rule's (agents_md delta 2)."""
    problems = _held(HONESTY + "## Engineering standards\n\n- **R.** Text.\nGuard: B1\n", "H. | B1", "R. | B1")
    assert problems == [
        "AGENTS.md:8: a rule's guard belongs in docs/standards_guards.md, under its title, not in the rule"
    ]
    # A comment across lines is refused, and keeps the count of the lines below it.
    problems = _held(
        HONESTY + "## Engineering standards\n\n- **R.** Text <!-- a\nb -->\n  Guard: B1\n", "H. | B1", "R. | B1"
    )
    assert problems == [
        f"AGENTS.md:7: {UNREAD}",
        "AGENTS.md:9: a rule's guard belongs in docs/standards_guards.md, under its title, not in the rule",
    ]


UNREAD = "a rule section holds only headings, paragraphs, bullet lists and quotes: a rule anywhere else goes uncounted"


@pytest.mark.parametrize(
    ("block", "lines"),
    [
        ("<!--\n- **S.** Hidden.\n-->", [9]),
        ("~~~\n- **T.** Fenced.\n~~~", [9]),
        ("<!-- a note --> **S.** A rule.", [9]),  # the text after the comment is part of the HTML block
        ("<div>**S.** A rule.</div>", [9]),
        ("Text.\n\n    - **S.** An indented code block.", [11]),
        ("```\n- **S.** Code.\n```py\n- **T.** Code.\n```", [9]),  # a closer with an info string closes nothing
        ("  <!--\n  - **S.** In R's own item.\n  -->", [9]),
        ("Text. <!-- - **S.** Hidden. --> More.", [9]),  # an inline comment (delta 5, T5-1: the owner's ruling)
        ("  Text. <!--\n  **S.** Hidden in R's own item.\n  -->", [9]),  # across lines (X5-1)
        ("Text.\nMore. <!-- a --> and <!-- b -->", [10]),  # one finding a line, on the line it opens on
        ("Text. <!--\na\n--> then <!-- b -->", [9, 11]),  # a comment's own lines count
        # The allowlist (the owner, delta 5): T5-2, X5-4 and D5-W2, then the forms a denylist would miss next.
        ("Text ![**S.** A rule](x.png).", [9]),  # an image's alt text
        ('[x]: https://example.org/u "**S.** A rule."', [9]),  # a link-reference definition makes no token
        ('  [x]: https://example.org/u "**S.** In R\'s own item."', [9]),  # nor inside an item, whose lines hold it
        ("| A | B |\n|---|---|\n| **S.** A rule. | x |", [9]),  # a table
        ("1. **S.** A rule.", [9]),  # an ordered list
        ("---", [9]),  # a thematic break
        ('[a](https://example.org "**S.** A rule.")', [9]),  # a link's title
        ("Text <span title='**S.** A rule.'>x</span>.", [9]),  # inline HTML and its attributes
    ],
)
def test_a_rule_section_holds_only_what_the_lint_reads(block, lines):
    """A page hides what a comment, a fence or a link's title holds, but an agent reads the file's bytes, so a rule
    written there would bind every agent with no guard row asked of it (agents_md delta 4, Trust F2). A rule section
    holds only what the lint reads (the owner's allowlist, delta 5), so the rules any other form holds aren't counted
    and the form is refused."""
    problems, held = guards.check_guards(
        HONESTY + f"## Engineering standards\n\n- **R.**\n\n{block}\n",
        {**BACKLOG, **_guards("H. | B1", "R. | B1")},
        ROOT,
    )
    assert (problems, held) == ([f"AGENTS.md:{n}: {UNREAD}" for n in lines], guards.GuardCounts(review_only=2))


@pytest.mark.parametrize(
    "body",
    [
        "### A subheading\n\nText.",
        "> A quote.\n>\n> More of it.",
        "  - A nested bullet.\n\n    Its second paragraph.",
        "Text with *emphasis*, ~~strikethrough~~, `code`, [a link](https://example.org) and <https://example.org>.",
        "Text.  \nA hard break, and a lazy\ncontinuation.",
        "  >\n  > A quote in R's own item.",
    ],
)
def test_what_the_lint_reads_passes_the_allowlist(body):
    """Each form the allowlist names is held without a finding, so the allowlist can't tighten past what the rule
    sections hold unseen."""
    problems = _held(HONESTY + f"## Engineering standards\n\n- **R.**\n\n{body}\n", "H. | B1", "R. | B1")
    assert problems == []


@pytest.mark.parametrize(
    "line",
    [
        "* **S.** A rule.",
        "  - **S.** A rule.",
        "\t- **S.** A rule.",
        "+ **S.** A rule.",
        "**S.** A rule.",
        "> - **S.** A rule.",
        "> **S.** A rule.",
        "  **S.** A second paragraph opening in bold.",
        "### **S.** A rule.",  # a heading opening in bold (agents_md delta 6, T6-1)
    ],
)
def test_a_rule_the_lint_would_not_read_is_refused(line):
    """A rule written in another bullet form would drop out of the count without a word (agents_md delta 1)."""
    problems = _held(HONESTY + f"## Engineering standards\n\n- **R.**\n\n{line}\n", "H. | B1", "R. | B1")
    assert problems == ["AGENTS.md:9: write a rule as a '- **Title.**' bullet, so the lint reads it"]


@pytest.mark.parametrize(
    ("rule", "line"),
    [
        ("-\t**S.** A rule.", 8),  # a dash and a tab is a '-' bullet
        ("```x``` is a code span\n- **S.** A rule.", 9),  # a run of backticks closed on its line opens no fence
        ("  `<!--` in a code span\n- **S.** A rule.", 9),  # a code span holds no comment
        ("> ## A heading in a quote ends no section\n\n- **S.** A rule.", 10),
    ],
)
def test_a_rule_markdown_shows_is_read(rule, line):
    """What a reader sees as a rule is one, however its line is spelled; the hand-rolled reader dropped these
    without a finding (agents_md delta 3, T3-1)."""
    problems = _held(HONESTY + f"## Engineering standards\n\n- **R.**\n{rule}\n", "H. | B1", "R. | B1")
    assert problems == [
        f"AGENTS.md:{line}: 'S.' has no row in docs/standards_guards.md (cite a test, script or backlog row)"
    ]


def test_a_heading_inside_a_list_item_ends_no_section_and_crashes_nothing():
    """A heading token one level down once ended the section mid-list, so reading the item after it raised IndexError
    (agents_md delta 4, D4-W1)."""
    problems = _held(HONESTY + "## Engineering standards\n\n- **R.**\n- # A heading\n", "H. | B1", "R. | B1")
    assert problems == [
        "AGENTS.md:8: a rule with no bold title has no row in docs/standards_guards.md (cite a test, script or backlog "
        "row)"
    ]


def test_table_rows_tolerate_spacing_and_refuse_a_third_cell():
    """GitHub drops a cell past the header's two, so a guard there is one no reader sees (agents_md delta 2)."""
    table = "| Rule | Guard |\n| --- | :-- |\n|  H.  |  B1  |  \n| R. | B1 | `scripts/lint_repo.py` |\n"
    rows, problems = guards.guard_rows(table)
    assert (rows, problems) == (
        {"H.": (3, "B1")},
        ["docs/standards_guards.md:4: not a row of two cells, '| rule | guard |'"],
    )


@pytest.mark.parametrize(
    ("table", "line"),
    [
        ("| Rule | Guard |\n|---|---|\n| H. | B1 |\n\n| R. | B1 |\n", 5),  # after a blank line: text, not a row
        ("| Rule | Guard |\n|---|---|\n| H. | B1 |\n| R. |\n", 4),  # one cell, which GitHub pads
        ("| Rule | Guard |\n|---|---|\n| H. | B1 |\n```\n```\n| R. | B1 |\n", 6),  # a fence ends the table
    ],
)
def test_a_line_shaped_like_a_row_that_is_not_one_is_refused(table, line):
    rows, problems = guards.guard_rows(table)
    assert (list(rows), problems) == (
        ["H."],
        [f"docs/standards_guards.md:{line}: not a row of two cells, '| rule | guard |'"],
    )


@pytest.mark.parametrize(
    "table", ["| Rule | Guard | Note |\n|---|---|---|\n| R. | B1 | x |\n", "| Rule |\n|---|\n| R. | B1 |\n"]
)
def test_a_table_not_of_two_columns_is_refused_row_by_row(table):
    """A header of one column drops a row's second cell, which the raw line still shows."""
    rows, problems = guards.guard_rows(table)
    assert (rows, len(problems)) == ({}, 2)


def test_a_row_is_read_as_markdown_shows_it():
    """No closing pipe is still a row; a comment in a cell hides itself, so its row and guard stand (E2-5)."""
    rows, problems = guards.guard_rows(
        "| Rule | Guard |\n|---|---|\n| R. | B1\n| `a` b. | B2 <!-- B3 --> |\n| P. | a \\| b |\n"
    )
    assert (rows, problems) == ({"R.": (3, "B1"), "`a` b.": (4, "B2"), "P.": (5, "a | b")}, [])


@pytest.mark.parametrize(
    "hidden",
    [
        "```\n| R. | B1 |\n```\n",
        "<!--\n| R. | B1 |\n-->\n",
        "~~~\n| R. | B1 |\n~~~\n",
        "   ```\n| R. | B1 |\n   ```\n",
        "````\n```\n| R. | B1 |\n````\n",
        "text <!-- open\n| R. | B1 |\nclose --> text\n",
    ],
)
def test_rows_markdown_hides_are_not_rows(hidden):
    rows, problems = guards.guard_rows(hidden + "\n| Rule | Guard |\n|---|---|\n| H. | B1 |\n")
    assert (list(rows), problems) == (["H."], [])


def test_a_missing_rule_section_is_a_finding():
    assert guards.check_guards("# AGENTS.md\n", BACKLOG, ROOT) == (
        [
            "AGENTS.md: no '## First principle: brutal honesty' section with rule bullets",
            "AGENTS.md: no '## Engineering standards' section with rule bullets",
        ],
        guards.GuardCounts(),
    )


def test_a_rule_section_with_no_bullets_is_a_finding():
    files = {**BACKLOG, **_guards("H. | B1")}
    problems, _ = guards.check_guards(HONESTY + "## Engineering standards\n\nprose only\n", files, ROOT)
    assert problems == ["AGENTS.md: no '## Engineering standards' section with rule bullets"]


def test_a_standards_section_at_the_end_of_the_file_is_read():
    instructions = HONESTY + "## Engineering standards\n\n- **R.**"
    problems, held = guards.check_guards(instructions, {**BACKLOG, **_guards("H. | B1", "R. | `tests`")}, ROOT)
    assert (problems, held) == ([], guards.GuardCounts(checked=1, review_only=1))


@pytest.mark.parametrize(
    ("name", "text", "symbol", "present"),
    [
        ("a.toml", 'select = ["BLE", "S110"]\n', "BLE", True),
        ("a.toml", '# BLE and S110 are the swallow rules\nselect = ["E"]\n', "BLE", False),
        ("a.toml", 'select = ["E"]  # BLE comes later\n', "BLE", False),
        ("a.toml", 'select = ["BLEX"]\n', "BLE", False),
        ("a.sh", '"$PY" -m diff_cover.diff_cover_tool x\n', "diff_cover", True),
        ("a.py", "def check(x):\n    pass\n", "check", True),
        ("a.py", "CHECKS: list[str] = []\n", "CHECKS", True),
        ("a.py", "x = check(1)\n", "check", False),
        ("a.py", "class Lint:\n    def run(self): ...\n", "Lint.run", True),
        (".gitignore", ".worktrees/\n", ".worktrees", True),
        ("notes.md", "the BLE rule\n", "BLE", True),
    ],
)
def test_symbols_are_whole_words_outside_comments(tmp_path, name, text, symbol, present):
    p = tmp_path / name
    p.write_text(text)
    assert guards.symbol_present(p, symbol) is present


# -- coverage ratchet -------------------------------------------------------------------------------------------------


LIMITS = "[tool.maxim_overdrive.size_limits]\nfunction_lines = 40\nmodule_lines = 500\npublic_methods = 12\n"


def _pyproject(floor: float | None, limits: str = LIMITS) -> str:
    return "[tool.coverage.report]\n" + ("" if floor is None else f"fail_under = {floor}\n") + limits


@pytest.mark.parametrize(
    ("now", "base", "complaint"),
    [
        (100, 100, None),
        (100, 95, None),
        (95, None, None),
        (95, 100, "fell from 100 to 95"),
        (None, 100, "fail_under is missing"),
    ],
)
def test_the_coverage_floor_only_ratchets(now, base, complaint):
    problems = ratchet.check_coverage_ratchet(_pyproject(now), None if base is None else _pyproject(base))
    if complaint is None:
        assert problems == []
    else:
        assert len(problems) == 1
        assert complaint in problems[0]


def test_a_base_without_a_floor_has_nothing_to_ratchet_against():
    assert ratchet.check_coverage_ratchet(_pyproject(90), "[project]\nname = 'x'\n") == []


# -- the whole run, against a real repository -------------------------------------------------------------------------


def _git(repo: Path, *args: str) -> None:
    git(repo, *args)


def _commit(repo: Path, message: str) -> None:
    """A throwaway commit in a temp repo (tests/_gitutil.py: a fixed identity, unsigned, no inherited git state)."""
    git(repo, "commit", "-qm", message)


@pytest.fixture
def repo(tmp_path):
    """A minimal repository that passes: AGENTS.md and .ignore, roadmap, backlog, pyproject, and a binary file."""
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/roadmap.md").write_text("## Phase 1: Tile (next)\n")
    (tmp_path / "AGENTS.md").write_text(
        "## First principle: brutal honesty\n\n- **H.**\n\n## Engineering standards\n\n- **R.**\n\nEnd of AGENTS.md\n"
    )
    (tmp_path / "docs/standards_guards.md").write_text(
        "| Rule | Guard |\n|---|---|\n| H. | `pyproject.toml` |\n| R. | `pyproject.toml::fail_under` |\n"
    )
    (tmp_path / ".ignore").write_text("/spikes/specgen1b/labels/\n/spikes/specgen1b/runs/\n")
    (tmp_path / "pyproject.toml").write_text(_pyproject(100))
    (tmp_path / "logo.png").write_bytes(b"\x89PNG\r\n\x1a\n\xff\xfe\x00")
    _git(tmp_path, "init", "-q")
    _git(tmp_path, "add", "-A")
    _commit(tmp_path, "x")
    return tmp_path


def test_main_passes_a_clean_repository_and_reports_the_counts(repo, capsys):
    assert lint.main(["--base", "HEAD"], root=repo) == 0
    assert (
        "PASS (0 finding(s)); rules enforced by a check: 2 (0 of them partly, citing a backlog row too), held only by "
        "review (backlog): 0" in capsys.readouterr().out
    )


def test_main_fails_and_reports_each_finding(repo, capsys):
    (repo / "pyproject.toml").write_text(_pyproject(90))  # below the base's 100
    (repo / "hack.py").write_text("x = 1  # TEMPORARY(phase1): untracked files are scanned too\n")
    assert lint.main(["--base", "HEAD"], root=repo) == 1
    out = capsys.readouterr()
    assert "FAIL (2 finding(s))" in out.out
    assert "fell from 100 to 90" in out.err
    assert "list hack.py under Phase 1" in out.err


def test_main_refuses_a_home_directory_in_an_untracked_file(repo, capsys):
    (repo / "notes.md").write_text("ran in " + "/Users/" + "alice/repo\n")  # joined: this file is scanned too
    assert lint.main([], root=repo) == 1
    assert "notes.md:1: a path under someone's home directory" in capsys.readouterr().err


def test_main_runs_the_contracts_check_once_there_are_designs(repo, capsys):
    assert "the contracts check has nothing to hold" in (lint.main([], root=repo), capsys.readouterr().out)[1]
    (repo / "docs/design").mkdir()
    (repo / "docs/design/d.md").write_text("# D\n\n## Fold table: a review\n")
    assert lint.main([], root=repo) == 1
    err = capsys.readouterr().err
    assert "docs/design/contracts.md is missing" in err
    assert "docs/design/d.md:3: a fold table belongs in docs/design/reviews/" in err


def test_main_runs_the_id_check(repo, capsys):
    (repo / "docs/x.md").write_text("see lesson 7\n")  # no lesson record holds 7
    assert lint.main([], root=repo) == 1
    assert "docs/x.md:1: cites lesson 7, which no lesson has" in capsys.readouterr().err


def test_main_without_a_base_or_backlog_still_runs(repo, capsys):
    assert not (repo / "docs/standards_backlog").exists()
    assert lint.main([], root=repo) == 0
    assert gitfiles.base_pyproject(repo, None) == (None, [])


def test_an_unknown_base_is_a_finding_not_a_skip(repo, capsys):
    (repo / "pyproject.toml").write_text(_pyproject(10))
    assert lint.main(["--base", "mian"], root=repo) == 1
    assert "--base mian is not a commit" in capsys.readouterr().err


def test_a_base_with_no_pyproject_has_nothing_to_ratchet_against(repo):
    _git(repo, "rm", "-q", "pyproject.toml")
    _commit(repo, "y")
    assert gitfiles.base_pyproject(repo, "HEAD") == (None, [])


@pytest.mark.slow
@pytest.mark.skipif(
    not ALL_TIERS, reason="slow: every lint over the whole tree, 32 s (O157 (4)); set MAXIM_OVERDRIVE_ALL_TIERS=1"
)
def test_the_repository_itself_passes(capsys):
    assert lint.main([], root=ROOT) == 0, capsys.readouterr().err


# -- the digest numbers' ratchet, against a real repository (review As1, ruling (b)) ----------------------------------

NUMBERS = "docs/generated/digest_numbers.md"


def _codes(repo: Path, *values: str) -> None:
    rows = "".join(f"| `refusal` | {n} | `{v}` |\n" for n, v in enumerate(values, start=1))
    (repo / NUMBERS).parent.mkdir(parents=True, exist_ok=True)
    (repo / NUMBERS).write_text(f"<!-- digest-numbers: v1 -->\n| Vocabulary | Number | Value |\n|---|---|---|\n{rows}")
    _git(repo, "add", "-A")


@pytest.fixture
def coded(repo):
    """``repo`` with main at codes a, b, and a branch ``work`` cut from it."""
    _codes(repo, "a", "b")
    _commit(repo, "codes a, b")
    _git(repo, "branch", "-M", "main")
    _git(repo, "checkout", "-q", "-b", "work")
    return repo


def _numbered(repo: Path) -> tuple[list[str], list[str]]:
    problems, notes = lint.number_problems(gitfiles.tracked_text_files(repo), repo, "main")
    return list(problems), list(notes)


def _main_appends(repo: Path, *values: str, branch: str = "work") -> None:
    _git(repo, "checkout", "-q", "main")
    _codes(repo, *values)
    _commit(repo, f"main has {values}")
    _git(repo, "checkout", "-q", branch)


def test_main_refuses_a_branch_that_moves_a_published_number(coded, capsys):
    _codes(coded, "a", "fuel", "b")
    _commit(coded, "a code put before a published one")
    assert lint.main(["--base", "main"], root=coded) == 1
    assert "refusal 'b' is number 2 on the base and number 3 here" in capsys.readouterr().err
    _codes(coded, "a", "b", "fuel")
    _commit(coded, "appended instead")
    assert _numbered(coded) == ([], [])
    assert lint.number_problems({}, coded, None) == ([], [])  # no base, nothing to compare


def test_main_holds_a_branch_to_the_numbers_it_has_merged_not_to_mains_tip(coded):
    _codes(coded, "a", "b", "fuel")
    _commit(coded, "the branch appends fuel")
    _main_appends(coded, "a", "b", "bindings")
    assert _numbered(coded) == ([], [])  # behind main, not wrong


def test_main_refuses_an_uncommitted_merge_that_puts_its_own_code_before_mains(coded):
    _codes(coded, "a", "b", "fuel")
    _commit(coded, "the branch appends fuel")
    _main_appends(coded, "a", "b", "bindings")
    assert git(coded, "merge", "--no-commit", "main", check=False).returncode != 0  # both appended: a conflict
    _codes(coded, "a", "b", "fuel", "bindings")  # the resolver keeps the branch's code first
    problems, _ = _numbered(coded)
    assert len(problems) == 1  # HEAD's merge base is before bindings: only MERGE_HEAD's holds it
    assert "'bindings' is number 3 on the base and number 4 here" in problems[0]
    _codes(coded, "a", "b", "bindings", "fuel")  # main's first, as the merge of #198 into #200 did
    assert _numbered(coded) == ([], [])


def test_an_upper_branch_merging_a_stale_lower_one_is_held_by_its_own_merge_base(coded):
    """Review Ex1, the shape of #200 taking #198: only HEAD's merge base has main's newer code."""
    _git(coded, "checkout", "-q", "-b", "lower")
    _codes(coded, "a", "b", "fuel")
    _commit(coded, "lower appends fuel")
    _git(coded, "checkout", "-q", "-b", "upper")
    _main_appends(coded, "a", "b", "z", branch="upper")
    assert git(coded, "merge", "-q", "--no-edit", "main", check=False).returncode != 0
    _codes(coded, "a", "b", "z", "fuel")
    _commit(coded, "upper merges main, z first")
    _git(coded, "checkout", "-q", "lower")
    _codes(coded, "a", "b", "fuel", "pilot")
    _commit(coded, "lower appends pilot")
    _git(coded, "checkout", "-q", "upper")
    assert git(coded, "merge", "--no-commit", "lower", check=False).returncode != 0
    _codes(coded, "a", "b", "fuel", "pilot", "z")  # the resolver takes the stale lower's order
    problems, _ = _numbered(coded)
    assert len(problems) == 1  # MERGE_HEAD's merge base predates z: only HEAD's holds it
    assert "'z' is number 3 on the base and number 5 here" in problems[0]


def test_a_finding_both_merge_bases_share_is_reported_once(coded):
    """Review Ex2 and Dt5: a merge of main again, each merge base holding the same codes."""
    _main_appends(coded, "a", "b", "c")
    _git(coded, "merge", "-q", "--no-edit", "main")
    _codes(coded, "a", "b", "c", "fuel")
    _commit(coded, "the branch appends fuel")
    _main_appends(coded, "a", "b", "c", "d")
    assert git(coded, "merge", "--no-commit", "main", check=False).returncode != 0
    _codes(coded, "b", "a", "c", "d", "fuel")
    problems, _ = _numbered(coded)
    assert len(problems) == 2  # a and b, once each, though HEAD's and MERGE_HEAD's merge bases both hold them


def test_a_stack_parents_own_values_stay_unfrozen(coded):
    """The owner's ruling on review Dt2, "agreed stack codes stay unfrozen", held (review Ex7): only main publishes."""
    _git(coded, "checkout", "-q", "-b", "lower")
    _codes(coded, "a", "b", "fuel")
    _commit(coded, "lower appends fuel")
    _git(coded, "checkout", "-q", "-b", "upper")
    _codes(coded, "a", "b", "fuel", "x")
    _commit(coded, "upper appends x")
    _git(coded, "checkout", "-q", "lower")
    _codes(coded, "a", "b", "fuel", "pilot")
    _commit(coded, "lower appends pilot")
    _git(coded, "checkout", "-q", "upper")
    assert git(coded, "merge", "--no-commit", "lower", check=False).returncode != 0
    _codes(coded, "a", "b", "fuel", "x", "pilot")  # pilot moves from 4 on lower to 5: lower isn't on main
    assert _numbered(coded) == ([], [])


def test_an_unreadable_table_on_main_is_a_finding_not_a_note(coded):
    """Reviews Dt7, Ar7 and Ex8: a table main has but this reader can't read fails closed."""
    _git(coded, "checkout", "-q", "main")
    (coded / NUMBERS).write_text("| `refusal` | one | `a` |\n")
    _git(coded, "add", "-A")
    _commit(coded, "main's table in a layout this reader can't read")
    _git(coded, "checkout", "-q", "work")
    _git(coded, "merge", "-q", "--no-edit", "main")
    _codes(coded, "b", "a")
    _commit(coded, "the branch swaps a and b")
    problems, notes = _numbered(coded)
    why = "no one version marker, v1 expected"
    assert problems == [f"{NUMBERS}: the base's table can't be read here ({why}), so nothing holds its numbers"]
    assert notes == []


def test_a_base_with_no_table_is_said_aloud(repo, capsys):
    """Review Ar3 and Wi4: nothing to compare shows as a note, never a silent pass."""
    (repo / "README.md").write_text("no table yet\n")
    _git(repo, "add", "-A")
    _commit(repo, "before the table")
    _git(repo, "branch", "-M", "main")
    _git(repo, "checkout", "-q", "-b", "work")
    _codes(repo, "a")
    _commit(repo, "the table arrives")
    problems, notes = _numbered(repo)
    assert problems == []
    assert len(notes) == 1
    assert f"has no {NUMBERS}, so the digest-number ratchet has nothing to compare there yet" in notes[0]
    lint.main(["--base", "main"], root=repo)
    assert "digest-number ratchet has nothing to compare there yet" in capsys.readouterr().out


# -- Separation of concerns: size and complexity tripwires -------------------------------------------------------------

SMALL = sizes.SizeLimits(function_lines=4, module_lines=20, public_methods=2)


def _function(name: str, body_lines: int, docstring: bool = False) -> str:
    doc = '    """A docstring\n    over two lines."""\n' if docstring else ""
    return f"def {name}():\n" + doc + "".join(f"    x{i} = {i}\n" for i in range(body_lines))


def test_the_real_limits_load_and_match_the_standard():
    limits, problems = sizes.size_limits((ROOT / "pyproject.toml").read_text())
    assert problems == []
    assert limits == sizes.SizeLimits(function_lines=40, module_lines=500, public_methods=12)


@pytest.mark.parametrize(
    "table",
    [
        "",  # missing
        "[tool.maxim_overdrive.size_limits]\nfunction_lines = 40\nmodule_lines = 500\n",  # one missing
        LIMITS + "class_lines = 9\n",  # an unknown key would be a limit nobody enforces
        LIMITS.replace("40", "0"),
        LIMITS.replace("40", "40.5"),
        LIMITS.replace("40", "true"),
    ],
)
def test_a_missing_or_malformed_limits_table_is_a_finding(table):
    limits, problems = sizes.size_limits(_pyproject(100, limits=table))
    assert limits is None
    assert len(problems) == 1


def test_code_within_the_limits_passes():
    code = _function("f", 4) + _function("g", 4, docstring=True)
    assert sizes.check_sizes({"src/a.py": code}, SMALL) == []


def test_a_long_function_is_found_and_the_docstring_does_not_count():
    problems = sizes.check_sizes({"src/a.py": _function("long", 5)}, SMALL)
    assert problems == ["src/a.py:1: long has a 5-line body (limit 4); split it by responsibility"]


def test_a_nested_function_counts_towards_its_parent_and_is_checked_itself():
    inner = "".join("    " + ln + "\n" for ln in _function("inner", 5).splitlines())
    problems = sizes.check_sizes({"scripts/a.py": "def outer():\n" + inner}, SMALL)
    assert any("outer has a 6-line body" in p for p in problems)
    assert any("inner has a 5-line body" in p for p in problems)


def test_a_long_module_is_found():
    problems = sizes.check_sizes({"src/a.py": "x = 1\n" * 21}, SMALL)
    assert problems == ["src/a.py: 21 lines (limit 20); split the module by concern"]


def test_a_class_with_too_many_public_methods_is_found_and_private_ones_do_not_count():
    methods = "".join(f"    def m{i}(self): pass\n" for i in range(3))
    private = "".join(f"    def _p{i}(self): pass\n" for i in range(5))
    problems = sizes.check_sizes({"src/a.py": "class God:\n" + methods + private}, SMALL)
    assert problems == ["src/a.py:1: class God has 3 public methods (limit 2); it is doing more than one job"]
    assert (
        sizes.check_sizes({"src/a.py": "class Fine:\n" + methods[: methods.index("    def m2")] + private}, SMALL) == []
    )


@pytest.mark.parametrize(
    "line",
    [
        "def f():  # noqa: C901",
        "def f():  # noqa: PLR0912",
        "def f():  # noqa: E501, PLR0915",
        "def f():  # NOQA:C90",
        "def f():  # noqa",  # a blanket noqa silences every rule, these included
        "# ruff: noqa",
        "# ruff: noqa: C901",
        "# flake8: noqa",  # ruff honours it as a file-wide exemption
    ],
)
def test_a_noqa_may_not_silence_the_complexity_rules(line):
    problems = sizes.check_sizes({"src/a.py": line + "\n"}, SMALL)
    assert any("a noqa may not silence the complexity rules" in p for p in problems)


def test_a_noqa_for_another_rule_is_allowed():
    assert sizes.check_sizes({"src/a.py": "import os  # noqa: F401\n"}, SMALL) == []


def test_the_limits_apply_to_src_and_scripts_only():
    long = _function("long", 9) + "# noqa: C901\n"
    files = {"tests/test_a.py": long, "docs/a.md": long, "src/a.txt": long, "tools/a.py": long}
    assert sizes.check_sizes(files, SMALL) == []


def test_an_unparseable_file_is_a_finding_not_a_pass():
    problems = sizes.check_sizes({"src/a.py": "def f(:\n"}, SMALL)
    assert len(problems) == 1
    assert "does not parse" in problems[0]


def test_main_reports_a_god_function(repo, capsys):
    (repo / "src").mkdir()
    (repo / "src/god.py").write_text(_function("god", 41))
    assert lint.main([], root=repo) == 1
    assert "god has a 41-line body (limit 40)" in capsys.readouterr().err


def test_main_reports_a_malformed_limits_table(repo, capsys):
    (repo / "pyproject.toml").write_text(_pyproject(100, limits=""))
    assert lint.main([], root=repo) == 1
    assert "size_limits] must set exactly" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("base", "complaint"),
    [
        (None, None),
        (_pyproject(100), None),
        (_pyproject(100, limits=LIMITS.replace("40", "60")), None),  # tightening is fine
        (_pyproject(100, limits=LIMITS.replace("40", "30")), "function_lines rose from 30 to 40"),
        (_pyproject(100, limits=LIMITS.replace("500", "400")), "module_lines rose from 400 to 500"),
        (_pyproject(100, limits=LIMITS.replace("12", "10")), "public_methods rose from 10 to 12"),
        (_pyproject(100, limits=""), None),  # a base from before the limits existed
    ],
)
def test_the_size_limits_only_tighten(base, complaint):
    current = sizes.SizeLimits(function_lines=40, module_lines=500, public_methods=12)
    problems = sizes.check_size_ratchet(current, base)
    assert problems == [] if complaint is None else [p for p in problems if complaint in p] == problems != []


def test_main_refuses_a_loosened_limit(repo, capsys):
    (repo / "pyproject.toml").write_text(_pyproject(100, limits=LIMITS.replace("40", "80")))
    assert lint.main(["--base", "HEAD"], root=repo) == 1
    assert "function_lines rose from 40 to 80" in capsys.readouterr().err


def test_comments_and_blank_lines_do_not_count_towards_a_body():
    code = (
        "def f():\n    # why the first step\n    a = 1\n\n"
        "    # why the second\n    b = 2\n    c = 3\n    return a + b + c\n"
    )
    assert sizes.check_sizes({"src/a.py": code}, SMALL) == []
    assert sizes.check_sizes({"src/a.py": code.replace("    return", "    d = 4\n    return")}, SMALL) != []


def test_a_body_that_is_only_a_docstring_counts_as_empty():
    code = 'def f():\n    """One\n    two\n    three\n    four\n    five."""\n'
    assert sizes.check_sizes({"src/a.py": code}, SMALL) == []


def test_async_functions_and_methods_are_checked():
    body = "".join(f"    x{i} = {i}\n" for i in range(5))
    problems = sizes.check_sizes({"src/a.py": "async def f():\n" + body}, SMALL)
    assert problems == ["src/a.py:1: f has a 5-line body (limit 4); split it by responsibility"]
    methods = "".join(f"    async def m{i}(self): pass\n" for i in range(3))
    assert any("3 public methods" in p for p in sizes.check_sizes({"src/a.py": "class C:\n" + methods}, SMALL))


@pytest.mark.parametrize(
    ("base", "base_text", "expected"),
    [
        (None, None, []),
        ("main", None, ["coverage and size ratchets have nothing to compare"]),
        ("main", "[tool.coverage.report]\n", ["no coverage floor", "no valid size limits"]),
        ("main", _pyproject(100, limits=""), ["no valid size limits"]),
        ("main", _pyproject(100), []),
    ],
)
def test_a_ratchet_with_nothing_to_compare_says_so(base, base_text, expected):
    notes = lint.ratchet_notes(base, base_text)
    assert len(notes) == len(expected)
    assert all(e in n for e, n in zip(expected, notes, strict=True))


def test_main_says_aloud_that_a_repository_without_the_engine_has_no_gate_registry_to_hold(repo, capsys):
    assert lint.main([], root=repo) == 0
    assert "no engine under src/simcore/, so the gate registry has nothing to hold" in capsys.readouterr().out


def test_main_prints_the_ratchet_notes(repo, capsys):
    _git(repo, "checkout", "-q", "--orphan", "bare")
    _git(repo, "rm", "-q", "-r", "--cached", "pyproject.toml")
    _commit(repo, "a base with no pyproject")
    _git(repo, "add", "-A")
    assert lint.main(["--base", "bare"], root=repo) == 0
    assert "bare has no pyproject.toml" in capsys.readouterr().out


@pytest.mark.parametrize("ignore_file", [".gitignore", ".git/info/exclude"])
def test_an_ignored_instructions_file_is_still_refused(repo, capsys, ignore_file):
    """An ignore file hides CLAUDE.local.md from git, not from Claude Code (agents_md delta 1, Trust F1)."""
    (repo / ignore_file).parent.mkdir(parents=True, exist_ok=True)
    (repo / ignore_file).write_text("CLAUDE.local.md\n")
    (repo / "CLAUDE.local.md").write_text("A rule only Claude sees.\n")
    assert "CLAUDE.local.md" not in gitfiles.repository_names(repo)
    assert lint.main([], root=repo) == 1
    assert "CLAUDE.local.md: a second instructions file" in capsys.readouterr().err


def test_main_runs_the_agent_docs_checks(repo, capsys):
    """Check 11 is wired into the lint the gate runs, not only defined (agents_md Executor SF1)."""
    (repo / "GEMINI.md").write_text("x\n")
    (repo / "CLAUDE.md").write_text("@AGENTS.md\nRule.\n")
    (repo / ".ignore").write_text("")
    assert lint.main([], root=repo) == 1
    err = capsys.readouterr().err
    assert "GEMINI.md: a second instructions file" in err
    assert "CLAUDE.md: must hold the one line '@AGENTS.md'" in err
    assert ".ignore: must name /spikes/specgen1b/labels/" in err


def test_a_tracked_file_deleted_from_disk_is_skipped_not_read(repo):
    """lint_repo.tracked_text_files reads what is on disk: a tracked file deleted in the working tree has no text."""
    (repo / "logo.png").unlink()
    files = gitfiles.tracked_text_files(repo)
    assert "logo.png" not in files
    assert "AGENTS.md" in files


def test_a_nested_bold_run_is_part_of_the_title():
    """The title runs to the bold close that matches its open, as a reader sees it (agents_md delta 4, N2)."""
    rules, _ = guards.standards_rules(HONESTY + "## Engineering standards\n\n- **A **B.** C.** Text.\n")
    assert rules == [(3, "H."), (7, "A B. C.")]


def test_titles_drop_format_characters_so_two_rules_cannot_share_a_title_unseen():
    """'R.' and 'R<zero-width space>.' read alike, so they are one title, refused the second time (N3)."""
    problems = _held(HONESTY + "## Engineering standards\n\n- **R.**\n- **R\u200b.**\n", "H. | B1", "R. | B1")
    assert problems == ["AGENTS.md:8: a second rule titled 'R.'; each rule needs its own title and row"]


@pytest.mark.parametrize(
    ("table", "problem"),
    [
        ("| Rule | Guard |\n|---|---|\n| H. | B1 |\n| ~~R.~~ | B1 |\n", "4: a struck-through row reads as removed"),
        ("| Rule | Guard |\n|---|---|\n| H. | B1 |\n\n| X | Y |\n|---|---|\n| R. | B1 |\n", "5: a second table"),
    ],
)
def test_a_struck_row_and_a_second_table_are_refused(table, problem):
    """A struck row reads as removed, and a row in a second table as another table's (agents_md delta 4, N3, N5)."""
    rows, problems = guards.guard_rows(table)
    assert "H." in rows
    assert len(problems) == 1
    assert problems[0].startswith(f"docs/standards_guards.md:{problem}")


def test_table_lines_are_counted_as_markdown_counts_them():
    """A line separator inside a comment above the table splits a line for str.splitlines() but not for markdown-it,
    so the third cell below must still be read from its own line (N4)."""
    table = "<!--\u2028x\n-->\n\n| Rule | Guard |\n|---|---|\n| R. | B1 | x |\n"
    assert guards.guard_rows(table) == ({}, ["docs/standards_guards.md:6: not a row of two cells, '| rule | guard |'"])


def test_a_table_inside_a_blockquote_is_read_cell_by_cell():
    """The quote marks are not a cell (agents_md delta 4, X4-5)."""
    assert guards.guard_rows("> | Rule | Guard |\n> |---|---|\n> | R. | B1 |\n") == ({"R.": (3, "B1")}, [])


def test_an_h1_ends_a_rule_section_and_a_title_is_trimmed():
    """Two of delta 4's surviving mutants (X4-3): a top-level h1 ends the section, and a title loses its spaces."""
    rules, _ = guards.standards_rules(
        HONESTY + "## Engineering standards\n\n- **&#32;R.&#32;** Text.\n\n# Next\n\n- **S.**\n"
    )
    assert rules == [(3, "H."), (7, "R.")]
