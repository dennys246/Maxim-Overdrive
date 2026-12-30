# Delta 2 (on c8da66a1, 246c8c96, 52ca9522): Trust boundary

The reader's report, as it came back (kept here so the fold table's statuses have a source; O25).

# Delta 2, Trust boundary lens (phase1/agents-md, c8da66a1, 246c8c96, 52ca9522)

Ran in the export (imports checked: `lint_guards`, `lint_repo` load from `delta2_export/scripts/`). Probes:
`<scratchpad>/trust_probe.py` (check_guards on crafted inputs), `<scratchpad>/trust_fix.py` (the proposed ROW fix
against the real table), a throwaway git repo `<scratchpad>/tn` for `tracked_names`. Narrow runs:
`tests/test_lint_standards.py`, `tests/test_lint_agent_docs.py`, `tests/test_isolation.py`: all pass except 4 tests that
need a `.git` or the sealed set, which the export lacks by construction (CalledProcessError 128 from `git ls-files`;
FileNotFoundError on `spikes/specgen1b/scorer.py`). Not a finding.

## Findings

### T2-1 SHOULD-FIX: `scripts/lint_guards.py::ROW` (and `guard_rows`): a third cell is a hidden citation
The fold made "a third cell joins the guard" a tested feature (`test_table_rows_tolerate_spacing_and_join_a_third_cell_to_the_guard`).
GFM drops cells beyond the header's count ("If greater, the excess is ignored"), so the rendered table does not show
the third cell, but the lint scans it for paths and `B` numbers. This is the same class as the fenced/commented rows
D-T4 asked to skip, reintroduced by the fold.
Failure scenario (ran): table row `| R. | B1 | `scripts/lint_repo.py::tracked_names` |`. Rendered: R is guarded by
B1, review only. Lint: no problems, counts `GuardCounts(checked=1, partly=1, review_only=1)` against
`(0, 0, 2)` without the cell. The B35 count ("so no number hides") goes up on text no reader sees.
Fix (verified): `ROW = re.compile(r"^\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$")`. On the real
`docs/standards_guards.md` it reads the same 55 rows with no problems; the three-cell row is refused as
"not a row of two cells". The test above flips to assert the refusal.

