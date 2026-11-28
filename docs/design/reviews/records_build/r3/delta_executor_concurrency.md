# R3 delta round: Executor, and Concurrency and lanes

Reviewer: Executor and Concurrency lenses. Recorded verbatim, apart from its hypothetical lesson numbers, written as "lesson number `n`" so
`lint_ids` doesn't read them as citations.

I read the diff `af9df85` → `6b1aa845`. Scenarios were run on a scratch origin built from the chain 825e75c → 1f22cf52
→ 6b1aa845, with main a merge of a5cf4bd and that chain. Scripts and clones are in `<scratchpad>/r3/delta_ec/`:
setup.sh, clones.sh, mb.sh, twice.sh, race2.sh, raceb2.sh, noraceb.sh, and the clones slice2, slice2b, regions,
regions2, regions3, twiceA, twiceB, race, raceb, flip and t2. t2 is a clone of the folded main. In t2,
`tests/test_records.py`, `tests/test_records_branches.py` and `tests/test_records_migrate.py` pass (227 passed), and
`lint_standards` passes. I edited nothing in the worktree, and every scratch commit was unsigned.

## 1. Status of each finding

| Finding | Status | Read from the tree |
|---|---|---|
| E1 | **fixed** | The status prose is gone. The `**done**` and "open" cells are now "—" or have lost their mark, and the three gap bodies have lost their step prose. `stated_in_prose` refuses the forms the converter reads (I ran the fixture and the live tree). Its reach is narrow: see DE3. |
| E2 | **fixed** | In t2 I flipped B2 to `done` with a `done_in`, added lesson number `99`, deleted a gap, ran `index` and then the converter test. It passes, and so does `lint_records --base HEAD`. The author's mutation of D20's wording turns it red. |
| E3 | **fixed** | The traceback is gone. A rerun before any merge is a no-op, rc 0 (my probe p1b and the new test). A committed hand edit of the generated lessons file is now refused by name (probe p1), not crashed on. The re-run path has a new defect: DE1. |
| E4 | **fixed** | The anchor is now the branch's own first-parent history. Round 1's probe `test_p4_main_moved_during_the_migration_branch` passes. |
| E5 | **fixed** | Round 1's probe p3 now finds both changes. In t2, setting a gap's `gate:` and B11's `status:` to `unknown` gives 2 findings. Pointing a red gate's gap at another test turns `test_a_gaps_named_red_gate_is_the_one_its_record_names` red. |
| E6 | left (author's call on a NIT) | The weak `len(...) <` check went with E2's test. The ten removals of gap and backlog prose are now held by no test, only by the commit's list. I can't read that list: the patches are outside the tree. No trigger is needed, because the converter is deleted under RL17. |
| E7 | **fixed** | Lesson 11's record carries `amended: [{2026-11-20, reworded}]`, and line 152 of the generated lessons file renders it. |
| E8 | **fixed** | An edit of a generated file in the middle of a body is now refused by name (probe p2), not applied at an offset. |
| E9 | **fixed in part** (author's call) | A duplicate key is now named, and a `done_in` with no status is refused. A `statuses` or `titles` key that names no row is still ignored silently (`records_migrate.backlog`, lines 152–155). Trigger: the next hand-file edit, or none, since the file is deleted under RL17. |
| E10 | deferred (author's) | The reason holds: nothing on main has a v1 record with `legacy`. Trigger: the next format change. |
| E11 | **fixed** (text) | §5 now says the seal makes branches that change one family conflict. The test still cannot fail when the index is deleted (it is unchanged). The author left that, and the text makes it visible. |
| C1 | **fixed** | Run on the real branches, at rc 0 every time: slice2 before its merge writes only lesson number `44`. slice2b (merge with main's side taken, then the run) writes only lesson number `44`. regions and regions2 write only D38. twice.sh case A gives lesson number `44` with MERGE_NEXT printed. Case B (pre-R3 main merged, then R3 main) gives lesson number `44` alone. After the second run, `lint_records`, `check_plan` and `lint_standards` pass on regions, and `lint_records` passes on slice2. I mutated three things beyond the author's 22, and each turned `test_records_branches.py` red: dropping `--first-parent` (3 failures), counting merges in `later` (1) and taking the base from the tip (7). |
| C2 | **fixed** | race2.sh: the branch edits lesson 41, the run is committed, then main amends lesson 41. After the merge as MERGE_NEXT prints it, the second run refuses `lessons 41: main changed ['body']`, and main's edit is kept. raceb2.sh does the same for B47 and gives the same refusal, with main's edit kept. Round 1's silent revert is gone. noraceb.sh (main doesn't edit) has the second run put back the branch's B47 edit. The new mechanism has two side defects: DE1 and DE2. |
| C3 | **fixed** (text) | §5 states the cost. Whether to accept it is RL19 and RL8's question for the owner. The fold says the hand-off names it, but the hand-off is not in the tree. |
| C4 | rejected (author's status, on the owner's 2026-11-28 allowance) | That allowance is recorded only in fold.md, and design line 234 already prescribes the §4 sentence. I checked the resolution: regions conflicts in `foundations_plan.md`. Taking main's side drops the D38 line, and `check_plan` and `lint_standards` then pass. Neither MERGE_NEXT nor anything else in the tree tells regions' session this; only the hand-off does. |
| C5 | **fixed** | The temporary replay index is gone (`REPLAY_INDEX`, `_replayed` and `ok_with` were removed). |
| C6 | **fixed** | MERGE_NEXT names `git checkout origin/main -- <paths>`, which works with or without a conflict. One cosmetic leftover: the docstring of `tests/test_records_branches.py::_merge_main_taking_its_old_files` (line 404) still says "so they conflict". |

## 2. New defects in the fold

### DE1 SHOULD-FIX: scripts/records_branch.py::branch_diff — `later` refuses the session's own correct record-form commits, including migrate-branch's own committed output, so the second run MERGE_NEXT prescribes can be refused with a false message

`later` holds every non-merge commit after `migrated[0]` that touches `SCOPE`, and `SCOPE` includes all of
`docs/design/decisions/` and the generated files. Every commit `index` touches qualifies. Each one is refused as
"edits a generated file after the migration; move that edit into its record by hand", even when its edit is already
in a record.

Runs:
- **Rerun after a committed run, after the merge.** slice2b: merge, run, commit, run again. rc 1,
  `refused: commit 806c011 run edits a generated file after the migration`. regions2 gives the same, with
  `5e4ee7b run`. slice2, rerun after the committed second run, gives the same (`19eb5e9 run 2`).
- **The printed path with work in between.** regions3: run 1, commit. Then add a new gap record, run `index` and
  commit, which is correct record-form work. Then merge as MERGE_NEXT prints and run the second time. rc 1,
  `refused: commit 780e608 add a gap record, indexed edits a generated file after the migration`. Nothing is written,
  and the tree is left with 3 stale generated files that `lint_records` reports.

The fold's E3 claim, "a second run is a no-op", holds only on the route where the run is committed before any merge.
`test_a_second_run_is_a_no_op_not_a_crash` covers only that route.

How bad it is:
- For a branch that only adds records (both real late branches), it is recoverable: run `index`.
- For a branch that edited an existing record: MERGE_NEXT has already discarded the branch's side of that conflicted
  record. The refusal then blocks the second run for good, and the session must redo the edit by hand. The message
  misleads it, because it says the edit belongs in a record when it is already in one.
- It is loud, never silent.

Fix (unverified): refuse only a later commit whose change to the generated files differs from what `index`
regenerates from that commit's records. Or exclude commits whose generated files match their records.

### DE2 NIT: scripts/records_branch.py::_edited — the fold's prose removals count as "main changed X since the branch's base", so a late branch's ordinary backlog flip is refused with a false message

The race check compares main's record with the converter's reading of the branch's base. E1's fold changed records
away from that reading:
- 15 `lands_with` cells went from "open" to "—";
- three or four status marks were removed;
- B36's body and three gap bodies were reworded.

Run (flip/): a branch from a5cf4bd marks B1 done in today's form (`| **done** (PR #99) |`). migrate-branch gives rc 1,
`backlog B1: main changed ['lands_with'] since the branch's base too`, but main never changed it after the migration.
An edit to the bodies of region-breached, physics-runs-slower, place-accepts or B36 meets the same.

The same mechanism already applied at round 1 to the 7 gaps whose red-gate prose was removed. The fold widens it to
the backlog. Neither real late branch edits the backlog or those gaps, and the tool goes under RL17, hence NIT.
Trigger: any late branch other than the two.

### DE3 NIT: scripts/lint_records.py::stated_in_prose — only the converter's exact forms are refused, while §4 and §7 now say "refuses backlog prose that states a status"

Run in t2, with B1's `lands_with` set to each value below, then `index` and `lint_records`:
- `done (PR #9)`: PASS, and the table shows `done (PR #9) | open`;
- `Done in PR #9`: PASS;
- `**Done** (PR #9)`: PASS;
- `**done** (PR #9)`: FAIL. Only this one is caught.

Only a lowercase bold `**done**`, `**done in part**` or a leading "open" is caught. E1's failure scenario, two owners
of one status with nothing holding them together, returns with any other spelling. The fold's wording ("using the
converter's one reading") is accurate. The design's wording overstates. Trigger: a backlog row whose prose states a
status in another form, or the next edit of §4 and §7's text.

## Not found

- No fold adds or removes a record, and no fold takes an id. Lessons run 1–43 and 45, and world_model ends at D37, so
  44 and D38 stay free for the late branches.
- I reran the author's mutation script's C1, C2 and E5 entries in spirit, and added three of my own. All were red.
- The tests and lints named above pass on the folded tree.

No BLOCKER. DE1 is a SHOULD-FIX found in the delta round, so under the stop rule it goes to the author or owner
without another round.
