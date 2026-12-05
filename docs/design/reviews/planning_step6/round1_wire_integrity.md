# Round 1, Wire integrity

Scope: the uncommitted diff in `.worktrees/planning-step6` against `origin/main` `ff80d15`, plus the untracked records, briefs and review files. I checked the claims against the tree, not against the author's description.

## Checked and holding

- `scripts/lint_standards.py` gives PASS with 0 findings, and `scripts/check_plan.py` gives PASS. `lint_records` reads untracked files (`git ls-files -co`), so the regenerated `docs/design/decisions/boundaries.md` and `docs/generated/decisions_index.md` match `records.py index` with O113 to O117 in place.
- **TEMPORARY markers:** `simulation.py:98`, `imagination.py:159`, `bridge.py:192`, `data/world/actions.yaml:7` and the six `records-build` files are all still listed under Phase 1. `check_markers` is clean.
- **PRs and commits:** every number cited matches `git log --merges --first-parent origin/main`. That covers #73, #74, #76, #77, #79, #84, #86, #88 (`19a2521`), #89 (`dbdb405`, 2026-11-28), #97 to #102 and #103 (`ff80d15`).
- **The audit's line numbers:** checklist lines 110, 126, 175, 185, 191, 208, 210, 218, 228, 231, 236, 260, 263, 266; `fire_solid.md:36`; `sim_core.md:282`; `boundaries.md:380`. All are correct.
- **Ids:** O116's blocks match each brief exactly: 6a, 6b, 6c, 6.0a, 5b, slice 2, and none for the clean-up. Nothing in the tree or in any unmerged branch takes O113 to O136, lesson numbers 51 to 59 or B50 to B63. The tree's highest ids are B49 and lesson 50.
- **O115's "one older branch" claim:** `phase6/specgen-structure-brief` and `phase6/specgen1b-final-test` both contain `fcbecf7`. Only `phase6/specgen-spike` lacks it, so the claim holds.
- **Formats:** 6c's `intent_log` v0 matches `sim_core.md` §14. 6.0a's files, loaders, versions and catalogue codes match `fire_solid.md` §5.1. `kind_rank` 30 and 40 match `boundaries.md` §6.2. Tile §3.4 needs no edit for 6.0a's new codes, because `tests/test_refusals.py:47` only requires tile ⊆ `RefusalCode`.
- **6b's spike callers:** the four named `place(` sites (`spikes/specgen/protocol.py:256`, `score.py:281`, `burn.py:48`, `m5_golden_recorder.py:56`) exist, and so do 29 calls in `tests/`.

## BLOCKER

**W1. `docs/roadmap.md`, Phase 1 table, rows 5a (SEM half), 7, 8, 9, K1/K2 and "Off the path".** O79 part 5 gives this session the job of writing step 6's brief and assigning steps 5b to 9. Those rows still say "planning assigns it". The edited intro paragraph now says "Planning" *meant* the session that ran on 2026-12-04. So those rows name an owner that has finished, and they have no live owner.
- Failure scenario: 6c merges, which is the trigger for 7 and the SEM half. Nobody owns starting them. The same "planning" that row 7 waits on has already declared itself done.
- `kinematics.md` §7.1 (lines 266 to 268) also still says "planning assigns it … until planning schedules 5b".
- Fix (unverified): assign the remaining steps, or name the next planning session with a concrete trigger (for example "when 6c merges") in a record. O118 is still free in the planning block.

**W2. `docs/roadmap.md`, Phase 1 bullet "Review the content-identity proposal … before the intent-log header (`boundaries.md` §6.3), protocol v0 … and save v0 freeze".** The review hasn't happened:
- No review folder exists under `docs/design/reviews/`.
- `ip_and_licensing.md:3` says "note, not a reviewed design".
- Its §6 says it "belong[s] in … intent log v0" (content-addressed `SpecId` per placement, provenance records).

