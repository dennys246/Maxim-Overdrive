# agents_md delta 6: Executor

Export: `export_d6_exec` at f8d6dc43, the only tree read. Runs used the repository's own `pythonpath` (`src`) and no
`PYTHONPATH`. `lint_guards.__file__` resolved to the export. `PYTHONDONTWRITEBYTECODE=1` was set throughout. Every
mutant was restored from a copy and checked with `filecmp`/`cmp`: byte-identical after each one and at the end.

Two tests in `tests/test_lint_standards.py` fail in the export only because it is not a git repository
(`git ls-files` exits 128): `test_the_repository_documents_need_no_marker_exemption` and
`test_every_rule_in_the_repository_has_one_guard_row_and_every_row_one_rule`. I deselected both for the mutation
runs. `scripts/lint_standards.py` fails in the export for the same reason. In its place I called
`check_guards` on the real AGENTS.md, the guards table and the backlog records.

## Findings

**X6-1 NIT, `scripts/lint_guards.py::_source_lines`. Deferred.**
No test fails when the CR normalisation is removed. Both mutants survive the module's tests:
- `text.split("\n")`, which also drops the CRLF handling
- dropping only `.replace("\r", "\n")`

This covers both callers, `unread_forms` and `guard_rows`. The second one predates the fold: the old inline split
in `guard_rows` was untested too.

Failure scenario: someone "simplifies" `_source_lines`, and an AGENTS.md with old-Mac line endings makes
`_unread_lines` raise `IndexError`. I ran this mutant on a lone-CR section holding a link-reference definition and
got the traceback.

The shipped code is right. On the same input, both lone CR and CRLF, it reports line 11 as it should. So the lint is
correct and the gap is in the tests: this is not a gate that can't fail (case 2), and not a false claim. The message
says the split matches markdown-it, which is true, and does not say a test proves it.
- Trigger: the next change to `_source_lines`, or a CR line ending in AGENTS.md or `docs/standards_guards.md`.
- Fix, verified by the probe above: add a lone-CR case to `test_a_rule_section_holds_only_what_the_lint_reads`, in
  the style of `test_lint_standards.py:159`, e.g. `'[x]: u "t"'` with every `\n` replaced by `\r`, expecting
  `[9]`.

**X6-2 NIT, `scripts/lint_guards.py::READ_INLINE`. Deferred.**
A link's destination is text an agent reads but the page doesn't show, and nothing searches it. Both of these pass
with no finding (probed):
- `[x](Guard:B1)`
- `[a](<- **S.** do X always>)`

This follows the owner's ruling exactly ("links without a title" are allowed), so the code matches the message. It
is not case 1 either: the A5-NIT2 row's "none can hold a guard unseen" names three forms (inline HTML, a link's
title, a link-reference definition), and each of those is refused (probed). AGENTS.md holds no such link.
- Trigger: a link destination in a rule section that is not a URL or a path, or the next change to `READ_INLINE`.

**X6-3 NIT, `scripts/lint_guards.py::_is_stray`. Deferred. This predates the fold.**
A heading that opens in bold, such as `#### **S.** A rule.`, is neither counted as a rule nor reported as stray.
Headings are on the allowlist, but `_is_stray` checks only paragraphs and bullet lists. The page shows the heading,
so nothing is hidden, and AGENTS.md has none in its rule sections.
- Trigger: a level-3 or deeper heading in a rule section, or the next change to `_is_stray`.

**X6-4 NIT, `REVIEW_d6_fold_msg.txt`. Deferred, no fold.**
The message says it "converts" `test_a_rule_markdown_shows_is_read`. In fact the fold deleted that test's case
`- **S.** A rule. <!-- a note -->`, and the test now holds nothing about comments. The refusal the premise turned
into is held elsewhere, and for the same shape (a rule with an inline comment on its line):
- `test_an_inline_guard_in_a_form_the_lint_does_not_read_is_refused_and_so_is_the_form`
- the new comment cases of `test_a_rule_section_holds_only_what_the_lint_reads`

So nothing went untested. I read this as loose wording, not a false claim.
- Trigger: none. It is wording in a signed message.

## Mutation proof of the fold's guards

I wrote my own 24 mutants, covering the fold message's 14 and more, and ran each against
`tests/test_lint_standards.py`. All 21 that break the gate went RED:
- the block allowlist off
- a refused block's insides reported
- the inline allowlist off
- a link's title allowed
- breaks not counted
- a comment's own newlines not counted
- `_unread_lines` dropped
- containers counted as holding lines
- `MARKS_ONLY` matching only blanks
- `MARKS_ONLY` matching anything
- a span run to the end of the file (a `pass` mutant; my first attempt broke the indentation, I redid it)
- `set` dropped (one finding a line)
- `_is_stray`'s bullet branch returning `False`
- the old ordered-list stray branch put back (the ordered-list case is now a double finding, so the test goes red)
- each of these added to an allowlist: table, `hr`, image, `html_inline`, ordered list
- `unread_forms` dropped from `check_guards`

