# Spec generator spike, stage 1b: plan (pre-registration draft, 2026-11-29; not frozen)

The contract is `stage1b_brief.md`: the reply format r1 (§3), the checks and the loop (§4), the composites C0 and C1
(§5), the arms (§6), the iteration protocol (§7) and the final rule (§8). This plan fixes what the brief leaves to
pre-registration: the sizes, the seeds, the prompts' procedure, the label sets, the statistics, the files that freeze
and the schedule. It restates none of the brief's contract. It freezes when its files exist, pass their code review
and are hashed in the freeze commit, as stage 1's plan did (`plan.md` §7).

## 1. Rulings it rests on

O97 (owner, 2026-11-29): stage 1b, structure and support; new test prompts dealt by family; the hosted ceiling arm C2
as a diagnostic only, under O58; the upcoming spec rules (`subcell_solids.md` §11.3, §12's spike row); feedback by
index; 40 labels per iteration; failure checkboxes; and each hypothesis's paired Δ sized for ±0.10. Rule 1 reads delivery
at the instrument's bars (O106, amending O56's P = 0.8 on C1; brief §8).

## 2. Sizing (written before any stage 1b sample exists)

**Measured on stage 1's paired set** (30 prompts, 4 seeds, the owner's labels; `score.is_good`, C0):
- the within-prompt correlation of "good" (one-way ANOVA ICC) is 0.331 for R-A3 and 0.253 for S-A3;
- the correlation between R's and S's per-prompt good rates is 0.381;
- for reference, M1's ICC is −0.027 for R-A3 and 0.234 for S-A3.

**The calculation.** For the paired Δ on one pair of arms, with n prompts, m samples per prompt and arm, a planning
rate p, ICC ρ and between-arm correlation r of per-prompt rates:

half-width = z · √( 2 · p(1 − p) · (1 + (m − 1)ρ) / m · (1 − r) / n )

- z = 2.394, the two-sided normal quantile for a family-wise 95% over rule 2's three pairs per model (Bonferroni,
  brief §8).
- p = 0.5, the worst case, because stage 1b's rates are unknown.
- ρ = 0.331 (the larger measured value) and r = 0.381. Arms of one model, differing by one hypothesis, are expected
  to correlate more than two models do, so r is conservative.

| m (samples per prompt and arm) | n for ±0.10 | samples per arm | four B arms, one model |
|---|---|---|---|
| 1 | 178 | 178 | 712 |
| 2 | 119 | 238 | 952 |
| 4 | 89 | 356 | 1,424 |

Because the ICC is well above zero, a second sample from the same prompt adds less than a new prompt. So **m = 1
minimises both the generation and the labels**.

**Fixed: 178 test prompts, one sample each (seed 0), per arm and model.** If r is in fact 0, the same design gives
±0.13. The achieved half-widths are reported as they come out; the test set is never resized after a test sample
exists. The ICC comes from 30 prompts, and its uncertainty is accepted, not modelled.

## 3. The test prompts

- **178 new prompts, outside the impossible stratum.** Rule 1 and rule 2 read possible prompts only; M8 stays stage
  1's measurement.
- **Each prompt carries every field stage 1's metrics read, plus `family`** (brief §7).
- **Families:**
  - Each family holds 4 to 10 prompts.
  - Each family is tagged `seen` (its category appears in the 150 dev prompts) or `unseen`, and at least a third of
    the prompts are `unseen`.
  - Rates are reported for `seen` and `unseen` apart, as a diagnostic.
  - No family appears in any pack's examples (brief §6).
- **Who writes them, and the seal.** The author who tunes packs must never read the test prompts. So:
  - a separate session writes them, under this section's rules, before the first iteration;
  - their file is kept outside the tree, and only its SHA-256 is committed in the freeze commit;
  - tuning sessions never open it;
  - the file is committed and read only when the final pack is frozen (§6).
  - The owner, who labels, sees prompts as stage 1's labelling did.
- **Nothing that hangs from a wall or ceiling** (brief §7).
- **Shape difficulty as in tuning:** `hard: shape` on 5–10% of the prompts, near the tuning pool's share, so rule 1's
  absolute rates aren't depressed by a harder mix (owner, 2026-11-30). Written and sealed: 178 prompts, 14 `hard: shape`.

## 4. Iterations

