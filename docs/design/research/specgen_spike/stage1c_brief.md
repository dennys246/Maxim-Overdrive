# Spec generator spike, stage 1c: think, list, look (brief, 2026-12-11; reviewed: `reviews/specgen_stage1c/`)

Stage 1b ended with no local caller candidate: R's best arm, B3, made a good object on 0.34 of test prompts, with
precision 0.58 against `P_q` = 0.8, and a hosted model (C2) reached 0.89 (`stage1b_results.md`). The owner chose
small steps with one question each, ending in decomposition (O154), as R&D then one final test (O157), and ruled
on the review (O156). This
brief holds stage 1c's contract; the judge's has its own (`stage1c_j0.md`). There is no `src/` change.

## 1. What stage 1b showed

- **No local arm is good enough.** On R, H1 and H2 each moved C1 by about +0.07, intervals reaching zero; the rule
  adopted nothing on R (H3 on S). The arms cleaned faults, not objects: C1 candidates rose from 0.27 to 0.60, C0
  stayed at 0.41–0.46.
- **Most remaining misses are semantic.** Of 48 noted weak R items (`spikes/specgen1b_diag/`), 35 are
  semantic (a missing part, another object, a wrong axis or shape; an item may carry several), 14 placement (6
  under B0, 1 under B3), 4 world types.
- **The local models stop early.** No local attempt reached 4,096 tokens; B3's median reply is about 350 tokens
  (thinking off), C2's about 1,830 (thinking on).
- **The world doesn't hold thin parts yet.** Cell-centre voxelization at 0.1 m leaves 36–78% of the primitives of a
  cell's M1 passes without a cell (`spikes/specgen1b_diag/voxel_survival.json`). Stage 1c judges specs and never shows
  the model this (O156, D36 (3)). `subcell_solids.md` S1, scheduled after 6.0b (O156 (6)), removes the rule.

## 2. Questions

Stage 1c is R&D in small batches, then one final test (O157). Each R&D step asks one question on R against the
current pipeline and is kept or dropped by the owner's judgement (§7). A kept mechanism joins the pipeline the next
step starts from. The first baseline is B3 (pack 4: r1 with H3 boxes and both feedback loops), the owner's choice
over stage 1b's rule 3 (O156 (2)).

- **T1, thinking.** Does R with thinking on make better objects than the same pipeline with thinking off?
- **T2, a parts list.** Does it help when a first call lists the object's parts (§4) and the geometry call works
  from that list, checked against it? T2 tries the call and its check together.
- **T3, look and revise.** Does a loop that shows R a text view of its object (§5), and asks for a revised object or
  "done", help? Its view and round are stated whether or not T2 was kept.
- **T4, decomposition with assembly.** Does writing each part in its own frame, placed by an assembler, help? T4
  runs only if placement is the main reason for at least a quarter of the owner's not-yes labels in the last R&D
  step (§7), the owner's trigger, not an outcome bar. Its contract is its own document, with its own review.
- **The final test** asks whether the pipeline R&D ends with is ready, on local and hosted models alike (§7).

## 3. What stays from stage 1b

- **The checks.** Stage 1b's steps 1 to 5, their verdicts and its metrics M1, S1, C1 candidates and C1 are used
  read-only and unchanged. The list check and the view decide no M1 or C1 verdict. Under T2 the list reaches M1
  through its own refusals and through step 3, which judges its parts and `on` as plan parts (§4).
- **The decoding.** Temperature 0.7 with every other sampler off; retry seeds by `protocol.retry_seed`.
- **The world's limits** are `imagination.Budget`'s. Larger objects built from several imagined objects are left
  out (O154).
- **The fences.** The generator is the world's writer, not the agent's imagination (O57). Stage 1b's feedback rule
  holds (`stage1b_brief.md` §4): fixed sentences per code, no world outcome, nothing that becomes a `RefusalCode`,
  `agent_text` or anything an NPC reads. Stage 1c's one exception: part names the model wrote, held to r1's
  part-name pattern, appear in feedback and in the view, inside the generator's loop only. Step 2 strips them before
  `place`.
- **Hosted output** never becomes examples, prompts or training data (O58, O97). Hosted generators run only in the
  final test's hosted lane.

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
than 12 parts, or counts summing past `imagination.Budget`'s primitive limit; the grammar can't bound a sum). The call retries up to 3 times on stage
1b's loop rules. A sample whose list never passes makes no geometry call and fails M1, in every denominator.

