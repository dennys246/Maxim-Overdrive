# Spec generator spike, stage 1c: think, list, look (brief, draft 2026-12-11; not reviewed)

Stage 1b ended with no local caller candidate: R's best arm, B3, made a good object on 0.34 of test prompts, with
precision 0.58 against `P_q` = 0.8, and a hosted model (C2) reached 0.89 (`stage1b_results.md`). The owner chose
decomposition as the line to follow, run as a sequence of small tests with one question each (O154). This brief holds
stage 1c's contract. As in stage 1b, there is no `src/` change: the code is spike code and throwaway. This draft
waits on its design review, with Bio-faithful integration among the lenses (CLAUDE.md).

## 1. What stage 1b showed

- **No local arm is good enough.** On R, plan-first (H1) and the step 5 retry loop (H2) each moved C1 by about
  +0.07, with intervals reaching zero. Corner-plus-size (H3) was adopted on S only.
- **The arms cleaned faults, not objects** (post hoc). On R, C1 candidates rose from 0.27 to 0.60 while C0, the
  owner's judgement without the step 5 condition, stayed between 0.41 and 0.46.
- **Most remaining misses are semantic.** `spikes/specgen1b_diag/` covers 60 of R's partly and no items, with
  notes on 48. Of those 48, 35 are semantic: 21 lack a part (no clock face, no drawer) and 13 read as another
  object. 14 are placement; per arm, placement falls from 6 under B0 to 1 under B3. 4 need world types.
- **The local models stop early.** No local attempt reached 4,096 tokens. R's median reply is about 350 tokens,
  with thinking off. C2's is 1,835, with its thinking included.
- **The world doesn't hold thin parts yet.** At 0.1 m cells, voxelization by cell centre leaves 36–78% of the
  primitives of a cell's M1 passes without a cell: R 55–65%, S 36–49%, C2 78%
  (`spikes/specgen1b_diag/voxel_survival.json`). `stage1b_brief.md` §1 named the gap; these are its sizes. Stage 1c
  judges specs, as stage 1b did. Specs hold in the world once `subcell_solids.md` S1 lands (roadmap).
- **The owner's partly and no are unstable for one rater.** On re-labelling the 60 diagnostic items, 32 kept their
  label. On yes against not-yes, 48 of 60 kept it (0.80). Stage 1c labels yes against not-yes only.

## 2. Questions

Each test asks one question on R, against one baseline, and is decided alone. A test that adopts its mechanism makes
it part of the next test's baseline.

- **T1, thinking.** Does R with thinking on raise C1 over the same arm with thinking off?
- **T2, a parts manifest.** Does R raise C1 when a first call lists the object's parts (§4) and the geometry call
  works from that list, checked against it?
- **T3, look and revise.** Does a loop that shows R a text view of its object (§5), and asks for a revised object
  or "done", raise C1 over the same pipeline without the loop?
- **T4, decomposition with assembly.** Does writing each part in its own frame, placed by an assembler, raise C1?
  T4 runs only if placement still accounts for at least a quarter of the misses after T3. Its contract is a later
  section of this brief, written then.

The baseline for T1 is stage 1b's B3: pack 4, r1 with H3 boxes and both feedback loops, on R, which was the best
arm.

## 3. What stays from stage 1b

- **The checks.** Stage 1b's steps 1 to 5 and their verdicts are used read-only, as stage 1b used stage 1's. Every
  test reports M1, S1, C1 candidates and C1 as stage 1b defined them.
- **The engine.** The engine is the mini's llama.cpp build with stage 1b's R weights. The decoding is stage 1b's:
  temperature 0.7 with every other sampler off, and seed 0 with retries at 100k + seed. T1 changes thinking, and
  with it the token budget (§6).
- **The world's limits.** At most 3 m across, 500 kg and 32 primitives (`imagination.Budget`). Larger objects built
  from several imagined objects are a world question, left out of stage 1c (O154).
- **The reference.** C2 (Claude Fable 5.2) runs each test's winning pipeline once on the test set, as the ceiling.
  It decides nothing.

## 4. The manifest (T2)

**What a manifest is.** One call, before any geometry, returns the object's parts:

```
{"format": "m1", "parts": [{"name": short snake_case, "source": "named" | "implied",
  "count": 1..8, "function": the instrument's function list, "on": a part name or "floor"}]}
```

**Its sources.** `named` means the prompt names the part or its exact feature: "clock face" in "a wall clock with
a round face". `implied` means the object's use requires the part: a chair's legs, a door's handle. Nothing else
may enter the list, which keeps the manifest from reaching beyond the prompt.

**Its limits.** The list holds at most 12 parts, and their counts sum to at most 32, the primitive budget.

**The geometry call.** It receives the manifest and writes stage 1b's r1, whose plan parts are the manifest's
parts by index, in order.

**The manifest check,** automatic, as a new step after step 3:
- every manifest part has at least one primitive;
- each part's primitive count is at least its `count`;
- each `on` holds as step 3's `plan_rest` judges contact.

A failure is fed back in step order, like a plan fault, naming the part. It is the first automatic check of
meaning in the line. It catches a listed part that was never built, not a part the manifest itself forgot. The
labels measure that.

## 5. The text view (T3)