### T2-2 NIT: `scripts/lint_guards.py::_shown_lines`: only column-0 backtick fences are fences
`~~~` fences and backtick fences indented 1 to 3 spaces are CommonMark fences, but the lint reads rows inside them.
Ran: rows inside `~~~ ... ~~~` and `  ``` ... ``` ` both count as R's row, no problem raised. Visible as code, so the
harm is low (a row a reader sees as a code sample stands as the guard). The opposite direction is loud: a line
starting ```` ``` ```` that is not a fence (`` ```js``` ``) toggles the state and hides every row below it, which shows up as
"no row" findings, so nothing slips. Fix (unverified): treat `^ {0,3}(```|~~~)` as a fence and close it only with the
same character.

### T2-3 NIT: `scripts/lint_guards.py::STRAY`: forms Markdown renders as a rule still drop out silently
D-T5's named forms are fixed and tested. Still silent (ran, each: no problems, counts unchanged): `-\t**S.** ...`
(dash then tab, a CommonMark bullet), `1. **S.** ...` (an ordered item), and a bare `**S.** ...` paragraph. Fix
(unverified): add `-\t` and `\d+[.)]\s` to `STRAY`; a bold-lead paragraph in a rule section could be refused the
same way.

### T2-4 NIT: `scripts/lint_guards.py::standards_bullets` / `INLINE_GUARD`: inline guards that still pass
Ran, each passes with no finding: a lazy continuation line (unindented, which Markdown renders inside the bullet)
`Guard: ...` (standards_bullets joins only lines indented two spaces, so neither the inline check nor the title check
sees it); `**Guard**: B2`; `Guard\: B2`; `Guard&#58; B2`. Low harm: the rule still needs its table row, so the inline
text is a stale second copy, not a substitute guard. Fix (unverified): join any non-blank, non-heading, non-bullet line
to the current bullet, and strip `*`, `\` and entities before `INLINE_GUARD`.

### T2-5 NIT: `scripts/lint_agent_docs.py` (docstring) / `scripts/lint_repo.py::tracked_names`: the wholly-ignored-folder escape is recorded only in a docstring
Ran in a throwaway repo: with `.claude/` or `build/` ignored, `.claude/rules/r.md` and `build/CLAUDE.md` come back as
`.claude/` and `build/` and pass; `notes/*` and per-file ignores are caught, as the fold says. The escape is named
honestly in the module docstring and in the fold row, but AGENTS.md's standards ask that a trust gap with no code to
mark be a backlog row or a known gap, and a docstring is a document. Realistic carriers: a global gitignore of
`.claude/` (which makes the new `.claude/rules/` refusal dead), or a package that ships a `CLAUDE.md` into `.venv/`
(searched the worktree's `.venv`: none today). Fix: a backlog row (or extend the walk into ignored folders other than
`.git`, `.worktrees`; cost unmeasured).

## Statuses (Trust rows)

- D-E4, D-T3, D-W3: **fixed**. `check_guards` refuses a second rule with a used title and `continue`s before counting it
  (lint_guards.py `title.group(1) in titles`); `test_a_second_rule_with_a_title_already_used_is_refused` passes.
- D-E5, D-T4: **open**. Malformed-row refusal, comment and column-0 fence skipping and spacing are in the tree and
  tested, but the "third cell joins the guard" half of the fold is itself a hidden-content channel (T2-1); open until
  a third cell is refused. T2-2 is a residual NIT, not a blocker to fixing.
- D-E6, D-T5: **fixed** for the forms named (`* `, `+ `, indented `- **`, tab-indented; the five inline spellings),
  tested by `test_a_rule_the_lint_would_not_read_is_refused` and `test_an_inline_guard_in_any_spelling_is_refused`.
  Residuals are new NITs T2-3, T2-4.
- D-E8, D-T1, D-A7: **fixed**. `tracked_names(root, ignored=True)` adds `ls-files -oi --exclude-standard --directory`;
  `lint_standards.main` passes `ignored=True`; `test_an_ignored_instructions_file_is_still_refused` covers `.gitignore`
  and `info/exclude`; I confirmed a per-file global-style ignore in a subfolder is caught. Residual T2-5.
- D-T2: **fixed**. `.claude/rules/`, `.clinerules/`, `.windsurf/rules/` are in `OTHER_INSTRUCTION_DIRS`; the comment
  says the list is never complete.
- M-N1: not my lens; not set.

## Checked and clean

- `tracked_names` spawn: argv list, no shell, `cwd=root`, explicit env (`_git_env`, deliberately the gate's own),
  `check=True` (a git failure crashes the gate loudly), `-z` on both calls; the spawn stays inside the
  `("scripts/lint_repo.py", "tracked_names")` site `ALLOWED_SPAWNS` names (test_isolation's scan passes). The loop adds
  a second process, not a new site. `--directory` keeps `.venv/`, `.worktrees/` (other sessions' instruction files in
  the main checkout) to one name each, so the lint does not trip on them. `text=True` would raise on a non-UTF-8
  filename on Linux: loud, and predates the branch.
- `_second_file`: names compared case-folded; a wholly ignored `.cursor/rules/` listed as a directory name is still
  refused (prefix match on the trailing `/`); the root pointer exemption is exact-case and its content is checked, an
  ignored root `CLAUDE.md` is refused (absent from `files`), a symlinked one too.
- Crafted titles: a pipe in a title (`- **A | B.**`) or `\|` in a row splits the row and yields "no row", loud.
- The merge (246c8c96) and 52ca9522 touch no lint, ignore file or instructions file; `CLAUDE.md` and `AGENTS.md`
  are unchanged on main since the merge base f6783644, so no rule was lost in the merge. Only `AGENTS.md` and the
  pointer `CLAUDE.md` are tracked instruction files.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 4 NIT.
