# Vision upstream draft (OD-C18): Bio-faithful integration, delta round

**Reviewed:** the fold diff `489f66e..5b28969` (`docs/`), and the whole rewritten `docs/maxim_upstream/vision_DRAFT.md`
at `5b28969`. I set statuses from the draft as committed, not from the fold table.
**Maxim:** `1e5df996e`, via `git show` and `git grep` only; nothing run. #1810 and #1790 unverified.

## Summary

All twelve round-1 findings are fixed in the tree. The fold adds no BLOCKER. It adds one SHOULD-FIX: Q1's re-key
would revive a phase whose own prerequisite names CLIP or ResNet encoders, and Q1 doesn't depend on Q2's answer. It
also adds four NITs. Every new Maxim citation I checked is accurate. The one claim that overreaches is that the game
fires the placement plan's trigger.

## Round-1 statuses (reviewer-set, O25)

| Finding | Status | Evidence in the tree |
|---|---|---|
| BF1 B | fixed | §2 "two plans, two triggers" cites `substrate_native_orienting.md` Phase 2 (encoder + `PerceptSource`), 3a without binding, 3b binding, the 2026-09-19 trigger, and "G4 did not re-key it". Q1 asks to re-key Phase 2 using G4's reasoning. |
| BF2 B | fixed | Q2 sorts encoders by training signal (caption-aligned, label-supervised, self-supervised, hand-built). §2 quotes the house stance, the three-factor fixed-encoder rule and Probe 4. Q2 asks for a fixed-early, plastic-later split. Residual nuance in ND4. |
| BF3 S | fixed | §3 "Evidence from Overdrive, and its limits" says no failing game scenario exists yet and gives lesson 64 plus three label routes. Q6 names three candidate consumers, G13's GL5 among them. |
| BF4 S | fixed | §2 credits the encoder's placement to the fabric's rev 2. DN vision in G4 and "V1→IT" are both cited, and Q4 asks to move detections off V1→IT. |
| BF5 S | fixed | Q4 covers centroids and threshold, the 0b(ii) floor and the seam plan's credit target. |
| BF6 S | fixed | Q5 covers the fovea as a parameter, gaze as an action and the `reflex` / `extero_detail` fan-out under G3. |
| BF7 S | fixed | Won't-do bars a depth buffer and requires an optics model. Ground truth is `apparatus` (G16). Q5 asks where the photometric line falls. |
| BF8 S | fixed | §2 cites gap 8, the open-string modality, the trace map's `sensor` tag and `EncoderKind`. Q4 cites rule 4. |
| BF9 S | fixed | §2 cites P4's Stage 3 pass and what it measured. |
| BF10 N | fixed | Q3 narrows the clock question to push or pull, and a pid per frame or per pass. |
| BF11 N | fixed | Q5: one format contract, calibration per body (§D). |
| BF12 N | fixed | Q2 asks for the developmental schedule. |

## Citations checked at `1e5df996e`

These citations hold:
- **`frozen_centroid_modalities`:** `similarity/ec.py` (`frozenset({"interoception", "audio", "world"})`) and
  `hivemind/merge.py::DEFAULT_FROZEN_CENTROID_MODALITIES`. `"vision"` is absent.
- **Hippocampus:** `hippocampus.py` refuses a `target_modality` other than `"text"` or `"vision"`.
- **The vision percept:**
  - `perception_agent.py` builds a `modality="vision"` percept when detections exist and there's no new transcript
    or CLI input;
  - `memory_hub.py::on_percept_received` and `LinguisticEncoder.encode` embed `transcript_chunk or content`;
  - so the draft's "transcript text carried on a vision-sourced percept, not detection labels" matches the code as
    read.
- **The relay:**
  - `AfferentEvent.payload` is "sensor values+ranges | text; JSON-safe";
  - GL3.B1 lands only with a consumer of provenance;
  - M39 is `scripts/lint_relay_only_encode.py`, landing in the GL3.B1 PR;
  - the post-fence resume stage owns `PhysicalEventId`.
- **The forward model:** rule 1's second sentence keeps sentence-transformers "for the word block only".
- **Relay §9:** Stage 0c runs on the Reachy.
- **Overdrive:** O162's "Until sight exists, NPCs perceive no appearance", `sem_stimuli.md` §2.2 and `boundaries.md`
  §8.1 exist.

## New findings

### ND1. SHOULD-FIX: Q1 would revive Phase 2 with its own label-trained encoder, because the re-key doesn't wait on Q2

