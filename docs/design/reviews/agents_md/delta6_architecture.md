# agents_md delta 6: Architecture

Reader: Architecture lens. Export: `export_d6_arch` (head `f8d6dc43`), read and run only there. Python: the brief's
venv, the repository's own `pythonpath`, no `PYTHONPATH`; every run printed `lint_guards.__file__` in the export.
Probes in `<scratchpad>/d6arch_probe/`. The one mutation (A6-1's fix) was restored byte-identical (`cmp`).

## Findings

### A6-1 SHOULD-FIX: `scripts/lint_guards.py` (module docstring); also the fold message and the delta-5 fold table
**Blocks: case 1 (a false claim).**

The module docstring says "A rule section holds only what the lint reads (headings, paragraphs, '-' bullet lists
and quotes ...): a block, inline form or line outside that allowlist is refused (unread_forms), and so is a
rule-shaped block the lint would not read as one (stray_rules)". 56e8fdbe's message says the same: "'-' bullet lists
and quotes (READ_BLOCKS)". `READ_BLOCKS` holds `bullet_list_open` whatever its marker. `_is_stray` refuses a list
not marked '-' only at the top level (`tok.level == 0`). So a nested `*` or `+` list passes both checks.

Scenario (ran it, `probe.py`): under `## Engineering standards`, `- **B.** text.` followed by `  * nested **C.**
rule` gives `unread_forms == []`, `stray_rules == []`. The section holds a non-'-' bullet list, and both the
docstring and the message say it can't. Nothing goes uncounted through this gap: the nested list's inline runs are
read by `inline_guards`, and a nested item that opens in bold is still stray. So the code is safe. What's false is
the claim, and the code is looser than the ruling's own wording as the brief relays it ("`-` bullet lists").

Fix, either one:
(a) Reword to what the code does: "bullet lists (a top-level one marked '-', stray_rules)". The same change is
needed in the message's wording in the hand-off note. Unverified, but it's text only.
(b) Make the code match the ruling: in `_unread_blocks`, refuse `bullet_list_open` with `markup != "-"` at any
level. Partly verified. With that change in the export, AGENTS.md gives `unread_forms == []` and the nested case is
refused. `tests/test_lint_standards.py` then has 4 failures: two are the `* **S.**` and `+ **S.**` cases of
`test_a_rule_the_lint_would_not_read_is_refused`, which would now also get the UNREAD finding and need their
expectations changed (the other two are the export's git-dependent failures, below). `_is_stray`'s bullet branch
then repeats the refusal and could go.

The owner's ruling decides between (a) and (b). (a) is the smaller change and is enough to fold.

### A6-2 NIT: `scripts/lint_guards.py::_is_stray`, the module docstring's "so no rule goes uncounted"
**Deferred.**

A heading in a rule section that opens in bold (`### **C.** Always do X.`) is in the allowlist. It isn't counted
and it isn't stray (`probe.py`: no finding). `_is_stray` looks only at paragraphs. Neither docstring claims headings
are checked, and no file here holds such a heading: AGENTS.md's `###` headings are group names. **Trigger:** the
next change to `_is_stray`, or a heading opening in bold in a rule section.

### A6-3 NIT: `scripts/lint_guards.py::unread_forms` and the 56e8fdbe message ("A refused block is reported once, at its first line")
**Deferred.**

`_unread_blocks` keeps that promise for the block walk. But `unread_forms` then runs `_unread_inline` over every
inline token in the section, including those inside a refused block. A refused table or ordered list that also
holds an image or inline HTML is reported twice, at its first line and at the inline form's line (`probe2.py`:
`[7, 8]` and `[7, 9]`). The message's other sentence ("one finding a line") still holds, and the extra finding is
for a second refused form, so the lint's verdict is right. **Trigger:** the next change to `unread_forms` or
`_unread_inline`.

### A6-4 NIT: `scripts/lint_guards.py::UNREAD` (the finding's text)
**Deferred.**

