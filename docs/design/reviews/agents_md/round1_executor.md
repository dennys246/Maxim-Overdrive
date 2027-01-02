# Round 1 (on 19d2cc9c): Executor

The reader's report, as it came back (kept here so the fold table's statuses have a source; O25).

## Executor review: 19d2cc9c (phase1/agents-md)

**Result: no BLOCKER. 2 SHOULD-FIX, 5 NIT.** The commit's four mutation claims hold up when re-run, and so does the lint count.

### What I ran (in my export, which I made into a local git repo so the tracked-file tests could run)
- I ran `tests/test_lint_agent_docs.py`, `test_records_moves.py`, `test_lint_standards.py`, `test_records.py` and `test_records_branches.py`: 358 passed, 1 skipped.
- `scripts/lint_standards.py` printed `PASS (0 finding(s)); rules enforced by a check: 28, held only by review (backlog): 26`. That matches the commit's "28 / 26". I did not re-measure main's 26/26.
- **Mutations**, all run with PYTHONDONTWRITEBYTECODE=1. The commit's four claims reproduce:
  - owner_section path no longer resolved: 1 red.
  - `_move_problems` disabled: 2 red.
  - Marker check reduced to `if not lines`: 2 red.
  - `.ignore` check blinded: 3 red (the commit says 2; mine was 3).
- **Extra mutations I added:**
  - MAX_BYTES check removed: 1 red.
  - Nested `AGENTS.md` check removed: 1 red.
  - `restates` no longer resolved: 3 red.
  - Section looked up in the unresolved file: 1 red.
  - "old path still in tree" clause dropped: 1 red.
  - `moves` field removed from the schema: 9 red.
  - `check_guards` fed a constant instead of AGENTS.md: 5 red.
  - Marker check weakened to `MARKER in text`: 1 red.
- **External behaviour I checked:**
  - rg skips the two `.ignore` folders but still searches a sibling folder.
  - ruff 0.17.5 obeys `.ignore`: an F401 in `labels/` was not reported, one in a sibling folder was. So the reason for not ignoring the whole tree holds.
  - The installed Claude Code binary (2.1.358) contains the string "Claude Code hardcodes CLAUDE.md / AGENTS.md discovery". So Claude Code does find AGENTS.md, and deleting CLAUDE.md doesn't leave Claude sessions without instructions.
- Rule bullets in old CLAUDE.md vs AGENTS.md: identical titles, plus the two new rules. "No rule moved" holds at the title level.
- **Not checked:** "the whole tree hid 43 files" (it would need a listing of `spikes/specgen1b`, which I may not read) and "65 citations in 45 files".

### Findings

**SHOULD-FIX 1: `scripts/lint_standards.py::main`. Nothing tests that check 11 is wired in.**
- If you delete the line `problems += check_agent_docs(files) + check_sealed_ignore(files)`, `tests/test_lint_standards.py` stays green (167 passed).
- `test_lint_agent_docs.py` calls the functions directly. lint_guards stays green too, because the guard symbols still exist.
- Diff coverage won't catch it either: the line runs today.
- Failure scenario: a refactor drops the call. A `CLAUDE.md` comes back, or `.ignore` is emptied. The gate passes, and the guard count still reports both rules as enforced by a check.
- **Fix, verified:** I added this test to my export's `tests/test_lint_standards.py`:
  ```python
  def test_main_runs_the_agent_docs_checks(repo, capsys):
      (repo / "CLAUDE.md").write_text("x\n")
      (repo / ".ignore").write_text("")
      assert lint.main([], root=repo) == 1
      err = capsys.readouterr().err
      assert "CLAUDE.md: a second instructions file" in err
      assert ".ignore: must name /spikes/specgen1b/labels/" in err
  ```
  It passes on the commit and goes red with the wiring line deleted.

