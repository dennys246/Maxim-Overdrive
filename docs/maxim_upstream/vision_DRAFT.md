# Sight from pixels for every Maxim agent: questions to the plans that gate a visual receptor (DRAFT)

**Overdrive id:** OD-C18 (`docs/roadmap.md`, Phase 3, tier C). Overdrive's side is decision O159.
**Venue:** one Maxim issue for Maxim's owner, with questions to the plans that own each part. It carries #1810's Q2
forward ("Does G4's trigger cover a game's need?"): that question assumed a game with no camera, and O159 has since
given the game pixels, so #1810 gets a comment saying that this issue supersedes its Q2 and the routing half of its
Q3, and that its identity questions stand. If the owner re-keys a
trigger, the vision work follows as a sub-plan through Maxim's three-lens plan review. Nothing here asks Maxim to
build anything before its decomposition fence lifts. Game runs never go on Maxim's ledger.
**Done when:** Maxim's owner records a G-numbered entry on the trigger (Q1), or declines it with a reason, and each of
Q2 to Q6 is answered in its owning plan or recorded there as open with a trigger.
**Why now, not at GL3.B1 (where `thalamic_relay.md` §11 asks TR27):** paper may start before code, as GL3's own did,
and Overdrive's third planning session places the world's renderer; it needs to know which Maxim surface the image
crosses into.
**Filed:** Maxim #1967 (2026-12-12), with a comment on #1810. **Maxim tree read:** `origin/main` `1e5df996e` (2026-12-12),
re-checked at `2247994bd` before filing: the cited files were unchanged. Review:
`docs/design/reviews/vision_upstream/`.

## 1. The need, in two bodies

The owner's direction (2026-12-11; Overdrive O159): vision is built in Maxim, as a system every Maxim agent has when
visual input exists. Overdrive develops its side of the boundary in parallel, and the same system runs on the owner's
Reachy Mini.

- **In the game,** an NPC watches a player carry a red canister into an alley. The world renders a small image from
  the NPC's eye, on the server, from the physical spec. The NPC should come to tell canisters from crates, and this
  alley from the next, from what it saw, not because the world or an encoder named them.
- **On the Reachy,** the camera sees a mug on a desk. Today a detector's label can reach memory, and nothing of what
  the mug looks like does.

Both bodies need image content entering the substrate as a percept. Neither needs cross-modal binding to start.

## 2. What Maxim has and plans (searched)

Searched at `1e5df996e`: `docs/plans/` (active, `deferred/`, `archive/`) and `docs/experiments/` for vision, visual,
image, pixel, camera, fovea, retina, saccade, V1, depth, "no labels" and `VisionEncoder`; `DECISIONS.md`;
`src/maxim/models/vision/`, `embodied_runtime/vision_stream.py`, `agents/perception_agent.py`, `similarity/ec.py`,
`memory/hippocampus.py`, `attention/gaze_controller.py`; issues mentioning the fabric, G4 or vision (#1790, #1810).

**What exists.**
- A camera stack with nothing visual in the substrate: `models/vision/engine.py::VisionEngine` detects, tracks and
  estimates pose; `embodied_runtime/vision_stream.py::VisionStreamMixin` captures and logs. The fabric's audit table:
  vision reaches the substrate "No. Nothing visual is encoded into EC at all".
- A `"vision"` tag over text. `agents/perception_agent.py::PerceptionAgent` tags percepts `modality="vision"`; read
  in the code (not run), what such a percept encodes on the `MemoryHub` path is transcript text carried on a
  vision-sourced percept, not detection labels and not image content. The relay's 2026-10-24 correction (§9, citing
  §2 gap 8) records "vision" as percept text, and gap 8 says to leave it "until a vision receptor exists". EC's
  modality is an open string; `ec.py::_EC_TRACE_MODALITY_TAG_MAP` maps `"vision"` to `sensor`, so the fabric's Stage
  0c instrument would count these text nodes as sensory. Hippocampus's cross-modal retrieval accepts only `"text"` or
  `"vision"`. #1790 shows text and detection percepts sharing one novelty measure.
- Detections counted as vision. G4's premise counts "DN vision" among five live perception sources, and the relay's
  §5.4 track table maps "vision detections" to `extero_detail`, "V1→IT".
- A dormant image encoder. `models/vision/clip_encoder.py::VisionEncoder` wraps `clip-ViT-B-32`; no `src/` module
  imports it. P4 used it: Stage 2's v1 and v2 conclusions were withdrawn as construction identities and v3 measured
  no lift; Stage 3 passed and gated 1.0 (`archive/substrate_p4_cross_modal_binding.md`), measuring class-name
  retrieval over a labelled image set through a caption-aligned encoder.

