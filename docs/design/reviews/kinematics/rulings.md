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

## Rulings on the delta round (2026-11-25)

Each delta reader found a new blocker in folded text (`delta1_*.md`, `a778850`). The author proposed closing the
paper rounds under B33 and making each movable region's travel a declared track. The owner: "Stopping paper rounds
sounds reasonable here. Alos declared track makes sense, but this will still allow us later to do more dynamic
movements right?" The author answered that the track is K1's rule for cell regions only: K2's objects and D32's
dynamics decide contact on exact geometry in µm and need no track, and K2's review revisits whether tracks stay.

| # | Decision | Ruling | What it changes |
|---|---|---|---|
| KR5 | Close the paper rounds | Yes, under B33: the contract blockers fold; mechanism findings move to K1's build checklist, each deferred by a reviewer with its step as the trigger | `fold2.md`; `plans/checklists.md`, "Kinematics, K1 and K2" |
| KR6 | How the swept check stays grid-independent | A declared track: the region's whole travel is reserved space, judged in µm at scene build and at `imagine`/`place`; stage 2 checks only bodies, in µm | `kinematics.md` §2.3, §3.3 |
