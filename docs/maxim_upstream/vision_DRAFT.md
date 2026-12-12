# Sight from pixels for every Maxim agent: a visual receptor ahead of the fabric's binding (DRAFT)

**Overdrive id:** OD-C18 (`docs/roadmap.md`, Phase 3, tier C). Overdrive's side is decision O159.
**Venue:** one Maxim issue that carries a proposed `DECISIONS.md` amendment to G4 for its owner, and questions to
`deferred/cross_modal_perception_fabric.md` and `thalamic_relay.md`. If the amendment is taken, a sub-plan follows
through Maxim's three-lens plan review. Nothing here asks Maxim to build anything before its decomposition fence
lifts. Game runs never go on Maxim's ledger.
**Maxim tree read:** `origin/main` `1e5df996e` (2026-12-12). Re-check against a fresh fetch before filing. Review:
`docs/design/reviews/vision_upstream/`.

## 1. The need, in two bodies

The owner's direction (2026-12-11, recorded in Overdrive as O159): vision is built in Maxim, as a system every Maxim
agent has when visual input exists. Overdrive develops its side of the boundary in parallel, and the same system runs
on the owner's Reachy Mini.

- **In the game,** an NPC watches a player carry a red canister into an alley. The world renders a small image from
  the NPC's eye, on the server, from the physical spec. The NPC should come to tell canisters from crates, and this
  alley from the next, from what it saw, not because the world named them.
- **On the Reachy,** the camera sees a mug on a desk. Today the robot's detector can name it "cup", and that name is
  all that reaches memory.

Both bodies need the same thing: image content that enters the substrate as a percept. Neither needs cross-modal
binding to start.

## 2. What Maxim has and plans (searched)

Searched at `1e5df996e`: `docs/plans/` for vision, visual, camera, image, fovea, retina and V1; `DECISIONS.md`;
`src/maxim/models/vision/`, `embodied_runtime/vision_stream.py`, `agents/perception_agent.py`,
`similarity/ec.py` and `memory/`; Maxim issues with "vision" in the title.

- **A camera stack, with nothing visual in the substrate.** `models/vision/engine.py::VisionEngine` and
  `ultralytics_engine.py` detect, track and estimate pose. `embodied_runtime/vision_stream.py::VisionStreamMixin`
  captures and logs. The fabric's audit table says it plainly: vision is "YOLO detections → DefaultNetwork behaviors",
  and reaches the substrate: "No. Nothing visual is encoded into EC at all".
- **The `"vision"` modality holds text.** `agents/perception_agent.py::PerceptionAgent` tags percepts
  `modality="vision"`, and EC and Hippocampus accept `"text"` or `"vision"` (`similarity/ec.py`,
  `memory/hippocampus.py`). `thalamic_relay.md`'s correction of 2026-10-24 (environment S7, citing its §2 gap 8)
  records that this "vision" is a sentence embedding of percept text, live only on a robot with detections. Issue
  #1790 shows the two kinds of percept already sharing one novelty measure.
- **A dormant image encoder.** `models/vision/clip_encoder.py::VisionEncoder` wraps `clip-ViT-B-32` (512-dim) for the
  P4 cross-modal line. No `src/` module imports it; only P4's scripts and tests do. P4's Stage 2 measurements were
  withdrawn as construction identities (`docs/experiments/p4_stage2_v2_post_mortem.md`).
- **The design that owns a vision encoder is deferred.** The fabric's target state adds a "Vision foveal" stream:
  a "NEW fixed pretrained image encoder" into EC `"vision"`, for emergent identity, at its Stage 3, after the Stage 0c
  co-activation test. Its Open decision B asks whether vision needs a pretrained encoder at all or could use a
  hand-built V1 analog, and keeps the pretrained one for now.
