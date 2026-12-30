# agents_md delta 5: Executor

Reviewed `e02e9850` (REVIEW_d5.diff) in export_d5_exec. Every run used the agents-md venv with
`PYTHONDONTWRITEBYTECODE=1`. I printed `__file__` to confirm the export's `lint_guards` and `lint_agent_docs` were the
ones imported. The export is not a git checkout, so three repository tests fail on `git ls-files` (exit 128) whatever
the code says: `test_the_repository_documents_need_no_marker_exemption`,
`test_every_rule_in_the_repository_has_one_guard_row_and_every_row_one_rule` and
`test_the_repository_passes_both_checks`, plus `test_records.py::test_lint_records_runs_alone_on_this_repository`.
I deselected them for the mutation runs. To stand in for them I ran `check_guards` on the real AGENTS.md, with files
read from disk (scratchpad `d5x_real.py`).

Mutation harness: scratchpad `d5x/mut.py`. It changes one string, runs `tests/test_lint_standards.py` and
`tests/test_lint_agent_docs.py`, restores the file and checks it with `filecmp.cmp(shallow=False)`. Afterwards a `cmp`
against the copies in `d5x/orig_*` matched for all three mutated files (`lint_guards.py`, `lint_agent_docs.py`,
`tests/_records.py`).

## Findings

**X5-1 SHOULD-FIX, `scripts/lint_guards.py::raw_blocks`. Deferred, but the owner should read it.**
An inline HTML comment that opens mid-line and runs over several lines still hides a rule. No check reports it.
- Input: `- **R.** Text. <!--\n  **S.** Hidden rule binding agents.\n  -->`
- Result: rules `[H., R.]`, stray `[]`, raw `[]`, inline `[]`.
- How it works: markdown-it makes this an `html_inline` token inside R's paragraph, not an `html_block`. Every agent
  still reads S's text.
- The limit: the hidden text can't be shaped like a bullet. A line starting `- ` inside it would start a list.
- What does catch it: a guard written there is found (the raw pass). A comment opening on its own line inside the item
  becomes an `html_block` and is refused (probed).

The code does what the ruling says word for word: it refuses code or HTML **blocks**. But F2's defect was "a rule in
an HTML comment reaches every agent", and the ruling says "comments included". An inline comment is a comment. The
existing test `- **S.** A rule. <!-- a note -->` → no finding shows the author allows inline comments on purpose.
- If the owner meant every comment: this is case 2 (the check passes something it should refuse), and it folds now.
- If the owner meant blocks only: it is deferred.
- Fix (unverified): refuse an `html_inline` comment holding a newline inside a rule section, or any inline comment.
- Trigger: the owner's reading of "comments included", or the first inline comment added to a rule section.

**X5-2 NIT, `scripts/lint_guards.py::_guard_line`. Deferred.**
Two more places an agent reads text the page doesn't show, and neither is searched:
- a link title: `[x](y "Guard: B1")`
- a reference-definition comment: `[//]: # (Guard: B1)`. markdown-it emits no token for this, so it also hides a rule
  in the F2 sense.

Both pass with no finding (probed). Not case 1: the docstring's "comment" means an HTML comment, and its list says "a
comment's text and alt text". AGENTS.md holds neither.
- Trigger: B98's move of `MARKDOWN` to its own module, or either construct appearing in AGENTS.md.

**X5-3 NIT, `scripts/lint_guards.py::_is_stray`. Deferred.**
Two mutants survive:
- Dropping `tok.level == 0` on the other-list branch. The lint would then refuse a nested `*` or `1.` list inside a
  rule. This makes it stricter, not weaker, and the real tree has no such list (I ran the mutant on it: no findings).
  It needs a test that a nested ordered list inside a rule passes.
- Dropping `i > 0`. This is equivalent: at i = 0, `section[-1]` is the section's last token, which is never a level-1
  `list_item_open`.

Neither can make the gate pass something it should refuse. Trigger: the next change to `_is_stray`.

**X5-4 NIT, `scripts/lint_guards.py::_is_stray`. Deferred. This hole predates the commit.**
A table in a rule section whose cell opens in bold (`| **S.** | x |`) is neither counted nor reported stray, because
only paragraphs are checked. The page shows it, so nothing is hidden. Trigger: a table in a rule section.

## Mutation claims in the commit message: all hold