The same message, "holds only headings, paragraphs, bullet lists and quotes", is given for a link's title, an image
or inline HTML. Each of those sits inside a paragraph, which the message lists as allowed. So the author isn't told
what to remove (`probe.py`, "linkref title": the finding is at line 7 and doesn't name the title). It isn't false,
just unhelpful. **Trigger:** the next change to the findings' wording, or B98's move.

## Fold table (`delta5_fold.md`): statuses for the rows this lens covers

| Row | Status | What I read or ran |
|---|---|---|
| T5-1, X5-1, A5-NIT1 | **fixed** | Each of these gets an `unread_forms` finding at its line: a comment mid-line, a comment over two lines, a comment block, a comment in a quote, and a comment in the honesty section. `test_a_rule_markdown_shows_is_read` no longer holds the "inline comment hides only itself" case. The message puts its correction first. |
| A5-SF1 | **fixed** | `lint_markers._inline_text`'s docstring names `lint_guards._shown` and how the two differ. The difference it states matches both bodies. |
| A5-SF2 | **fixed** | `guard_rows`' docstring names the struck-through row and the second table. Both are in the body. |
| D5-W1 | **fixed** | `_shown`'s docstring names the exception (a break folded inside a code span or an image, X4-4). |
| T5-2 | **fixed** | An image (`![Guard: x](b)`) and a link-reference definition inside an item (line 9) are each refused. |
| A5-NIT2, X5-2 | **fixed** | Inline HTML (so a tag's attribute), a link's title and a link-reference definition are each refused (`probe3.py`). A definition outside the section that carries a title is refused through the link that uses it. The table still says `_guard_line` wasn't changed. That's true, and it's moot. |
| A5-NIT3 | **deferred** (confirmed) | `_shown` still holds both policies behind `raw`. Trigger unchanged: B98's move of `MARKDOWN`. |
| A5-NIT4 | **deferred** (confirmed) | Not touched. Trigger unchanged. |
| A5-NIT5 | **open** | The module docstring now names `unread_forms` and `stray_rules`, but it states the allowlist wrongly (A6-1). It's fixed when A6-1 folds. |
| X5-4, D5-W2 | **fixed** | A table in a rule section is refused once, at its first line (`probe2.py`). |

I didn't set X5-3, D5-W3 or D5-W4: they belong to other lenses and I didn't check them.

## Checked and clean

- **Root fix, not a band-aid.** `unread_forms` fails closed: a block, an inline form, or a line outside any block
  is refused unless the allowlist names it. That ends the denylist pattern every round had found a new hole in. The
  line check (`_unread_lines`, over each `Section`'s spans) catches what makes no token, such as a link-reference
  definition. Containers are counted only through the blocks inside them.
- **One job per function.**
  - `_sections` finds sections and their spans.
  - `_unread_blocks`, `_unread_inline` and `_unread_lines` each refuse one kind of form.
  - `unread_forms` is a short list of those three steps.
  - `_source_lines` is the one place lines are split, and both `unread_forms` and `guard_rows` use it.
  - `_shown`'s two policies stay deferred (A5-NIT3).
- **Docstrings are true to the code**, apart from A6-1: `_sections`, `Section`, `_is_stray`, `_unread_blocks`,
  `_unread_inline`, `_unread_lines`, `unread_forms`, `_inline_text`, `guard_rows` and `_shown`.
- **One owner.** The allowlist's vocabulary is held only in `scripts/lint_guards.py` (`READ_BLOCKS`, `READ_INLINE`,
  `CONTAINERS`; the prose there points at them). No document restates it: I grepped AGENTS.md, `docs/*.md`,
  `docs/design/*.md`, the backlog and the lessons. The owner's ruling is recorded in the fold table.
- **Sizes.**
  - `lint_sizes.check_sizes` over `scripts/lint_*.py` reports nothing. `lint_guards.py` is 432 lines.
  - `ruff check` passes on `lint_guards.py` and `lint_markers.py`.
  - The new functions are split by form, not cut at the line count.
- **On the real tree.** On AGENTS.md, `unread_forms`, `stray_rules` and `inline_guards` each return `[]`, and
  `standards_rules` reads 55 rules with no missing section.
- **Tests.** `tests/test_lint_standards.py`: 251 passed, 1 skipped, 2 failed. The two failures
  (`test_the_repository_documents_need_no_marker_exemption` and
  `test_every_rule_in_the_repository_has_one_guard_row_and_every_row_one_rule`) are `git ls-files` failing because
  the export isn't a repository. They aren't defects. `scripts/lint_standards.py` can't run in the export for the
  same reason.
- **The merge.**
  - The combined diff touches only `docs/generated/decisions_index.md`, `docs/known_gaps.md`, the tissue gap record,
    `docs/lessons_maxim_in_games.md` and `tests/test_stimuli_wire.py`, which matches the message.
  - The gap record takes main's `closes_at` whole (agents part 8, O289) and renames its gate's citation to AGENTS.md.
    `known_gaps.md`'s body says the same.
  - The three indexes are regenerated. I loaded the export's records and ran `lint_records.generated`, `relations`
    and `check_records`: all `[]`.
- **The `CLAUDE.md` count.** Among #207's files, live `CLAUDE.md` citations remain only where the message says:
  the four review reports (`delta_architecture`, `delta_biofaithful` ×2, `round1_architecture`,
  `round1_biofaithful`), plus lines from before #207: `decisions/sem_stimuli.md:4` is the "Moved verbatim at
  5c054f6" header that all eight decision logs carry, and the index lines come from older records. Lesson 95 and the
  `src/` and `tests/` files hold none. The two renames the message names are in the tree. CLAUDE.md is `@AGENTS.md`.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 3 NIT; 1 blocks (A6-1, case 1).
