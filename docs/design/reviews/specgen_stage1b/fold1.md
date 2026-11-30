# Stage 1b brief, fold 1: the author's account of round 1

The four round 1 reports in this directory were read against the brief at `e537564`. This is the author's account of
how each finding was folded into the brief. **Every status here is the author's proposal** (O25): the delta round's
reviewers read the tree and set each one. The owner ruled on 2026-11-29 that stage 1b follows `subcell_solids.md`'s
upcoming spec rules (O97). That ruling decided SF-2 and A4, and it reshaped §3 and §4.

## How fixes were checked

The author checked `subcell_solids.md` §3.2, §4.1, §4.2, §8.1 to §8.4 and §11.3, and D36 and D37, against this commit.
No code was run for this fold; the reviewers' runs (W4, W5, E1, E3, E4) are cited as theirs.

## Blockers

| Id | Fold | Proposed |
|---|---|---|
| A1, W1, E9 | §4 step 1: one site, the plan check, before conversion. `plan_ref` and `plan_rest` are spec faults that fail M1. Duplicate names and self-rest are covered; material sits on primitives only. | fixed |
| A2, W3, E6 | §6: every B arm, B0 included, comes from the same pack and is tuned together. Each pack holds three example forms. The A3 rerun is a separate drift reference. | fixed |
| A3, E1 | §4 step 3 also runs on `too_small`-only refusals. S1's denominator is every M1 pass, and each one is checked. | fixed |
| W2 | §4 "The loop": the pass rule, the end rule, one message with every fault, and the scored attempt (first pass, else last M1 pass, else last). | fixed |

## Should-fix

| Id | Fold | Proposed |
|---|---|---|
| SF-1 | §4 "Feedback": the findings live only in the generator's loop, never in a `RefusalCode`, `agent_text` or anything an NPC reads. "Adopt" means adopted into that loop. | fixed |
| SF-2, A4 | §4 step 3 implements `subcell_solids.md` §11.3's spec faults (`parts_overlap`, `parts_disconnected`, thickness) by citation, not restatement. `loose`, `unstable` and `role` are dropped. Stability is a diagnostic only. Wall-mounted objects are out of scope (§7, §10). | fixed |
| SF-3, A12, E8, N-3 | O97 records the rulings and cites O58. C2 appears in §6 and §8: it can't meet rule 1, and its outputs never become examples or training data. | fixed |
| A5 | §4: the scored attempt. | fixed |
| A6 | §4: every fault in an attempt is fed back, and S2 counts each one. | fixed |
| A7 | Contact is `subcell_solids.md`'s, per part as that document defines it. | fixed |
| A8 | §7: the instrument is frozen at pre-registration and is not part of the pack. The `function` list is fixed at pre-registration, and the pack carries it. | fixed |
| A9, W7 | §3: a part has no material. Densities come from stage 1's table (§4 diagnostics). | fixed |
| A10, E7, A17 | §8: each hypothesis is read on its own adjacent pair, H3 is read on M1 overall, and the intervals are Bonferroni-adjusted. | fixed |
| A11 | §10: r1 isn't yet an assembler format, and decomposition's own brief adds frames and attachment points. | fixed |
| A13, E2, W12 | Header: the labelled numbers are cited as landing with `phase6/specgen-labels`. Code lives in `spikes/specgen1b/`, and stage 1's code is untouched (§3, §11). The test prompts carry stage 1's fields plus `family` (§7). | fixed |
| A16 | §3: the reply format is named r1, not "schema v1". | fixed |
| E3 | §1 uses E3's numbers. The diagnostics count components ignoring the floor. | fixed |
| E4 | §1: 13 to 20 of the 86 passed only as `too_small`. | fixed |
| E5 | §1 no longer asserts a cause. | fixed |
| E10, W5 | §3: conversion refuses a far corner beyond 300 cm as `out_of_range`. | fixed |
| E11 | §8: the target is the owner's (§9 item 6), and ρ is measured at pre-registration. | fixed |
| W4 | §3: a stage 1b conversion strips the r1 fields. Stage 1's `convert` is unchanged. | fixed |
| W6 | §3: parts are referred to by index, so the grammar bounds every reference, and `plan_ref` covers what the grammar can't. | fixed |
| W8 | B0 has no plan, so step 1 doesn't apply to it. Step 3 applies to every arm. | fixed |
| W9, W10, W11 | §7: `pack.yaml` is versioned, a sample's key includes the pack hash, and the record and label files carry versions. §1 lists all ten themes. | fixed |
| Bio-faithful N-1 | §11 routes a positive H1 result to O57's deferred question. | fixed |

## NITs and the rest

| Id | Fold | Proposed |
|---|---|---|
| E12 | §1 lists ten themes. | fixed |
| E13 | §1 no longer cites r050's line. | fixed |
| E14, W15 | §4: a fixed sentence per code is now contract. Stage 1 had one template; the template's text is a build-step test. | fixed |
| E15, A14 | The "only law" sentence is removed. | fixed |
| E16 | §7: the cost line is in place, and an iteration of four arms costs about 44 h on R. | fixed |
| E17 | §7: 38 of the 150 prompts have labels. | fixed |
| E18, A15 | `upside_down` is removed. | fixed |
| E19 | "Stage 1's B0" now reads A3. | fixed |
| W13 | §6: C2's schema handling and its header fields. | fixed |
| W14 | §3: key order is contract, and the grammar's order is checked at the build step. | fixed |
| W16 | Arm names are hard-coded in stage 1's code. This is a mechanism, so it goes to the build checklist. | deferred (build step) |
| Bio-faithful N-2 | §10: decomposition's brief says whose budget its calls spend. | fixed |

Any finding not listed here is meant to be covered by a row above. A reviewer who finds one missing marks it `open`.