Code turns the current object into text, the same for every round and arm. It shows:
1. **Manifest coverage:** each manifest part, its primitives, and whether it is present.
2. **The contact graph:** which parts touch which, each gap under 5 cm and each overlap with its size in
   centimetres, and the chain to the floor.
3. **World survival:** each primitive that fills no cell at 0.1 m, named as such ("the world can't hold this part
   yet; it is thinner than a cell").
4. **Bounding sizes:** the object's width, depth and height, and each part's, in centimetres.
5. **Three coarse views:** top, front and side, as character grids at 10 cm, one letter per part.

Items 1 to 4 are exact. How well R reads item 5 is unknown. T3's plan says whether item 5 enters the view or is
measured first on its own.

**The round.** Each round is a fresh conversation built from state, never from history:
- the prompt;
- the manifest;
- the current object;
- its view;
- at most five lines saying what earlier rounds changed and why.

It returns either a full revised object or `{"done": true}`. A revision goes through steps 1 to 5 and the manifest
check. A revision that fails M1 is discarded, and the round's line says so. The loop holds at most 3 rounds.

**Why state, not history.** R's prompts with retries already reached 10,082 tokens of the 16,384-token context in
stage 1b. A loop that carries its history would overflow. A round built from state stays bounded.

## 6. Tokens and context

- **Thinking on (T1) needs room.** The cap rises from 4,096 to 12,288 tokens, and the context stays at 16,384. T1's
  plan measures thinking length on the dev slice first. If more than 5% of attempts are truncated, the context
  rises before the test runs, and the plan records it.
- **Every call reports** tokens in and out and wall time.

## 7. Prompts, sizing and the stop

**Prompts.** Each test runs on dev prompts for its slice and on a fresh sealed test set for its decision. Stage 1b's
178 test prompts are public (owner, 2026-12-03), so they are spent. A separate session draws the new test set, by
stage 1b's procedure.

**Sizing, per test.** One paired Δ on C1, at m = 1. The owner sets the smallest Δ worth adopting; the planning
default is 0.10. Each test's plan computes n from stage 1b's measured ICC and its measured between-arm correlation
of R's per-prompt C1.

**Sequential looks.** Labels come in batches. Each test pre-registers at most two looks with a group-sequential
bound, so a clear effect or a clear null stops early. Its plan states the bound and the maximum n before any
sample exists.

**Labels.** Each test labels only C1 candidates, blind to arm, yes against not-yes, with failure themes and a note
encouraged on every not-yes.

**The evolution panel** (owner, 2026-12-11). This panel is for seeing how the pipeline changes. It decides nothing.
- **What it holds:** 10 dev prompts, chosen once before T1, at least one from each dev family stratum, and among
  them at least three whose stage 1b samples show a missing part. Each prompt runs at seeds 0, 1 and 2, so 30
  samples per pipeline.
- **What runs it:** B3, then each test's arms and each adopted pipeline after it, on the same 30 keys.
- **How it is shown:** one page, prompt by prompt, each pipeline's objects side by side in stage order. The page
  carries no arm names until the owner opens the key.
- **Kept apart from decisions:** the panel's prompts never enter a test's slice or test set. Its samples are never
  pooled into a decision, and no label on it is counted.
- **The seeds:** a fixed seed reproduces a sample only for an unchanged pipeline on the pinned engine. The panel's
  pairing comes from its prompts. C2 takes no seed.

## 8. A judge, validated before it labels (J0)

A model may label in place of the owner only after J0 passes (O154).

**The test.** J0 runs before T1 and costs no new labels. A hosted vision model judges rendered images of stage 1b's
934 labelled test items, under stage 1b's rubric, reduced to yes against not-yes.

**The bar,** derived from its source: the owner's agreement with their own earlier labels, 0.80 on yes against
not-yes on the diagnostic's 60 items. That figure has a wide interval, and J0's plan states it.

**If J0 passes,** the judge labels a test's bulk, and the owner labels a seeded 20% of it. The test reports the
agreement on that 20%. **If J0 fails,** the owner labels every test.

J0's cost is measured on a 50-item slice before the full run, and the owner sets its cap.

## 9. Files and determinism

The files follow stage 1b's records. Each test has a frozen instrument and run headers with provenance. Its scorer
runs twice under different `PYTHONHASHSEED`s, and both runs print one digest. Each test's runs are scored on the tree
they recorded. Stage 1b's two open items go to stage 1c's build if the owner agrees, since its harness replaces
`serve.py`:
- `spikes/specgen1b/serve.py`'s exemption from B47's scan;
- five default-tier tests that run 9–34 s without the `slow` mark.

## 10. Owner decisions

- **Open: may the shipped game use a hosted caller?** If yes, stage 1c is about cost, and C2 is the bar to beat.
  If no, it is about making a local model good enough, and a curated catalogue built offline is the fallback.
- **To set before T1's plan:** the smallest Δ worth adopting; J0's and C2's spend caps.
- **To rule:** whether stage 1b's two open items move to stage 1c's build (§9).

## 11. Out of scope

- Rotation, curves and hollows (new world types);
- objects past the world's budget, or assemblies of several imagined objects;
- fine-tuning (stage 2);
- the world holding thin parts (`subcell_solids.md` S1);
- NPC use.
