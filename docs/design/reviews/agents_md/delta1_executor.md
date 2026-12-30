# Delta 1 (on bb4666cd): Executor

The reader's report, as it came back (kept here so the fold table's statuses have a source; O25).

## Executor delta review: bb4666cd against 19d2cc9c

**Correction first: one claim I was asked to verify is false.** The fold removed more from AGENTS.md than `Guard:` passages and the reworded preface sentence. I rebuilt the parent's AGENTS.md by reverse-applying the AGENTS.md hunk of DELTA.diff (it applies cleanly) and compared the two word by word. There are 51 `Guard:` removals, and these other changes:
1. The game blurb paragraph was removed. It moved to `docs/agents_reference.md` ("The game").
2. `## Licensing` was removed. It moved to agents_reference ("### Licensing").
3. The "Commands and layout" sentence was reworded ("…the map of every package, what the game is and how it is licensed").
4. "Stack dependent branches" and "Assume other agents" got their rule text back inline (fold A2), and agents_reference lost its Isolation and Stacked branches sections.
5. "Sealed sets stay unread" was rewritten: new date form, "diffed", "Every search, and every git command that prints file content…", a new carve-out "Only code that prints counts and hashes reads it (… B95)", and "and nothing else does". The old "names its paths or" alternative was dropped.
6. "One instructions file" was rewritten for the pointer, and gained a `.ignore` sentence.

Every change traces to a fold row or to the owner's pointer ruling, and I found no rule sentence lost. But the claim as worded is false.

### Findings

**F1 SHOULD-FIX: `docs/design/decisions/boundaries/O292-…md` (and its row in `docs/design/decisions/boundaries.md`), "the one sentence reworded is the standards preface's".** This is false for the same reason: the Commands-and-layout sentence was also reworded, and two rules were rewritten in the fold. Failure scenario: decision records never change once merged, so a false statement about what moved gets locked in. Proposed fix (unverified): name the sentences that changed, or drop the count.

**F2 SHOULD-FIX: `docs/design/reviews/agents_md/round1_fold.md`, author column and closing paragraph, are stale against the fold.**
- A4 says "Not folded … Now 35,456 bytes". The tree has `MAX_BYTES = 31_744` and AGENTS.md at 28,960 bytes.
- A6/X6 says "the `MAX_BYTES` comment says 34,395". The comment now states no byte count.
- "Guards proven by deletion" cites `tests/test_records_moves.py` and a "moved-back allowance", and neither exists any more.

Failure scenario: the round record contradicts the tree, which is the overstatement pattern behind O25.

**F3 NIT: `scripts/lint_agent_docs.py::check_agent_docs`, the ceiling boundary is untested.** Mutating `size > MAX_BYTES` to `size > MAX_BYTES + 1` left every test green. The test is `"x"*MAX_BYTES` plus the marker, which is 18 bytes over. Proposed fix (unverified): test a file of exactly MAX_BYTES (passes) and MAX_BYTES+1 (refused).

**F4 NIT: `scripts/lint_guards.py::check_guards`, two bullets with the same bold title share one row and get no finding.** Probe: `- **R.** x` and `- **R.** y` with one row gives no findings and counts both. A new rule that reuses a title silently takes the other rule's guard. Before the fold, each bullet carried its own guard. Proposed fix (unverified): refuse a title that appears twice in AGENTS.md.

**F5 NIT: `scripts/lint_guards.py::ROW` / `guard_rows`, a malformed row is invisible.** A row with trailing spaces, or with no trailing pipe, doesn't match.
- If its rule exists, you get a loud but misleading "'R.' has no row".
- If it's an orphan, it is never reported.

The regex also counts rows inside a fenced block. A title containing ` | ` splits, and gives both findings (loud).

Turning the title to greedy `(.+)` left every test green. It's equivalent on today's table, but nothing tests a ` | ` inside a title.

**F6 NIT: `scripts/lint_guards.py::standards_bullets` (unchanged by the fold), rules can drop out of the count silently.**
- A rule written as `* **R.**` or as an indented `- ` disappears from the count with no finding. Probe: counts went 2 instead of 3, no problems.
- A `Guard:` on a tab-indented continuation line isn't joined, so the inline-guard check misses it.
- The check also misses `guard:` and `Guards:`.

These are the only silent-drop paths I found.