**Where:** draft §3 Q1. Maxim `deferred/substrate_native_orienting.md`: §"Central clarification" ("Visual: EC
**category recognition** (person vs distractor)") and Phase 2 ("First clear **P1**"). `docs/experiments/43_gaze_operant_substrate.md`
§P1 ("re-run Probes 4/5 with a real **vision** encoder (CLIP/ResNet-class)").

**Defect.** Q1 asks Maxim's owner to re-key Phase 2 ("the visual encoder and `PerceptSource`") to "GL3.B1 ships". As
recorded, Phase 2 is gated on P1, and P1 names CLIP or a ResNet-class encoder: the caption-aligned and
label-supervised kinds that Q2 asks Maxim to exclude. Its visual valuation is also framed as category recognition
("person vs distractor"), seeded by Exp 43's origin, a server alert that a skier is present.

The two questions are independent as written. The owner can take Q1 and leave Q2 open, which Q2 even invites ("or
recorded there as open with a trigger").

**Failure scenario.** The owner takes Q1 and records Q2 as open. GL3.B1 ships and Phase 2 revives on its own terms:
P1 runs CLIP on the Reachy and the visual `PerceptSource` follows. Then the game's eye feeds the same receptor. This is
round 1's BF2 path, reopened by the draft's own lead ask, and lesson 64's refusal fails through Maxim's recorded plan
rather than a new one.

**Proposed fix (unverified):** make Q1 conditional on Q2 ("re-key Phase 2 once its encoder is chosen under Q2"), or
add a Q1 sub-question asking whether P1's "CLIP/ResNet-class" stands. Also say that Phase 2's category valuation is a
use of the percept, not a label crossing the boundary, or ask whether it is.

### ND2. NIT: "its own Stage 0c builds the encoder before any binding" overstates the case

**Where:** draft §3 "The argument". Maxim `cross_modal_perception_fabric.md` Stages table, 0c.

**Defect.** Stage 0c builds the foveal encoder as the instrument of the co-activation test: does a `"text"` node
co-activate with a stable `"vision"` node? The fabric says 0c "earns the binding-plan revival". So the encoder exists
there *for* a binding question, even though the Hebbian mechanism comes later. Read literally the draft's sentence is
true, but it implies the fabric already treats the encoder as binding-independent, and it doesn't.

**Failure scenario.** A Maxim reader answers "0c is the binding test", and the argument loses a leg.

**Proposed fix (unverified):** say "Stage 0c builds the encoder as the instrument of its co-activation test, so the
encoder precedes the binding mechanism".

### ND3. NIT: Q1 leans on G4's "five sources" premise, which the draft itself discounts

**Where:** draft §3 "The argument" ("five sources already satisfy the perception abstraction"). Maxim
`thalamic_relay.md` §9, the 2026-10-24 correction: two encoders, "vision" is percept text.

**Defect.** The draft counts DN vision as a label route, which is correct, and Maxim's own relay has already narrowed
the five. Q1 still borrows G4's premise unqualified. The argument doesn't depend on the count: four sources still
differ, and the game is a second *visual* body, which is the N=2 point G4 cared about.

**Failure scenario.** A reader notes the inconsistency and discounts the reasoning.

**Proposed fix (unverified):** cite the §9 correction and rest Q1 on the game as a second visual body.

### ND4. NIT: Q2's taxonomy treats "self-supervised" and "a fixed V1" as cleaner than they are

**Where:** draft §3 Q2.

**Defect.** Two nuances are missing:
- **Self-supervised corpora can carry curation.** A network trained without labels on object-centred, class-curated
  images (ImageNet's images, or corpora retrieved against labelled sets) inherits a category-shaped distribution. Q2
  already asks to name "the self-supervised corpus as a divergence", which covers this if the corpus's curation is
  named explicitly.
- **Adult V1 is not fixed.** It keeps perceptual-learning plasticity; "settles after its critical period" is the
  bulk picture. A fixed early stage is an ANALOG in `bio_faithful_roadmap.md` terms, and Q2 should say so rather
  than present it as the biology.

**Failure scenario.** Maxim adopts a self-supervised encoder pretrained on ImageNet's images as "label-free", without
naming the curation.

**Proposed fix (unverified):** add "including how the corpus was curated" and "a fixed early stage is an ANALOG".

### ND5. NIT: the claim that the game fires the placement trigger is asserted, not argued

**Where:** draft §2, "The other two plans G4 re-keyed": "A game that renders on its host and runs agents in worker
processes puts a stage across a wire". Maxim `deferred/perception_pipeline_placement.md` (the stages are Maxim's
capture, segmentation and encode; "raw-frame transport"); `deferred/mesh_perception_transport.md` ("the peer is 'a
sensor'").

**Defect.** Placement's stages are stages of Maxim's perception pipeline. The game's renderer is the body's sensor,
on the embodiment side of the boundary, like the Reachy's camera hardware. If the frame reaches a worker process
before Maxim's receptor, no Maxim stage has crossed a wire. Whether it has depends on where Maxim's receptor runs,
which is Q3's open cut. The sentence states the trigger as met.

**Failure scenario.** The placement plan's owner disputes the claim, and Q3's real question (frame payload or feature
payload) is argued as a trigger dispute.

**Proposed fix (unverified):** say "may place a stage across a wire, depending on Q3's cut".

## What holds

The won't-do list now holds (depth barred, optics stated, ground truth `apparatus`, O162 carried). Q5's photometric
split puts the line in the bio-faithful place: adaptation is retinal.

## Counts

0 BLOCKER, 1 SHOULD-FIX (ND1), 4 NIT (ND2–ND5). BF1–BF12: all fixed.
