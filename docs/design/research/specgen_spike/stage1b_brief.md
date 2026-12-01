# Spec generator spike, stage 1b: structure and support (brief, 2026-11-29; reviewed)

Stage 1 (`plan.md`) ended in §6's rule 3: R-A3 0.167 [0.083, 0.267], S-A3 0.058 [0.008, 0.125], against P = 0.8
(`results.md`, "§6, decided"). The owner chose structure and support, run as
iterated prompt engineering (O97). This brief holds stage 1b's contract. No `src/` change; spike code, throwaway.

## 1. What stage 1 showed

- **R's misses are semantic.** Of R-A3's 100 paired samples that aren't good, 86 pass M1 (13 to 20 only as
  `too_small`, E4) but are labelled partly or no.
- **The owner's notes, tallied post hoc.** One reader tagged the 156 notes after all labels were in
  (`scores/posthoc_note_tags.json`). No scheme was pre-registered, so the counts steer and decide nothing: wrong
  structure or orientation 48, a hollow or opening 34, proportions 28, a named part missing 27, floating or detached
  20, a part buried in another 18, the wrong shape for a part 15, rotation or a curve 8, the viewer 7, beyond the
  prompt 3. Only hollows (D34) and rotation or curves (new world types) lie outside today's primitives.
- **The instruction alone doesn't hold support.** `arms.yaml` says "Every part must touch another part or the floor",
  yet M2(c) flags 0.04 to 0.09 of M1 passes. Of the 20 notes tagged floating, M2(c) flags 5. Area contact would catch
  5 more of the 15 it misses; some of the rest are detached parts that each stand on the floor (E3).
- **S's `out_of_range` replies all hold a box fault** the `min_cm`, `max_cm` encoding allows: 487 of 487 on dev
  (`results.md`, Post-hoc). Whether the encoding causes them, no stage 1 arm separates.
- **The upcoming rules refuse most of stage 1's output.** Applied to every dev M1 pass (delta 1, D6; cylinders
  approximated), `parts_overlap` or `parts_disconnected` holds for 63% of R-A3's, 51% of S-A3's and 63% of R-A2's;
  overlap alone for 57%, 48% and 56%. Stage 1's instructions invited overlap ("may touch or overlap").
- **The labels judged exact shapes,** so thin walls the 0.1 m grid loses were judged present.

## 2. Question

Does naming parts and supports before geometry, checked against the world's upcoming spec rules with feedback,
raise the good-spec rate? Three hypotheses, read on adjacent arms (§6): **H1**, plan first; **H2**, the retry loop on
step 5's spec faults (§4); **H3**, a corner-plus-size box, removing box faults by construction.

## 3. The reply format, r1

Stage 1's reply is r0 (`arms.yaml`). r1 is this stage's, named so it can't be read as the world's spec v1 (D36 (4)).
B0 replies in r0 under stage 1b's loop; the A3 rerun is stage 1's protocol exactly (§6).

```
{ "format": "r1", "intent": str (≤ 300), "name": snake_case (as r0),
  "parts": [ { "name": snake_case (≤ 24), "function": enum, "rests_on": [ plan index | "floor" ] (1 to 4) } ] (1 to 16),
  "primitives": [ { "part": plan index, ...r0 cylinder fields }
                | { "part": plan index, "kind": "box", "material": enum,
                    H3: "at_cm": [x,y,z] 0..300, "size_cm": [dx,dy,dz] 1..300; else r0's "min_cm", "max_cm" } ] (1 to 32) }
```

