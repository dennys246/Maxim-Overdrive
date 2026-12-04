# Delta, Architecture

Reviewer: Architecture lens, delta round. I read the worktree at `702e936` against `ff80d15` and changed nothing. Under the stop rule no round follows this one. **I found no BLOCKER**, so nothing goes to the owner from this lens. There are two SHOULD-FIX and three NIT.

Word counts, measured with `git show ff80d15:<f> | wc -w` against the tree:
- `sim_core.md`: 3,770 before, 3,764 after.
- `kinematics.md`: 4,670 before, 4,662 after.
- `world_v2.md`: 5,404 before and after.
- `checklists.md`: 13,820 before and after.

No design document grew.

## Status of round 1's findings (A1–A19)

| Id | Status | Evidence at 702e936 |
|---|---|---|
| A1 | fixed | 6b's exit test now greps only `src/simcore/core/imagination.py`. |
| A2 | fixed | O118 (3) rules that the class table has one owner, in code, with a generated artifact. 6c scope 7 moves the whole table and turns tile §3.4 into a link. The question of how a code-primary owner is registered with `lint_contracts.py` goes to 6c, which must report it in its review. The registry stating the codes' owner stays visible as 6c's work. One leftover is D-A2. |
| A3 | fixed | (a) 6a scope 4 builds the snapshot and digest readers, and its file list includes `protocol/encoding.py`. (b) The roadmap's 5a row gives "the SEM fold rows 5a settles" to the SEM 5a half's step. (c) `checklists.md:197` now says "two" markers, which matches the two `git grep` hits. |
| A4 | fixed | The 5a row puts the SEM half "before 5b's code". The 5b row and the 5b brief say the half reserves `body_points` and `join` and 5b implements them, so the order is set and each item has one owner. One leftover is NIT D-A3. |
| A5 | fixed | 6c scope 2 builds the `invocation` refusal and marks it done in "Step 5b". 6c's file list includes that checklist item. |
| A6 | fixed | `sim_core.md` §12 now says "after 6.0a (O114)". The checklist says "committed in 6c, after 6.0a" (line 191) and "before the first golden is recorded" (line 209). One leftover is D-A1. |
| A7 | fixed | `rules.md` "Scope" now allows the record files for a step's reserved ids and the indexes `records.py index` regenerates. |
| A8 | fixed | `burn.py` and `m5_golden_recorder.py` now move to records through `step`. Two callers move to the validator, and stage 2 shares one validation function with it. `lint_gates.py`, `fields.py`, `docs/generated/fields.md` and `contracts.md` replace the wrong `lint_contracts.py`. |
| A9 | fixed | `applier.py` is in 6c's file list. |
| A10 | fixed | The scope and file list now name `test_records_branches.py`, `records.py`'s docstring and `lint_records.py`. The exit test runs `test_records_branches.py`. `git grep` finds no other reference to the converter outside records, reviews and the roadmap. |
| A11 | fixed | O115 and O117 now state that the owner "confirmed it directly when the review asked (round 1 E8, A11)". The source of that confirmation is the record's own text: I can't check it beyond the tree. |
| A12 | fixed | 6a's "Where you overlap" names `simulation.py` and 6.0a's `fields.py`, and 6.0a has its own overlap paragraph. 6.0a item 4 notes that `FieldSpec` already carries `units`. |
| A13 | deferred (§9 copy) / open (hand-off) | The slice 2 brief's first commit shrinks `slice2.md` §9 to pointers, with slice 2's first commit as the trigger. §9.1's entry in `docs/book_to_world.md`'s hand-off is still in no brief or row (NIT, author's call). |
| A14 | fixed | "Off the path" now reads "6c and 7", and rows 6, 10 and "Off the path" are now separate sentences. |
| A15 | open (NIT, left) | `world_v2.md:412` still says "below the trip", and nothing in `world_v2.md` defines "trip". |
| A16 | fixed | `kinematics.md` §7.1 now says "5b's code follows step 6c (O113, O115)". |
| A17 | fixed | `rules.md` now has "don't start another", "recheck word budgets", the rerun ids (O79 part 3), the protection of `.worktrees/specgen-spike`, the waiter command and "O113 to O118". |
| A18 | fixed | 6a scope 3's checkpoint now lists the region table and `topology_version`. |
| A19 | n/a | These were confirmations, not defects. |

## New findings

### SHOULD-FIX

**D-A1. `O114-*.md` and `6c_intent_log.md` scope 8 tell 6c to correct `sim_core.md` §12, but this PR already corrected it.**
- O114 says "6c corrects §12's sentence in place".
- 6c item 8 says "Correct `sim_core.md` §12's sentence that 6.0a regenerates the golden (O114): it no longer does."
- §12 at `702e936` no longer says that (the A6 fold).
- What fails: 6c's session finds no such sentence. Under `rules.md` ("if your brief is wrong against the tree, say so first") it stops to report a brief error. Or it rewrites §12 a second time, for example changing "5a's PR names each break" to name 6c, which no ruling asks for.
- The decision record also misstates which change made the correction. O114 was written on this branch, so it can be corrected before merge.
- Fix (unverified): in O114, write "this PR corrects §12 and the checklist in place". Drop the §12 sentence from 6c item 8. Keep `sim_core.md` §12 in 6c's file list only because §12 records the first golden.

**D-A2. `content_identity_review.md` scope 2 and "Files you may touch": the review can rule a field into the `imagine` record, but no step may write that field's contract or build it.**
- Scope 2 asks "whether 6b's `imagine` record carries the `SpecId`". It names owner sections only for the header (`boundaries.md` §6.3), client messages (tile §3.3) and the save.
- The record's fields are the registered contract `intent_record.fields`, owned by `boundaries.md` §6.2 (`contracts.md`). The review may not edit §6.2.
- The review may edit 6c's brief only for "the header slots".
- 6b may merge before the review rules, because they run beside each other.
- What fails: the review rules that the `imagine` record carries `SpecId` in v0. It can't write that into §6.2, which is the field's one owner. It can't hand the field to 6c either, because 6c's scope 3 lists only header slots and 6c logs `imagine` "as 6b made it". So 6c freezes `intent_log` v0 without the field, and the record format needs a version bump: exactly the migration that O114 and O118 order the steps to avoid.
- Fix (unverified):
  - add `boundaries.md` §6.2 to the review's owner sections and its file list;
  - let it edit 6c's brief for "the header slots and any record field it rules into v0";
  - 6c already may touch §6.2, `intents.py` and `applier.py`, so 6c can build the field. Its file list lacks `imagination.py`, so either list that file or say the field is carried at stage 1.

### NIT

**D-A3. The SEM 5a half's members are still listed three different ways.**
- O113 and 6c's "Not yours" name only "lane chains, per-NPC lanes, toy-row digest plants".
- The roadmap's 5a row adds "record kinds and `body_points` container".
- `checklists.md:210-217` also has the per-tick law slot, the two-rate contact exchange, `radiant_emitters` and the `_core_modules`/`as_packages` equality test. The audit lists `radiant_emitters` under 5b.
- The checklist is the fullest list, so a pointer to "checklist 'Step 5a', the SEM 5a half" in O113 and 6c, instead of a partial list, would leave the third planning session one list to read.
- Separately, some SEM fold rows (DP3-N3, DP-F-S3) are header slots that 6c builds. The roadmap gives their statuses to the half's reviewers, who will review after 6c has built them. 6c's reviewers could set those rows' statuses instead.

**D-A4. `checklists.md:206` contradicts O118.**
- It still says the codes get their classes "beside tile §3.4's".
- O118 and 6c scope 7 move the whole table into `refusals.py`.
- 6c's brief cites O118, so a careful session follows the ruling. But the planning PR fixed the O114 lines of the same checklist in place (A6) and left this one.
- Fix (unverified): change it to "the whole class table in `refusals.py` with a generated artifact (O118)".

**D-A5. Minor wording.**
- O118 amends O113's condition for starting 6c (it adds the content-identity review), but it doesn't say "amends O113". The decisions index derives status from the amendments a ruling states.
- `records_converter_cleanup.md` says it "touches no file step 6 touches". Both it and 6a/6b edit the roadmap's Phase 1 marker list, so this is a merge overlap, not a double owner, but the sentence is false.
- `slice2.md`'s brief limits its roadmap edit to "the slice 2 row only". The Phase 1 table has no slice 2 row: slice 2 sits inside row 10 and the next-steps table.

## Checks with no defect

- Order against dependencies. 6a and 6b may run together. 6.0a, the content-identity review and both of them come before 6c. The SEM half comes after 6c and before 5b's code. K1 comes after 5b. 6.0b comes after 5b. That order matches the real dependencies (the digest, `imagine` and the material files go into 6c's header and golden; `body_points` and `join` are reserved before 5b implements them).
- PR 4b's items, against `checklists.md` lines 110, 228, 231, 236, 242, 260, 263 and 266 and §6, §9, §13 and §14. Each has exactly one owner among 6a, 6b and 6c. 6a's "the last PR 4b item in the PR 4a deferrals" is line 266, which is correct.
- 6.0a adds refusal codes without classes, and 6c classes "every code produced today" after 6.0a merges. That order holds.
