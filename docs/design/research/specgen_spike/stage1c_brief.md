# Spec generator spike, stage 1c: think, list, look (brief, 2026-12-11; round 1 folded)

Stage 1b ended with no local caller candidate: R's best arm, B3, made a good object on 0.34 of test prompts, with
precision 0.58 against `P_q` = 0.8, and a hosted model (C2) reached 0.89 (`stage1b_results.md`). The owner chose a
sequence of small tests with one question each, ending in decomposition (O154), and ruled on round 1 (O156). This
brief holds stage 1c's contract; the judge's validation has its own (`stage1c_j0.md`). There is no `src/` change:
the code is spike code. Round 1's findings are in `docs/design/reviews/specgen_stage1c/`.

## 1. What stage 1b showed

- **No local arm is good enough.** On R, plan-first (H1) and the step 5 retry loop (H2) each moved C1 by about
  +0.07, with intervals reaching zero; stage 1b's rule adopted nothing on R. Corner-plus-size (H3) was adopted on S.
- **The arms cleaned faults, not objects** (post hoc). On R, C1 candidates rose from 0.27 to 0.60 while C0, the
  owner's judgement without the step 5 condition, stayed between 0.41 and 0.46.
- **Most remaining misses are semantic.** `spikes/specgen1b_diag/` covers 60 of R's partly and no items, with notes
  on 48. Of those, 35 are semantic (a missing part such as a clock face, an object that reads as another, a wrong
  axis or shape; an item may carry several), 14 are placement, falling from 6 under B0 to 1 under B3, and 4 need
  world types.
- **The local models stop early.** No local attempt reached 4,096 tokens; B3's median reply is about 350 tokens,
  with thinking off. C2's median is about 1,830, its thinking included.
- **The world doesn't hold thin parts yet.** Cell-centre voxelization at 0.1 m leaves 36–78% of the primitives of a
  cell's M1 passes without a cell (`spikes/specgen1b_diag/voxel_survival.json`). Stage 1c judges specs, as stage 1b
  did, and never shows the model this (O156, D36 (3)). `subcell_solids.md` step S1 removes the cell-centre rule; the
  roadmap gives it no step or trigger yet (§10).

## 2. Questions

Each test asks one question on R against one baseline, and is decided alone by §7's rule. A test that adopts its
mechanism makes it part of the next test's baseline. T1's baseline is B3 (pack 4: r1 with H3 boxes and both
feedback loops), the owner's choice over stage 1b's rule 3 (O156).

- **T1, thinking.** Does R with thinking on raise C1 over the same arm with thinking off?
- **T2, a parts list.** Does R raise C1 when a first call lists the object's parts (§4) and the geometry call works
  from that list, checked against it? T2 tests the call and its check together.
- **T3, look and revise.** Does a loop that shows R a text view of its object (§5), and asks for a revised object
  or "done", raise C1 over the same pipeline without the loop? Its view and round are stated for both outcomes of
  T2.
- **T4, decomposition with assembly.** Does writing each part in its own frame, placed by an assembler, raise C1?
  T4 runs only if placement is the main reason for at least a quarter of the owner's not-yes labels in the last
  test (§7). This is the owner's trigger to run a test, not an outcome bar. T4's contract is its own document, with
  its own design review.

## 3. What stays from stage 1b

- **The checks.** Stage 1b's steps 1 to 5, their verdicts and its metrics M1, S1, C1 candidates and C1 are used
  read-only and unchanged. Stage 1c's new checks decide no M1 and no C1 verdict; they act only in the loop.
- **The decoding.** Temperature 0.7 with every other sampler off; retry seeds `100 * attempt + seed`.
- **The world's limits** are `imagination.Budget`'s. Larger objects built from several imagined objects are left
  out (O154).
- **The fences.** The generator is the world's writer, not the agent's imagination (O57). Stage 1b's feedback rule
  holds (`stage1b_brief.md` §4): fixed sentences per code, no world outcome, nothing that becomes a `RefusalCode`,
  `agent_text` or anything an NPC reads. Stage 1c's one exception: part names the model wrote, held to r1's
  part-name pattern, appear in feedback and in the view, inside the generator's loop only. Step 2 strips them before
  `place`.
- **The reference.** C2 runs each adopted pipeline once on its test set, as the ceiling, and decides nothing. Its
  outputs never become examples, prompts or training data (O58).

## 4. The parts list (T2)

