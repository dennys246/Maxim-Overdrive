# Delta review: `phase1/record-filings` fold of round 1 (Wire integrity, Architecture)

**Every round-1 finding is fixed except N5's second half, which stays open, and no new finding blocks. Blinding is still clean.** While I was reviewing, the author committed the fold as `6fe71a9` (a good signature; 31 files, +404 −21). It holds exactly the files I reviewed: I compared every changed path byte for byte against my scratch copy taken just before, and none differs. So this delta applies to `6fe71a9`.

## What I ran

- **Regeneration.** I made a fresh copy at `<scratchpad>/review_filings/tree2` as a throwaway git repo and ran `scripts/records.py index` there. It printed "16 generated file(s), 326 record(s)" and left no diff, so every generated file matches a fresh run.
- **Lint.** `scripts/lint_standards.py` in the worktree: `PASS (0 finding(s))`.
- **Text.** I read the fold's diff of each file it touched: lesson 49, O84, O87, O90, O91, both gaps, `results.md`, `rulings.md`, `body_standard_note.md`, and `npc_inspector.md` §8 and §10. I checked lesson 49 again against `results.md` and `scores/posthoc_boxes.json`.
- **Stale wording.** I grepped `docs/` for "barely steers". It survives only in my round-1 record.

## Round-1 statuses (read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| S1, lesson 49 overclaims | **fixed** | Details below |
| S2, O87 and the contracts other documents own | **fixed** (the second fix round 1 offered) | O87 now says the owners "take the change at their build steps; `npc_inspector.md` §8 lists both, and neither is made yet". There is no `also_in`. The author's reason holds: the cell `npc_inspector.md` cites for the audit record, `boundaries.md` §6.1, is "Three rules (TB-B3)". The audit record itself is mentioned at line 399 (OD-A15), and I didn't settle which cell owns it. The O17 relation is not recorded; O17 still stands, so that is optional. |
| S3, stale "filed after step 4" text | **fixed** | `rulings.md` now reads "Filed as O82 to O90 … the record from then on". `body_standard_note.md` §5 now names O91 to O96. `npc_inspector.md` §8's bullet now reads "(O87) … at their owners", and §10 now points to O82 to O90. The design document got shorter, not longer. |
| N1, O84 and O90 cells | **fixed** | O84's cell is "§1". O90's is "§7", under a rule the author states: the cell is the section that the ruling's "What it changes" column names. NI9's column names v3's §7, so that is consistent. |
| N2, "SEM" in O91 | **fixed** | Removed from the title and the body. The slug still contains `sem` (see NIT D1). |
| N3, the gaps don't say "dev" | **fixed** | Both say "dev". The M3 gap carries the `too_small` caveat. The numbers are unchanged and match what I recomputed in round 1. |
| N4, results.md wording | **fixed** | It now reads "The two Known gaps named below carry these numbers". |
| N5, placement and line length | **fixed in part, rest open** | The long line is gone. The note that the author chose `npcs_and_sem` for O91–O96 is claimed to be in the PR text, but there is no PR text in the tree, so I can't verify it. It stays open until the PR body shows it. |

S1 in detail, line by line against `results.md`:

- **Lead.** It now says "consistent with confusing a corner and a size but not yet separated from a capacity limit". That matches Post-hoc's "consistent with an encoding confusion, and equally with a capability limit".
- **"Most … refused objects."** 487 of S-A3's 517 M1 failures are box faults, so "most" holds.
- **The heuristic.** 584 of 638 inverted axes, called "a heuristic, and one example was read by hand". Matches lines 147–149.
- **Retries.** 150 of 637, with 131 accepted and 19 `too_small`, now stated as a description. Matches `posthoc_boxes.json` S: `first_attempt_out_of_range` 637, `fixed_by_retries` 131 and 19.
- **"The retries are still S's largest step (0.29 under A2 to 0.55 under A3)".** Matches the M1 table and "The retries, A3, are the largest step for both".
- **"no arm retries without feedback".** True of plan.md's arms table (A0–A3; only A3 retries). `results.md` doesn't say it; it's a correct inference from the plan.
- **R's 40** matches.
- **Consequence.** The levers are now "untested candidates for a new spike plan", and the Maxim sentence is a conditional question about "the world's refusals a Maxim agent reads". Both are accurate.

## Blinding

Still clean. The fold adds no paired-set counts, no slack figures or bounds, and no label-flip counts. Every number added is a full dev-cell figure that `results.md` already publishes. The "Owed" item that announced the old lesson wording ("a bare refusal code barely steers it") is replaced. The spike's held-back list is untouched.

## New findings

None block. Two NITs:

- **D1 (NIT). Two slugs still carry wording the fold dropped.**
  - Lesson 49's slug `a-generator-s-failures-can-be-its-format-not-its-capacity` and O91's slug `the-body-standard-s-base-is-the-part-level-sem-body-spec-and` no longer match their new titles.
  - The generated index shows both side by side (`docs/lessons_maxim_in_games.md` line 61, and `decisions_index.md`). O91's slug keeps the "SEM" that N2 removed. Lesson 49's keeps the format-not-capacity claim that S1 softened.
  - **Failure scenario:** a reader scanning the index, or a citation by slug, picks up the old framing.
  - The records are unmerged, so renaming costs nothing today. After merge, a decision file can never change.
  - **Fix (unverified):** regenerate both slugs and file names from the new titles, then rerun `scripts/records.py index` and the lint.
- **D2 (NIT). `npc_inspector.md`'s status header still points only at `rulings.md`.** It still says "The owner's rulings on its questions are `reviews/npc_inspector/rulings.md` (NI1 to NI9, 2026-11-27)", while §10 now points at O82 to O90.
  - This is not wrong, since `rulings.md` now names the O ids, but the two pointers disagree.
  - **Fix (unverified):** point the header at O82 to O90 as well, or at §10.
