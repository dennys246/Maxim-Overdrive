# Delta 1 (on bb4666cd): Wire integrity

The reader's report, as it came back (kept here so the fold table's statuses have a source; O25).

## Wire integrity, delta round 1 (bb4666cd vs 19d2cc9c)

No BLOCKER. The new checks are wired into the gate. The guards file is read from the same file map as everything else. A missing file fails loudly. The lint counts come out at 27 / 20 / 27. Findings follow.

### Findings

**F1, SHOULD-FIX: `docs/design/reviews/agents_md/round1_fold.md` (rows A4 and A6, and the deletion-proof paragraph) contradicts the tree.**
- A4's author column says "Not folded … asked of the owner. Now 35,456 bytes".
- A6 says "O292 states the current 35,456; the `MAX_BYTES` comment says 34,395 at the move".
- In the tree:
  - AGENTS.md is **28,960 bytes**. I reconstructed the parent's AGENTS.md from DELTA.diff and it measures 34,395.
  - `scripts/lint_agent_docs.py::MAX_BYTES` is 31,744 with a "31 KiB" comment.
  - O292 states no byte count. It says only "about 1 KiB of headroom".
- The "Guards proven by deletion" paragraph names `tests/test_records_moves.py`, which this fold deletes. It records no deletion proof for the fold's two new mechanisms: the guards-table join in `check_guards`, and the partly count.
- Failure scenario: the Architecture delta reader, or the owner, reads A4 as still waiting on the owner and A6 as true. The hand-off record misstates what shipped, and nothing on record shows the new join can go red. I checked the join myself: removing the table gives 54 findings. The fold record should still say so.

**F2, NIT: `docs/standards_backlog/_header.md` line 4 (and the generated `docs/standards_backlog.md` line 5) still says "When a row's check lands, cite the check in AGENTS.md".**
- `check_guards` now refuses a `Guard:` inside a rule.
- `docs/design/records_layout.md` line 206 has the same stale text: "Backlog citations in AGENTS.md's `Guard:` lines stay `lint_guards`'".
- Failure scenario: an agent landing a backlog check follows the header, edits AGENTS.md, and the gate goes red. The failure is loud and its message names `docs/standards_guards.md`, which is why this is a NIT. It is still live procedure text that points to the wrong place.
- Proposed fix (unverified): say "its row in `docs/standards_guards.md`" in both places. The records_layout edit has to be word-neutral because of the word budget.

**F3, NIT: `scripts/lint_guards.py::check_guards` lets a new rule bullet reuse an existing bold title without a finding.**
- The new rule shares the old title's row, and `titles` is a set, so it is counted (55 rules) with no complaint.
- Renaming a rule onto an existing title is caught, because the abandoned row becomes an orphan. I ran this: renaming "Disagree when you disagree." to "No band-aids." gave exactly one orphan-row finding.
- Adding a second bullet with the same title is not caught (reasoned from the code, not run).
- Failure scenario: a new rule inherits an unrelated rule's guard and is counted as checked.

**F4, NIT (reasoned from Claude Code's documented behaviour; not run): in a worktree, Claude Code loads two copies of the rules.**
- Claude Code loads every `CLAUDE.md` from the working directory up to `/`, and adds them together.
- In `.worktrees/<name>/` that means the main checkout's `CLAUDE.md` (and through it main's AGENTS.md) and the worktree's `CLAUDE.md` (the branch's AGENTS.md). That is about 58 KB, plus two different versions of any rule the branch edits.
- This existed before the fold (there were two CLAUDE.md files then too), so it is not a regression.
- AGENTS.md's "One instructions file" says "a tool that finds one reads it instead". For Claude Code that is inaccurate: it reads all of them. The same applies to W5's docstring, which says `CLAUDE.local.md` "takes over". Claude Code loads it in addition, not instead. Refusing it is still justified, because it adds Claude-only rules.

### Answers to the wire questions

