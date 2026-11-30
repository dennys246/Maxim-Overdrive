# Spec generator spike, stage 1: results (scored 2026-11-28; labelled and decided 2026-11-29)

The plan is `plan.md`, frozen on 2026-11-22, with its readings in `../../../../spikes/specgen/errata.md`. Every metric
here was defined there before any measurement, except M6's instrument (`stage1/method.md`); "Post-hoc" was not. **§6
decides rule 3, neither** ("§6, decided"): on the owner's 218 blind labels (§5, M6), committed on 2026-11-29, neither
model's good-spec rate comes near P = 0.8. The paired set's counts and the slack analysis were held out of the tree
until the labels were in (owner, 2026-11-28; delta review AW SF-C). The owner labelled having heard that analysis in the
session on 2026-11-28, before the hold; the labels carry that exposure.

This file holds the decision and the headline numbers; each experiment's results are in a sub-file of `stage1/`, and
each figure below links to where it is measured, with its interval, its breakdown and its caveats.

## Headline

Dev split, S = Qwen3.5 4B and R = Qwen3.5 27B, under A3 (grammar, examples and up to 3 retries) unless named.

| Metric | S-A3 | R-A3 | Where |
|---|---|---|---|
| M1, accepted by the world (held-out agrees) | 0.55 [0.50, 0.59] | 0.95 [0.94, 0.97] | `stage1/acceptance.md` |
| M2, degenerate among M1 passes | 0.10 [0.06, 0.14] | 0.08 [0.06, 0.11] | `stage1/degeneracy_and_material.md` |
| M4, material fit | 0.99–1.00, every cell | | `stage1/degeneracy_and_material.md` |
| M3, placed over authored volume at 0.1 m, M1 passes (scene, half-cell offset) | 0.90, 0.76 | 0.84, 0.84 | `stage1/world_side.md` |
| M5, fire on air at turn 0 | 0.03 | 0.17 | `stage1/world_side.md` |
| M6, "yes" among labelled paired specs, plain prompts | 0.11 [0.03, 0.21] | 0.19 [0.09, 0.29] | `stage1/labels.md` |
| §6, good-spec rate (L, H) against P = 0.8 | 0.058 [0.008, 0.125] | 0.167 [0.083, 0.267] | "§6, decided" below |
| M7, distinct specs per prompt, of 8 | 4.6 | 7.3 | `stage1/diversity_closest_fit_cost.md` |
| M8, impossible prompts accepted | 0.70 [0.58, 0.80] | 0.85 [0.76, 0.92] | `stage1/diversity_closest_fit_cost.md` |
| M8, closest fit labelled yes | 0.25 [0.00, 0.55] | not drawn | `stage1/diversity_closest_fit_cost.md` |
| M9, tokens and seconds per good spec | 84,379 and 258 s | 12,754 and 278 s | `stage1/diversity_closest_fit_cost.md` |

What ran, the labelling instrument's departure from §5, and the commands and digests that reproduce every file in
`scores/` are in `stage1/method.md`.

## §6, decided

§6 decides on the paired set: 30 prompts × 4 samples × S-A3 and R-A3, with §5's composite for a good spec.

| | Pass M1 | Not degenerate | Labelled yes, so good | Rate |
|---|---|---|---|---|
| S-A3 (L) | 67 of 120 | 63 | 7 | 0.058 [0.008, 0.125] |
| R-A3 (H) | 116 of 120 | 106 | 20 | 0.167 [0.083, 0.267] |

Δ = H − L is 0.108 [0.025, 0.200], paired over prompts. Neither L's nor H's lower bound is near P = 0.8 (both are under
0.09), so rules 1 and 2 fail and **rule 3, neither, holds: this data doesn't justify training, and the owner decides the
next step** (§6). Without `template` prompts (13 prompts, diagnostic only): L 0.10 [0.00, 0.23], H 0.23 [0.08, 0.40].
One R-A3 sample labelled yes is degenerate, so it isn't good.

**Which failure classes dominate** (§6 asks). Of S-A3's 113 samples that aren't good, 53 fail M1, 4 are degenerate and
56 are labelled partly (39) or no (17). Of R-A3's 100, 4 fail M1, 10 are degenerate and 86 are labelled partly (71) or
no (15). For S the world's checks and the owner's judgement fail about equally; **for R almost every miss is semantic:
the world accepts the object, and the owner judges it only partly the object asked for, or not at all.** The notes say
why case by case; they are not tallied here, because no category scheme was pre-registered.

The labels carry the owner's exposure to the slack analysis (header). That analysis said rule 2 needed nearly every R-A3
render labelled yes (`stage1/posthoc.md`, item 1: even all 106 give H's lower bound 0.808, against P = 0.8). The labels
gave 20 of 106, and H's lower bound is 0.083.

## Post-hoc (not pre-registered; decides nothing)

`stage1/posthoc.md` holds both analyses, computed from the run records before the labels:
1. **§6's bounds, and rule 2's slack.** With every paired sample labelled "yes", L is at most 0.525, so rule 1 could
   never hold; rule 2 held only if at most one of R-A3's 106 good-if-yes samples, rarely two, was not "yes".
2. **What S's `out_of_range` is.** All 487 of S-A3's final `out_of_range` replies have a box fault: zero extent on an
   axis, `max_cm` below `min_cm`, or both. That is consistent with writing a size where a corner belongs, and equally
   with a capability limit; no arm separates the two.

The owner's notes on the labels are tagged in `scores/posthoc_note_tags.json` (#90), likewise post-hoc.

## What this is, and isn't

- It is stage 1, complete: M1–M5 and M7–M9 on both splits, and M6, §6, M8's closest fit and M9 per good spec on the
  owner's dev labels, reproducible from the committed records on one machine (`stage1/method.md`).
- It doesn't choose the next step. Rule 3 left that to the owner, who chose stage 1b, structure and support (O97;
  `stage1b_brief.md`, `stage1b_plan.md`).
- It says nothing about §8's list: physical plausibility, combustion realism, hosted models, NPC use, or players.

## Rulings made while scoring

- **The labelling instrument** (owner, 2026-11-28; O98): the 3D page, not the sheet's SVGs (`stage1/method.md`).
- **E8's "labelled set"** (owner, 2026-11-29; O99): M9 per good spec counts every drawn paired and trend sample,
  failures included, and leaves M8 out (`stage1/diversity_closest_fit_cost.md`).
