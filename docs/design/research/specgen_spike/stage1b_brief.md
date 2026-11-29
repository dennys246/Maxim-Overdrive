# Spec generator spike, stage 1b: structure and support (brief, 2026-11-29; round 1 folded)

Stage 1 (`plan.md`) ended in §6's rule 3: neither model comes near P = 0.8, and the owner decides the next step. The
labelled decision lands with `phase6/specgen-labels` (`results.md`, "§6, decided", not yet on main): R-A3 0.167
[0.083, 0.267], S-A3 0.058 [0.008, 0.125]. The owner chose structure and support, run as iterated prompt engineering
(O97). This brief holds stage 1b's contract: its question, the reply format, the checks, the loop, the iteration
protocol and the final test. Mechanisms go to the build checklist. No `src/` change; spike code, throwaway.

## 1. What stage 1 showed

- **R's misses are semantic.** Of R-A3's 100 paired samples that aren't good, 4 fail M1, 10 are degenerate and 86
  pass M1 but are labelled partly or no; 13 to 20 of those 86 passed only as `too_small` refusals (round 1, E4).
- **The owner's notes, tallied post hoc.** One reader tagged the 156 notes after all 218 labels were in
  (`scores/posthoc_note_tags.json`). No scheme was pre-registered, so the counts steer and decide nothing: wrong
  structure or orientation 48, a hollow or opening 34, proportions 28, a named part missing 27, floating or detached
  20, a part buried in another 18, the wrong shape for a part 15, rotation or a curve 8, the viewer 7, beyond the
  prompt 3. Hollows need D34's sub-cell solids; rotation and curves need new world types. The rest the current
  primitives can express.
- **The instruction alone doesn't hold support.** `arms.yaml` says "Every part must touch another part or the floor",
  yet M2(c) flags 0.04 to 0.09 of M1 passes. Of the 20 notes tagged floating, M2(c) flags 5. Area contact would catch
  5 more of the 15 it misses; most of the rest are detached parts that each stand on the floor (E3).
- **S's `out_of_range` replies all hold a box fault** the `min_cm`, `max_cm` encoding allows: 487 of 487 on dev
  (`results.md`, Post-hoc). Whether the encoding causes them, no stage 1 arm separates.
- **The labels judged exact shapes,** as the labelling page asked. Thin walls the 0.1 m grid loses were judged
  present, so the labels are generous where D34 bites.

## 2. Question

Does a reply that names its parts and what each rests on, checked against the world's upcoming spec rules and fed
back, raise the good-spec rate? Three hypotheses, read on adjacent arms (§6):
- **H1, plan first:** naming parts and supports before geometry improves structure.
- **H2, structure feedback:** feeding back the check's spec faults fixes what H1 doesn't.
- **H3, encoding:** a corner-plus-size box removes the box faults by construction.

## 3. The reply format, r1

Stage 1's reply is r0 (`arms.yaml`). r1 is this stage's, named so it can't be read as the world's spec v1 (D36 (4)).
Every reply carries `"format": "r0"` or `"r1"`.

```
{ "format": "r1", "intent": str (≤ 300), "name": snake_case (as r0),
  "parts": [ { "name": snake_case (≤ 24), "function": enum, "rests_on": [ part index | "floor" ] (1 to 4) } ] (1 to 16),
  "primitives": [ { "part": part index, ...r0 cylinder fields }
                | { "part": part index, "kind": "box", ...H3: "at_cm": [x,y,z] 0..300, "size_cm": [dx,dy,dz] 1..300,
                    or r0's "min_cm", "max_cm", "material": enum } ] (1 to 32) }
```

- **Key order is contract:** `format`, `intent`, `name`, `parts`, `primitives`, so the plan is written before the
  geometry (the grammar emits properties in schema order, checked at the build step).
- **Parts are referred to by index,** never by name, so the grammar's integer ranges bound every reference and
  feedback never echoes model text (§4). Names are for the model and the labeller only.
- **`function`** is a closed list fixed at pre-registration from the prompt families (seat, back, leg, top, shelf,
  panel, door, handle, rail, post, base, frame, rung, drawer, hook, other). It is not the world's `role`
  (`subcell_solids.md` §3.2) and nothing in the world reads it. A part has no material; its primitives carry it.