**SHOULD-FIX 2: the claim "live text names AGENTS.md" is false for the generated indexes' headers and some live records.**
- `docs/standards_backlog/_header.md:3-4` still says "Every rule in CLAUDE.md's 'Engineering standards'…" and instructs "When a row's check lands, cite the check in CLAUDE.md". That is an instruction pointing at a file the lint now forbids.
- `docs/known_gaps/_header.md:6` and `docs/lessons/_header.md:4` cite "(CLAUDE.md, …)" rules.
- These render into `docs/standards_backlog.md`, `docs/known_gaps.md` and `docs/lessons_maxim_in_games.md`.
- Live records still citing CLAUDE.md: 3 backlog rows (for example B16 "Brutal honesty (CLAUDE.md, first principle)" and B67), 3 known gaps, and 6 lessons. The commit counts lessons as history; backlog rows and known gaps are live.
- Failure scenario: an agent follows the backlog header and edits or creates `CLAUDE.md`. Check 11 then fails, or the agent concludes it has no instructions file.
- **Fix, unverified:** edit the three `_header.md` files and the live backlog and known-gap records, then run `scripts/records.py index`.

**NIT 3: `scripts/lint_agent_docs.py::OTHER_INSTRUCTIONS` misses a file read "instead".**
- `check_agent_docs` returns `[]` for `AGENTS.override.md` and `docs/AGENTS.override.md`. To my knowledge (not verified here), Codex reads `AGENTS.override.md` in place of `AGENTS.md` in the same directory. That is exactly the case the rule names.
- It also returns `[]` for `claude.md`, `Claude.md` and `client/agents.md`. On macOS's case-insensitive filesystem a tool opening `CLAUDE.md` or `AGENTS.md` finds those.
- `.cursor/rules/*.mdc` and `.github/instructions/*.instructions.md` also pass. Those are additive rather than replacements, so they are lower risk.
- Fix, unverified: add `AGENTS.override.md` and compare names case-insensitively.

**NIT 4: `scripts/lint_agent_docs.py::check_sealed_ignore` accepts a negation that undoes the ignore.**
- `.ignore` holding both required lines plus `!/spikes/specgen1b/labels/` (or `!spikes/specgen1b/labels/**`) returns `[]`.
- I confirmed with rg in a scratch tree: with the negation line, rg searches `labels/a.txt` again.
- Failure scenario: someone adds a negation to let a tool see one file. The lint stays green and the sealed folder is searchable.
- Fix, unverified: refuse any `!` line that matches a sealed folder's prefix.

**NIT 5: `scripts/lint_records.py::_move_problems`. A move that is later reversed, or a path that is re-created, leaves a permanent red.**
- Probe: O2 moves a→b, then O3 moves b→a, with a in the tree. Result: `O2-two.md: moves docs/a.md to docs/b.md, but docs/a.md is still in the tree`.
- Decisions never change, so the lint stays red forever with no legal fix. The same happens if any new file is ever created at a moved-from path.
- Separately, two decisions moving the same `from` collapse silently in `moved_paths`; the last one wins, with no finding.
- Unlikely for `CLAUDE.md`, but `moves` is a general field.

**NIT 6: the byte count in the commit is wrong.** The commit message, the `MAX_BYTES` comment in `lint_agent_docs.py` and O292 all say AGENTS.md is 34,380 bytes. `git show 19d2cc9c:AGENTS.md | wc -c` gives 34,395. The comment's "when it moved" wording is defensible; the commit's "the file is 34,380 bytes" is not. O292 can't be edited, so fix the code comment. Codex's 32 KiB cut loses the last ~1.6 KB, the end of "Working" and the Licensing section, and the marker covers that.

**NIT 7: `AGENTS.md`, "Sealed sets stay unread".**
- The rule is dated "(owner, 2026-12-18, O292)", but O292 is dated 2026-12-28.
- Its guard, `check_sealed_ignore`, only checks what `.ignore` contains. It can't enforce "never read".
- Yet lint_guards counts the rule among the 28 "enforced by a check". That count is accurate under the lint's own definition but overstates what the check holds. B95 is cited alongside it, which is the honest part.

### Nothing found in
- `resolve` terminates on cycles (bounded by `len(moved)`; the cycle test passes) and follows chains.
- Sections are looked up in the resolved file.
- `MAX_BYTES` and the marker handle CRLF and trailing newlines.
- A nested `AGENTS.md` is refused.
- `lint_guards` and `lint_standards` read AGENTS.md through `tracked_text_files`, and the missing-file paths report it.

Files: `<scratchpad>/review/executor/scripts/lint_agent_docs.py`, `.../scripts/lint_records.py`, `.../scripts/lint_standards.py`, `.../docs/standards_backlog/_header.md`, `.../docs/known_gaps/_header.md`, `.../docs/lessons/_header.md`. I put `tests/test_lint_standards.py` back as it was after the probe.
