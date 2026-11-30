# Stage 1: post-hoc analyses (not pre-registered; decide nothing)

Part of stage 1's results; the decision and the index are `../results.md`. Rates are the plan's: prompt-clustered
95% bootstrap intervals (`../plan.md` §5).

## Post-hoc (not pre-registered; decides nothing)

`../../../../../spikes/specgen/posthoc.py` computes both analyses from the run records alone, and their outputs are in
`../scores/posthoc_*.json`. Both were computed before the labels.

1. **§6's bounds, and rule 2's slack.** With every paired sample labelled "yes" (§6's best case, `best_case`):
   - **L is 0.525 [0.417, 0.633].** L's lower bound can only fall as labels drop from "yes", so **rule 1 can't hold**,
     whatever the labels.
   - **H is 0.883 [0.808, 0.942] and Δ 0.358 [0.233, 0.475]:** rule 2, by 0.008 on H's lower bound, one sample in 120.

   Then k of R-A3's 106 good-if-yes samples are relabelled "no". S's labels can't change rule 2, because lowering L
   only widens Δ. Rule 2 still holds in:
   - **k = 1:** 101 of 106 choices, exact;
   - **k = 2:** 368 of 5,565 choices (0.066), exact;
   - **k = 3 to 6:** 0 of 200 random draws each, with one generator per k.

   So rule 2 survives one non-"yes" label among R-A3's paired renders unless it falls on one of five samples, and two in
   6.6% of choices. The plan's power note expected a Δ under about 0.25 to fall to rule 3. Δ's best case (0.358) is
   larger; what leaves no room is P, since H's best case is only 0.08 above it.
2. **What S's `out_of_range` is.** It reads the codes generation recorded; the Executor review's recount found the same
   per-code breakdown on the scoring engine. All 487 of S-A3's final `out_of_range` replies on dev contain a box fault:
   - 219 have a box of zero extent on some axis;
   - 165 have a box whose `max_cm` is below its `min_cm`;
   - 103 have both.

   - **Inverted axes:** of 638, 584 have a max at most half the min, which fits a size written where a corner belongs.
     Sample `f01` seed 0 gives `min_cm [0, 0, 40]`, `max_cm [40, 40, 8]` for a seat. The half-of-min rule is a
     heuristic, and only that example was read by hand.
   - **Zero extent:** the 219 have no such reading. A corner-plus-size encoding would still allow a size of 0.
   - **Retries:** of the 637 first-attempt `out_of_range` replies, 150 end passing M1 (131 accepted, 19 `too_small`),
     475 end `out_of_range` and 12 `over_budget`. The fed-back text names only the code, never the primitive or the
     axis (§3).
   - **R** gives `out_of_range` 40 times, 30 of them zero extent.

   The faults are consistent with an encoding confusion, and equally with a capability limit that code-only feedback
   can't reach; no arm separates the two. Untested candidates for a new plan, each changing frozen files: a
   corner-plus-size encoding or a grammar that can't emit max below min, and feedback that names the primitive and
   axis. §6's rule 3 left the next step to the owner, who chose stage 1b (O97, `../stage1b_brief.md`).