**What gates a visual encoder: two plans, two triggers.**
- `deferred/substrate_native_orienting.md` sequences vision **before** binding: "Phase 2 — sim → hardware, VISUAL"
  (P1: a vision encoder clustering real images into EC `"vision"`, Exp 43's prerequisite), drive-level fusion in 3a
  with no binding, and binding only in 3b. It is deferred on the 2026-09-19 trigger, "a second robot body physically
  exists". **G4 kept that trigger on purpose:** "The robot hardware factory (`deferred/second_body_staging.md` Stage B,
  the orient line, the microduck) keeps its physical-robot trigger, because Minecraft is not a `maxim.robots` controller"
  (relay §9: "Unchanged"). Neither the game nor Minecraft can fire it. Exp 43's P1 names a "CLIP/ResNet-class"
  encoder, and the phase rests on a `PerceptSource`, the ingress before the registry.
- `deferred/cross_modal_perception_fabric.md` placed "a NEW fixed pretrained image encoder" in its rev 2 (2026-08).
  Its pivotal Stage 0c builds that foveal encoder and runs on the Reachy (relay §9). G4 (2026-10-07) re-keyed its
  trigger to "GL3's registry+provenance stage ships AND a 1.4 rung needs cross-modal binding"; TR27 leaves a stricter
  wording open at GL3.B1.

**The other two plans G4 re-keyed.**
- `deferred/modality_resolution_and_alignment.md` revives on GL3.B1 alone, and owns per-modality geometry and
  thresholds (today `"vision"` uses the text path's `pattern_complete_threshold` and is not among
  `frozen_centroid_modalities`).
- `deferred/perception_pipeline_placement.md` revives on GL3.B1 AND a stage placed across a wire. Whether a game
  that renders on its host and runs agents in worker processes places one depends on where the cut falls (Q3).

**What GL3.B1 is and when it lands.** `thalamic_relay.md`: GL3.B0 is built (#1201); GL3.B1 waits on the decomposition
fence and the post-fence resume stage, and lands only with a consumer **of provenance** (G8: GL5's experiment or the
forward model's contamination guard). Its `ReceptorSpec.encoder` is a closed, persisted `EncoderKind`
(`sensor_sum`, `linguistic`, `linguistic_affordance`, `precomputed`); `AfferentEvent.payload` is JSON-safe sensor
values or text; receptors derive from a body's declared sensors. M39, the lint that keeps EC encoding inside the
relay, lands with GL3.B1 and is a process invariant until then. G3: tracks are logical channels on the loop clock,
hardware edges post into an inbox, and one receptor may fan out onto several tracks.

**The encoder stance.** The fabric: "Fixed pretrained encoder at the sensory boundary: YES. Already the house
pattern", with Open decision B asking whether a hand-built V1 analog could serve instead.
`deferred/three_factor_credit_assignment.md`: "Fixed encoders at the sensory boundary stay fixed". `latent_forward_model.md`
rule 1: "No CLIP, ImageBind or any imported alignment"; its next sentence keeps sentence-transformers as "runtime
infrastructure for the word block only". Exp 43 Probe 4: "The substrate's generalization is exactly as good as the
embedding geometry it's handed."

## 3. The pushback, and the questions

**The argument.** Single-modality vision is already sequenced before binding, in the orienting plan, and G4 kept
that plan on its physical-robot trigger for the robot-factory argument: don't design a robot controller from one
robot. That argument covers the plan's motor half ("bearing → motor loop", "Reachy turns toward people"). It does not
cover P1, which is offline clustering of images and needs no robot, nor a visual receptor, which is perception, the
argument G4 moved to capability triggers; the relay's own §9 row for the orient line adds that "the grounding
line's Receptor is a percept receptor, not this plan's robot 'engine seam'". The split into a motor half and a
perception half is this draft's reading, not G4's. The fabric's encoder is held back by a binding rung, though its Stage 0c
builds the encoder as the instrument of the co-activation test that earns binding. Two bodies now need sight, and
the owner has ruled that Maxim builds it.

**Evidence from Overdrive, and its limits.** The game cannot yet show an NPC failing to tell two physically different
objects apart for want of sight, because its renderer is unbuilt. What it can show is lesson 64: the first draft of
its creator-content design handed NPCs a declared appearance vocabulary, review found that a label, and O159 chose
pixels so that no label crosses. Maxim's records count three label routes as vision (DN vision in G4, detections as
"V1→IT", P4's class-name retrieval), and a frozen encoder trained on labels would add a fourth.

1. **The triggers (Maxim's owner; G4, `substrate_native_orienting.md`).** Will the owner split the orienting
   plan's Phase 2 three ways, as Maxim already gives deferred plans per-item triggers (`deferred/behavior_tiers.md`,
   `deferred/retro_tagging_extensions.md`)?
   - **P1**, offline image clustering with no robot, waits only on Q2's answer and runs through Maxim's
     pre-registration process, so its result informs the receptor's design instead of following it.
   - **A visual receptor**, routed through the registry rather than a `PerceptSource`, revives on the capability
     trigger G4 gave modality resolution. If it is pulled, that is GL3.B1 (behind the fence, the resume stage and
     G8's consumer of provenance); if it is pushed, as a camera or a game eye on its own clock likely is, it waits
     for GL3.B3's edge inbox, which also needs GL2a and GL2b. Push or pull is Q3's.
   - **The motor half** keeps G4's physical-robot trigger, and 3b and the fabric's binding keep theirs.
   Both P1's encoder and the receptor's wait on Q2; if the owner keeps the current stance there, a label-trained
   encoder returns by that explicit ruling, not by default. Vision's first consumer is Q6.
2. **The encoder's training signal (the fabric's Open decision B, three-factor's fixed-encoder stance, rule 1).** An
   encoder's geometry is set by what trained it: caption-aligned (CLIP), label-supervised (an ImageNet classifier),
   self-supervised on unlabelled images (whose corpus may still be curated by category), or hand-built (a V1
   analog). Under a frozen encoder, no experience can teach
   a distinction the encoder doesn't already carve (Probe 4), so the first two put word categories into what an
   agent can ever see. Does Maxim take only the last two, naming the self-supervised corpus as a divergence? And how
   does a fixed stage square with sight that is learned: a fixed early stage with plastic stages above it (as V1
   largely settles after its critical period while inferotemporal cortex keeps learning; adult V1 keeps some
   plasticity, so a fixed early stage is an approximation), and on what developmental schedule?
3. **The crossing (`thalamic_relay.md` §5.2, `perception_pipeline_placement.md`).** Which `EncoderKind` carries
   pixels, and is the receptor a pushed edge or a pulled read? Which public Maxim call does an embedder use to hand
   over a frame, on the embedder's clock, with no thread of Maxim's own? For an embedder that renders in another
   process, is the cut a frame payload or a pre-substrate feature payload, and does either count as a stage placed
   across a wire under the placement plan's trigger? Does a pushed frame mint a pid per frame
   or per pass?
4. **The modality and its dynamics (`modality_resolution_and_alignment.md`, relay gaps 8 and 9, rule 4).** Is the
   `"vision"` tag over transcript text a defect to fix now, as its own issue? Does image content take a new modality
   name, given rule 4 ("the EC's existing modalities are not edited")? A per-tick image stream is the dense stream
   the fabric's drift lesson warns about: frozen or running-mean centroids, at what threshold? Stage 0b(ii)'s
   visibility floor (~0.11) applies once images split into many clusters, and the seam plan's open "operant credit target
   under MULTIPLE exteroceptive channels" (`archive/exteroception_interoception_seam.md`) fires once vision ships. Should detections move off "V1→IT", to a language
   track or a `reported` kind?
5. **The image and the gaze (the fabric §B, §D; relay §5.4).** Who owns which number: the eye's sampling layout and
   rate are anatomy the body declares, as Overdrive's stimulus design treats receptor sites, and rendering onto that
   layout is the world's job; pooling or resampling to an encoder's input size is transduction, Maxim's. Does the
   receptor accept a declared layout and state only a minimum and a format? Where does the photometric line fall:
   radiance at the eye, with exposure, noise and adaptation as Maxim's transduction, or a camera response applied
   before? Is the fovea a parameter of the receptor, with where it points left to binding (§B's correspondence by
   orienting), and is gaze an action the body executes? Does one receptor fan out to the `reflex` and `extero_detail`
   tracks under G3? One format contract for both bodies, with calibration per body (§D)?
6. **The consumer (G8; G13's GL5; the orienting plan).** After GL3.B1, which consumer earns the receptor: the
   fabric's Stage 0c, GL5's acquired-equivalence design (authored items whose sensed readings and consequences
   disagree), or the orienting plan's visual consumer? Its "turns toward people" needs bearing, which a visual receptor's
   position code supplies from where a thing falls in the image (the reflex fan-out Q5 asks about), so it serves
   the game eye as well as the Reachy.

## 4. What Overdrive brings, and what it won't do

**Brings:**
- **A second body with known ground truth.** The game renders each eye from a physical spec it knows exactly, so a
  stimulus set is reproducible: bit-identical on one recording environment, the same outcome class across machines
  and grid spacings. That makes the fabric's falsification checks cheap: one object under changed light, two objects
  of one shape and different materials. The ground truth stays on the evaluation side, outside the agent: never a
  record written into it, never a training target, never credit. (G16's `apparatus` kind marks harness writes into an
  agent, which this is not.)
- **Its cost, measured before any design fixes a resolution.** O159 requires the per-eye render cost first; none is
  measured yet.
- **Reachy runs,** by the owner, on the same receptor, under Maxim's experiment process.

**Won't do:**
- hand an NPC a label, a class, a depth buffer or another world-side reduction as "vision": what crosses is a
  rendered image through an optics model the renderer's design states;
- read from the client's decoration: the eye renders the physical spec only;
- stand in for the receptor: until Maxim's visual receptor exists, NPCs perceive no appearance (O162), and no
  Overdrive-side classifier or encoder feeds them text about what they see;
- patch Maxim, or count a game run as evidence outside Maxim's process (Overdrive's joint plan, link JP1);
- treat this draft as Maxim's decision: the triggers, the encoder and the modality are Maxim's owner's and its review
  lenses'.

**Overdrive's side of the contract** is the renderer's design, which the third planning session places: the image's
format, optics, determinism and grid independence, its digest lane, and the channel the image takes (beside `BoundFrame` or as a new version of it). It amends
`sem_stimuli.md` §2.2's scalar light rows and `boundaries.md` §8.1's membrane surface when it lands.