Three mutants survived:
- The span starting at `map[0]` instead of `map[1]`. This is equivalent: the heading's own `inline` token is in the
  section, and its map holds that line.
- The two `_source_lines` mutants (X6-1).

The `_is_stray` mutant that drops `tok.level == 0` was run under the X5-3 row below, where its result is reported.

The fold message's own case-correction (a line opening with `<!--` is an HTML block, so the comment goes mid-line)
holds. The case `Text.\nMore. <!-- a --> and <!-- b -->` kills the line-count mutant.

## Claims checked against the tree

- **Real tree counts.** `check_guards` on the real AGENTS.md gives `[]` and `GuardCounts(checked=28, partly=22,
  review_only=27)`, as the message says.
- **Branch coverage.** `lint_guards.py` and `lint_markers.py` are at 100% branch coverage under
  `tests/test_lint_standards.py`, with the two git-dependent tests deselected: 346 statements, 152 branches, 0
  missed.
- **The allowlist matches the ruling.** The code is the ruling:
  - Blocks: headings, paragraphs, `-` bullet lists (other markers are stray), quotes.
  - Inline: `text`, `code_inline`, breaks, `strong`, `em`, `s`, and links without a `title` attribute (an empty title
    is refused too).
  - Lines: every non-blank, non-marks-only line must be held by a block. Probes confirmed that a link-reference
    definition is refused at the top level, inside an item, inside a quote and with CR or CRLF endings.
  - Under commonmark+table+strikethrough on markdown-it 4.3.0, the parser emits no inline type outside
    `READ_INLINE` that the lint fails to refuse. Entities are joined into `text`, and autolinks are `link_open`
    with no title.
- **Docstrings (A5-SF1, A5-SF2, D5-W1, A5-NIT5).** Each states what the code does:
  - `_inline_text` names `_shown` and how the two differ.
  - `guard_rows` names the struck-row and second-table refusals.
  - `_shown` names the X4-4 exception.
  - The module docstring names `unread_forms` and `stray_rules`.
- **The merge's account.**
  - The combined diff touches five files. Three are generated indices, and `lint_records.generated` reports none
    stale on the export.
  - The gap record takes main's `closes_at` whole, and its `gate` says AGENTS.md.
  - `tests/test_stimuli_wire.py`'s docstring says AGENTS.md.
  - Grep of the 75 files #207 changed: the remaining `CLAUDE.md` mentions are:
    - the four `agents_stimuli` review reports (`delta_architecture`, `delta_biofaithful`, `round1_architecture`,
      `round1_biofaithful`), which keep it as history, as the message says
    - generated or older text: the `decisions/sem_stimuli.md` header (a move note from phase1/docs-contracts), the
      decisions index rows for O292, RL5 and `claude-md`, and older lessons in the lessons index
  - None is in live text #207 added. I counted the two renamed citations from the combined diff; I could not
    recount against the merge base without git.
  - No `src/`, `scripts/` or `tests/` file outside the lint's own fixtures cites CLAUDE.md.
- **Not checked.** The test counts (11,498 and 11,700), because the full gate can't run in the export.

## Fold table statuses (rows my lens covers)

| Id | Status | Read from the tree |
|---|---|---|
| T5-1, X5-1, A5-NIT1 | fixed | `_unread_inline` refuses `html_inline`, so a comment is refused on the line it opens on. The four test changes hold the refusal (X6-4 on wording). The mutants "inline allowlist off" and "html_inline allowed" go RED. The correction comes first in the message. |
| A5-NIT2, X5-2 | fixed | Each named form is refused. Probed: `[//]: # (Guard: B1)` at the top and inside an item, `<b title='Guard: B1'>`, and `[x](y "Guard: B1")`. The link-destination variant is new and deferred as X6-2. |
| X5-3 | deferred | Its trigger fired, since the fold changed `_is_stray`. I re-ran the mutants: dropping `tok.level == 0` still survives. It only makes the lint stricter, and on the real AGENTS.md it gives `[]`. The ordered-list half is moot, since `unread_forms` now refuses any ordered list. `i > 0` stays equivalent. New trigger: a nested non-`-` bullet list in a rule section, or the next change to `_is_stray`. |
| X5-4, D5-W2 | fixed | `table_open` is outside `READ_BLOCKS` and reported once at its first line. "table allowed" and "insides reported" both go RED. |

I confirm the author's `deferred` statuses on A5-NIT3, A5-NIT4, D5-W3 and D5-W4. None of their triggers fired in
this fold: `MARKDOWN` didn't move, and neither did `OTHER_INSTRUCTION_DIRS` nor the name list.

Counts: 0 BLOCKER, 0 SHOULD-FIX, 4 NIT. 0 block.