- **Key order is contract:** `format`, `intent`, `name`, `parts`, `primitives`, so the plan is written before the
  geometry (the grammar's emission order is checked at the build step).
- **Two index spaces, both 0-based, both written by the generator:** a **plan index** is a position in `parts`; a
  **primitive index** is a position in `primitives`, which is also the part index of the converted spec that step 5
  judges (`subcell_solids.md` §11.2: there each primitive is a part). The grammar's integer ranges bound both, and
  feedback never echoes model text. Names are for the model and the labeller only.
- **`"floor"`** in `rests_on` means the spec's base as `subcell_solids.md` §8.4 defines it; the instructions keep
  stage 1's convention that the object's minimum corner is at its origin.
- **`function`** is a closed list fixed at pre-registration from the prompt families (seat, back, leg, top, shelf,
  panel, door, handle, rail, post, base, frame, rung, drawer, hook, other), held by the instrument, not the pack. It is
  not the world's `role` (`subcell_solids.md` §3.2). A part has no material; its primitives carry it.

## 4. The checks and the loop

Every attempt runs these steps in order, in a stage 1b module (`spikes/specgen1b/`; stage 1's `protocol.convert` is
unchanged and refuses r1 fields as `unknown_field`, W4). In steps 1 to 4 the first refusal ends the attempt's checks;
step 5 reports every fault it finds.

1. **Read:** truncation, then the parse, as stage 1's protocol.
2. **Convert** (all B arms, O103): `at + size` becomes `min_cm`, `max_cm` exactly (whole centimetres, before stage
   1's `v / 100`); any primitive reaching beyond 300 cm on an axis, a cylinder's centre plus its radius included, is
   `out_of_range` (the grammar can't bound a sum; W5, delta 1 D11; `domain`, `plan_form`: O105); `format`, `parts` and
   each `part` are stripped, leaving an r0 spec.
3. **Plan** (r1), on the converted geometry: `plan_ref` (a plan index out of range, a duplicate part name, a part
   resting on itself, a part with no primitive) and `plan_rest` (a `rests_on` entry that no primitive of the part
   touches, with contact as step 5 judges it).
4. **The world, as stage 1:** the scorer's bounds check, then `place`.
5. **The upcoming spec rules,** on authored geometry, run on every attempt that passed steps 1 to 3 and that step 4
   accepted or refused only `too_small` (round 1, A3, E1): `parts_overlap` (§4.2) and `parts_disconnected` (§8.4),
   the spec faults that `subcell_solids.md` §11.3 owns and that read only the spec, with contact, the base, the
   tolerances and §2.1's micrometre rule as that document defines them. The
   pre-registration names the `subcell_solids.md` commit the module follows and every value it copies, and each run
   header carries them (delta 1, D4). Every arm, B0 included, meets step 5.

An attempt refused in steps 1 to 4 fails M1. Step 5 decides no M1 verdict; it decides §5's composite C1.

**Diagnostics, never fed back:** connected components ignoring the floor (E3), and whether the centre of mass (stage
1's densities) lies over the base's footprint, a preview of the world's stability (`subcell_solids.md` §8.3).

**Feedback.** Every message is built from a fixed sentence per code (per cause: O103, O105) and the indices the code
concerns; no name (step 4's engine-written `code (field)` excepted), no model text, no world outcome
(`subcell_solids.md` §11.3's classes: `too_small`, `outside_extent`).
- **Spec faults of steps 2 and 4** (stage 1's codes other than those two) are fed back in every arm as its code and
  sentence, as A3 feeds them. A step 4 world outcome gets one fixed sentence that names no code.
- **Plan faults (step 3)** are fed back in every r1 arm, with the plan index: they are part of H1's mechanism, so B1
  and B2 differ only in step 5 (delta 1, D1, D6).
- **Step 5 faults** are fed back only in H2 arms, with the primitive index and the plan index of its part.
- The findings live only in the generator's loop: never a `RefusalCode`, `agent_text` or anything an NPC reads
  (round 1, SF-1). "Adopt" in §8 means into that loop.

**The loop.** At most 3 retries, as A3. An attempt **passes** when it passes M1 and, in H2 arms, has no step 5 fault.
The loop ends at a pass, a truncated reply, or the third retry. Every fault of an attempt is fed back, in step order,
in one message. **The scored attempt** is the first that passes; else the last that passed M1; else the last, so
feedback never lowers M1 (W2). H2 is therefore "the retry loop on step 5 faults, with their feedback", which includes
the extra attempts it buys (D6); the report shows how many it used.

## 5. Metrics

Stage 1's metrics apply to the scored attempt. M1 stays v0's acceptance, not a rate a deployed loop reaches; after
the S steps `place` refuses step 5's faults itself (delta 1, D9). Added, all automatic, per arm:
- **S1, rules pass:** the fraction of M1 passes with no step 5 fault (`too_small` refusals included).
- **S2, fault mix:** counts per code at the scored attempt, steps 2 to 5.
- **S3, the diagnostics** of §4.

**Two composites, reported for every arm and the A3 rerun wherever the draw supports them** (delta 1, D5; O105): **C0**,
stage 1's (M1, no M2 flag, labelled yes); **C1**, stage 1b's (C0 and no step 5 fault). §8's rule reads C1 and what
passes it under the upcoming rules (O97); stage 1's 0.167 and 0.058 are C0 values and sit beside C0 only. Drift is read
on C0 and on replies (O106).

## 6. Arms

| Arm | Plan first, with plan feedback (H1) | Step 5 feedback (H2) | Corner-plus-size (H3) | Reply |
|---|---|---|---|---|
| B0 | no | no | no | r0 |
| B1 | yes | no | no | r1, r0 boxes |
| B2 | yes | yes | no | r1, r0 boxes |
| B3 | yes | yes | yes | r1, H3 boxes |
| C2 | as B2, on a hosted frontier model | | | r1 |

- **Every arm, B0 included, comes from the same pack** (§7), so tuning can't be credited to H1 (round 1, A2, W3,
  E6). The arms share one instruction text; each hypothesis adds a declared delta (the plan section and its feedback
  for H1, step 5's sentences for H2, the box form for H3). Every arm's instructions say parts "may touch", never
  overlap (`subcell_solids.md` §12's spike row, which binds stage 1b, O97). The three example forms (r0; r1 with r0
  boxes; r1 with H3 boxes) encode the same four objects, outside the test families. An iteration's objective is the
  mean over the four B arms (delta 1, D7).
- **Stage 1's A3 is rerun once,** with stage 1's `arms.yaml` and protocol exactly, on the tuning slice and on the
  test set, as the drift reference, read on C0. Its samples' key carries `stage1-a3` in place of a pack hash.
- **C2,** the ceiling diagnostic (O97), runs B2's pack once on the test set, under the provider's schema-constrained
  output if it takes r1's schema, else parsed as A0; its header names the provider, model and date. It can't meet
  rule 1 (O58), and its outputs never become examples, prompts or training data.
- Each B arm runs on R and S, with A3's decoding and retry budget.

## 7. Prompts and iteration

- **Tuning pool:** stage 1's 150 dev prompts.
- **Test set:** new prompts, written and dealt **by family** (a new `family` field) before the first iteration, with
  every field stage 1's metrics read, hashed at pre-registration, run only at the final test. Nothing that hangs from
  a wall or ceiling: the scene's only anchor is the floor.
- **The pack** is a versioned file, `pack.yaml` (`version: 1`): the common instructions, each hypothesis's delta, the
  examples, the schemas (sentences frozen apart, O103); never edited, its SHA-256 in each run header and sample. **The
  instrument is fixed:** the checks, tolerances, `function` list and scorer are frozen at pre-registration (A8).
- **Records:** a sample's key is (pack hash or `stage1-a3`, model, arm, prompt, seed), and a label's is (label set,
  item id), so runs and labels from different iterations never collide (W10). Run files, label sheets, keys and label
  files carry `version` fields.
- **An iteration** runs the four B arms on a tuning slice sized at pre-registration from cost (plan §4), and reports
  every automatic metric.
- **Labels, every second iteration:** 40 blind renders from the slice, mixing the B arms and the A3 rerun, each with optional
  `failures` ticked from §1's ten themes, fixed at pre-registration (O97).
- **Stop:** when the owner calls it or after a pack count fixed at pre-registration. The last pack is frozen and the
  test set runs once.

## 8. The final test and its rule

- **Run:** the test set; B0 to B3 on R and S with the frozen pack; the A3 rerun; C2.
- **Labels:** one blind set mixing every arm and model, A3 rerun included, with stage 1's rubric (exact shape).
- **Intervals** in the rule are family-wise 95%, Bonferroni-adjusted over the comparisons each rule makes per
  model (four arms for rule 1, three pairs for rule 2).
- **The rule, per model, checked in order:** (1) any B arm whose **precision**, yes among its C1 candidates, has an
  exact lower bound reaching `P_q`, and whose **cost**, model calls per C1 candidate, has an upper bound within `C_max`
  (`instrument.yaml`; O106), becomes the Phase 6 caller candidate; (2) each hypothesis is read on its pair, H1 on B1 −
  B0, H2 on B2 − B1, H3 on B3 − B2 (H3 on M1 overall, since a primitive past 300 cm is now `out_of_range`): a mechanism
  whose paired Δ excludes zero, with the later arm higher, is adopted into the generator's loop, and the owner decides
  whether decomposition (§10), stage 2 or a world spec change comes next; (3) otherwise the structure line isn't the
  bottleneck, and the report says what the notes point to.
- **Step 5 verdicts are conditional** on the named `subcell_solids.md` revision. When the S steps land, the report
  rescores M1, S1 and C1 under `src/`; H2's Δ can't be rescored and stays conditional on that revision (D4).
- **Power:** the target half-width of each Δ's interval is the owner's to set at pre-registration; the test set's
  size follows from it and stage 1's within-prompt correlation, measured on the paired labels at pre-registration.

## 9. Owner decisions

Ruled (O97): item 1, new prompts dealt by family; item 2, the ceiling arm, a diagnostic only; the upcoming spec rules
over v0's; feedback by index, which closes item 4; item 3, 40 labels every second iteration; item 5, failure checkboxes; item 6, a power target of ±0.10 on each Δ.

## 10. Out of scope, and the next step

Rotation, curves and subtraction (new world types); hollows (D34); fine-tuning (stage 2); the world's support and
stability (`subcell_solids.md` §8, D32, D33); wall-mounted objects.

**The named next step: decomposition with assembly (O97).** A first call writes the parts and their relations, one
call per part writes its primitives in a local frame, and a spike-side assembler places them. Its own brief adds
what r1 lacks (frames, attachment points) as a new reply format, says whose budget its calls spend, and waits for
stage 1b's result.

## 11. Next

A positive H1 is also evidence for O57's question deferred to Phase 6 (should `ImaginationDesigner` emit part
structure?); its report routes it there. The paper rounds are closed (owner, 2026-11-29, under the stop rule):
mechanism findings are on the build checklist (`docs/plans/checklists.md`, "Spec generator stage 1b"). Next: the
power target, then a pre-registered plan with frozen files, whose base carries stage 1's labelled results (D11), and
its code review. Stage 1b's code lives in `spikes/specgen1b/` and imports stage 1's read-only.