- **The trigger.** G4 (2026-10-07) re-keyed the fabric: it revives when "GL3's registry+provenance stage ships AND a
  1.4 rung needs cross-modal binding". `thalamic_relay.md`'s status: GL3.B0 is built (#1201); "GL3.B1 onward still
  waits on the decomposition fence". Its TR27 already leaves the trigger's wording open, in the strict direction (add
  "AND the join the binding needs exists"), decided at GL3.B1.
- **Every percept enters through the registry.** `thalamic_relay.md`'s M39 lint allows EC encoding only from the
  relay. GL3.B1 "lands only with its consumer".
- **A rule against imported alignment.** `latent_forward_model.md` carries G2's four rules; rule 1 reads "No
  pretrained cross-modal weights. No CLIP, ImageBind or any imported alignment."

## 3. The pushback, and the questions

**The argument.** G4 placed a visual encoder inside a plan whose purpose is cross-modal binding, so vision waits for
a rung that needs binding. But seeing is a single-modality need first: an agent in a world of pixels perceives
nothing of what things look like, whatever any rung needs. Binding needs vision; vision does not need binding. Two
bodies now need it, the owner's robot and the game, and the owner has ruled that it is built in Maxim.

**Proposed amendment to G4 (the owner's to take):** the visual receptor (pixels in, an image-content percept out,
through the GL3 registry) is separated from the fabric's binding and gets its own trigger: **GL3.B1 ships**. The
fabric keeps its trigger, and TR27's strict clause, for binding. Design work on the receptor may start now, as paper,
since GL3 itself was designed and reviewed before its code. Its code waits for the fence like every other `src/`
change.

Questions:

1. **The trigger.** Will Maxim's owner split the visual receptor from the fabric's binding, as above? If not, which
   recorded reason keeps a single-modality receptor behind a binding rung?
2. **The modality name.** A pixel receptor's content would land in the modality that holds percept text today. Does the text-of-detections stream get renamed, or does the new receptor take a new modality, and who owns that
   rename?
3. **Rule 1 and the encoder.** The fabric's target encoder is a fixed pretrained network, and the only one in the tree
   is CLIP, which rule 1 names. Does rule 1 bind every receptor or only the forward model's training pairs? If it binds
   every receptor, does Open decision B (a V1 analog, or a vision-only pretrained network without text alignment)
   become the first design question? Overdrive's interest: an encoder trained to align with captions carries word
   categories into what the agent "sees", the label percept that Overdrive's own design refuses (lesson 64).
4. **The clock.** G3 makes tracks logical channels on the loop's clock. A camera and a world renderer produce frames
   at their own rates. Is the visual track's cadence the loop's, with frames as an inbox the loop drains, and who
   picks the frame a tick reads?
5. **The image.** Size, field of view, colour and depth, and whether a fovea is a crop or a retinotopic code, are the
   receptor's contract. Should the Reachy's camera and a game eye be held to one contract, so evidence from one body
   transfers to the other?
6. **A consumer for GL3.B1.** GL3.B1 lands only with its consumer. Could the visual receptor be one, or must it wait
   for GL5's experiment and the forward model's contamination guard?

## 4. What Overdrive brings, and what it won't do

**Brings:**
- **A second body with ground truth.** The game renders each eye deterministically from a physical spec it knows
  exactly, so a stimulus set is reproducible bit for bit, and what is in front of the eye is known without labelling.
  That makes the fabric's "what would falsify what" checks cheap to run: the same object under changed light, two
  objects of one shape and different material.
- **Its cost, measured before any design fixes a resolution.** O159 requires the per-eye render cost to be measured
  first; the numbers go to the sub-plan when they exist. None exist yet.
- **Reachy runs,** by the owner, on the same receptor, under Maxim's own experiment process.

**Won't do:**
- hand an NPC a label, a class or a world-side reduction as "vision": what crosses the boundary is pixels (O159);
- read from the client's decoration: the eye renders the physical spec only;
- patch Maxim, or count a game run as evidence outside Maxim's process (Overdrive's joint plan, link JP1);
- treat this draft as Maxim's decision: the trigger, the modality and the encoder are Maxim's owner's and its review
  lenses'.