**The call.** Before any geometry, one call returns, under a grammar from its schema:

```
{"format": "parts-1", "parts": [{"name": r1's part-name pattern, "source": "named" | "implied",
  "count": 1..8, "function": the instrument's function list, "on": 1..4 part names, or ["floor"]}]}
```

`named` means the prompt names the part or its exact feature; `implied` means the object's use requires it. `source`
is recorded, not enforced: only the labels show a part beyond the prompt.

**Its refusals,** each a code with a fixed feedback sentence: `parts_read` (truncated or unparsable), `parts_ref` (a
duplicate name, a name `floor`, an `on` naming no part or its own, or no chain to the floor), `parts_budget` (more
than 12 parts, or counts summing past 32; the grammar can't bound a sum). The call retries up to 3 times on stage
1b's loop rules. A sample whose list never passes makes no geometry call and fails M1, in every denominator.

**The geometry call** receives the list and writes `r1p`: r1 without `parts`. Code inserts the list as r1's plan
parts (each `on` resolved to indices), so the plan is stored once, and steps 1 to 5 run unchanged.

**The list check,** after step 5, on authored geometry: every listed part has at least `count` primitives, and each
`on` holds as step 3's `plan_rest` judges contact. A fault is fed back with the part's index and name, and an
attempt with one doesn't pass the loop; it decides no M1 or C1 verdict. It catches a listed part never built, not
a part the list forgot.

## 5. The text view (T3)

Code turns the current object into text (`view-1`). It is a pure function of the spec: parts in index order,
contacts in index-pair order, the lowest part index taking a shared grid cell, and no set or dict iteration order
reaching the text. It is tested for one output under two `PYTHONHASHSEED`s. It shows:
1. **Coverage:** each part (the list's under T2, else r1's plan parts), its primitives, and whether it is present.
2. **Contacts:** which parts touch, by step 5's contact rule; each gap between them up to 5 cm and each overlap,
   in centimetres; and each part's chain to the floor.
3. **Sizes:** the object's width, depth and height, and each part's, in centimetres.
4. **Three views:** top, front and side, as character grids at 10 cm, one letter per part, at most 30 × 30 each.

Every item reads the spec only. The view never states what the world holds (D36 (3)). T3's plan says whether item 4
enters the view or is measured alone first.

**The loop** runs only on a sample whose scored attempt passed M1; every other sample is scored as it stands.
**A round** is a fresh conversation built from state: the prompt, the list (under T2), the current object
re-serialized from its parsed spec without `name` or `intent`, its view, and at most five lines built by code from
fixed sentences, one per earlier round ("round 1's revision was kept"; "round 2's revision failed M1:
`out_of_range`"). It returns, under one grammar, a revised object or `{"format": "done-1"}`. A revision runs steps
1 to 5 and the list check, and replaces the current object only if it passes M1 and has no more step 5 and list
faults than the current object. **The scored object** is the current one when the loop ends: at `done`, at a reply
that fails to read, or after 3 rounds. So the loop never lowers M1 or C1 candidates.

## 6. Thinking, tokens and context

- **Thinking text** is kept apart from the reply (`reasoning_content`). It is recorded in full, never parsed, never
  fed back, and never shown on a label page or to a judge.
- **T1's dev slice checks first** that every thinking-on attempt has thinking (`reasoning_chars` > 0) and a reply
  that parses under the grammar. If the pinned build can't do both, T1 stops and reports.
- **The cap** is set on the dev slice, before the test: the 99th percentile of thinking-on output, rounded up to
  1,024. T1's plan records it.
- **The context** must hold the longest prompt plus the cap. Stage 1b's longest R prompt was 10,082 tokens, so a
  12,288 cap needs more than 16,384. The engine configuration is versioned (`engine-2`: its context and flags), and
  both T1 arms run under it. First, the new harness reruns a stage 1b dev B3 run at stage 1b's configuration, and
  its replies must be identical; a difference stops the build.
- **Every call reports** tokens in and out, the finish, any context overflow, and wall time. Every verdict reports,
  per arm, calls, tokens and wall time per C1 candidate. T1's thinking lengths go to OD-I12's row.

## 7. Prompts, sizing and the stop

**Prompts.** A test tunes on dev prompts by stage 1b's procedure (`instrument.yaml`: a 20-prompt slice, at most 10
packs, the slice drawn with seed `1000 + k`) unless its plan says otherwise before its dev work. It decides on its own sealed test set,
drawn by a separate session by stage 1b's procedure and spent at its decision. The set's hash is in the test's
frozen instrument, and the arms freeze before the set is unsealed.

**The rule** (O156). One paired Δ on C1 per test, paired by prompt, at one sample per prompt. A test adopts its
mechanism if the one-sided 95% lower bound on Δ is above zero. It is sized for 80% power at Δ_min = 0.10, using the
smallest per-prompt C1 correlation among stage 1b's adjacent R arm pairs, or the dev slice's, if lower. It has at
most two looks with O'Brien–Fleming bounds, and stops for futility when the one-sided 95% upper bound falls below
Δ_min. α is per test, and the family T1 to T4 is not controlled; a mechanism adopted in error enters every later
baseline, which the report says.

**The stage's exit,** on each adopted pipeline: precision against `P_q` = 0.8 and calls per C1 candidate against
`C_max` = 10, as stage 1b's §8 defined them, plus the latency it costs (no ceiling yet; O156).

**Labels.** Each test labels only C1 candidates, blind to arm, yes against not-yes. A not-yes carries one main
reason: missing part, another object, placement, proportions, world type or other. T4's trigger reads the owner's
labels only.

**Seeds.** A sample's base seed is `s`. Its calls take `s` (geometry), `10000 + s` (the parts list) and
`20000 + 1000·k + s` (round k), each plus `100 * attempt` on a retry, for `s` < 100. Pairing between arms is by
prompt only: one seed doesn't fix the sampling once thinking, a list or a round changes what precedes the answer.

**The evolution panel** (owner, 2026-12-11) shows how the pipeline changes and decides nothing. 10 dev prompts,
chosen once before T1, at least one per dev stratum except `impossible`, three of them chosen by the owner for a
part that stage 1b's objects lacked. Each prompt runs at seeds 0, 1 and 2: 30 samples per pipeline. B3 runs it, then
each test's arms and each adopted pipeline, on the same 30 keys. One page shows them prompt by prompt, side by
side in stage order. A test's arms enter the panel only after that test's labels close. Its prompts never enter a
slice or test set, and nothing on it is counted. C2 doesn't run it.

## 8. The judge

A model labels in place of the owner only after J0 passes (O154); `stage1c_j0.md` holds J0's contract. If J0
fails or doesn't run, the owner labels every test.

## 9. Files and determinism

Stage 1c's run records are `specgen1c-run` v1. A sample's key is (test, pipeline, prompt-set hash, prompt, seed),
where pipeline is the digest of the pack, model, arm, decoding and engine configuration. Every call is recorded
with its role (list, geometry, round k), attempt, seed and reply, and the scored object is named. Labels are
`specgen1c-labels` v1 (rater: owner or judge; value: yes or not-yes; main reason) and the panel is
`specgen1c-panel` v1. `parts-1`, `r1p`, `done-1` and `view-1` are versioned in the frozen instrument, with each
round's message digest in its record. Each test has a frozen instrument and run headers with provenance. Its scorer
runs twice under different `PYTHONHASHSEED`s and prints one digest, on the tree its runs recorded. Stage 1b's two
open items move to stage 1c's build if the owner agrees, since its harness replaces `serve.py`:
- `spikes/specgen1b/serve.py`'s exemption from B47's scan;
- five default-tier tests that run 9–34 s without the `slow` mark.

A mechanism that ships sits on the generator's side of `imagination.parse` and `judge`, adds no check inside the
gate, and reads the world's contact rule (`subcell_solids.md` §5.1, §8.4). A positive T2 is evidence for O57's
Phase 6 question (should the designer emit part structure?).

## 10. Owner decisions

- **Open: may the shipped game use a hosted caller?** A "yes" amends O58. With it,
  stage 1c is about cost and C2 is the bar; without it, a local model must reach the exit, with a curated catalogue
  as the fallback. The latency ceiling is set with this answer.
- **To set before J0:** J0's and C2's spend caps.
- **To rule:** whether stage 1b's two open items move to stage 1c's build (§9); and whether `subcell_solids.md`
  step S1 gets a roadmap step, or stage 1c tunes specs the world drops.

## 11. Out of scope

Rotation, curves and hollows (new world types); objects past the world's budget, or assemblies of several imagined
objects; fine-tuning (stage 2); the world holding thin parts (`subcell_solids.md` S1); NPC use.