- **Conversion** (a stage 1b module, `spikes/specgen1b/`): checks the plan (§4, step 1), maps `at + size` to
  `min_cm`, `max_cm` exactly (whole centimetres, before stage 1's `v / 100`), refuses a far corner beyond 300 cm as
  `out_of_range` (the grammar can't bound a sum; round 1, W5), strips `format`, `parts` and each `part`, and hands
  `place` an r0 spec. Stage 1's `protocol.convert` is unchanged; it refuses r1 fields as `unknown_field` (W4).

## 4. The checks and the loop

Every attempt runs these steps in order. The first refusal ends the attempt's checks.

1. **Plan** (r1 only), before conversion: `plan_ref` (an index out of range, a duplicate part name, a part resting on
   itself, a part with no primitive) and `plan_rest` (a `rests_on` entry with no contact, as step 3 defines it). Both
   are spec faults of the reply. An attempt refused here fails M1.
2. **Stage 1's order:** truncation, the scorer's bounds check, `place` (`arms.yaml`, `a3_conversation`).
3. **The upcoming spec rules,** on authored geometry in metres, also when `place` refused only `too_small` (round 1,
   A3, E1): stage 1b implements, spike-side and ahead of `src/`, the spec faults that `subcell_solids.md` §11.3 owns
   and that read only the spec: `parts_overlap` (§4.2) and `parts_disconnected` (§8.4), with contact, the base and
   the tolerances as §4.1, §4.2 and §8.4 define them, and `out_of_range`'s thickness clause (D37 (1)). This brief
   restates none of their laws; when the S steps land, `src/` replaces this module and the report says which judged.
   r0 arms get step 3 too, so every arm meets the same rules.

**Diagnostics, never fed back and never part of M1:** the count of connected components ignoring the floor (catches
detached parts that each stand, E3), and whether the centre of mass, from authored volume and stage 1's densities,
lies over the base's footprint. Stability itself is the world's, after acceptance (§8.3); this is a preview only.

**Feedback.** A spec fault from steps 1 and 3 is fed back in H2 arms as its code, a fixed sentence per code and the
part's index (D36 (3)); never a name or any model text, and never a world outcome (`too_small`, `outside_extent`).
Faults from step 2 are fed back as in stage 1's A3. The findings live only in the generator's loop: never a
`RefusalCode`, `agent_text` or anything an NPC reads (round 1, SF-1). "Adopt" in §8 means into that loop.

**The loop.** At most 3 retries, as A3. An attempt **passes** when it passes M1 and, in H2 arms, has no step 1 or
step 3 fault. The loop ends at a pass, a truncated reply, or the third retry. In arms without H2, a step 3 fault ends
nothing and is only recorded. Each fault in an attempt is fed back, in check order, in one message. **The scored
attempt** is the first that passes; else the last that passed M1; else the last. So feedback never lowers M1 (W2).

## 5. Metrics

Stage 1's metrics apply unchanged to the scored attempt. Added, all automatic, per arm:
- **S1, rules pass:** the fraction of M1 passes with no step 3 fault (every M1 pass is checked, `too_small` included).
- **S2, fault mix:** counts per code at the scored attempt, steps 1 and 3.
- **S3, the diagnostics** of §4.

The primary outcome is stage 1's good spec. A spec with a step 3 fault is not good in this stage: its composite is
M1, no M2 flag, no step 3 fault, labelled yes. S1 is reported apart.

## 6. Arms

| Arm | Plan first (H1) | Feedback of steps 1 and 3 (H2) | Corner-plus-size (H3) | Reply |
|---|---|---|---|---|
| B0 | no | no | no | r0 |
| B1 | yes | no | no | r1, r0 boxes |
| B2 | yes | yes | no | r1, r0 boxes |
| B3 | yes | yes | yes | r1, H3 boxes |
| C2 | as B2, on a hosted frontier model | | | r1 |

- **Every arm, B0 included, comes from the same pack** (§7): each iteration revises all four B arms' instructions
  and examples together, so tuning can't be credited to H1 (round 1, A2, W3, E6). Each pack holds three example
  forms (r0; r1 with r0 boxes; r1 with H3 boxes), four examples each, outside the test families.
- **Stage 1's A3 is rerun once,** unchanged, on the tuning slice and on the test set, as the drift reference.
- **C2** is the ceiling diagnostic (O97): it runs B2's pack once on the test set, never during tuning, under the
  provider's schema-constrained output where it accepts r1's schema, else parsed as A0; its run header names the
  provider, model and date. It can't meet
  rule 1 (O58), and its outputs never become examples, prompts or training data.
- Each B arm runs on R and S, with A3's decoding and retry budget.

## 7. Prompts and iteration

- **Tuning pool:** stage 1's 150 dev prompts (38 have owner labels).
- **Test set:** new prompts, written and dealt **by family** (a new `family` field) before the first iteration, with
  every field stage 1's metrics read (`stratum`, `expect`, `single_ok`, `hard`, `breaks`, `template`), committed with
  a hash at pre-registration, run only at the final test. Prompts that need a wall or ceiling to hang from are left
  out, since the scene's only anchor is the floor.
- **The pack** is a versioned file, `pack.yaml` (`version: 1`): instructions, examples, schemas, the `function`
  list and the feedback sentences for all arms. Each pack is a new file, never edited; its SHA-256 is in each run's
  header and each sample. **The instrument is fixed:** the checks, their tolerances and the scorer are frozen at
  pre-registration and are not in the pack (A8).
- **Records:** a sample's key is (pack hash, model, arm, prompt, seed), so runs and labels from different iterations
  never collide (W10). Run files, label sheets, keys and label files carry `version` fields.
- **An iteration** runs the four B arms on a tuning slice whose size the pre-registration sets from cost: at R's
  66 s a sample, the whole pool at 4 seeds takes 11 h per arm, so about 44 h for four. It reports every automatic
  metric.
- **Labels per iteration:** a small blind set from the slice, mixing the B arms and the A3 rerun. 40 renders per
  iteration (O97). Each label may carry `failures`, a list from a fixed vocabulary (§1's ten themes, fixed at
  pre-registration), ticked on the labelling page beside the label (O97).
- **Stop:** when the owner calls it or after a pack count fixed at pre-registration. The last pack is frozen and the
  test set runs once.

## 8. The final test and its rule

- **Run:** the test set; B0 to B3 on R and S with the frozen pack; the A3 rerun; C2.
- **Labels:** one blind set mixing every arm and model, with stage 1's rubric (exact shape, as before; D34's losses
  stay a separate measurement), with the same per-iteration mix's A3 samples to read drift.
- **Intervals** in the rule are family-wise 95%, Bonferroni-adjusted over the comparisons each rule makes per
  model (four lower bounds for rule 1, three pairs for rule 2).
- **The rule, per model, checked in order:** (1) any B arm whose good-spec rate's lower bound reaches P becomes the
  Phase 6 caller candidate; (2) each hypothesis is read on its pair, H1 on B1 − B0, H2 on B2 − B1, H3 on B3 − B2
  (H3 on M1 overall, since a corner past 300 cm is now `out_of_range`): a mechanism whose paired Δ excludes zero, with
  the later arm higher, is adopted into the generator's loop, and the owner decides whether decomposition (§10),
  stage 2 or a world spec change comes next; (3) otherwise the structure line isn't the bottleneck, and the report
  says what the notes point to.
- **Power:** the target half-width of each Δ's interval is the owner's to set at pre-registration; the test set's
  size follows from it and stage 1's within-prompt correlation, measured on the paired labels at pre-registration.

## 9. Owner decisions

Ruled (O97): item 1, new prompts dealt by family; item 2, the ceiling arm, a diagnostic only; the upcoming spec rules
over v0's; feedback by part index, which closes item 4; item 3, 40 labels per iteration; item 5, failure checkboxes. Open:
6. **The power target** (§8).

## 10. Out of scope, and the next step

Rotation, wedges, curves and subtraction (new world types); hollows and thin walls (D34); fine-tuning (stage 2); the
world's support and stability (`subcell_solids.md` §8, D32, D33); wall-mounted objects.

**The named next step: decomposition with assembly (O97).** A first call writes the parts and their relations, one
call per part writes its primitives in its own local frame, and a deterministic spike-side assembler places them.
r1's `parts` list doesn't yet carry what an assembler needs (frames, attachment points); decomposition's own brief
adds them as a new reply format, and says whose budget its several calls per object spend on the shipped path. It
waits for stage 1b's result: if H1 helps, r1's plan is its first call's starting point.

## 11. Next

A positive H1 is also evidence for O57's question deferred to Phase 6 (should `ImaginationDesigner` emit part
structure?); its report routes it there. A delta round on this fold (Wire integrity reads every section using a changed contract), then the open rulings, then
a pre-registered plan with frozen files. Stage 1b's code lives in `spikes/specgen1b/`, importing stage 1's modules
read-only, so stage 1's reproduce commands don't change.
