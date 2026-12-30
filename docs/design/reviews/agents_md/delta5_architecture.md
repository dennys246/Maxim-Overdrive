# Delta 5, Architecture lens: phase1/agents-md, e02e9850 (the delta-4 fold)

Read from my export's head files and `REVIEW_d5.diff`. Runs used the agents-md venv with
`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:scripts:.`; `lint_guards.__file__` printed the export's copy.

Counts: 0 BLOCKER, 2 SHOULD-FIX (both case 1, one-line folds), 5 NIT (all deferred). 2 block.

## Findings

### SHOULD-FIX 1: the A4-N3 fold row and the commit claim "each docstring" says how it differs; one does not

`docs/design/reviews/agents_md/delta4_fold.md` row A4-N3 (and the commit's "the renderers' ... docstrings").
**Defect.** `scripts/lint_guards.py::_shown`'s docstring now names `lint_markers._inline_text` and how it differs.
`scripts/lint_markers.py::_inline_text` is not in the diff. Its docstring still says only "The rendered text of an
inline token", with no mention of `_shown` or why it keeps raw HTML. The fold row says "Each docstring says how it
differs", which is false for that one.
**Failure scenario.** Someone editing `_inline_text` reads a docstring that claims it is the rendered text. They
don't learn that a second renderer with a different policy exists, which was A4-N3's point.
**Blocking: case 1** (a false claim in a fold row).
**Fix (unverified, docstring only).** Add one clause to `_inline_text`, e.g. "keeps raw HTML and alt text, since a
marker may not hide in a comment; not lint_guards._shown, which gives what a reader sees". Or reword the row to
"`_shown`'s docstring says how it differs".

### SHOULD-FIX 2: `guard_rows`' docstring lists its findings, and leaves out two the fold added

`scripts/lint_guards.py::guard_rows`.
**Defect.** The docstring says it returns "findings: a title listed twice, and a line a reader sees as anything but
a row of two cells". The fold added two more: a struck-through row, and a second table. It reads as the complete
list, and it is not.
**Failure scenario.** A reader of the docstring decides a struck row is silently skipped, or that a second table
counts. That is the very behaviour N3 and N5 removed.
**Blocking: case 1** (a docstring claim, stale after this fold).
**Fix (unverified).** "…a title listed twice, a struck-through row, a second table, and a line a reader sees as
anything but a row of two cells."

### NIT 1: an inline HTML comment in a rule section still holds an uncounted rule

`scripts/lint_guards.py::raw_blocks`.
`- **A.** Do a. <!-- - **Hidden.** Never push main. -->` gives one rule, no stray finding, no raw-block finding and
no inline-guard finding. I ran it. The text binds an agent that reads the bytes, and no row is asked of it. The
code does what the ruling says as written ("no code or HTML block, comments included"), because an inline comment
is not a block. F2's finding, though, was "a rule in an HTML comment". The Trust reader should judge whether the
ruling meant every comment. AGENTS.md holds no `<!--` at all today.
**Deferred.** No file here holds it, and the ruling's text is met. Trigger: the first `<!--` in AGENTS.md's rule
sections, or the owner reading the ruling as covering inline comments. The fix is the same scan over `html_inline`
tokens of the sections (unverified).

### NIT 2: a guard in a tag's attribute is not searched

`scripts/lint_guards.py::_shown`. With `raw`, only a whole-comment `html_inline` yields its text. A
`<span title="Guard: x">` yields nothing, so `inline_guards` passes it. I ran it.
**Deferred.** No file holds it; it is an edge case of N1. Trigger: the next change to `_shown` or `_guard_line`.

### NIT 3: `_shown(raw=...)` is one function with two policies behind a flag, and `_sections` parses four times

`scripts/lint_guards.py::_shown`, `scripts/lint_guards.py::check_guards`.
The boolean switches what counts as text (comment bodies, alt text), so one function decides two policies. A
`_read`/`_shown` pair sharing a token walker would say so in the names. Separately, `standards_rules`,
`stray_rules`, `raw_blocks` and `inline_guards` each call `_sections`, so AGENTS.md is parsed four times per run.
That is cheap, but it means the four can't share one view of the sections by construction.
**Deferred.** These are design preferences, with no defect. Trigger: B98's move of `MARKDOWN` to its own module (a
third reader), or a fifth section scan.

### NIT 4: `OTHER_INSTRUCTION_DIRS` now holds file prefixes, not folders