Even so, 6c freezes `intent_log` v0 (a format other people hold) and commits the first golden, and 6b fixes how `imagine`'s spec is logged. Neither brief, nor O113 to O116, nor the roadmap schedules that review or rules it moot.
- Failure scenario: 6c ships the v0 header and the golden without `SpecId` or provenance slots. Adding them later costs a version bump and a re-recorded golden, which is the header migration O114 was ruled to avoid.
- Fix (unverified): put the review before 6c (and before 6b's logged form) in O113, O114 or the roadmap, or get the owner to rule it out of v0 and record that.

**W3. `docs/plans/next_steps/6b_imagine_intent.md`, exit test line 1: `! grep -rn 'TEMPORARY(phase1/sim-clock)' src/`.** Both markers match this pattern: `simulation.py:98` (6a's, the frame-0 band-aid) and `imagination.py:159` (6b's). O113 lets 6b run beside 6a.
- Failure scenario: 6b finishes first and its exit test can't pass. The only way through is for 6b to remove 6a's marker without building its root fix, which is a band-aid removal with no fix behind it. 6b's files list (`simulation.py`) even allows that edit.
- Fix (verified by grep against the tree): change the check to `! grep -n 'TEMPORARY(phase1/sim-clock)' src/simcore/core/imagination.py`.

## SHOULD-FIX

**W4. `docs/plans/next_steps/records_converter_cleanup.md`, "Files you may touch" and "Review".** The files list doesn't cover the scope:
- `scripts/lint_records.py:159-163` (`HAND_EDIT`) tells users to run `scripts/records.py migrate-branch …`.
- `scripts/records.py:19` documents `migrate` and `migrate-branch`.
- `tests/test_records_branches.py` references `migrate-branch`.

None of these is listed, and the brief says "nothing else".
- Failure scenario: the converter is deleted, and the records lint's hand-edit finding then tells a user to run a command that no longer exists. Or the session stops at the first test that imports the deleted code.
- The review lenses are "Executor and Architecture". CLAUDE.md requires Executor, Architecture *and* Wire integrity on every branch that changes code.
- Fix (verified by grep): add the three files and the Wire integrity lens.

**W5. Every new brief, "Files you may touch", against `rules.md` "Records" and "Scope".** `rules.md` says to touch only the files your brief lists, and also to write records with your reserved ids and regenerate the indexes. Only 5b's brief lists a decision log. None of the others lists `docs/lessons/`, `docs/design/decisions/<log>/`, `docs/standards_backlog/` or `docs/known_gaps/`, or the generated files (`docs/lessons_maxim_in_games.md`, `docs/standards_backlog.md`, `docs/known_gaps.md`, `docs/generated/decisions_index.md`).
- 6c is explicitly told to "Record the ruling as one of your ids".
- 6a must edit `docs/known_gaps/a-destroyed-region-still-claims-its-space.md`, and that body is reproduced in the generated `docs/known_gaps.md:16-19`. Running `records.py index` then changes a file 6a may not touch.
- Failure scenario: a session following its brief to the letter can't file a ruling or a lesson, or it breaks its scope rule to do so.
- Fix (unverified): one sentence in `rules.md` that the record directories for your reserved ids and their generated indexes are always in scope.

**W6. `docs/plans/next_steps/slice2.md`, Scope §6 and "Files you may touch".** The brief recommends copying to `spikes/slice2/`. The gate only wires in spikes by name:
- `pyproject.toml:65` (`testpaths`) and `:87` (per-file ignores);
- `scripts/prepush.sh:72` and `:74` (the ruff paths);
- the tooling test that requires every tests directory to be a test path.

None of these is listed.
- Failure scenario: the slice 2 lane's tests (§5) never run in the gate, or the tooling test fails. Either way the session has to step outside its scope.
- Fix (verified by grep): list those three files for the copy option.

**W7. `docs/plans/next_steps/6_0a_fire_data.md`, Scope item 4 (units and provenance on `Field`).**
- The item's owner text, `checklists.md:76-77` ("Step 3b"), says these "land with 6.0a's material table v1".
- The brief and `fire_solid.md` §5.1 keep `core.yaml` at "v0, unchanged" and drop `materials_v0_to_v1`.
- The brief doesn't resolve the contradiction, and it may edit only checklist "Step 6", so it can't record the 3b item's state.

Failure scenario: the session either bumps the material table, against §5.1, or adds schema tags that change `schemas.txt` with no version bump. The stale "v1" line then survives.

**W8. `docs/roadmap.md`, "Off the path" row, trigger cell: "trigger: 5a PR 4b and 7".** This is stale after O113. Row 7 was updated to "6c", but this row wasn't.
- Failure scenario: the agent line's trigger names a PR that no longer exists as a unit, so nothing ever fires it.
- Fix (unverified): change it to "6c and 7".

## NIT

- **W9. Run-on cells in `docs/roadmap.md` rows 6, 10 and "Off the path".** Sentences are joined with no full stop: "removes the marker 6.0a runs now", "after `close()` Next: slice 2", "Open: the agent line, as tests The spec generator's", and "trigger: 5a PR 4b and 7 Stage 1b's items". This makes it unclear which items are open and which trigger belongs to what.
- **W10. The Phase 1 table's header column "State at `v0.1.0`".** Its intro still says the table was "read from `git log v0.1.0` … the tree at `41036dc`", but the rows now carry state through `ff80d15` (#88, #89, #103).
- **W11. `6c_intent_log.md`, exit test `grep -rqiE 'Format\("intent.log"'`.** The name has to sit on the same line as `Format(`. `MATERIAL_TABLE` (`materials.py:48`) and `SCENE` (`scene.py:274`) are formatted with a line break after `Format(`. This gives a false red, not a false green.
- **W12. `6b_imagine_intent.md`, Scope 5, "`scripts/lint_contracts.py`'s registration".** `record.kinds` is registered in `docs/design/contracts.md:22` and by the marker in `boundaries.md` §6.1. `lint_contracts.py` has no entry for each contract. The brief lists a file with nothing to edit, and omits `contracts.md` in case the restates-at references (`contracts.md:44`) change.
- **W13. `6c_intent_log.md`, Scope 3, header list.** It drops `boundaries.md` §6.3's "one digest over the sorted recipe set (Wire S7)" while restating the rest of the material-file entry.
- **W14. `rules.md`, "Your base".** It cites "rulings O113 to O116". The slice 2 brief, which follows these rules, rests on O117.
- **W15. Roadmap row 10, "four playtests".** The verdict's heading is "The three playtests on the current rules". Session 1 replays only on `a147467`.
- **W16. O116 and O79 part 3.** O116 reuses B50 to B54, which O79 part 3 once reserved for steps 2 and 3. They are free in the tree and the first-run reservations have lapsed, but O116 doesn't cite O79 part 3, so the record trail between the two is missing.
