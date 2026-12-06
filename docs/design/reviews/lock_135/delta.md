# lock-135, delta round (fold `9fd6d01..e7c29ee`): Executor, Architecture, Wire integrity, Determinism and replay

**Verdict:** no BLOCKER. Every round 1 SHOULD-FIX the tree can show is fixed. One new SHOULD-FIX (DE1: the B66
procedure can't be found from the places a future lock move reads) and two NITs. Items that live only in a PR body
can't be checked yet, because no PR exists (`gh pr list --head phase1/lock-135` is empty and the branch isn't on
origin). They are marked as such below.

## What I ran (worktree `.venv`, read-only; mutations only in a `git archive` copy in the scratchpad)

1. **Lesson 61 and O141 against pymaxim 1.3.5.** I restored `d12627c:tests/test_maxim_fixes_pending.py` into the copy
   and ran it on 1.3.5. Result: 4 failed, 2 passed. OD-I3 and OD-I6 went `[XPASS(strict)]`. OD-I1 and its stand-in
   failed with `DeprecationWarning: CostTracker.record(timestamp=...) is deprecated and ignored`, raised from
   `cost_tracker.py:47` in the setup's `record`, so `get_totals` was never reached. **Counterfactual:** with the
   three `raises=AssertionError` lines deleted, the OD-I1 gate reports `XFAIL`. That confirms the lesson's claim
   that a wide `raises=` "would have ... kept the gate quietly XFAIL".
2. **The OD-I1 row's line numbers in the installed 1.3.5.** `salience_map.py:227` and `salience_network.py:222`
   both read `is not None`. In `cost_tracker.py`, `def record` is at `:383`, `def get_totals` at `:489` and
   `def get_per_provider_totals` at `:502`, each calling `_ignore_caller_clock` and then `time.time()`. All
   correct.
3. **The pyproject comment's claims about import-linter 2.17.**
   - `contracts/forbidden.py:121` skips a pair when `_modules_overlap` is true.
   - `contracts/layers.py::LayerField.parse` raises "Modules cannot contain each other in a layer", per layer.
   - A script over `[tool.importlinter]` finds 11 contracts. No `forbidden` contract has an overlapping
     source/forbidden pair (all `as_packages` default true), and the one `layers` contract has no nested modules.
   - `lint-imports` reports "11 kept, 0 broken".
   - The comment is accurate.
4. **The COLUMNS fix.** In the copy, `COLUMNS=40 FORCE_COLOR=1 pytest tests/test_tooling_config.py -k 'planted or
   import'` gives 12 passed. With the `"COLUMNS": "1000"` entry removed, `COLUMNS=40` gives 2 failed, 3 passed
   (`maxim_overdrive/data.py` among them), so the guard is proven by deleting it. The comment's "2.7+" also holds:
   I downloaded the 2.7 wheel (no install) and its metadata has `Requires-Dist: rich>=14.2.0`, while 2.6's has no
   rich. `ruff check` and `ruff format --check` on the file are clean.
5. **Records.** In the copy, `scripts/records.py index` reports "16 generated file(s), 360 record(s)", and
   `git status` afterwards is empty, so the regenerated `boundaries.md`, `lessons_maxim_in_games.md` and
   `standards_backlog.md` match. B66's frontmatter (`version`, `id`, `slug`, `title`, `date`, `rule`, `lands_with`,
   `status`) matches the backlog family. `scripts/lint_standards.py` gives PASS with 0 findings, and
   `scripts/check_lock.py` gives PASS. Nothing outside round 1's verbatim reports cites the old lesson-61 slug.
6. **No home paths.** `grep -rnE '/Users/|/home/|-Users-'` over `docs/design/reviews/lock_135/`, lesson 61 and B66
   finds no hits. `lint_paths` passed inside `lint_standards`.
