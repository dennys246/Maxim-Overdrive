# The second planning session's review (`phase1/planning-step6`, 2026-12-04)

**Scope:** the roadmap diff, rulings O113 to O117, the new briefs in `docs/plans/next_steps/` (`rules.md`, 6a, 6b,
6c, 6.0a, 5b's design, slice 2, the converter's deletion), the fix to brief 3's exit test, `world_v2.md` §10's
edit, and `audit.md`. This is documents only.

**Lenses:** Executor, Architecture and Wire integrity (`docs/code_review.md`), as parallel independent readers.

**The stop rule, written before round 1:**
- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the delta
  round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call: fixed in a fold or left. Either way it is recorded here with its reviewer's trigger,
  and it becomes a backlog row only if it is a rule waiting for a check (O80).
- Reviewers, not the author, set each finding's status (O25). Their reports are kept verbatim in this folder.

**Rounds:** round 1 (`round1_*.md`), its fold, and at most one delta (`delta_*.md`). The summary is added at the
end.

**One edit to a verbatim report:** in `round1_wire_integrity.md` line 11, the word "lessons" before the id range
became "lesson numbers", because `scripts/lint_ids.py::check_lessons` reads the first form as a citation of lessons that don't exist
yet. The same edit in `delta_executor.md` line 72, twice, before two lesson numbers. Nothing else in any report was
changed.

**The delta round's scope.** The round-1 state was not committed before the fold (an author's slip), so no diff of the
fold alone exists. The delta round reads the folded tree against round 1's findings: for each finding it sets a
status from the tree, and it reads only the passages the fold changed or added, which the fold commit names. No
round follows it.

## Summary

**Round 1** (`round1_*.md`): Executor 4 BLOCKER, 5 SHOULD-FIX, 9 NIT; Architecture 2 BLOCKER, 9 SHOULD-FIX, 8 NIT;
Wire integrity 3 BLOCKER, 5 SHOULD-FIX, 8 NIT. Four needed the owner, who ruled on 2026-12-04 (O118; and confirmed
O115 and O117 directly). The fold is `702e936`.

**Delta** (`delta_*.md`), reviewer-set statuses: every round-1 BLOCKER and SHOULD-FIX is `fixed`. No delta finding is a
BLOCKER, so nothing went to the owner. Three new SHOULD-FIX (D-A1, D-A2, D-W1) and the NITs D-A3, D-A4, D-A5, D-E1 to
D-E4 and D-W2 were folded after the delta, with no round after them, under the stop rule.

**NITs left, each with its reviewer's trigger:** A13's `docs/book_to_world.md` hand-off line (the next edit of that
file); A15, "trip" undefined in `world_v2.md` §10 (that section's next edit); D-W3, the checklist's done `heat.py`
floor marker (6a's or 6b's state edit of "Step 5a"); D-W4, the SEM half before 5b's code has a stated reason but no
ruling (the third planning session); E16, checklist "Step 5b"'s heading cites a §4.1 that doesn't exist (5b's design
step); W10, the table's heading still says `v0.1.0` (left: briefs cite it by that name).

**Folded after the delta from outside the review:** the session that first began this planning
(`maxim-overdrive-28`) checked its handed-over points against `702e936`. Three changes came from it, and no reviewer
read them: brief 2's note for the 1.3.5 repeat (OD-I1's expected `DeprecationWarning`, from its run at Maxim
`7f0e9de0`, unverified at the tag); the stage 1b scorer's exact trigger in the roadmap's "Off the path" row; and
slice 2's brief carrying slice 1's `_no_real_pacing` guard so B47's general scan stays waiting.

**Added after the review closed, with no round:** O139 (the owner's ruling on slice 1's playtest logs, 2026-12-05,
confirmed directly) and the matching item in slice 2's brief, after `main` brought in #104. Then a fix to that item,
from the same cross-checking session: it redacted only `say` text, but a vendor line can quote the player, so it now
redacts both, and its exit check reads every text instead of trusting the hashes (proven on planted logs).
