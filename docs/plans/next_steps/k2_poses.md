# K2: objects take poses (`phase1/kinematics-k2`)

`kinematics.md` §7.2: once the object store exists (`subcell_solids.md` S1), an object's pose changes by any distance,
with rotation, and nothing about its state is resampled, so the burning dumpster can be pulled off the wall and a
hinged door is possible. **Start when S1 has merged;** if it hasn't, stop and tell the owner. Follow
[`rules.md`](rules.md).

**Your one job:** first a reviewed K2 design, then its code. §7.2 says K2's design review is the trigger for the owner's
question on KR1 (whether a part marked `movable` becomes an object at any thickness, so the 0.2 m step goes away), and
lists revisions K1 doesn't need. This brief covers the design; the code gets its own brief from it.

## Scope (the design)

1. **A composition note,** at most 6,000 words, or a revision of `kinematics.md` §7.2 in place if it fits without
   growth: poses in µm of any distance, rotation about any axis, fuel parts moving, thin parts moving, the pose in the
   tick digest and the save. It carries the straddle bar (contact area and floor heat agreeing at 0.2, 0.1 and
   0.05 m) at off-lattice translations and at rotations whose edges cut cells obliquely, and links `world_model.md` §1.1
   (the thin-feature rule's one owner, with its fuel exception) and `kinematics.md` §2.2, applying them to moving
   parts, never restating them.
2. **The revisions §7.2 lists,** each in its owner section: `subcell_solids.md` §3.1 and §11.4 ("until K2"), §2.3's
   row with its strict red gate, §6's opening test; `torch_pilot.md` §2's pilot `centre_m` held in the object's frame;
   K2's refusals free of representation (`subcell_solids.md` §11.3).
3. **The owner's question on KR1,** put with a recommendation, and KR6's tracks revisited with the 0.2 m step.
4. **The checklist's K2 items:** A9 and T15, which the delta readers deferred to K2's review.
5. **The code's brief,** in this file's form, written after the owner's rulings.

**Not yours:** dynamics (D32); locks; code before the design merges; a held thing's pose (O171 R1): whether it
moves with its body is the 5b design's to state, and if K2 needs that answer before 5b gives it, stop and ask the owner.

## Files you may touch

`docs/design/kinematics.md` §7.2 (or a new K2 note), the owner sections item 2 names (in place),
`docs/plans/checklists.md` ("Kinematics, K1 and K2"), `docs/plans/next_steps/` (the code's brief),
`docs/roadmap.md` (the K1, K2 row and this step's), and `docs/design/reviews/kinematics_k2/`.

## Review

A design review before code (CLAUDE.md): Executor, Architecture, Wire integrity, Physics and resolution,
Determinism and replay, and Bio-faithful integration. One round, one delta, then stop; mechanism findings move to the
build's checklist (B33).

## Ids

The owner's rulings need decision ids: for each, ask the owner for it, as `rules.md` ("Records") says, until planning_3
question 9 is ruled; if it is ruled as recommended, take the next free id at writing time, checked against `main` and
every open branch.

## Exit test

```bash
set -e
! grep -qn 'until K2' docs/design/subcell_solids.md || exit 1   # item 2 resolved the "until K2" lines S1 left
test -f docs/plans/next_steps/k2_code.md
for f in docs/design/*.md; do  # no existing design document grows; a new one is at most 6,000 words
  if git cat-file -e origin/main:"$f" 2>/dev/null; then lim=$(git show origin/main:"$f" | wc -w); else lim=6000; fi
  [ "$(wc -w < "$f")" -le "$lim" ] || { echo "too long: $f"; exit 1; }
done
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Then `prepush: PASS <sha>` and every CI job read as `rules.md` says (six jobs since O169).
