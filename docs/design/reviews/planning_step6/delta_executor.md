# Delta, Executor

**Scope.** I read the tree at `702e936` (branch `phase1/planning-step6`, base `ff80d15`) against `round1_executor.md`. I read in full the passages the fold changed or added: all eight briefs, `rules.md`, the new `content_identity_review.md`, O115–O118, the roadmap's Phase 1 and next-steps tables, and the checklist, `sim_core`, `kinematics` and brief-3 diffs. I edited nothing.

At HEAD, `scripts/lint_standards.py` prints PASS (0 findings) and `scripts/check_plan.py` prints PASS. While I worked, an untracked `docs/design/reviews/planning_step6/delta_architecture.md` appeared in the worktree. It is another reviewer's file, not mine.

## Exit tests run on today's tree (`bash -c 'set -e; …'`)

Every brief's first check now goes red on today's tree, which is the state it is meant to catch:

| Brief | Line | Result today |
|---|---|---|
| 6a | `! grep -q 'TEMPORARY(phase1/sim-clock)' simulation.py \|\| exit 1` | exit 1 |
| 6a | `grep -rqn 'sha256/raw-1' src/simcore/core/` | absent, red |
| 6b | the `imagination.py` marker line | exit 11 |
| 6b | the `record.kinds … imagine ` line | exit 12 (boundaries.md:380 matches today) |
| 6b | the `place(` regex | exit 13 (29 hits in 6 test files, all `imagination.place` calls) |
| Clean-up | file loop | exit 21 |
| Clean-up | marker grep | exit 22 |
| Clean-up | `migrate-branch` grep | exit 23 |
| Clean-up | negated grep on a directory without the pattern | passes |
| 6c | `"intent.log"` grep | exit 1 |
| 6c | `ls tests/fixtures/formats/v0/ \| grep -qi log` | exit 1 |
| Content id | `! grep -q 'note, not a reviewed design'` | exit 1 (ip_and_licensing.md:3 carries it) |

Slice 2's H-item regex: I tested it on a planted verdict holding only the prose "H1 to H4 held, as did H2 and H3", and it fails with "no item for H1". On four real items (`- **H1:**`, `## H3:`, `| H4,`) it passes.

All test files the exit tests name that should exist today do exist: `test_imagination`, `test_simulation`, `test_ownership`, `test_formats`, `test_validation`, `test_records`, `test_records_branches`.

## Round-1 findings: status from the tree