- **Gate wiring:** `scripts/prepush.sh` line 107 runs `lint_standards.py --base`. Its `main` calls `check_guards(files.get(INSTRUCTIONS,""), files, root)`, `check_agent_docs(files, tracked_names(root))` and `check_sealed_ignore`, and prints the partly count. All three are wired.
- **Same file map:** `GUARDS` is read from `files`, i.e. `tracked_text_files`, which is `git ls-files -co --exclude-standard`. So an untracked table is read, the same as every other file.
- **Missing table:** I removed `docs/standards_guards.md` from the map and got 54 findings, one "has no row" per rule. It is loud, not a silent pass. There is no single "file missing" line, but every rule fails.
- **Guards carried over intact:** I compared the parent's 54 inline `Guard:` texts with the 54 table rows. They are identical apart from the two intended T2 swaps: "Sealed sets" is now B95 alone, and `check_sealed_ignore` moved to "One instructions file". Rule wording otherwise differs only in the A1, A2, T1 and T3 folds.
- **Size:** AGENTS.md is 28,960 bytes. That is 2,784 under `MAX_BYTES` and 3,808 under 32 KiB. The marker line is present.
- **Guard reachable from AGENTS.md alone:** yes. The preface (lines 68–73) names `docs/standards_guards.md` as each rule's guard location, by bold title.
- **Pointer:** `CLAUDE.md` holds exactly `@AGENTS.md\n`.
  - The check refuses extra content, a missing trailing newline, and a nested `docs/CLAUDE.md`. I mutated each and each went red.
  - Claude Code resolves a sibling `@AGENTS.md` import relative to the file (documented; its docs recommend exactly this pattern).
- **Other tools:**
  - Codex and Gemini CLI don't read CLAUDE.md.
  - From memory, not re-fetched: Copilot's coding agent and the Cursor CLI read a root CLAUDE.md in addition to AGENTS.md. They see a harmless literal `@AGENTS.md` and still get AGENTS.md. No tool I know of ends up with only the pointer.
- **Citations:** docs/code_review.md cites AGENTS.md rules by title only, so nothing breaks there. The prepush.sh pointers now name `docs/agents_reference.md`, Commands, which exists. Remaining stale text is F2. Historical CLAUDE.md mentions (design docs, lessons, the B16 and B67 titles and `rule`) are history, which O292 allows.
- **Counts:** `check_guards` on the export gives `GuardCounts(checked=27, partly=20, review_only=27)` with 0 findings. That matches B35's body ("20 of the 27") and the requested 27 / 20 / 27. O292 itself states no counts. I couldn't read the commit message: the export has no git, and DELTA.diff has no header.

### Statuses (Wire rows)

| Id | Status | From the tree |
|---|---|---|
| W1 (in the A1 row) | fixed | The root `CLAUDE.md` holds only `@AGENTS.md`. `check_agent_docs` refuses anything else (3 mutations red). Claude Code's documented import resolves it. F4 is a separate, pre-existing note. |
| W2 (in the A5 row) | fixed | The backlog, gap and lesson headers, the two gaps, B67's body and prepush.sh name AGENTS.md. B16's and B67's title and `rule` keep CLAUDE.md, which §4 allows. The new staleness, the guard location, is F2, not W2. |
| W3 | fixed | prepush.sh lines 7 and 56 point at `docs/agents_reference.md`, Commands, which exists. |
| W4 | fixed | README's Quick start names `AGENTS.md` and `docs/agents_reference.md`. |
| W5 | rejected | Kept on purpose. The reason is in `lint_agent_docs`' docstring: an untracked `CLAUDE.local.md` adds Claude-only rules. Not gitignored. The wording "takes over" is inaccurate (F4). |

### What I ran

Everything ran in the export with the agents-md venv, `-B` / `PYTHONDONTWRITEBYTECODE=1`, and no git. My scripts are in `<scratchpad>/delta1/wiretools/`.

- **`run.py`:** builds a file map with `os.walk` (pruning any `specgen1b` path), then runs `check_guards`, `check_agent_docs` and `check_sealed_ignore`, with and without `docs/standards_guards.md`.
- **`cmp.py` and `cmp2.py`:** take a parent AGENTS.md rebuilt with `patch -R` from DELTA.diff and compare its inline guards and rule texts with the fold's table and rules.
- **`mut.py`:** mutates the pointer, the size and nested names.
- **The duplicate-title probe** described in F3.
- **pytest:** `tests/test_lint_agent_docs.py`, plus three guard tests in `tests/test_lint_standards.py` that don't use git. 46 passed. I deselected `test_the_repository_passes_both_checks` because it calls git.

I could not run `python scripts/lint_standards.py`. `lint_repo.tracked_names` shells out to `git ls-files`, and git is out of scope here, so the counts above come from the check functions themselves.