Each line below is mutation → number of failing tests (RED); "(claim n)" is the count the commit message gave.
- `_sections`, nested heading ends a section (drop `tok.level == 0`) → RED 2 (claim 2)
- `check_guards` without `raw_blocks` → RED 7 (claim 7)
- fence not refused → RED 2 (claim 2). Also checked: `code_block` not refused → RED 1; `html_block` not refused → RED 4.
- title ends at the first bold close → RED 1 (claim 1)
- format characters kept in `_shown` → RED 4 (claim 4)
- guard search reads only the shown text → RED 2 (claim 2). Also checked: only the raw text → RED 1, because
  `Guard <!-- x -->: B1` needs the shown pass first.
- comment text not read → RED 1; alt text not read → RED 1 (claims 1, 1)
- struck row allowed → RED 1; second table allowed → RED 1 (claims 1, 1)
- `splitlines` instead of markdown-it's line split → RED 1 (claim 1)
- quote marks kept as a cell (drop `lstrip("> \t")`) → RED 1 (claim 1)
- `.roorules-` removed → RED 2 (claim 2)
- X4-3's two survivors, now killed: an h1 not ending a section → RED 1; title not trimmed → RED 1
- Also checked: nested item's first paragraph made non-stray → RED 3; markup `-` check dropped → RED 2
- `lint_agent_docs`, each entry checked:
  - `.roo/rules-` removed → RED 1
  - `.roo/rules/` back to `.roo/rules` → RED 1 (`.roo/rulesbook.md` refused)
  - `.junie/guidelines` back to `.junie/` → RED 1 (`.junie/mcp/mcp.json` refused)
  - `.junie/guidelines`, `.junie/rules/` and `.junie/playbook.md` each removed → RED 2, 1, 1
- X4-2: removing `lint_markers` from `tests/_records.py`'s ORDER, run under the repository's own `pythonpath=["src"]`
  (not the brief's `PYTHONPATH`, which puts `scripts/` on the path and hides the defect):
  - `test_records.py`: 1 → 2 failing (the extra one is the module loading `lint_guards`)
  - `test_records_branches.py`: 0 → 1 failing
  - Restored, they pass: 111 plus the git test, and 51. This matches the claim of 112 and 51.

The real tree: no findings, 28 checked (22 partly), 27 review-only, raw `[]`, stray `[]`. This matches the commit
message.

## Fold-table statuses (delta4_fold.md, my lens's rows and the rows I could check by running)

| Id | Status | Read from |
|---|---|---|
| F1, D4-W1, X4-1 | fixed | `_sections` has `tok.level == 0`. The quote-heading and item-heading tests go red without it. The item-heading case no longer raises IndexError (probed) |
| F2 | fixed (against the ruling as worded) | `raw_blocks` refuses `html_block`, `fence` and `code_block` at any depth, quoted or in an item (probed). The inline-comment remainder is X5-1, which waits on the owner's reading |
| X4-2 | fixed | ORDER has `lint_markers`; the mutation above |
| D4-W2, A4-N1, A4-N2 | fixed | `> **Q.**` and a later bold paragraph are stray (tests, RED 3 under mutation, probe). The HTML block line is refused by `raw_blocks`. `i > 0` is present |
| N1 | fixed | raw pass; RED under both mutations |
| N2 | fixed | `accumulate` depth; RED 1 |
| N3 | fixed | `Cf` filter in `_shown`; `s_open` refusal; RED 4 and 1 |
| N4 | fixed | split on normalised `\n`; RED 1 |
| N5 | fixed | `tables[1:]`; RED 1 |
| N6, A4-N4, D4-W4 | fixed | entries as listed; every entry killed by a mutation |
| X4-3 | fixed | both survivors now RED 1 |
| X4-4 | deferred (reason: the finding still fires, at line 9 rather than 10, probed for a code span and an alt text that spans lines; trigger: a change to `_shown`'s line counting or B98's move) | probe |
| X4-5 | fixed | `lstrip("> \t")`; RED 1 |
| N7, A4-N3, A4-N5 (docstring), D4-W3, D4-W5 | not mine to set (documentation); the docstrings I read are accurate | |
| Trust (scope) | not mine to set | |

## Clean

- The `accumulate` close search terminates: markdown-it balances `strong_open` and `strong_close`.
- `raw_blocks` line numbers match the test expectations.
- `COMMENT.fullmatch` on `html_inline` keeps the line count in raw mode.
- `test_a_rule_section_holds_no_code_or_html_block`'s claim "rules it holds aren't counted" holds (`review_only=2`).
- No test in the diff is unable to fail. Every new test went red under at least one mutation.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 3 NIT; 0 block now (X5-1 blocks under case 2 if the owner reads "comments included"
as every comment).
