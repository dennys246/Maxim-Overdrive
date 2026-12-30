# Delta 1 (on bb4666cd): Trust boundary

The reader's report, as it came back (kept here so the fold table's statuses have a source; O25).

## Trust boundary delta review: bb4666cd against 19d2cc9c

### Findings

**F1. SHOULD-FIX: `scripts/lint_repo.py::tracked_names`, used by `scripts/lint_agent_docs.py::check_agent_docs`.** The name list comes from `git ls-files -co --exclude-standard`, so any ignored file is invisible to the check. That covers `.gitignore`, `.git/info/exclude` and the user's `core.excludesFile`. `CLAUDE.local.md` is exactly the file people ignore, because it is meant to stay personal. Failure scenario: a developer writes rules into `CLAUDE.local.md` and lists it in `.git/info/exclude` or a global gitignore. Claude Code loads it alongside AGENTS.md and the lint stays green. A `.claude/` folder ignored globally hides `.claude/CLAUDE.md` the same way. The module docstring says "an untracked `CLAUDE.local.md` takes over Claude Code as surely as a tracked one". That holds only for an untracked file that is not ignored, so the claim overstates. This is reasoned from the code and git's documented `--exclude-standard` behaviour. I didn't run git, per my rules. Possible fix, unverified: run the name check over ignored names too (`ls-files -oi --exclude-standard`), limited to the instruction names, and test it against a file in `info/exclude`.

**F2. SHOULD-FIX: `scripts/lint_agent_docs.py::OTHER_INSTRUCTION_DIRS`.** Some instruction folders pass the check. Verified by calling `check_agent_docs`: it returns `[]` for `.claude/rules/x.md`, `.clinerules/x.md` (Cline's folder form) and `.windsurf/rules/x.md`. `.claude/rules/*.md` matters most. Claude Code loads it as project memory, the same tool the root pointer exists for, so a rule placed there "reaches Claude alone", which the module forbids. That Claude Code loads `.claude/rules/` comes from its memory docs; I didn't run Claude Code to confirm it. The deny-list can never be complete, which is worth saying in the module rather than implying full coverage.

**F3. SHOULD-FIX: `scripts/lint_guards.py::check_guards`.** This hole is new with the guards table being keyed by title. Two rule bullets with the same bold title both join to one table row, and nothing refuses it. Each bullet is also counted. Verified: one title on a bullet under "First principle" and another under "Engineering standards" returned no problems and was counted twice. Failure scenario: a new rule written as `- **No band-aids.** <different rule>` gets silently held by the existing row's guard, and the counts grow by one. Under the old inline `Guard:` scheme every bullet carried its own guard, so this case could not arise. The real tree has no duplicate titles today (54 bullets). Possible fix, unverified: refuse a bold title that appears on more than one bullet.

**F4. NIT: `scripts/lint_guards.py::ROW` / `guard_rows`.** The regex reads table rows inside an HTML comment (`<!-- … -->`) or a fenced code block, though Markdown hides or quotes them. Verified: both were returned as rows. A visible duplicate is refused loudly ("listed twice"). So the only silent case is a rule whose only row is hidden, and that row still shows in a raw diff. Pipes behave correctly: a title with `\|` doesn't match its rule (a loud miss), and a third column folds into the guard cell.

**F5. NIT: `check_guards`, the inline-`Guard:` refusal.** `**Guard:**` is caught. `Guard :`, `guard:` and `Guard：` (fullwidth colon) are not (verified). Risk is low: inline text is never parsed as a guard, so it can't make a rule look guarded to the lint. It can only mislead a human reader.

**Pointer probes (no defect).** I ran `check_agent_docs` directly on each variant:
- **Refused:** a BOM, a trailing space, a second `@import` line, a missing final newline, `@agents.md`, a root `claude.md`, `sub/CLAUDE.md`, `.claude/CLAUDE.md`, `CLAUDE.local.md`, `sub/agents.MD` and `.Cursor/Rules/x.mdc`.
- **Passes, harmless:** CRLF. `tracked_text_files` reads with universal newlines, so it becomes `"@AGENTS.md\n"`, and Claude Code reads the same import either way.
- **Refused by reasoning:** a symlinked `CLAUDE.md`. It resolves to its target's text, and a dangling link becomes `None`.

**Out of scope, existing before this fold.** In `_rule_problems`, any non-`docs/` path counts as "checked", including `AGENTS.md`, `README.md` or a bare `tests/`. This logic predates the fold (old line 1166).

### Fold-table statuses (from the tree)

| Row | Status | Evidence |
|---|---|---|
| T1 | fixed | Step 1 of `docs/code_review.md` uses `git diff main...HEAD -- . ':!spikes/specgen1b'`, and it is the charter's only git content command. The AGENTS.md "Sealed sets stay unread" rule names grep, diff, log with patches and show, and states the general rule. |
| T2, X7 | fixed | `docs/standards_guards.md` gives "Sealed sets stay unread" the guard B95 alone, and "One instructions file" cites `check_sealed_ignore`. The O292 record says "Review alone holds it", and the rule is dated "owner, 2026-12-18; written here by O292". `check_guards` on the real tree gives 27 checked (20 partly) and 27 review-only, which matches the row. |
| T3, X3 | fixed | Names come from `tracked_names` (`-z -co`) and are compared case-folded. `AGENTS.override.md`, `.cursor/rules/` and `.github/instructions/` were added, and probes confirm they are refused. F1 and F2 are new findings, not reopenings of T3. |
| A7, T4, X5 | fixed (moot) | `moves` appears nowhere in `scripts/records.py` or `scripts/lint_records.py`, so the code the finding was about is gone. |
| T5 | fixed (moot) | `tests/test_records_moves.py` is deleted, and the code it tested is gone too. |

### What I ran

- Read `DELTA.diff`, `scripts/lint_agent_docs.py`, `scripts/lint_guards.py`, `scripts/lint_repo.py`, `.ignore`, `.gitignore`, `docs/standards_guards.md`, the fold table, the relevant AGENTS.md and O292 lines, and step 1 of `docs/code_review.md`.
- Called `check_agent_docs`, `guard_rows` and `check_guards` directly with crafted inputs through the agents-md venv (`PYTHONPATH=src:.:scripts`). I wrote two CRLF probe files under `probe/` in the export.
- Ran `check_guards` on the real tree, building the file map from disk and excluding the sealed tree: no problems, and the counts above.
- Coverage: `pytest tests/test_lint_agent_docs.py tests/test_lint_standards.py --cov=scripts --cov-branch` gave 211 passed and 1 skipped (the slow whole-tree test). Three repository-level tests fail in the export only because it has no `.git` (`git ls-files` exits 128); they are environmental. With those failing tests deselected, `coverage report` shows `lint_guards.py` and `lint_agent_docs.py` at 100% of statements and branches, with no missing branches. Every refusal path in those two files is reached by a unit test. F1's ignored-file case sits in `lint_repo.py` and has no test.
- No git commands, nothing touched outside the export, and nothing under `spikes/specgen1b` read.
