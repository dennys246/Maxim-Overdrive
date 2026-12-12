# Spec generator spike, stage 1b: results (labelled and scored 2026-12-11)

The brief is `stage1b_brief.md`, the plan `stage1b_plan.md`, both frozen with the instrument at a45ffed (O111). Every
metric and the rule below were fixed there before any test sample existed; the section "Read, not decided" was not.
**The rule decides, per model (brief §8): R, rule 3, nothing adopted; S, rule 2, H3 adopted.** No arm on either model
becomes the Phase 6 caller candidate. C2, the hosted ceiling, is reported apart and decides nothing (plan §6).

## What ran

- **Test set:** 178 sealed prompts (seed 0, one sample per prompt, arm and model), prompts hash `1588ab05…`.
- **Local models** (the mini, llama.cpp build 10621, stage 1's weights): R = Qwen3.5 27B, S = Qwen3.5 4B. B0 to B3
  with the frozen pack `pack_04.yaml` (`8bf0b8f5…`), and the A3 rerun (stage 1's protocol exactly).
- **C2:** B2's pack on Claude Fable 5.2 (O109), from the owner's Mac; 178 of 178 samples, 192 calls, $22.62 of the
  $150 cap.
- **Labels:** the owner's 934, blind to arm and model, in one set (`spikes/specgen1b/labels/test/`): every C1
  candidate of B0 to B3 on both models, a seeded 25% of the M1 passes carrying a step 5 fault (weighted by 4 in C0),
  every C0 candidate of the A3 rerun and every C1 candidate of C2. 509 yes, 214 partly, 211 no; S's labels kept (O108).
- **Score:** `scores/test.json`, scored in the tree the runs recorded (no run rescored on a moved tree), freeze check
  28 of 28. Two runs under different `PYTHONHASHSEED`s give one digest, `abc981fa…c5c0d0` (plan §7).

C1 is stage 1b's composite: M1, no M2 flag, no step 5 fault, labelled yes. C0 is stage 1's: the same without the
step 5 condition. Rates below are over the 178 prompts; brackets are 95% bootstrap intervals over prompts unless named.

## Rule 1: the caller candidate (neither model)

An arm needs precision (yes among its C1 candidates) with an exact lower bound of at least `P_q` = 0.8, and cost (model
calls per C1 candidate) with an upper bound of at most `C_max` = 10, each at 98.75%.

| Arm | R precision (yes / cand.) | R lower | R cost (upper) | S precision (yes / cand.) | S lower | S cost (upper) |
|---|---|---|---|---|---|---|
| B0 | 0.60 (29 / 48) | 0.41 | 6.3 (9.3) | 0.36 (12 / 33) | 0.17 | 15.0 (24.8) |
| B1 | 0.65 (41 / 63) | 0.49 | 6.0 (8.4) | 0.45 (5 / 11) | 0.12 | 57.3 (161.5) |
| B2 | 0.59 (54 / 91) | 0.46 | 5.8 (7.5) | 0.24 (5 / 21) | 0.06 | 31.9 (63.0) |
| B3 | 0.58 (61 / 106) | 0.45 | 4.9 (6.1) | 0.32 (10 / 31) | 0.14 | 20.5 (35.1) |

R meets cost on every arm and misses precision on every arm by about 0.3: four in ten of what passes every automatic
check is still judged partly or not the object. S misses both.

## Rule 2: the hypotheses, on adjacent arms (98.33% each)

| Pair | Metric | R Δ [interval] | S Δ [interval] |
|---|---|---|---|
| H1, plan first: B1 − B0 | C1 | +0.067 [−0.011, +0.146] | −0.039 [−0.090, +0.006] |
| H2, step 5 retry loop: B2 − B1 | C1 | +0.073 [−0.011, +0.157] | 0.000 [−0.034, +0.034] |
| H3, corner plus size: B3 − B2 | M1 | +0.039 [−0.034, +0.118] | **+0.185 [+0.084, +0.287]** |

**S adopts H3.** Its mechanism shows in the refusals: S's `out_of_range` falls from 40 under B2 to 3 under B3. That is
the box fault lesson 49 named; an encoding that can't write a max below a min removes it. **R adopts nothing.** H1 and
H2 point up on R, and each interval reaches zero by two prompts in 178. The plan sized each Δ for ±0.10 (plan §2); the
effects measured are about 0.07, so the test could not separate them from zero, and this report doesn't call them
real. H1 hurts S: plan-first replies break the plan's references (`plan_ref` in 52 to 60 samples per r1 arm, none in
B0), and S's M1 falls from 0.57 under B0 to 0.28 under B1.

Brief §8 now leaves the next step to the owner: decomposition with assembly (brief §10), stage 2, or a world spec
change. The owner's ruling is recorded below when made.

## Reported apart (plan §6; deciding nothing)

**C1 and C0 per cell** (labelled; C0 carries the 25% sample's weights).

| Cell | C1 | C0 | C1 candidates (automatic) | M1 |
|---|---|---|---|---|
| R A3 rerun | 0.20 [0.14, 0.26] | 0.39 [0.32, 0.47] | 0.30 | 0.93 |
| R B0 | 0.16 [0.11, 0.22] | 0.46 [0.30, 0.62] | 0.27 | 0.90 |
| R B1 | 0.23 [0.17, 0.29] | 0.41 [0.29, 0.55] | 0.35 | 0.84 |
| R B2 | 0.30 [0.24, 0.37] | 0.44 [0.33, 0.56] | 0.51 | 0.82 |
| R B3 | 0.34 [0.27, 0.42] | 0.41 [0.31, 0.51] | 0.60 | 0.85 |
| S A3 rerun | 0.04 [0.01, 0.07] | 0.11 [0.07, 0.16] | 0.12 | 0.47 |
| S B0 | 0.07 [0.03, 0.11] | 0.13 [0.06, 0.23] | 0.19 | 0.57 |
| S B1 | 0.03 [0.01, 0.06] | 0.12 [0.04, 0.22] | 0.06 | 0.28 |
| S B2 | 0.03 [0.01, 0.06] | 0.05 [0.01, 0.11] | 0.12 | 0.25 |
| S B3 | 0.06 [0.02, 0.10] | 0.15 [0.06, 0.25] | 0.17 | 0.43 |
| C2 (Fable 5.2) | 0.89 [0.85, 0.94] | not drawn | 1.00 | 1.00 |

C2's C0 isn't drawn: its draw covers only C1 candidates, and every C2 sample is one.

**S1 to S3.** S1 (M1 passes with no step 5 fault): R rises from 0.30 (B0) to 0.70 (B3); S from 0.37 to 0.42, peaking
at 0.55 under B2; C2 1.00. S2, the step 5 fault mix: `parts_overlap` dominates every local cell (R B0 940 faults
at the scored attempts, B3 299; S B0 223, B3 158), then `parts_disconnected`; C2 has none. S3, more than one component: R
0.25 (B0) to 0.05 to 0.11 (r1 arms); C2 0.011.

**H2's attempt counts.** Mean attempts per sample, B1 to B2: R 2.12 to 2.94, S 3.54 to 3.76. Seconds per sample on
the mini: R 69 (B0) to 166 (B2); S 19 to 41. Tokens per sample: R 3,352 (B0) to 9,078 (B2).

**Seen and unseen families** (C1 candidates, unseen / seen; 94 and 84 prompts): R B0 0.19 / 0.36, B3 0.54 / 0.66; S
B0 0.16 / 0.21, B3 0.13 / 0.23; C2 1.00 / 1.00.

**Failure themes ticked** (optional, on 35 of 934 labels): `floating` (12), `structure` (8), `buried` (7) and
`shape_choice` (7); too few to read.

**C2, the ceiling.** All 178 samples pass M1 and carry no step 5 fault; 141 are accepted and 37 end `too_small`,
which M1 counts as a pass (D34). The owner labelled 159 yes, 18 partly, 1 no: precision 0.89, exact lower bound 0.82
at 98.75%, so C2 would clear rule 1 if it were an arm. Mean attempts 1.08: the 14 retries are all parse failures on
r1's part-name pattern, which only our grammar enforces (the provider's schema can't express it), so they cost
attempts, not passes. 20 s and 7,017 tokens per sample. Tokens include thinking (Wire N3): the call ran with adaptive
thinking, and no attempt of 192 returned any reasoning text. Spend: $22.62, about $0.13 per sample.

**Drift.** The scorer reads drift against stage 1 on the dev A3 rerun only, and the test run set holds none; the test
A3 rerun is reported above as a cell.

## Read, not decided (post hoc)

1. **The local arms' gains are step 5 cleanliness, not better objects.** Across R's arms, C1 candidates double (0.27
   to 0.60) and C1 roughly doubles (0.16 to 0.34), but C0, the owner's judgement without the step 5 condition, shows
   no movement (0.41 to 0.46, each interval about ±0.13). The arms removed overlap and disconnection faults from
   objects the owner would already accept; they didn't make more objects acceptable. This reading uses C0's weighted
   intervals, which are wide; it is a hypothesis for the next brief, not a result.
2. **B3 − B0 on R is about +0.18 on C1.** The plan registered adjacent pairs only, so this comparison has no rule
   and no interval here.
3. **The gap is the model, not the task.** C2 runs the same pack, prompts, checks and rubric as R's B2 and reaches
   0.89 against 0.30. Whatever limits R isn't the task's statement or the instrument.

## What this is, and isn't

- It is stage 1b's final test, complete and reproducible on one machine from the committed run files, labels and
  instrument. Step 5 verdicts are conditional on the pinned `subcell_solids.md` revision (`fdbe02aa`); when the S
  steps land, M1, S1 and C1 are rescored under `src/`, and H2's Δ stays conditional (brief §8). The frozen numbers
  stay the pre-registered result.
- H1 wasn't adopted, so this stage adds no evidence to O57's question (brief §11).
- It says nothing about NPC use, players, physical plausibility past step 5's rules, or a hosted model's cost at
  scale.
- The test set's 178 prompts are now public (owner, 2026-12-03); a later stage draws a fresh test set.

## Rulings made during the test

- O108, S's labels kept; O109, C2 is Claude Fable 5.2 with a $150 cap; O110, C2's rules; O111, the second freeze.
- 2026-12-11 (owner): all 934 labels, no cut. Future stages run smaller, sharper tests: one question per test, sized
  to the effect that matters, with a judge validated on the owner's labels before it labels the bulk, and a
  pre-registered stop. The next stage's brief carries it.

## Known issue in the frozen scorer

The descriptive labelled table prints C1 as None for a cell with no C1 candidates. No cell of this test has none, so
no number here is affected; the fix waits for the scorer's next unfrozen revision.