**The geometry call** receives the list and writes `r1p`: r1 without `parts`. Code inserts the list as r1's plan
parts (each `on` resolved to indices), so the plan is stored once, and steps 1 to 5 run unchanged.

**The list check,** after step 5, on authored geometry: every listed part has at least `count` primitives (step 3
already holds each `on` and each part's first primitive). Its fault, `parts_count`, is fed back with the part's
index and name, and an attempt with one doesn't pass the loop; it decides no M1 or C1 verdict. Stage 1c's codes and
sentences live in its own `feedback.yaml`. It catches a listed part never built, not
a part the list forgot.

## 5. The text view (T3)

Code turns the current object into text (`view-1`). It is a pure function of the spec: parts in index order,
contacts in index-pair order, and no set or dict iteration order reaching the text. It is tested for one output under two `PYTHONHASHSEED`s. It shows:
1. **Coverage:** each part (the list's under T2, else r1's plan parts), its primitives, and whether it is present.
2. **Contacts:** which parts touch, by step 5's contact rule; each gap between them up to 5 cm and each overlap,
   in centimetres; and each part's chain to the floor.
3. **Sizes:** the object's width, depth and height, and each part's, in centimetres.
4. **Three views:** top, front and side, as character grids at 10 cm, at most 30 × 30 each. A part marks every
   character cell its projection overlaps by any positive area, so no part with a primitive is missing; where parts
   share a cell, the one nearest the viewer shows, then the lowest index.

Every item reads the spec only. The view never states what the world holds (D36 (3)). A view without item 4 is
`view-1a`; T3's plan says whether it measures that first.

**The loop** runs only on a sample whose scored attempt passed M1; every other sample is scored as it stands.
**A round** is a fresh conversation built from state: the prompt, the list (under T2), the current object
re-serialized from its parsed spec in the arm's form (H3's corner and size under B3), without `name` or `intent`,
its view, and one line per earlier round, built by code from fixed sentences that name no code ("round 1's revision
was kept"; "round 2's revision failed M1"). A round is one call, with no retry. It returns, under one grammar, a
revised object in the arm's reply format (`r1p` under T2, so its parts stay the list's) or `{"format": "done-1"}`. A revision runs steps
1 to 5 and the list check, and replaces the current object only if it passes M1 and, each counted separately, has no
M2 flag the current object lacks, no more step 5 faults and no more list faults. **The scored object** is the current one when the loop ends: at `done`, at a reply
that fails to read, or after 3 rounds. So the loop never lowers M1 or C1 candidates.

## 6. Thinking, tokens and context

- **Thinking text** is kept apart from the reply (`reasoning_content`). It is recorded in full, never parsed, never
  fed back, and never shown on a label page or to a judge.
- **T1's first batch checks first** that every thinking-on attempt has thinking (`reasoning_chars` > 0) and a reply
  that parses under the grammar. If the pinned build can't do both, T1 stops and reports.
- **The cap,** set on T1's first batches before T1 is judged, is the 99th percentile of thinking-on output,
  rounded up to 1,024.
- **The context.** Each step's arms, and the final local lane, run under one versioned engine configuration
  (`engine-2` onward: context and flags) holding the longest prompt of their call kinds plus the cap (stage 1b's
  longest R prompt: 10,082 tokens). First, the new harness reruns a stage 1b dev B3 run at stage 1b's
  configuration; its replies must be identical, or the build stops.
- **Every call reports** tokens in and out, the finish, any context overflow and wall time; each step and the final
  test, per arm, calls, tokens and wall time per C1 candidate. T1's thinking lengths go to OD-I12's row.

## 7. R&D, the final test and labels

**R&D steps.** Each step runs both pipelines on the same dev prompts, about 20 per batch, drawn from the 150-prompt
dev pool less the panel's prompts with seed `1000 + k`, k continuing from stage 1b's k04; at most 10 batches per
step, and the owner may stop sooner. The owner labels the C1 candidates, blind to arm, and looks at the evolution
panel. A mechanism is kept if its yes rate over the step's batches isn't lower and its objects look better to the
owner (O157). The record calls it a judgement, with the
counts: about 20 prompts can't resolve effects near 0.10.
R&D runs on local models only, so it spends no hosted money.