- **Pack v1** is the first iteration's pack. It is written from stage 1's `arms.yaml`, with the brief's deltas, and
  is hashed when its run starts.
- **Every pack's examples are stage 1's four objects** (the footstool, the locker, the birdbath and the aquarium on a
  stand), so no pack can add a test family's object (owner, 2026-11-30). Packs may change how they encode them.
- **Iterations are numbered from k = 1,** so the first labels come at k = 2 (owner, 2026-11-30).
- **The A3 rerun, once, before the first iteration.**
  - It runs stage 1's `arms.yaml` exactly, at seed 0, on all 150 dev prompts, for R and S.
  - Each iteration's drift labels draw from it.
  - Its replies are compared with stage 1's seed-0 A3 replies prompt by prompt, per model: how many are identical,
    and how many end in the same M1 class and refusal code, reported and deciding nothing (owner, 2026-11-30; O106).
  - It is run once more on the test set at the final test.
- **The slice, small and S first** (owner, 2026-11-29, lever 2).
  - Each iteration draws 20 dev prompts with `numpy.random.default_rng(1000 + k)` for iteration k, from the 127
    possible ones only (the test set holds no impossible prompt; owner, 2026-11-30), and runs B0 to B3 at seed 0 on
    S. Every second iteration (k even) also runs them on R, as the confirmation.
  - Cost on the mini, from stage 1's per-sample times scaled by r1's longer reply and unmeasured until pack v1 runs:
    about 30 min for S, plus about 2 h for R on even iterations.
  - With 80 samples per model, the objective's standard error is about 0.05, so a change smaller than about 0.1
    between iterations can't be told from the slice's noise. The report says so beside each change.
