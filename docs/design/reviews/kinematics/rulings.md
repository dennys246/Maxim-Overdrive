# Kinematics: the owner's rulings on round 1 (2026-11-25)

Round 1's seven lenses (`executor.md` … `bio_faithful.md`, `4e855b8`) found that whole-cell moves are exact and that
sub-cell moves are not: the remap's diffusion depends on the grid, the residual rule depends on the energy reference,
and repainting from authored primitives heals craters. The author put three decisions to the owner, with a
recommendation for each. The owner's answer: "Awesome, overall agreed with your recommendations although let's be
sure to note in the plan when object store is available to do the alternative".

| # | Decision | Ruling | What it changes |
|---|---|---|---|
| KR1 | How a cell region moves | Whole steps of 0.2 m, the coarsest verification grid's spacing, so every move is a whole number of cells on every grid and carries every cell's state verbatim. The client smooths the motion on screen | `kinematics.md` §2–§5: the remap, the residual rule and the repaint are gone; a move is a permutation of the swept box's cells |
| KR2 | Slice 2's dumpster | The door slides in slice 2; the dumpster doesn't move until objects can (K2), because a fuel entry is always an object (`subcell_solids.md` §2.2). Pulling the burning dumpster is K2's showcase | `kinematics.md` §9; `plans/slice2.md` §3.4 at its fold |
| KR3 | When K1 lands | After step 5b (bodies and action vocabulary v1), so `shift` has a vocabulary version and bodies to collide with. 5b is "open, not started" (`roadmap.md`, step 5b row): its date is planning's | `kinematics.md` §7.1, §8 |
| KR4 | The alternative, recorded | When the object store is available (S1, then K2), the alternative (moves of any distance, by pose alone, honest at every grid) is taken up then, and the plan says so | `kinematics.md` §7.2: K2's scope and its trigger to revisit KR1; `roadmap.md`'s K1 and K2 rows |

The author's reading of KR1 (whole multiples of 0.2 m, one axis per region, authored on the 0.2 m lattice) and the
fold's other choices are the author's, not the owner's, and the delta round reviews them.