**The final test** (O157) decides readiness once, on the pipeline R&D ends with, in two lanes: R (local), and the
same pack and loop on a hosted model pinned before the test. The hosted lane follows stage 1b's hosted path (O109,
O110): the provider's decoding with no seed, thinking at the pinned effort, the schema checked on this side, and a
schema break counted as a call; its pipeline digest names that path. The prompts are new, written by a separate
session in stage 1b's strata and in `family` values absent from the dev pool, so no R&D batch can have seen their
kind. The set's hash is in the frozen instrument, and the pipeline freezes before the set is unsealed.

Each lane is read by stage 1b's rule 1 (O106), its two bounds at 97.5% each, O106's family-wise 95% over two lanes:
precision's Clopper-Pearson lower bound at least `P_q` = 0.8, and calls per C1 candidate (every call: list,
geometry, rounds) at most `C_max` = 10. Each lane reports latency and tokens, and the hosted lane dollars per C1
candidate. The test is sized, before unsealing, for 80% power on the local lane at a true precision of 0.90, its
prompt count from the local C1-candidate rate in the last R&D step. If the local lane isn't ready, R&D resumes, and a
later final test needs a fresh set: a spent set never decides again.

**Labels.** Labels are yes against not-yes, on C1 candidates, blind to arm and lane. A not-yes carries one main
reason: missing part, another object, placement, proportions, world type or other. The owner labels R&D. In the
final test the owner labels, or a judge does if J0 passed (§8). T4's trigger reads the owner's labels in the last
R&D step's kept pipeline.

**Seeds.** A sample's base seed is `s`. Its calls take `s` (geometry) and `10000 + s` (the parts list), each plus
`100 * attempt` on a retry, and `20000 + 1000·k + s` (round k, never retried), for `s` < 100. Pairing between arms is by
prompt only: one seed doesn't fix the sampling once thinking, a list or a round changes what precedes the answer.

**The evolution panel** (owner, 2026-12-11) shows how the pipeline changes and decides nothing. 10 dev prompts,
chosen once before T1 and never in an R&D batch, at least one per dev stratum except `impossible`, three of them chosen by the owner for a
part that stage 1b's objects lacked, the rest drawn by a seed in the instrument. Each prompt runs at seeds 0, 1 and 2: 30 samples per pipeline. B3 runs it, then
each step's arms and each kept pipeline, on the same 30 prompt and seed pairs. One page shows them prompt by prompt, side by
side in stage order. A step's arms enter the panel only after that step's labels close. Nothing on it is counted, and no hosted model runs it.

## 8. The judge

A model labels in place of the owner only as `stage1c_j0.md` allows (O154).

## 9. Files and determinism

Stage 1c's run records are `specgen1c-run` v1. A sample's key is (step or `final`, pipeline, prompt-set hash, prompt, seed),
where pipeline is the digest of the pack, model, arm, decoding and engine configuration. Every call is recorded
with its role (list, geometry, round k), attempt, seed and reply, and the scored object is named. Labels are
`specgen1c-labels` v1 (rater: owner or judge; value: `yes` or `not_yes`; main reason) and the panel is
`specgen1c-panel` v1. `parts-1`, `r1p`, `done-1` and `view-1` are versioned in the frozen instrument, with each
round's message digest in its record. Each step and the final test have a frozen instrument and provenance headers. A scorer
runs twice under different `PYTHONHASHSEED`s and prints one digest, on the tree its runs recorded. Stage 1b's two
open items (`serve.py`'s exemption from B47's scan; five default-tier tests of 9–34 s without `slow`) move to
stage 1c's build, whose harness replaces `serve.py` (O157).

A mechanism that ships sits on the generator's side of `imagination.parse` and `judge`, adds no check inside the
gate, and reads the world's contact rule (`subcell_solids.md` §5.1, §8.4). A kept T2 is evidence for O57's Phase 6
question.

## 10. Owner decisions

- **Ruled (O158):** the base game works on local models, refined until it does; a hosted caller stays the
  player's opt-in (O58), with efficient calls and the provider's rules kept.
- **Open:** the latency ceiling per object (O156 (4) left it to this answer; proposed: set after the final test).
- **Ruled (O157):** stage 1b's two open items move to stage 1c's build (§9).
- **To set before the final test:** the hosted lane's model and spend cap; J0's cap.

## 11. Out of scope

New world types; objects past the budget, or assemblies; fine-tuning (stage 2); thin parts in the world (S1);
NPCs.