**F7 NIT: AGENTS.md, standards preface, "prints how many rules a check enforces and how many only review holds".** It now prints three counts. The rewrapped preface also leaves a ragged short line, and two new lines run past 120 characters.

**F8 NIT (Trust-adjacent): `scripts/lint_repo.py::tracked_names` uses `--exclude-standard`.** A `CLAUDE.local.md` listed in a user's global gitignore (`core.excludesFile`) is never seen, so the "untracked CLAUDE.local.md" refusal doesn't hold on that machine.

### Mechanism proofs (each mutation in the export, file restored afterwards)

Four repo-level tests fail in the export only because it has no `.git`. All four fail with `git ls-files` exit 128 (CalledProcessError), so the baseline is "4 failed".

| Mutation | Red tests beyond baseline |
|---|---|
| Pointer content check off | 6 |
| Pointer allowance removed | 6 |
| Pointer text without `\n` | 2 |
| `MAX_BYTES` raised to 32,768 | 1 |
| Ceiling off by one | **0 (F3)** |
| Inline-`Guard:` check off | 1 |
| Missing-row finding off | 2 |
| Orphan-row finding off | 1 |
| Duplicate-row finding off | 1 |
| `partly` never assigned | 1 |
| `checked` excludes `partly` | 1 |
| "Rule" header skip removed | 10 |
| Greedy title regex | **0 (F5)** |
| check 11's call removed from `lint_standards` (X1) | 1 |
| Negation check off (X4) | 8 |
| Case-folding removed (X3) | 9 |
| Rules folders dropped (X3) | 2 |

### Statuses (read from the tree)

| Id | Status |
|---|---|
| X1 | fixed: `test_main_runs_the_agent_docs_checks` exists and goes red when the call is removed |
| A5, W2, X2 | fixed for the sites named: no CLAUDE.md in the three headers, the two gaps, `prepush.sh` or B67's body. B67's `rule:` field keeps it, as records_layout §4 requires. Design docs not named in the finding still say CLAUDE.md, which the pointer makes harmless |
| A6, X6 | fixed: no wrong byte count is left in live text (O292 cites the 44,670-byte origin and the 31 KiB ceiling, and the comment has no count). The fold table's own author text is stale (F2) |
| T2, X7 | fixed: the Sealed row cites B95 alone, so it counts as review-only; O292 says review alone holds it; the date reads "owner, 2026-12-18; written here by O292". Whether the commit message overstated can't be read from the tree |
| T3, X3 | fixed: names come from `git ls-files -co`, case-folded, and `AGENTS.override.md`, `.cursor/rules/` and `.github/instructions/` are included; the mutations above go red. Global-excludes gap: F8 |
| X4, T-N2 | fixed: refused in both `.ignore` and `.rgignore`; 8 red when the check is off |
| A7, T4, X5 | fixed (by removal): `moves` is gone from `records.py` and `lint_records.py`, and `tests/test_records_moves.py` is deleted. The defects have no code left to fail. I'd record this as fixed, not "moot" |

### What I ran
- Confirmed the imports come from the export: `simcore` and `lint_guards` both resolve under `.../delta1/exec/`.
- `pytest` on `tests/test_lint_standards.py`, `test_lint_agent_docs.py` and `test_records.py`: 321 passed, 1 skipped, 4 failed for want of `.git`.
- `lint_standards.py` needs git (`tracked_names`), so I skipped it. Instead I called `check_guards` directly on AGENTS.md, CLAUDE.md, the guards table and the backlog records: `GuardCounts(checked=27, partly=20, review_only=27)` and no findings. That confirms 27 / 20 partly / 27. AGENTS.md is 28,960 bytes and `check_agent_docs` passes. CLAUDE.md is exactly `@AGENTS.md\n`.
- The parent's AGENTS.md was rebuilt with `patch -R` from DELTA.diff and compared with a difflib word diff.
- Scratch files are in `<scratchpad>/delta1/tools/` (`drive.py`, `mut.sh`) and `<scratchpad>/delta1/rev/`.
- After the mutations I reran the counts (27/20/27) and checked that no `if False` was left in the scripts.

Nothing under `spikes/specgen1b` was read. One `grep -rn .` I started was blocked by the sealed-set hook before it ran, and I reran it scoped to `docs`, `scripts`, AGENTS.md and README.md.
