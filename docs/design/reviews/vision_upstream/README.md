# OD-C18 vision draft: review record

**Reviewed:** `docs/maxim_upstream/vision_DRAFT.md`, an upstream draft for Maxim (OD-C18, O159). Maxim read at
`1e5df996e` (2026-12-12) by every reader, `git show` and `git grep` only.

**Round 1** (at `e2ac70a`): three independent readers, Bio-faithful integration (required for every upstream
draft), Executor and Architecture. Reports verbatim: `round1_bio_faithful.md`, `round1_executor.md`,
`round1_architecture.md`. Totals: 6 BLOCKER, 18 SHOULD-FIX, 9 NIT. The draft was rewritten to fold them.

**Stop rule** (`docs/code_review.md`): one delta round reviews the fold; if it finds new blockers in text the fold
added, the rounds stop and the owner rules.

## Fold table

The "Fold" column is the author's claim. **Statuses set by the delta round's readers** (O25; `delta_*.md`): BF1–BF12
fixed; EX1–EX10 fixed; AR1–AR7 and AR11 fixed; AR8 deferred (trigger: the renderer's design, which becomes the one
owner of the pixel contract and amends `sem_stimuli.md` §2.2; until then a light row added there cites O159); AR9
fixed for the interim rule and deferred for the strict red gate (trigger: the renderer's design writes sight's first
perception bar); AR10 rejected (the draft no longer amends G4's shared wording).

| Finding | Fold (author's claim) |
|---|---|
| BF1 B | §2 cites `substrate_native_orienting.md` Phase 2 and its unre-keyed physical-robot trigger; Q1 asks to re-key that phase, using G4's own reasoning |
| BF2 B | Q2 classifies encoders by training signal, argues against the frozen-encoder house stance, asks fixed-early / plastic-later |
| BF3 S | §3 "Evidence from Overdrive, and its limits" (lesson 64, three label routes; says no failing game scenario exists yet); Q6 names candidate consumers incl. G13's GL5 |
| BF4 S | §2 says the fabric's rev 2 placed the encoder; DN vision and "V1→IT" cited; Q4 asks to move detections off V1→IT |
| BF5 S | Q4 adds centroids, the 0b(ii) floor, the seam plan's credit target |
| BF6 S | Q5 adds gaze as an action and the reflex / detail fan-out |
| BF7 S | won't-do bars depth and world-side reductions, names an optics model; ground truth marked `apparatus` |
| BF8 S | §2 cites gap 8, rule 4, `EncoderKind`, the trace map's `sensor` tag |
| BF9 S | §2 cites P4 Stage 3's pass and what it measured |
| BF10 N | Q3 narrows the clock to push or pull, and pid per frame or per pass |
| BF11 N | Q5: one format, per-body calibration (§D) |
| BF12 N | Q2 asks the developmental schedule |
| EX1 B | venue carries #1810 Q2 forward, with a comment on #1810; search list includes issues on the fabric or G4 |
| EX2 B | Q1 states the full chain (fence, resume stage, G8's consumer of provenance); trigger equals modality resolution's; Q6 no longer offers the receptor as GL3.B1's consumer |
| EX3 S | §2: Stage 0c builds the encoder, on the Reachy |
| EX4 S | §2 and Q3–Q5 cite modality resolution, `extero_detail`, gaps 8 and 9, §B, rule 1's second sentence |
| EX5 S | §2 and Q4 describe the tag as transcript text (code-read, not run) |
| EX6 S | header: "Done when" and "Why now" |
| EX7 N | M39 described as landing with GL3.B1 |
| EX8 N | EC modality an open string; Hippocampus's retrieval restricted |
| EX9 N | P4 Stage 2 v1, v2 withdrawn, v3 no lift |
| EX10 N | §1's Reachy sentence |
| AR1 B | Q3 asks the encoder kind, push or pull, the embedder's call and the cut; §4 says Overdrive's channel sits beside `BoundFrame` and amends `sem_stimuli.md` and `boundaries.md` §8.1 |
| AR2 B | §2 cites modality resolution and placement; Q3 and Q4 are put to them |
| AR3 S | one trigger; Q6 asks the consumer after GL3.B1 |
| AR4 S | §2 Stage 0c; Q5 splits the fovea's parameter from where it points |
| AR5 S | Q5: the embedder declares resolution and rate, the receptor a minimum and format; Q3 keeps only pid per frame or pass |
| AR6 S | depth dropped; Q5 asks the photometric line |
| AR7 S | §4's determinism promise matches Overdrive's (one environment; outcome class across machines and grids) |
| AR8 S | §4 and the roadmap row name the renderer's design as the owner; it amends `sem_stimuli.md` §2.2 when it lands (author proposes `deferred`, trigger: the renderer's design) |
| AR9 S | won't-do carries O162's interim rule; roadmap row adds the GL3.B1 recheck; a strict red gate waits for a perception bar, which the renderer's design writes (author proposes `deferred`) |
| AR10 N | not folded: the trigger sites are Maxim's to edit if the owner takes Q1 (author proposes `rejected`) |
| AR11 N | roadmap row cites `1e5df996e` and links the draft for its asks |

## Delta round and the stop rule

**Delta** (at `5b28969`, the same three readers): Bio-faithful 0 BLOCKER, 1 SHOULD-FIX, 4 NIT; Executor 1 BLOCKER, 0
SHOULD-FIX, 2 NIT (27 new claims: 25 confirmed, 1 wrong, 1 unsupported); Architecture 0 BLOCKER, 2 SHOULD-FIX, 2 NIT.
DX1, a BLOCKER in text the fold added, is the author's false claim that G4 left the orient line's physical trigger
behind, when G4 kept it on purpose. By the stop rule the rounds stop here. DX1 is a factual correction on the main ask,
so the author folded it, with the rest, **unreviewed**; the owner rules on filing.

| Finding | Post-delta fold (author's claim, unreviewed) |
|---|---|
| DX1 B | §2 quotes G4's clause keeping the orient line's trigger; §3's argument separates its robot-factory reason (the motor half) from P1 and a receptor; Q1 asks to split Phase 2 and names the per-phase trigger as a new convention |
| D1 S | Q1: the receptor is routed through the registry, not a `PerceptSource`; Q6 says "turns toward people" serves the Reachy, not the game |
| ND1 S | Q1: P1's encoder choice waits on Q2 |
| D2 S | §4: the ground truth stays outside the agent; `apparatus` named as not applying |
| ND2 N | §3: Stage 0c builds the encoder as its test's instrument |
| ND3 N | §3 no longer leans on G4's five-sources premise |
| ND4 N | Q2: curated self-supervised corpora; adult V1 plasticity |
| ND5, DX3 N | §2 and Q3: whether the game places a stage across a wire is asked, not stated |
| DX2 N | header: the #1810 comment names Q2 and Q3's routing half as superseded |
| D3 N | §4: beside `BoundFrame` or a new version of it |
| D4 N | Q5: which side resamples |

## Round 3 (owner-requested, on the delta fold)

At `36864b0`, the same three readers, on the delta fold only (`round3_*.md`). **Statuses they set:** DX1–DX3, ND1–ND5
and D1–D4 fixed. New: 0 BLOCKER, 5 SHOULD-FIX, 7 NIT. Two readers corrected their own earlier work: Executor's DX1
claim that Maxim has no per-phase triggers (it has per-item ones), and Bio-faithful's BF2 scenario ("ImageNet's 1,000
classes" overstated what a frozen encoder limits); Architecture's acceptance of "the embedder declares" named the
wrong owner. Folded by the author, **unreviewed**:

| Finding | Fold (author's claim, unreviewed) |
|---|---|
| Executor R3-1 S, Architecture R3-2 N | Q1 cites `behavior_tiers.md` and `retro_tagging_extensions.md`' per-item triggers; "new convention" removed |
| Executor R3-2 S | Q1: a pulled receptor revives at GL3.B1, a pushed one waits for GL3.B3's edge inbox (needs GL2a, GL2b); push or pull stays Q3's |
| Architecture R3-1 S | Q1 splits three ways: P1 waits only on Q2, through pre-registration; the receptor on its registry stage; the motor half on the physical trigger |
| Bio-faithful R3-1 S, Executor R3-3 N | Q6: bearing comes from the receptor's position code, so the orienting consumer serves the game eye too |
| Bio-faithful R3-2 S, R3-5 N; Architecture R3-4 N | lesson 68 rewritten (what the embedding keeps; three-factor deferred, decision A open; Probe 4 synthetic); its second lesson moved to lesson 69 |
| Bio-faithful R3-3 N | Q1: both encoders wait on Q2; a label-trained encoder returns only by explicit ruling |
| Bio-faithful R3-4 N | §3 quotes relay §9's "a percept receptor, not this plan's robot 'engine seam'", and says the split is the draft's reading |
| Architecture R3-3 N | Q5: the eye's sampling layout is anatomy the body declares; pooling to an encoder's input is Maxim's |
