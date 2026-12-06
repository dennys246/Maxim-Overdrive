# Review of the 1.3.5 lock move (`phase1/lock-135`)

**Scope.** The branch's diff against `origin/main` at `d12627c`: both lockfiles, `pyproject.toml`'s import-linter and
grimp pins, the deletion of `tests/test_maxim_fixes_pending.py`, the OD-I1, OD-I3 and OD-I6 rows of `docs/roadmap.md`,
O141, lesson 61 and the indexes regenerated from them. The brief is `docs/plans/next_steps/2r_lock_135.md`.

**Lenses:** Executor, Architecture, Wire integrity, and Determinism and replay (the lock moves the stack the replay
goldens are recorded on), per `docs/code_review.md`. One round, run in parallel by independent readers.

**The stop rule** (written before the round, as `docs/plans/next_steps/rules.md` requires):
- A BLOCKER or a SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call (O80): fixed or not, it is recorded with its reviewer's trigger, and becomes a backlog row
  only if it is a rule waiting for a check.
- The reviewers, not the author, set each finding's status (O25). Their reports are recorded verbatim beside this
  file.

## Round 1

Reports, verbatim apart from local paths masked as `<scratchpad>`, `<worktree>` and `<home>`: `round1_executor.md`,
`round1_architecture.md`, `round1_wire.md`, `round1_determinism.md`, on `d12627c..9fd6d01`. Counts: BLOCKER E1;
SHOULD-FIX E2, A1, A2, A3, W1, W2, D1; NIT E3, E4, A4, A5, W3, W4, W5, D2, D3. Several findings name one defect from
more than one lens, so they are folded once.

**Folds, as the author describes them.** The delta round reads the fold's diff and sets each status (O25).

| Findings | Fold |
|---|---|
| E2, A1, W1 | Lesson 61 rewritten under a new slug: the gate failed plainly, neither XFAIL nor `XPASS(strict)`; the narrow `raises=` is what told moot from fixed; the warning came from the setup's `record(timestamp=1.0)` |
| E3, W1 (O141) | O141 names `record` as where the gate failed and `get_totals` as what its bar measured. The OD-I1 row gives the five sites with their 1.3.5 lines |
| A2 | B19 points at `pyproject.toml`'s pin instead of restating 2.6 (owner, 2026-12-05: allowed outside the brief's list) |
| A3 | `pyproject.toml`'s comment names 2.17's two changes (an overlapping `forbidden` pair is skipped; nested modules in one layer are refused) and says to check both when adding a contract |
| W3 | `tests/test_tooling_config.py::_lint_imports` sets `COLUMNS=1000`, so 2.17's wrapping can't split a contract name the tests look for (owner, 2026-12-05: allowed outside the brief's list) |
| D1 | B66 (owner, 2026-12-05): until 6c's replay golden, a lock move compares a state digest on both locks. The PR body says this move was checked that way, not by replay goldens, which don't exist yet |
| E1, W2 | Not folded in the tree: the owner accepted the deviation (2026-12-05). The exit test runs with `--exclude-dir=fixtures --exclude-dir=__pycache__` on its grep line; the fixture is a frozen input of the records tests |

**Left as they are, with their reviewers' triggers:**
- A3's other half: `docs/design/sem_stimuli.md` §7.3 designs five contracts "in import-linter 2.6". Trigger: the build
  step that writes them (5b, `phase1/agents`) checks them against 2.17's overlap rule.
- E4, A4, W4: lesson 41 still describes the gates in the present tense, and `docs/maxim_upstream/joint_plan_DRAFT.md`
  JP14 lists the deleted module as live. Trigger: the upstream lane's next run at 1.3.5 (O77). Neither file is in the
  brief's list.
- D2: in 1.3.5, Maxim's router routes on budget windows that read the wall clock (D-WC5), so an agent's output must be
  logged, never recomputed, on replay. Trigger: `phase1/agents`, or the agent record in 6c's intent log.
- D3: stage 1b's provenance hashes the whole lockfile, so a dev-tool bump forces `--rescore-on-this-tree`. Trigger:
  the stage 1b session, at its next rescore.
- A5, W5: O142 and B67 are released in the PR body; stage 1b's session and the owner are told before the first push.

## Delta round

Report, verbatim apart from masked local paths: `delta.md`, on the fold `9fd6d01..e7c29ee`. It sets round 1's
statuses: E1, W2, A2, W3 and D1 fixed on the owner's rulings; E2, A1, W1 and E3 fixed; A3 fixed in part, the rest
deferred to 5b or `phase1/agents`; E4, A4, W4, D2, D3, A5 and W5 deferred with their triggers. No BLOCKER. New: DE1
(SHOULD-FIX), DE2 and DE3 (NIT). No round follows it.

**Folded after it, as the author describes them** (the owner allowed DE1's two files outside the brief's list,
2026-12-05):
- DE1: CLAUDE.md's "Dependencies are locked" rule cites B66 in its `Guard:` line, and O142 records the owner's
  amendment of O78's wording (a first try edited O78 itself, which the gate's base-aware lint refused: a decision
  never changes).
- DE2: lesson 61's consequence says another exception means the gate no longer reaches its bar, and names a gate's own
  precondition as the other common cause.
- DE3: the OD-I1 row marks its opening line numbers as 1.3.4's.
