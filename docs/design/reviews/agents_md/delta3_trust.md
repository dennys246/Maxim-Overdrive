# Delta 3, Trust boundary lens (phase1/agents-md, 52ca9522..bfac448e)

Ran in my own copy of the export (`export_d3_trust`, imports checked to load from its `scripts/`), with the
worktree's venv. Probes: `<scratchpad>/trust3/probe.py` (`check_guards` on crafted AGENTS.md text),
`<scratchpad>/trust3/cm.py` (markdown-it-py, CommonMark, on the same inputs, to establish what a reader sees),
`<scratchpad>/trust3/agent_probe.py` plus a throwaway git repo `<scratchpad>/trust3/r` (`repository_names` and
`check_agent_docs`), `<scratchpad>/trust3/fix.py` and `<scratchpad>/trust3/fixcopy` (a proposed fix). The same
probe was run on a copy of the delta-2 export (52ca9522) for comparison. Narrow runs: `tests/test_lint_standards.py`
and `tests/test_lint_agent_docs.py`: 245 passed, 1 skipped, 3 failed. The 3 failures need a `.git`, which the export
lacks by construction (`git ls-files` exits 128), so they are not findings. On the real tree, `check_guards` returns no
problems and `GuardCounts(checked=28, partly=22, review_only=27)`, which matches the fold's "22 partly checked".

## Findings

### T3-1 SHOULD-FIX: `scripts/lint_guards.py::_shown_lines`: a rule the reader sees drops out of the guard count with no finding (a regression from this fold)

The fold for T2-3 and T2-4 now runs `standards_bullets` and `stray_rules` over `_shown_lines`, which was written
for the guards table. `_shown_lines` diverges from CommonMark in the hiding direction, so text a reader sees is
skipped. Anything skipped in AGENTS.md is neither counted nor required to have a row. That bypasses the check whose
job, in its own docstring, is that "no rule drops out of the count without a finding".

Probe: append each input below to a valid two-rule AGENTS.md whose table has no row for `S.`. markdown-it-py
(CommonMark) shows `S.` as a list item in every case. At bfac448e the lint returns `problems=[]` with unchanged
counts. At 52ca9522 it reports `'S.' has no row` for every one:

| Input | Why the lint skips it |
|---|---|
| `- **S.** A rule. <!-- note -->` | any line containing `<!--` anywhere is dropped whole (a comment that opens and closes on the line is still dropped) |
| ``Text with `<!--` in code.`` then a blank line, then `- **S.** …` | `<!--` in a code span, or mid-paragraph, starts "comment mode"; CommonMark opens an HTML block only when `<!--` begins the line |
| ```` ```x``` ```` then `- **S.** …` | a line of inline code is read as a fence opener, so everything after it is hidden |
| ``` ``` a`b ``` then `- **S.** …` | a backtick fence's info string can't hold a backtick, so this is not a fence |
| ```` ``` ```` / code / ```` ```py ```` / more / ```` ``` ```` / `- **S.** …` | a closing fence can't carry an info string, so the lint closes at `` ```py `` and then opens at the real close |
| `- **Q.** …` / two spaces then ```` ``` ```` / code / `- **S.** …` | a fence inside a list item closes when the item ends; the lint keeps it open to the end of the file |

The first row is the one that matters. An agent writing a rule that quotes a comment marker (AGENTS.md already tells
documents to quote markers and pragmas in code spans) silently takes that rule, and every rule after it up to a
closing `-->`, out of the count. Nothing on the shipped path does this today: AGENTS.md holds no `<!--` and no fence.
That is why this is SHOULD-FIX rather than BLOCKER. It is still the third round of holes in a hand-rolled Markdown
reader (D-T4, T2-2, now this).

Fix, partly verified: take the hidden lines from a real parser. markdown-it-py is already a dependency, and
`lint_markers` already builds `MarkdownIt("commonmark").enable(["table", "strikethrough"])`. Hide exactly the
`map` ranges of `fence`, `code_block` and `html_block` tokens. In `trust3/fixcopy` that change:

- makes all six probes report `'S.' has no row`;
- leaves the real tree unchanged (no problems, 28/22/27);
- keeps `tests/test_lint_standards.py` green except one case,
  `test_rows_markdown_hides_are_not_rows[text <!-- open\n| R. | B1 |\nclose --> text\n]`.

That case is an inline comment spanning lines inside a paragraph: a line-level filter can't see it, and the row
should not count. So the table half needs the rows taken from `table`/`td` tokens, not from lines. That half is
unverified. Taking cells from the parser would also settle T3-2 and T3-4 and the extra-cell rule of T2-1 by
construction.

### T3-2 NIT: `scripts/lint_guards.py::guard_rows`: E2-5's fold claim is not what the tree does

The fold row says a row with a trailing comment is "now 'not a row of two cells': it no longer ends with a pipe".
Ran `guard_rows` on Executor N5's own input, `| R. | B1 <!-- n --> |`, and on `| R. | B1 | <!-- note -->`. Both
still return `({}, [])`: the line is dropped whole by `_shown_lines`, and the rule then reports "no row". Only a
non-comment trailer (`| R. | B1 | # note`) gets "not a row of two cells". The failure stays loud, but the message
names the wrong cause and the fold table overstates the fix. The fix is T3-1's.

