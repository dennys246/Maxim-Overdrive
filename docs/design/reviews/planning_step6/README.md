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
yet. Nothing else in any report was changed.

**The delta round's scope.** The round-1 state was not committed before the fold (an author's slip), so no diff of the
fold alone exists. The delta round reads the folded tree against round 1's findings: for each finding it sets a
status from the tree, and it reads only the passages the fold changed or added, which the fold commit names. No
round follows it.
