# The planning sweep: stale names, restatements and outlived checklist sections (`phase1/planning-sweep`)

The third planning session (`docs/design/reviews/planning_3/`) cut this step from the open items merged steps left
to "the planning sweep" or "the next edit". It is documents only: no `src/`, `tests/` or `data/` change. Start when
the third planning PR has merged. It may run beside any step; where it edits a section another open branch also
edits, whichever merges second merges `main` and adapts. Follow [`rules.md`](rules.md).

**Your one job:** every document says what the tree does today, each contract is stated once, and the checklist
holds only work that is still to do.

## Scope

1. **Stale `place` names** (6b's review, open item 4; content identity's W9). `imagination.place` is gone: stage 1 is
   `imagination.parse`, stage 2 `imagination.judge`, and the spec generator's validator `imagination.validate`.
   Rewrite each mention as the rule as built, in place and without growth, in: `generation_harness.md` (§2, §5, §7:
   U1, U1c, U2), `fire_solid.md`, `kinematics.md`, `subcell_solids.md`, `boundaries.md` §2–§5 (§4.1, §5.3's gate
   table), `sim_core.md` §13, `fire_model.md`, `docs/code_review.md`'s Call row, the roadmap's Phase 6 IP-gate line,
   `docs/plans/long_term_features.md`, `ip_and_licensing.md` (the spec store's hook), the known gaps
   `overlap-is-judged-on-bounding-boxes-and-it-has-an-authoring` and
   `whether-an-imagined-object-fits-in-the-world-can-depend-on`, and `checklists.md`'s later sections. A sentence that
   is history ("until 6b, `place` …") may stay if it says so, and so may a `place` that isn't the function
   (`fire_model.md`'s future NPC act `place`): list each line kept, as a fixed string, in
   `docs/design/reviews/planning_sweep/place_allowed.txt`, which your reviewers read. Each entry is the kept line's own
   text, never the bare word `place`, and the file has no blank line (an empty pattern would allow every line).
2. **The known gap `place-accepts-an-object-that-loses-most-of-its-geometry-or`:** its body says what `judge` does
   today, and its `closes_at` names 6.0b for the bounds refusal (spec v1 refuses geometry out of range,
   `fire_solid.md` §5.2) and S1 for the lost geometry (`subcell_solids.md` §13). The id and file name stay.
3. **`SpecId` restated** (content identity's A4): `subcell_solids.md` §11.2 and `generation_harness.md` §8 restate
   `ip_and_licensing.md` §6 item 1's hashed form, pinned to v1. Replace each with a link to §6 item 1.
   `spikes/specgen/geometry.py::spec_id`'s docstring cites a rule item 1 no longer states: that file is outside
   this step; record it as an open item for stage 1c's next build step.
4. **`boundaries.md` §8.2's licence table** gains the two fire data files 6.0a added (fire_data's W-N5), in place.
5. **`checklists.md`'s outlived sections** (the roadmap's step 1 row): "Step 1, the merge", "Step 3b, gates" and
   "Step 4, verify". For each item: done (cite the PR, merge commit and test that holds it), re-homed (moved to the
   section of the step that owns it now, with its finding id), or dropped (with the reason and the owner's word if it
   was a requirement). Then delete each section. `boundaries.md`'s status line ("DRAFT v3", step 1's "flip the
   status lines") is one of them. **If the owner rules planning_3 question 12 in,** do the same for "Step 5a"'s items
   whose PRs merged unmarked (§3, §4, §5, §7, §8, §10, §11, §13), leaving the SEM half's items.
6. **The second planning review's NITs whose trigger is "the next edit"** of a file you already touch: A15 in
   `world_v2.md` §10 only if you edit that file for another item; otherwise leave them.

**Not yours:** any contract change. A mention you can't rewrite without changing what a design promises is an open
item for that design's owner, recorded in your review README with a trigger. Stage 1c's spike files; the 5b design's
sections while its delta round or fold is open (check `git worktree list` and the open PRs before editing a section
it lists).

## Files you may touch

The documents named in items 1 to 5, in place; `docs/known_gaps/` (the two or three files named);
`docs/plans/checklists.md`; `docs/plans/long_term_features.md`; `docs/roadmap.md` (the step 1 row and this step's row;
the Phase 6 line); and `docs/design/reviews/planning_sweep/`. No design document grows: check each with `wc -w` against
`origin/main`.

## Review

Executor, Architecture and Wire integrity. One round, one delta, then stop ([`rules.md`](rules.md)).

## Ids

None expected. If a record needs an id, ask the owner for it, as `rules.md` ("Records") says, until planning_3 question
9 is ruled; if it is ruled as recommended, take the next free id at writing time, checked against `main` and every open
branch.

## Exit test

```bash
set -e
for s in '## Step 1, the merge' '## Step 3b, gates' '## Step 4, verify'; do
  ! grep -qF "$s" docs/plans/checklists.md || exit 1
done
docs="docs/design/*.md docs/known_gaps/*.md docs/code_review.md docs/plans/checklists.md docs/plans/long_term_features.md docs/roadmap.md"
a=docs/design/reviews/planning_sweep/place_allowed.txt
test -s "$a"; ! grep -qx '' "$a" || exit 1             # present, and no empty pattern that allows every line
! grep -nE 'imagination\.place|`place\(|`place`' $docs | grep -vFf "$a" || exit 1
! grep -nE 'hashes the migrated v1|digest of the migrated v1' docs/design/subcell_solids.md docs/design/generation_harness.md || exit 1
for f in docs/design/*.md; do  # no existing design document grows; this step adds none
  git cat-file -e origin/main:"$f" 2>/dev/null || { echo "new: $f"; exit 1; }
  [ "$(wc -w < "$f")" -le "$(git show origin/main:"$f" | wc -w)" ] || { echo "grew: $f"; exit 1; }
done
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

This step changes no code, so the gate's `prepush: PASS <sha>` and every CI job read as `rules.md` says (six jobs since
O169) are still required, as for any branch.