### T3-3 NIT: `scripts/lint_guards.py::_plain` / `INLINE_GUARD`: inline-guard spellings that still pass

Each of these is on a rule's continuation line, and each passes with no finding. A reader sees "Guard: B1" in all of
them:

- a zero-width space, raw (`Gu\u200bard:`) or as `&#8203;`;
- a soft hyphen, `&shy;`;
- `Gu<span>ard</span>:`;
- `Guard<b></b>:`;
- a code span, `` `Guard`: ``;
- a link, `[Guard](#x):`;
- an inline comment, `Guard<!-- -->:` (dropped whole, per T3-1);
- a Cyrillic `а`.

`&#x3A;`, `&colon;` and a no-break space before the colon are caught. The harm is low, as in delta 2: the rule
still needs its table row, so an inline guard is a stale second copy, not a substitute.

Fix, unverified: before matching, strip inline HTML tags, `[`, `]` and backticks, and drop Unicode category `Cf`
characters. Homoglyphs can't be closed by a pattern; say so in the comment rather than imply that "any spelling" is
covered.

### T3-4 NIT: `scripts/lint_guards.py::guard_rows`: a row shown as code can count

This is the inflation direction of T3-1's fence divergence, in the table. Probe: after the header and separator,
the lines are a bare backtick fence, a backtick fence with the info string `py`, `| R. | B1 |`, a bare backtick
fence, and `| S. | B1 |`. `guard_rows` returns `{'R.': (5, 'B1')}`. A reader sees R's row as code and S's row as a table row, so the lint
counts the hidden row and drops the shown one. It is visible as code, so the harm is small. T3-1's token-based fix
covers it.

### T3-5 NIT: `scripts/lint_agent_docs.py::_second_file`: a symlinked tool folder passes

Probe, in a throwaway repo: track `elsewhere/rules/a.mdc` and a symlink `.cursor -> elsewhere`. `repository_names`
lists `.cursor` (git stores a symlink to a directory as one blob) and `elsewhere/rules/a.mdc`, and `check_agent_docs`
refuses neither. Cursor follows `.cursor/rules/` through the link. The same works with a symlink to a folder outside
the repository holding a `CLAUDE.md`: the target is never listed. B97 does not cover this, and walking ignored
folders would not close it, since the mechanism is different. The link is a tracked, visible file, so the trigger is
narrow.

Fix, unverified: refuse a symlink whose path is a prefix of an `OTHER_INSTRUCTION_DIRS` entry (`.cursor`, `.claude`,
`.github`, `.clinerules`, `.windsurf`) or resolves outside the root. Alternatively, add a sentence to B97 so that
review holds this too.

### T3-6 NIT: `scripts/lint_agent_docs.py::OTHER_INSTRUCTIONS` / `OTHER_INSTRUCTION_DIRS`: a tool O292 names may not be covered

The comment says the list is never complete, and that is fair. But O292 names Antigravity as one of the five tools,
and its workspace rules folder is not in the list. From memory, without network, I believe it is `.agent/rules/`
(unverified). `.agent/rules/a.md` passes. So do `.kiro/steering/`, `.roo/rules/`, `.continue/rules/`,
`.junie/guidelines.md` and `.github/agents/*.agent.md`, all probed and none refused. Their exact paths and load
semantics are unverified here. At least the named tool's folder should be checked against its documentation.

