---
version: 1
id: O156
slug: stage-1c-round-1-rulings
title: Stage 1c's brief, the owner's review rulings (owner, 2026-12-11).
date: '2026-12-11'
who: owner
owner_section: []
---
**Stage 1c's brief, the owner's review rulings (owner, 2026-12-11).** On the brief's design review
(`docs/design/reviews/specgen_stage1c/`), the owner ruled:

1. **D36 (3) stands.** O154's look-and-revise view listed "what survives voxelization". That is a world outcome,
   which D36 (3) never feeds to a generator. It is dropped from the view. Voxel survival stays a diagnostic that is
   measured and never shown to the model.
2. **T1's baseline is B3**, the owner's choice over stage 1b's pre-registered rule 3, which adopted nothing on R.
   B3 had the best point estimates and the fewest placement misses.
3. **Adoption:** a test adopts its mechanism if the one-sided 95% lower bound on its paired ΔC1 is above zero. It is
   sized for 80% power at Δ_min = 0.10, with a futility stop below Δ_min. Replaced the same day by O157, which keeps R&D to the
   owner's judgement and decides once, in a final test.
4. **Latency:** each verdict reports latency and cost per C1 candidate, and stage 1b's precision and cost bars return
   as the stage's exit check. The owner sets no ceiling until the hosted-caller question is answered.
5. **J0's margin is 0.10** (delta 1): a judge passes if the one-sided 95% lower bound of its κ against the owner,
   minus the owner's own retest κ, is above −0.10, with both estimates' uncertainty counted.
6. **`subcell_solids.md` S1 gets its own roadmap step** (after the review), after 6.0b as that design's §1
   orders it, triggered by 6.0b's merge. Stage 1c then tunes specs the world will hold, not specs it drops.

Why: three of the six lenses (Architecture, Bio-faithful integration, Wire integrity) found the voxel item
against D36 (3). Stage 1b's ±0.10 sizing had about half the power at 0.10, which left H1 and H2 undecided. A
bar that compared the judge's lower bound with the owner's retest point estimate failed a judge as good as the
owner about three times in four (delta 1, NF-4).
