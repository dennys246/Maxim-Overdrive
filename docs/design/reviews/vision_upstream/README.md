# OD-C18 vision draft: review record

**Reviewed:** `docs/maxim_upstream/vision_DRAFT.md`, an upstream draft for Maxim (OD-C18, O159). Maxim read at
`1e5df996e` (2026-12-12) by every reader, `git show` and `git grep` only.

**Round 1** (at `e2ac70a`): three independent readers, Bio-faithful integration (required for every upstream
draft), Executor and Architecture. Reports verbatim: `round1_bio_faithful.md`, `round1_executor.md`,
`round1_architecture.md`. Totals: 6 BLOCKER, 18 SHOULD-FIX, 9 NIT. The draft was rewritten to fold them.

**Stop rule** (`docs/code_review.md`): one delta round reviews the fold; if it finds new blockers in text the fold
added, the rounds stop and the owner rules.

## Fold table

Statuses are `open` until the delta round's readers set them (O25). The "Fold" column is the author's claim.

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