- **Labels, every second iteration (40),** on even iterations only.
  - Four per arm and model, for B0 to B3 and the A3 rerun.
  - Drawn, with a seeded generator, from the samples that are C1 candidates (M1, no M2 flag, no step 5 fault); the
    A3 rerun's draws are C0 candidates.
  - Blind to arm and model, with optional `failures` ticked from the brief's §1 themes (brief §7).
  - The owner labels; no model judges. A local judge (qwen3-vl:32b, stage 1's rubric) agreed with the owner's 218
    stage 1 labels at binary kappa 0.04, calling 88% "yes" against the owner's 16% (2026-11-30).
- **What an iteration reports:**
  - every automatic metric;
  - the C1 candidate rate per arm;
  - the label set's yes counts.

  The iteration's objective is the mean C1 candidate rate over the four B arms (brief §6). Labels are a check, never
  a tuning target sample by sample.
- **The next pack** is written from that report, the S2 fault mix and the `failures` ticks. Its diff against the
  last pack is committed with a one-paragraph reason.
- **Stop:** the owner calls it, or after 10 packs (owner, 2026-11-29). The last pack is frozen, and §5 runs.

## 5. The final test

- **Runs, all at seed 0, on the 178 test prompts:**
  - B0 to B3 with the frozen pack, on R and S;
  - the A3 rerun, on R and S;
  - C2, B2's pack, on the hosted model.

  C2's provider and model are named in its header (§8). Its spend cap is set by the owner before it runs.
- **Labels, blind, in one set across arms and models, stage 1's rubric.** C1 needs no label on a sample that fails
  C1's automatic parts, so only these are labelled:
  - **every C1 candidate,** for B0 to B3 on both models;
  - **a seeded 25% of the M1 passes that carry a step 5 fault,** for B0 to B3 on both models, each by its own coin
    (owner, 2026-11-30), weighted by 4 when C0 is estimated (C0 where the draw supports it, O105);
  - **every C0 candidate of the A3 rerun,** so drift reads C0 on the same prompts;
  - **every C1 candidate of C2.**
- **The expected size, and its limit.** Assuming at most 60% of a model's 712 B samples are C1 candidates, at most about 430 labels per model for C1, plus about 60 for C0's sample, plus
  the A3 rerun's and C2's. The total is estimated at 1,000 to 1,100. At the owner's stage 1 pace that is about 8 to
  10 hours, split over sessions.
  - If the owner cuts it, the only pre-registered cut is S's C1 labels (about 430). S then reports automatic metrics
    only, and rule 1 and rule 2 run on R alone.
  - The cut is decided before any test label is drawn.
- **The labelling page** is the 3D page with the checkboxes, its output format versioned (checklist, W11).

## 6. Statistics

- **Intervals.** Percentile bootstrap, 10,000 resamples, seed 0, resampling prompts. With m = 1 that is a plain
  bootstrap over the 178 prompts.
  - Each paired Δ resamples prompts jointly for both arms.
  - Rule 1's bounds are read at a family-wise 95% over four arms, which is each interval at 98.75% two-sided. An arm
    needs both its bounds (brief §8), so neither needs a further correction. Precision, a binomial count over a few
    dozen candidates, takes the exact Clopper-Pearson bound in place of the bootstrap (O106).
  - Rule 2's three pairs are each read at 98.33%.
- **Weighting.** C0 for B arms combines the labelled C1 candidates with the 25% sample, weighted by 4. Its interval
  bootstraps prompts with the weights carried.
- **Reported apart, deciding nothing:**
  - `seen` and `unseen` families;
  - H2's attempt counts;
  - S1 to S3;
  - the `failures` ticks;
  - C2.
- **Rescoring.** When the S steps land, M1, S1 and C1 are rescored under `src/` (brief §8). The frozen numbers stay
  the pre-registered result.

## 7. Files, records and determinism

- **Frozen at the freeze commit, by SHA-256:**
  - the stage 1b modules in `spikes/specgen1b/`: conversion, the plan check, step 5, the diagnostics, the loop, the
    scorer and the labelling sets;
  - the `function` list;
  - the feedback sentences' file;
  - the test prompts' file hash;
  - the slice and label seeds;
  - the hashes of stage 1's two A3 dev run files, the drift replay's reference (O106).
  - Packs are versioned separately (brief §7) and are not frozen.
- **Step 5's revision.** The freeze commit names the `subcell_solids.md` commit step 5 follows, and every value it
  copies (`contact_tolerance_um`, the base rule, §2.1's micrometre rule). Every run header carries them (brief §4).
- **Run files** follow stage 1's records: a header with the engine, weights and frozen hashes, then one sample per
  line with its key (brief §7), every attempt, its verdicts and its feedback. They are committed, never regenerated,
  as stage 1's `plan.md` §7 holds.
- **The scorer runs twice,** under different `PYTHONHASHSEED`s, and both runs print one digest.
- **No test calls a model.** Only the generation script, run by hand, does.
- **The mini runs** stage 1's frozen engine (llama.cpp build 10621, the same weights).
- **C2** runs from the owner's main Mac through the provider's API, with its key in the environment, never in the
  tree.

## 8. Build, review and schedule

1. **Build** `spikes/specgen1b/` with its tests. The checklist items are part of this step:
   - the labels format, the arm entry points, the grammar order, step 5's exact overlap and the feedback sentences;
   - each check's test proven by deleting the check;
   - step 5 checked against `subcell_solids.md` §4.2 and §8.4 on hand-built specs, including D6's counts recomputed
     with exact cylinders.
2. **The test prompts,** by the separate session (§3), sealed.
3. **Code review:** Executor, Architecture, Wire integrity, Determinism and replay, Trust boundary (LLM output into
   `place`) and Bio-faithful integration (the feedback boundary). Then the freeze rounds, under the stop rule.
4. **Freeze commit:** the hashes in §7.
5. **The A3 rerun on the dev pool:** about 3 h on R and 1 h on S.
6. **Iterations:** up to 10, each about 30 min on the mini (2.5 h on even ones), with 40 labels on even ones.
7. **Final test.**
   - Generation, estimated: R 5 arms × 178 samples at about 80 s, about 20 h; S about 5 h.
   - C2: 178 samples, tokens and spend recorded.
   - Then the labels (§5) and the score.
8. **The report,** `stage1b_results.md`: the rule's outcome per model, everything §6 reports apart, and the lesson
   entries the result teaches.

Estimated wall time on the mini, generation only: about 1 day before the final test (the A3 rerun and 10 iterations), plus about 1 day for it. The
mini is shared with gates and the playtest plan, so the runs are scheduled in windows, as stage 1's were.

## 9. What this plan doesn't decide

- C2's provider and model, and its spend cap (owner, before §5).
- Whether S's C1 labels are cut (owner, before the first test label is drawn).
- Decomposition with assembly: its own brief, after this result (brief §10).