| Id | Status | Evidence |
|---|---|---|
| E1 | fixed | All three briefs (6a, 6b, clean-up) now write `! … \|\| exit 1`, and so does the new content-id brief. I ran every line (above). Each goes red with the defect present, and the negated form passes when the pattern is absent. |
| E2 | fixed | `records_converter_cleanup.md` Scope now names the `migrate-branch` section of `test_records_branches.py`, `records.py`'s docstring and `lint_records.py`'s docstring and hand-edit message. The exit test runs `test_records_branches.py`. `git grep` finds no converter import outside the listed files (`records_cli.py:15,19`, `tests/_records.py:25-31`, `test_records.py:43`, all listed). No reference in `pyproject.toml`. |
| E3 | fixed | `slice2.md` lists the gate wiring by name (`pyproject.toml`, `prepush.sh`, `test_determinism.py`, `test_isolation.py`, spike entries only) and its Files list allows them. |
| E4 | fixed | `6c_intent_log.md` item 5 names `INPUT_GATES`, the contract's ignore list and `lint_gates.py`, with `adapters/loaders.py` as the alternative. The Files list includes `lint_inputs.py`, `pyproject.toml` and `loaders.py`. |
| E5 | fixed | Roadmap rows 5a, 7, 8, 9, K1/K2 and "Off the path" read "the third planning session assigns it (O118)", each with a trigger. O118(1) defines that session, starting at 6c's merge. The "PR 4b and 7" cell is gone (the trigger is now "6c and 7"). |
| E6 | fixed | 6.0a's Files list has "`limits.py` for `WorldLimits` (`fire_solid.md` §7)". |
| E7 | fixed | 6b item 5 now cites `docs/design/contracts.md`'s registration and its restates-at note, and `lint_contracts.py` is gone from the brief. `contracts.md` and `fields.py` are both in the Files list. |
| E8 | fixed (text) | O115 and O117 now say the owner "confirmed it directly when the review asked (round 1 E8, A11)". The tree can't show that conversation. The author should confirm it in the hand-off. |
| E9 | fixed | `rules.md` Scope: "plus, always, the record files your reserved ids are for and the indexes `scripts/records.py index` regenerates". `docs/known_gaps.md` is among those indexes (`scripts/records_tree.py:13`), which covers 6a's gap edit. |
| E10 | fixed | 6a lists "`digest.py` or a new tick-digest module beside it" and CLAUDE.md's Layout line. Its overlap note names 6b's `simulation.py`, `topology.py`, `fields.py`, the roadmap bullets and checklist "Step 5a". |
| E11 | fixed | 6c's grep is now `'"intent.log"'`, case-insensitive, which matches whatever line the string lands on. The fixture check is `ls tests/fixtures/formats/v0/ \| grep -qi log`. Both are red today. |
| E12 | fixed | 6c item 7: "`tile_and_client.md` §3.4's table is replaced by a link to the artifact". |
| E13 | fixed | 6b item 4 keeps `place_verdict(spec)`'s signature for the frozen `check.py`, and names `spike_tree.stage1`. |
| E14 | fixed | All three parts are fixed: 1. `slice2.md` states that R7 is ruled and asks only who the players are. 2. The H regex needs each id as its own item (tested above). 3. `rules.md` gives the existing-branch `git worktree add` form. |
| E15 | fixed | `rules.md`: `git fetch origin && git log origin/main --oneline \| grep -i 'planning-step6'`. |
| E16 | partly fixed (NIT, author's call) | `5b_bodies_design.md` now cites "§2 to §4". `checklists.md:270`'s heading still reads "(`tile_and_client.md` §2, §3, §4.1)", and `tile_and_client.md` has no §4.1 (its headings run `## 4.` then `## 5.`). The 5b design step may edit that heading, since "Step 5b" is in its list. |
| E17 | fixed | Roadmap rows 6, 10 and "Off the path" now have their sentence breaks ("(O114) \|", "(O115, O117) \|", "Open: the agent line, as tests. The spec generator's…", "6c and 7. Stage 1b's items"). |
| E18 | fixed | 6.0a item 4 states the conflict, says to name the file that carries tile §5.1's provenance rows, and says to stop and ask before bumping `core.yaml`. Checklist "Step 3b" is in the list, so its line can be corrected. |

## New findings

No BLOCKER and no SHOULD-FIX. Under the stop rule, nothing goes to the owner from this lens.

### NIT

**D-E1.** `docs/plans/next_steps/6c_intent_log.md`, Scope item 8. The brief says "Correct `sim_core.md` §12's sentence that 6.0a regenerates the golden (O114): it no longer does." This same commit already made that correction: `git diff origin/main -- docs/design/sim_core.md` replaces "6.0a regenerates it in a commit that says so" with "after 6.0a (O114)". A 6c session will look for a sentence that isn't there. Under `rules.md` ("If your brief is wrong against the tree, say so first") it will spend time reporting a phantom gap. Fix (unverified): delete that sentence from item 8, and `sim_core.md` §12 from 6c's Files list if nothing else needs it.

**D-E2.** `docs/plans/checklists.md`, "Step 5a", the line "the refusal codes produced today get their stage, reply and logging class beside tile §3.4's". O118(3) and 6c item 7 now move the whole table into `refusals.py`, and §3.4 becomes a link. The checklist still describes the superseded design. A 6c reviewer reading the checklist as state could flag the rewritten §3.4 as a departure. 6c has "Step 5a" in its list, so it can fix the line as state. Fix (unverified): have the planning PR reword the line to point at O118, or add it to 6c item 7's list of things to close.

**D-E3.** `records_converter_cleanup.md`, exit test, the line `.venv/bin/python scripts/records.py index && git diff --quiet -- docs`. The step itself edits `docs/design/records_layout.md` §8 and `docs/roadmap.md`. Run before those edits are committed, the line goes red whether or not the indexes are correct, which is a false red. Fix (unverified): say "run on the committed tree", or narrow it to `git diff --quiet -- docs/generated docs/*.md` after a commit. `lint_records::generated` in `lint_standards` already holds the indexes.

**D-E4.** `6c_intent_log.md`, "Files you may touch". The brief adds "a new log module" under `src/simcore/host/`, but CLAUDE.md is listed only for its replay sentence, not its Layout line. CLAUDE.md's Layout enumerates `host/`'s modules (`tokens.py`, `sessions.py`, `server.py`), and 6a's list allows "CLAUDE.md's Layout line for a new module". No lint holds the Layout to the tree that I found, so the cost is a stale map, not a red gate. Fix (unverified): add "CLAUDE.md's Layout line for the new module" to 6c's list.

## Claims checked true

- The two `TEMPORARY(phase1/sim-clock)` markers are the only ones of that phase in `src/` (`simulation.py:98`, `imagination.py:159`). "Between them they remove both" in the roadmap's 5a row holds.
- The `TEMPORARY(phase1/records-build)` marker sits only in the six converter files, so the clean-up's marker check can't be blocked by a file outside its list.
- `replay MATCHES the recorded end` is the exact phrase that `spikes/slice/slice_server/metrics.py:300` prints, so slice 2's `grep -c` counts real reports.
- The id blocks are consistent: O116 ends at O136, lesson number 59 and B63, and O118 gives content id O137–O138, lesson number 60 and B64–B65. The 6a, 6b, 6c and content-id briefs and the roadmap all state 6c's start condition the same way: after 6a, 6b, 6.0a and the content-identity review.
- The `invocation` item exists in checklist "Step 5b" (lines 286–290), and the "destroyed region still claims its space" gap exists (`docs/known_gaps.md:16`), so 6c and 6a cite real targets.
- A loaded state needs no `physics.py` edit, because the existing eager build covers it. `sim_core.md:39-42,190-192` builds caches eagerly on construction and load, and `Physics.__init__` counts builds at rest, not in a tick. So 6a's list leaving out `physics.py` and `deposit.py` is consistent with "equal `WorkCounters` after a restore".