`scripts/lint_agent_docs.py::OTHER_INSTRUCTION_DIRS` holds `.roorules-`, `.junie/playbook.md` and
`.junie/guidelines`. The comment above it was corrected to say "Path prefixes", so nothing in it is false, but the
name is.
**Deferred.** A rename, with no behaviour change. Trigger: the next change to that list (B97's trigger too).

### NIT 5: the module docstring of `lint_guards` doesn't name the raw-block or stray refusals

`scripts/lint_guards.py` (module docstring). It lists three refusals: a row matching no rule, a title listed twice,
and an inline `Guard:`. It does not list the owner's new ruling (no code or HTML block in a rule section) or the
stray-rule refusal. It does not read as exhaustive, so this is not case 1.
**Deferred.** Trigger: the next change to `lint_guards`' refusals.

## Fold-table statuses (rows this lens covers, read from the tree at e02e9850)

| Id | Status | What I read |
|---|---|---|
| F1, D4-W1, X4-1 | fixed (Arch) | `_sections` ends a section only at `heading_open` with `level == 0`. A probe with `> ## Q` followed by `- **B.**` keeps B. A probe with `## Q` in an item doesn't crash and keeps the rule. |
| F2 | fixed (Arch) against the ruling's text | `raw_blocks` refuses `html_block`, `fence` and `code_block` at any depth in a section. The old `<!-- x --> - **S.**` form is refused, and so is `<div>` inside an item. Residue: an inline comment (NIT 1, deferred). |
| X4-2 | fixed (Arch) | `lint_markers` is in `ORDER`. With `PYTHONPATH=src` only, `test_lint_guards_reads_backlog_ids…` passes. With the line removed it fails, and the file was restored (`cmp`). |
| D4-W2, A4-N1, A4-N2 | fixed (Arch) | `> **Q.**` gives 1 stray finding. Bold in a nested or quoted item is stray. A comment-led block with text after it is a raw block. |
| A4-N3 | open (Arch) | B98 has the `MARKDOWN` move, and `_shown`'s docstring says how it differs. `_inline_text`'s does not (SHOULD-FIX 1). |
| A4-N4 | fixed (Arch) | `.junie/guidelines`, `.junie/rules/`, `.junie/playbook.md`. Tests pass `.junie/mcp/mcp.json`. |
| A4-N5 | fixed (Arch) | `_owner_sections` says "named once". `_is_stray` checks `i > 0`. B97's body is wrapped to 120 (only its unchanged `lands_with` line, 126, is over). |
| N7 | fixed (Arch) | B97, the guards row ("a wholly ignored or a symlinked folder") and the `lint_agent_docs` docstring agree. Checked against `lint_repo.repository_names`: `--directory` applies to the ignored listing only, and `_second_file` doesn't match a bare `.cursor/rules` link name, so B97's three cases are true. |
| D4-W3 | fixed (Arch) | `lint_contracts` has exactly two backtick scans, `blocks()` (l.82) and `markers()` (l.183). B98 names them correctly. |
| D4-W5 | fixed (Arch) as the author's note | The `STRAY` constant remains as the message string. The commit message says so. |

I set no status on N1–N6, D4-W4 or X4-3–X4-5: they belong to the other lenses.

## Checked and clean

- **The real tree.** `check_guards` on AGENTS.md, `docs/standards_guards.md` and the backlog records: no findings;
  `GuardCounts(checked=28, partly=22, review_only=27)`, as the commit claims.
- **Sizes and lint.** `lint_sizes.check_sizes` on `lint_guards`, `lint_agent_docs` and `tests/_records.py` returns
  nothing (344 lines). `ruff check` on the touched scripts and tests passes.
- **Structure.** Each function has one job, and the docstrings match the code:
  - `_sections` reads; `standards_rules` counts; `stray_rules`, `raw_blocks` and `inline_guards` are separate
    refusals.
  - `_is_stray`'s docstring matches its code: a non-`-` top-level list, or a bold-led paragraph anywhere but a
    top-level item's first.
  - `_title` matches nested bold by depth. Its `next` relies on markdown-it closing every bold run, which the
    docstring states.
- **The loader.** `tests/_records.py` loads `lint_agent_docs`, then `lint_markers`, before any module that imports
  `lint_guards`. `lint_markers` imports only `re` and markdown-it, so the order holds.
- **The tests alone.** Run on their own, `test_records.py` gives 111 passed and 1 failed. The failure is
  `test_lint_records_runs_alone_on_this_repository`, because my export is not a git repository, not because of the
  diff. `test_records_branches.py` gives 51 passed.
- **One owner.** No contract is restated, and B98 is the one place the `MARKDOWN` move is written.
- **Band-aids.** None: no `TEMPORARY`, no `noqa`, no pragma.

Counts: 0 BLOCKER, 2 SHOULD-FIX, 5 NIT; 2 block (both case 1).