### Second-instructions-file probes that held

All were run through `check_agent_docs`, the last also through `repository_names` in a real repo:

- `Agents.md` beside `AGENTS.md` is refused. On a case-insensitive file system the two can't coexist, and git tracks
  one.
- `claude.md` at the root is refused. The pointer exemption is exact-case, and its content is checked.
- `x/.Cursor/Rules/a.mdc` is refused (case-folded).
- A nested `sub/AGENTS.md` is refused.
- `.github/copilot-instructions.md` at the root and at depth is refused.
- `notes/claude.md` under a per-file `info/exclude` pattern is refused.

The one escape, besides T3-5, is a wholly ignored folder: `.claude/`, `.cursor/` or `.github/` listed by name, which
passes. That is B97.

### B97: accurate

Checked against the probe repo, with `.claude/` in `info/exclude`:

- `.claude/CLAUDE.md` and `.claude/rules/r.md` come back as `.claude/` and pass, as B97 says.
- `.worktrees/` and `.venv/` are ignored folders in `.gitignore`, so the stated cost of listing inside them is real.
- The row, the guards row, the module docstring and O292 (record and index) all cite it.

Two small points, neither blocking:

- "git reports a folder … by its name alone (`--directory`)" is the lint's flag choice, not git's default. That is
  accurate as worded, but it could say "the lint asks git".
- B97 does not mention the symlink case (T3-5), which its `lands_with` would not close.

## Fold statuses (rows touching Trust)

| Id | Status | From the tree |
|---|---|---|
| T2-1 | **fixed** | `ROW` takes exactly two `[^|]` cells. A third cell gets "not a row of two cells". `test_table_rows_tolerate_spacing_and_refuse_a_third_cell` passes, and the real table gives no problems with counts 28/22/27. |
| T2-2, W2-6, E2-1 | **fixed** for the cases named | `~~~` fences and fences indented 1–3 spaces are hidden, closed by the same mark at least as long, and tested. The remaining CommonMark divergences are T3-1 and T3-4, which are new findings. |
| T2-3, E2-2 | **open** | The three named forms (`1. `, `-\t`, a bare `**S.**`) are refused and tested. But the fold's other half ("rules are read from shown lines only") introduced T3-1, under which a shown rule drops out silently. Open until T3-1 folds. |
| T2-4, E2-2 | **fixed** for the four named forms | `**Guard**:`, `Guard\:`, `Guard&#58;` and the lazy continuation are refused (parametrized test plus `test_an_inline_guard_on_a_lazy_continuation_line_is_refused`). Residuals are T3-3. |
| T2-5, W2-3 | **deferred** | Reason: closing it needs a name walk into ignored folders that skips `.venv/` and other sessions' `.worktrees/`. Trigger: B97's `lands_with`. B97 is in the tree and cited from the guards row, the module and O292. |
| E2-5 | **open** | The fold's claim does not hold for N5's input (T3-2). |
| W2-2 | **fixed** | The message reads "instead of AGENTS.md, or beside it (O292)". |
| W2-5, A2-3 | **fixed** | `repository_names` is renamed at every caller, including the `ALLOWED_SPAWNS` key, and `test_the_repository_passes_both_checks` passes `ignored=True`. It can't run in the export (no `.git`), so this is read from the tree, not run. |

## Ruling on A2-4 (deferred by the author)

**Not accepted as deferred: open, because its trigger has fired.** The author's trigger was "the next change to its
fence handling", and T3-1 is that change. The direction should also be reversed. The finding is not that
`lint_contracts` should adopt `_shown_lines`. It is that this repo has three hand-rolled fence trackers while
`lint_markers` already parses the same documents with markdown-it-py, a locked dependency described in
`pyproject.toml` as how "the standards lint parses docs as they render". Each round has found a new place where the
hand-rolled tracker and CommonMark disagree.

The fold should move `lint_guards` onto the parser, which T3-1 needs anyway (its line-hiding half is verified above).
Moving `lint_contracts` may stay deferred, with a reviewer's trigger: the next finding against `lint_contracts`'
fence handling, or the next change to it.

Counts: 0 BLOCKER, 1 SHOULD-FIX (T3-1), 5 NIT (T3-2 to T3-6).
