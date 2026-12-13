# Vision upstream draft (OD-C18): Bio-faithful integration review, round 1

**Lens:** Bio-faithful integration (`docs/code_review.md`).
**Reviewed:** `docs/maxim_upstream/vision_DRAFT.md` at `e2ac70a`, with O159 and lesson 64.
**Maxim revision read:** `1e5df996e` (2026-12-12), via `git show` and `git grep` only; nothing run. #1790 unverified.

## Summary

The gap is real, and §2's facts check out:
- nothing visual reaches EC;
- the `"vision"` modality carries a sentence embedding of detection text (`thalamic_relay.md` §2 gap 8, §9);
- `clip_encoder.py::VisionEncoder` has no `src/` importer;
- G4, TR27, M39 and G8 are quoted correctly.

Two problems are serious. The draft misses Maxim's single-modality vision plan, which waits on a physical-robot
trigger G4 never re-keyed, so the pushback hits the wrong gate (BF1). And Q3's "label-free" alternative to CLIP is
trained on labels too; under the frozen-encoder stance its categories bound what an agent can learn to see (BF2).

Totals: two BLOCKERs, seven SHOULD-FIX, three NITs.

## Findings

### BF1. BLOCKER: the draft misses Maxim's single-modality vision plan, so the pushback targets the wrong gate