7. **The exit test's amended grep.** `/usr/bin/grep -rq --exclude-dir=fixtures --exclude-dir=__pycache__
   test_maxim_fixes_pending tests scripts src pyproject.toml` exits 1, so the line passes. Without the excludes,
   the only hit is `tests/fixtures/records/today/docs/lessons_maxim_in_games.md`.

## Round 1 statuses (set from the tree)

| Id | Status | Basis |
|---|---|---|
| E1 | **fixed (rests on owner ruling, 2026-12-05)** | Both reviewers' fix direction was a recorded deviation plus the owner's acceptance, not a fixture edit. The README records the acceptance and the narrowed grep, and I ran the narrowed grep: it passes (run 7). The brief's text itself is unchanged. The PR-body half can't be checked until the PR exists. |
| W2 | **fixed (rests on owner ruling)** | Same defect and same fold as E1. |
| E2 | **fixed** | Lesson 61 now states the third outcome (neither XFAIL nor `XPASS(strict)`), credits the narrow `raises=`, and names `record(timestamp=1.0)`. Each claim checked by run 1, including the counterfactual. |
| A1 | **fixed** | As E2. |
| W1 | **fixed** | Lesson and O141 both fixed. The "both flips are red" point is in the lesson, and O141 now names `record` as where it failed and `get_totals(now=0.0)` as the bar. |
| E3 | **fixed** | O141 names `record`. The OD-I1 row adds the 1.3.5 lines, all verified (run 2). See DE3 for a leftover. |
| A2 | **fixed (rests on owner ruling: allowed outside the brief's list)** | B19 now says "at `pyproject.toml`'s pin", with no restated version and no stale reason. |
| A3 | **fixed in part, rest deferred** | The pyproject comment names both 2.17 changes and tells contract authors to check them; verified (run 3). Deferred: `sem_stimuli.md:418`'s "In import-linter 2.6" premise, trigger 5b / `phase1/agents` checking its five contracts against the overlap rule. I accept the trigger, but it lives only in this review's README; nothing in `sem_stimuli.md` or a 5b brief points there. |
| W3 | **fixed (rests on owner ruling: allowed outside the brief's list)** | `COLUMNS=1000` in `_lint_imports`, proven red without it (run 4). |
| D1 | **fixed in the record, rests on owner ruling (B66)** | B66 states that no replay golden exists before 6c and the cross-lock digest procedure, and records this move's digests as identical. But see DE1: O78 still names replay goldens as the check, and nothing a lock-mover reads points to B66. The PR-body sentence can't be checked yet. |
| E4 | **deferred** | Trigger: the upstream lane's next run at 1.3.5 (O77). Acceptable. Lesson 41 (`amended: []`, still "flips on #1773") and JP14 ("exists; the 1.3.5 flip is intended") are unchanged, as I confirmed. |
| A4 | **deferred** | Same trigger as E4. |
| W4 | **deferred** | Same trigger as E4. W4 also asked for lesson 41 to get an `amended` pointer to 61, at the owner's call; not done. |
| A5 | **deferred to the PR body (author's; unverifiable now)** | B66 is now used, so the release list is O142 and B67, which is what the README says. Check at the first push. |
| W5 | **deferred to the PR body and the hand-off (author's; unverifiable now)** | Covers the stage 1b notice and the id release. Nothing in the tree records the notice, and the README says it is given "before the first push". |
| D2 | **deferred** | Trigger: `phase1/agents`, or 6c's agent record. Acceptable. The README states the substance (in 1.3.5 the router's budget windows read the wall clock, so agent output is logged, never recomputed). |
| D3 | **deferred** | Trigger: the stage 1b session at its next rescore. Acceptable; it is that session's code, not this branch's. |

## New findings in the fold's diff

### DE1 SHOULD-FIX: B66 is undiscoverable from where a lock move starts, and O78 still states the false check

`docs/standards_backlog/B66-a-lock-move-before-6c-compares-a-state-digest-on-both-locks.md` and
`docs/design/decisions/boundaries/O78-the-pymaxim-lock-moves-to-1-3-4-now-and-to-1-3-5-when-it-is.md`.

**Defect.** B66 corrects O78. O78 still says each move "reruns the whole gate, whose replay goldens are the
bit-identical check", and has no amendment or pointer to B66. CLAUDE.md's "Dependencies are locked" rule lists only
checks in its `Guard:` line, not B66. `lint_guards` passes either way, because nothing requires a backlog row's
`rule:` to be cited back. So the procedure exists only as a backlog row that no lock-move entry point leads to. The
fold also leaves the lock-move procedure stated in two places that disagree (O78 and B66), which is what "one
owner per contract" exists to prevent.

**Failure scenario.** Before 6c, the drift job turns red and a session regenerates the lock with a numpy bump. It
reads CLAUDE.md's rule and O78, runs the gate, sees the determinism tests pass on the new stack against itself, and
reports "bit-identical per the replay goldens". This is D1's exact scenario, and B66 was written to stop it.

**Fix (unverified).** Add B66 to the "Dependencies are locked" `Guard:` line in CLAUDE.md, so the rule cites the
review-held step. Have the owner amend O78, or give it a pointer, saying that until 6c the check is B66's
cross-lock digest. Both are small. Since no round follows this one, the author or the owner decides.

### DE2 NIT: lesson 61's consequence overgeneralises

`docs/lessons/61-a-deprecation-fails-a-strict-gate-rather-than-flipping-it.md`, the *Consequence* paragraph.

**Defect.** The paragraph says "`XPASS(strict)` means fixed: delete the gate. Any other exception means upstream
changed the contract the gate calls". Neither holds in general.
- Another exception can come from the gate's own precondition: a fixture, the environment, or a new unrelated
  upstream bug. CLAUDE.md's strict-gate rule names that case.
- An XPASS can come from a bar that has gone vacuous. Lesson 41 asks for a proof that the gate flips on the fix
  itself.

**Failure scenario.** A session sees a gate fail on an `ImportError` from its own test helper and takes it to the
owner as an upstream contract change.

**Fix (unverified).** Narrow it, for example: "any other exception means the gate no longer reaches its bar; find
out why (an upstream contract change, as here, or a broken precondition) before ruling."

### DE3 NIT: the OD-I1 row mixes two releases' line numbers without labels

`docs/roadmap.md`, row OD-I1.

**Defect.** The opening clause still gives `cost_tracker.py:376`, `:469`, `:480`. Those are the 1.3.4 lines, but
the clause doesn't say so. The new clause gives `:383`, `:489`, `:502` "in 1.3.5". The salience lines are the same
in both releases.

**Failure scenario.** A reader takes `:376` as a 1.3.5 site and lands mid-function.

**Fix.** Add "(in 1.3.4)" to the opening list.