**Where:** draft §2 ("The design that owns a vision encoder is deferred"), §3 "The argument" and the proposed
amendment; `Maxim 1e5df996e:docs/plans/deferred/substrate_native_orienting.md` (§"Central clarification", §"Phased
sequence" Phase 2 and 3a); `docs/experiments/43_gaze_operant_substrate.md`.

**Defect.** The draft argues that "G4 placed a visual encoder inside a plan whose purpose is cross-modal binding, so
vision waits for a rung that needs binding". But Maxim already sequences vision **before** binding, in another plan:
- `substrate_native_orienting.md` (the umbrella that absorbed `archive/audiovisual_orienting.md`) has a
  **"Phase 2 — sim → hardware, VISUAL"**. It needs a vision encoder clustering real images into EC `"vision"` (P1),
  then a visual `PerceptSource` feeding bearing to the motor loop and category to valuation.
- Binding sits later and apart, as "3b — substrate cross-modal binding (GATED research)".
- 3a fuses azimuth at the drive level "and needs none of the binding machinery".
- Its "Central clarification" separates the shared motor-centering signal from a modality-specific visual valuation
  ("EC category recognition"), backed by Exp 43 Probes 4 and 5. Exp 43's P1 is exactly a single-modality vision
  validation.

That plan's trigger is the **2026-09-19 physical-robot trigger** ("a second robot body physically exists"). G4 did
**not** re-key it: G4 re-keyed only the fabric, placement and modality-resolution plans. So single-modality vision is
gated twice:
- by the physical-robot trigger on the orienting line, which neither the game nor Minecraft can fire (neither is a
  `maxim.robots` controller, `thalamic_relay.md` §9);
- by G4 on the fabric.

The draft's amendment touches only the second gate. The search list in §2 doesn't show `deferred/` orienting plans,
`archive/audiovisual_orienting.md` or Exp 43. Under CLAUDE.md, an ask that duplicates a plan Maxim already has becomes
a question to that plan.

The draft also misses its best evidence: G4's reason ("the physical trigger conflated two arguments") applies word
for word to that plan's trigger, which G4 left alone.

**Failure scenario.** Maxim's owner answers: "single-modality vision is `substrate_native_orienting.md` Phase 2; the
fabric is its binding tier (3b). Your amendment re-keys the wrong plan." The receptor stays behind a second physical
robot after the amendment is taken, and the issue is corrected in public, as the person re-identification draft's was
(BR1 in `docs/design/reviews/person_reid/bio_faithful.md`).

**Proposed fix (unverified):**
- Re-aim §3 at both gates: ask that Phase 2's trigger be re-keyed under G4's own reasoning.
- Frame the receptor as Phase 2's encoder stage, a question to that plan rather than a split of the fabric.
- Add the plan, Exp 43 and the archived coordination plan to §2's search record.

### BF2. BLOCKER: Q3's label-free alternative still trains the agent's sight on labels

**Where:** draft §3 Q3 ("a V1 analog, or a vision-only pretrained network without text alignment"); §4 "Won't do",
first bullet.

The Maxim sources:
- `cross_modal_perception_fabric.md` §"The neural-network boundary": "Fixed pretrained encoder at the sensory
  boundary: YES. Already the house pattern".
- The same plan, §B: "No class vocabulary, no labels".
- `deferred/three_factor_credit_assignment.md` §"Deliberately NOT doing": "Fixed encoders at the sensory boundary
  stay fixed — that is what makes them admissible".
- `latent_forward_model.md` §2, rule 4: existing encoders untouched.
- `docs/experiments/43_gaze_operant_substrate.md` Probe 4 ("The substrate's generalization is exactly as good as the
  embedding geometry it's handed") and P1 ("CLIP/ResNet-class").

**Defect, in two parts.**

(a) **The alternative is not label-free.** A vision-only pretrained network trained with supervision (the ResNet
class Exp 43's P1 names, or any ImageNet classifier) has an embedding whose geometry is its training label set. That
is the same contamination as CLIP's caption alignment, with one-hot labels in place of captions. Only two kinds of
encoder avoid word categories:
- a self-supervised one, trained on images with no labels;
- a hand-built front end (the V1 analog of Open decision B).

A self-supervised network still carries its corpus's statistics: closer to an evolved prior than a label, but a
divergence to name (EARN, ANALOG or OPEN).

(b) **A frozen encoder caps what an agent can learn to see.** Maxim's stance keeps the encoder fixed. EC then only
clusters by cosine at a threshold, and NAc only values clusters. So no experience can teach the agent a visual
distinction the encoder doesn't already carve; Exp 43 Probe 4 measured that bound directly. The draft's §1 promise,
that an NPC "should come to tell canisters from crates ... from what it saw", is therefore decided by whoever trained
the encoder, not by what the NPC saw.

The draft asks whether rule 1 binds every receptor. But rule 1 is not the stance it has to argue against. The house
stance, which explicitly admits a pretrained encoder at the boundary, is. And the draft brings no evidence against
it.

**Failure scenario.** Maxim adopts an ImageNet ResNet as "vision-only, no text alignment". O159 holds on paper, but
NPCs' visual clusters are ImageNet's 1,000 classes: a canister lands near "milk can", and two alleys with the same
objects collapse into one cluster. Lesson 64 is broken in substance, through a door the draft opened.

**Proposed fix (unverified):**
- Restate Q3 against the fabric's "house pattern" stance.
- Classify encoders by their training signal (text-aligned, label-supervised, self-supervised, hand-built), not by
  whether they are cross-modal.
- Ask Maxim how a frozen encoder squares with sight that is learned. Two possible answers: plasticity downstream of a
  fixed early stage (V1 is largely fixed after its critical period; IT keeps learning), or Open decision B's hand-built
  front end with learned stages above it.

### BF3. SHOULD-FIX: the pushback brings an argument but no evidence and no consumer, which Maxim's principles require

**Where:** draft §3 "The argument" and "Proposed amendment"; `Maxim 1e5df996e:CLAUDE.md` §"Working principles for new
mechanisms" (two-tier tracking, dormancy, front-gate scope pressure); `DECISIONS.md` G8; `thalamic_relay.md`
§GL3.B1 ("lands only with its consumer").

**Defect.** CLAUDE.md asks a pushback for "evidence from here (numbers, a failing scenario, a review finding)". The
draft offers the owner's direction and a syllogism ("Binding needs vision; vision does not need binding"). Maxim's
principles say a new mechanism:
- enters `[engineering]` and earns `[behavioral]` through an experiment;
- names why existing infrastructure can't carry it;
- arrives with a consumer: G8, and the orphan-module lint, which fails a module no import reaches.

The proposed trigger, "GL3.B1 ships", names no consumer, no rung and no experiment that reads a visual percept. Q6
raises this as a question but the amendment doesn't depend on its answer. Two candidates are already in Maxim and
uncited:
- G13's GL5 acquired-equivalence design: "authored items whose sensed readings and consequences DISAGREE". A game eye
  rendering authored items under controlled light is a natural stimulus source for it.
- `substrate_native_orienting.md` Phase 2's "turns toward people".

**Failure scenario.** Maxim's owner applies G8: a receptor with no consumer doesn't land. Or it lands and is marked
`Dormant` at the next release, under the same T4a rule `affective_slow` faces.

**Proposed fix (unverified):** name a consumer and a measurable claim. Supply a failing scenario from Overdrive, for
example the slice-2 inspector showing an NPC unable to tell two physically distinct items apart for want of sight.

### BF4. SHOULD-FIX: the decision is misattributed, and the label-as-vision premises in G4 and the relay go unchallenged

**Where:** draft §3 "The argument" ("G4 placed a visual encoder ..."); `DECISIONS.md` G4 ("Five live sources (...
DN vision) already differ ..."); `thalamic_relay.md` §5.4, the `extero_detail` row ("cortical route (V1→IT)",
emitters "vision detections"); `grounding.md` track table (same mapping).

**Defect.**

The attribution is wrong. The visual encoder entered the fabric at its rev 2, in August 2026 ("Vision as its **own
encoder** → EC directly"). G4 only re-keyed the trigger. The fabric's vision is also designed around orienting: the
"foveal" content is whatever sits at centre after the body turns (§B, "correspondence by orienting"). Splitting the
encoder from that design changes what "foveal" means (see BF6).

The draft also misses the stronger, game-shaped pushback, which is lesson 64's. Maxim's own records count
label-derived percepts as vision:
- G4's premise counts "DN vision" (YOLO detections rendered as text) as one of five sources that satisfy the
  perception abstraction;
- the relay's track table maps "vision detections" to "V1→IT".

A detector's class name is the end product of an IT-like categoriser, delivered as a word. Under a cortical label it
is a label percept. The relay's 2026-10-24 correction (§9: "two encoders"; vision is text) already weakens G4's
premise, and the draft quotes that correction without turning it on G4.

**Failure scenario.** The trigger is debated while the mapping that lets a detector stand in for sight stays on
record; GL3.B7 wires detections onto the track as "vision", and the receptor is judged redundant.

**Proposed fix (unverified):**
- Name the fabric's rev-2 placement as the decision the split argues against.
- Add a question to `thalamic_relay.md`: should detections be reclassified as a `language`-track or `reported`-kind
  emitter, rather than mapped to V1→IT?

### BF5. SHOULD-FIX: the questions skip the EC dynamics that decide whether a visual stream can be learned at all

**Where:** draft §3 Questions; `cross_modal_perception_fabric.md` §"A filterbank rides `ModalityChannel`" (frozen
centroid: "a dense continuous stream on running-mean centroids is the documented drift collapse"), Motivation fact 4
and Stage 0b(ii) (the ~0.11 visibility floor); `archive/exteroception_interoception_seam.md` ("Once a second extero
channel (vision) ships, 'which cluster gets the operant credit'").

**Defect.** "What visual learning looks like without labels" is, in Maxim, three questions the draft doesn't ask:
- **Centroids.** A per-tick image stream is the dense continuous stream the drift lesson warns about. Frozen or
  running-mean centroids, and at what threshold?
- **Expressibility.** Rich images split into many clusters, which divides credit below the visibility floor. Stage
  0b's two-sided gate applies to vision as written.
- **Operant credit with two exteroceptive channels.** The seam plan's open problem fires the moment vision ships.

**Failure scenario.** The percepts encode, but the clusters either drift into one blob on the running mean or split
so finely that no learned bias clears 0.11. NPCs "see" and nothing they see changes what they do. That is the Exp 48 failure the fabric's 0c(ii)
clause was written to catch, now on a new mechanism.

**Proposed fix (unverified):** add these as questions to the sub-plan, citing 0b(ii), the drift lesson and the seam's
credit-target problem.

### BF6. SHOULD-FIX: vision is treated as one passive stream, though Maxim and biology make it active and two-pathway

**Where:** draft §3 Q5 ("whether a fovea is a crop or a retinotopic code"), §1 (the NPC "watches"); Maxim
`attention/gaze_controller.py` (saccade-fixate dynamics), `default_network/gaze_manager.py`; `thalamic_relay.md`
§5.4 (`reflex` track: "superior colliculus orienting"; `extero_detail`: V1→IT); G3 ("One receptor emits onto one or
more tracks").

**Defect.**

A fovea means nothing without gaze. In the fabric, foveal content is defined by an action: orient, settle, then bind.
Maxim already has saccade and fixation machinery and inhibition of return (`bio_faithful_roadmap.md`, Attention). The
draft's receptor has "pixels in, a percept out" and no motor side. So:
- for the game eye, whether NPC gaze is an affordance (an intent the world executes) is a boundary contract O159
  doesn't cover;
- for the Reachy, it already exists.

Biology and G3 both say one visual receptor fans out:
- a fast, coarse retinotectal copy to the colliculus for orienting (the `reflex` track);
- a slow, detailed geniculostriate copy for identity (`extero_detail`).

The draft's single "image-content percept" collapses the two.

**Failure scenario.** The sub-plan fixes a centre-crop "fovea" on a head-locked camera. It works on the Reachy by
accident; a game NPC whose eye can't be pointed never solves correspondence by orienting (the fabric's §B premise).

**Proposed fix (unverified):** add a question on gaze as an action, and on the receptor's track fan-out under G3.

### BF7. SHOULD-FIX: a noiseless render and an exact depth buffer are world-side reductions under the name "pixels"

**Where:** draft §3 Q5 ("colour and depth"), §4 Brings ("what is in front of the eye is known without labelling"),
§4 Won't do, first bullet; Overdrive lesson 64 and lesson 24; Maxim G16 (`apparatus` provenance).

**Defect.**

A server render from the physical spec is optically perfect unless the contract says otherwise: no sensor noise, no
exposure limits, no blur, exact attenuation. An exact per-pixel depth channel gives the agent metric range that no
eye measures; biological depth comes from stereo disparity, motion parallax and accommodation. So Q5's "colour and
depth" can open an oracle channel, which is the same breach as lesson 64's "reads `red` exactly in a dark, smoky
stall", one level down. The Reachy Mini's camera is monocular, so a depth channel would also break Q5's own
one-contract goal.

Separately, the ground truth the game "brings" is fine as an evaluation key. But the draft never says it is
apparatus: never a training target, never credit, never on the agent's side. In Maxim's vocabulary that is G16's
`apparatus` kind.

**Failure scenario.** The game eye ships RGB-D; NPCs judge distances the Reachy can't, and game evidence overstates
what sight earns.

**Proposed fix (unverified):**
- State that the eye renders through an optics model (exposure, noise, attenuation through smoke) and carries no
  depth buffer.
- Mark the game's ground truth as apparatus-only.

### BF8. SHOULD-FIX: Q2 asks what Maxim has partly answered, and misses a live inconsistency that sharpens it

**Where:** draft §3 Q2; `thalamic_relay.md` §2 gap 8 ("Leave it alone until a vision receptor exists"), §5.2
(`EncoderKind`), GL3.B1's TR11 kind table (it lists "vision-as-text");
`latent_forward_model.md` rule 4 ("the EC's existing modalities are not edited");
`src/maxim/similarity/ec.py::_EC_TRACE_MODALITY_TAG_MAP` (`"vision": "sensor"`).

**Defect.**

Gap 8 already anticipates a vision receptor, and rule 4 bears directly on a rename. Neither is cited.

`EncoderKind` has no image kind, so the receptor needs a new kind or `precomputed`. That is a contract question for
`thalamic_relay.md`, not only for the fabric.

There is also a live inconsistency that sharpens Q2. The EC trace maps `"vision"` to the `sensor` category while its
content is text. The fabric's Stage 0c instrument (Roy-4 co-activation over `MAXIM_EC_TRACE_ACTIVATIONS`) would
therefore count text nodes as sensory.

**Proposed fix (unverified):** cite gap 8, rule 4 and `EncoderKind`, and put the trace mapping in as evidence.

### BF9. SHOULD-FIX: P4 is represented by its withdrawn Stage 2 and not by its 1.0-gating pass

**Where:** draft §2 ("P4's Stage 2 measurements were withdrawn as construction identities");
`docs/plans/archive/substrate_p4_cross_modal_binding.md` banner ("P4 COMPLETE ... Stage 3 ... PASS", CLIP+CLIP+hippo
F1 1.000 vs 0.901; "THIS PHASE GATES 1.0"); `clip_encoder.py` docstring (Oxford Flowers-102).

**Defect.** The Stage 2 withdrawal is true. But P4 completed, and its Stage 3 pass is Maxim's recorded 1.0 evidence
for a visual path. That evidence is class-name retrieval over a labelled image set, through a caption-aligned encoder.
It is the strongest Maxim-side example of a label percept being measured as success, which is exactly lesson 64's
point, and the draft leaves it out.

**Failure scenario.** A Maxim reader cites P4's pass, and the thread turns to the draft's accuracy, not labels.

**Proposed fix (unverified):** cite the Stage 3 pass and what it measured.

### BF10. NIT: Q4 asks what G3 and the relay already decide

**Where:** draft §3 Q4; G3 ("Real concurrency exists only at hardware edges, which post into an inbox the loop
drains"); `thalamic_relay.md` §5.1 item 3, `ReceptorSpec.clock` (derived "realtime" | "turn").

**Defect.** A camera is a hardware edge, and G3 already fixes its pattern. The open question is narrower: is a game
eye on the authoritative world's tick a hardware edge or a pull read? That ties to Overdrive's world-clock draft.

**Proposed fix (unverified):** ask the narrow question.

### BF11. NIT: "evidence transfers" between bodies conflicts with the fabric's per-unit calibration

**Where:** draft §3 Q5; `cross_modal_perception_fabric.md` §D (Layer 2 calibration is "per-unit, never shared").

**Defect.** One image format can be shared. Calibration and optics are per body by Maxim's own rule, and BF7's depth
asymmetry applies too.

**Proposed fix (unverified):** say "one format contract, per-body calibration".

### BF12. NIT: development is absent

**Where:** draft §3; `three_factor_credit_assignment.md` §"Developmental timescale" ("learn at the speed of an infant:
slowly").

**Defect.** Visual development is missing: acuity and contrast sensitivity mature, and critical periods exist. This
bears on BF2(b): what is fixed and what is plastic, and when.

**Proposed fix (unverified):** one question on whether the receptor's early stage has a developmental schedule, and
how a frozen encoder squares with it.

## On the "won't do" items

- **"No label, class or world-side reduction as vision":** holds only if BF2 (the encoder's training signal) and BF7
  (optics and depth) are closed. As written, both leave a path.
- **"Never read from the client's decoration":** holds (O159).
- **"Patch Maxim, or count a game run as evidence outside Maxim's process":** holds.
- **"Treat this draft as Maxim's decision":** holds.

## What I searched in Maxim (`1e5df996e`)

**Read:** `DECISIONS.md` (2026-10-07 grounding entry, G1–G20), `CLAUDE.md` (working principles); plans: the fabric,
`thalamic_relay.md`, `latent_forward_model.md` §2, `grounding.md`, `bio_faithful_roadmap.md`, and in `deferred/`
`three_factor_credit_assignment.md`, `substrate_native_orienting.md`, `modality_resolution_and_alignment.md`,
`perception_pipeline_placement.md`, `mesh_perception_transport.md`; archived `audiovisual_orienting.md`,
`exteroception_interoception_seam.md`, `percept_substrate_v1.md`, `percept_testbed_audit.md`,
`substrate_p4_cross_modal_binding.md`; Exp 43 and the P4 post-mortem; `clip_encoder.py` and its importers,
`similarity/ec.py`, `hippocampus.py`, `perception_agent.py`, `gaze_controller.py`, `gaze_manager.py`.

**Terms grepped** (plans, decisions, briefs, wiring): vision, image, pixel, retina, fovea, saccade, V1, visual
cortex, optic flow, stereo, depth, gabor, "no labels", class vocabulary, YOLO, VisionEncoder.

**Nothing found** on retina, optic flow, stereo or depth as a design topic. "No labels" appears only in the fabric's
§B.
