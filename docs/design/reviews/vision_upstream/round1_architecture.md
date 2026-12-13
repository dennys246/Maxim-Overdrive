# OD-C18 vision draft, round 1: Architecture lens

**Reviewed:** `docs/maxim_upstream/vision_DRAFT.md` at `e2ac70a` (branch `phase3/vision-upstream`), with O159,
`boundaries.md` (§4.2–§4.4, §6, §7.3, §8.1), `npcs_and_sem.md` §7, `sem_stimuli.md` (§0–§2, §4, §5, §7) and
`creator_content_note.md` §4. **Maxim read at `1e5df996e` only** (`git show` / `git grep`): `DECISIONS.md`
2026-10-07 (G1–G8), `docs/plans/thalamic_relay.md` (§2, §5.1–§5.3, §6 GL3.B1, §8, §9),
`docs/plans/deferred/cross_modal_perception_fabric.md`, `deferred/perception_pipeline_placement.md`,
`deferred/modality_resolution_and_alignment.md`, `docs/plans/latent_forward_model.md` (rule 1),
`docs/plans/outstanding.md` (M39), `src/maxim/similarity/ec.py`, `src/maxim/memory/hippocampus.py`.

**Verdict:** the main argument, that encoding what is seen doesn't need cross-modal binding first, is sound. The
draft's own sources support it, and the fabric's Stage 0c already needs a foveal encoder before any binding (AR4).
But the draft proposes a seam without saying where pixels cross into Maxim. It also amends one of the three plans
G4 re-keyed and ignores the other two, and one of those two is triggered by the game's own pixel path. Overdrive's
stimulus contract (`sem_stimuli.md`) can't carry an image as written either, and doesn't yet agree with O159.

Counts: **2 BLOCKER, 7 SHOULD-FIX, 2 NIT.**

---

## AR1 (BLOCKER): no path is named for pixels to cross into Maxim, and every path that exists on either side refuses an image

**Location:** draft §3 (the amendment: "pixels in, an image-content percept out, through the GL3 registry"), §4;
Maxim `thalamic_relay.md` §5.2 `ReceptorSpec.encoder` / `EncoderKind`, `AfferentEvent.payload`, §5.3
`registry_for`; Overdrive `sem_stimuli.md` §4.2 `BoundFrame.value`, §4.4 (the push, the thread check),
`boundaries.md` §8.1 (the adapter table), O159.

**Defect.** "Through the GL3 registry" is the only routing the draft states. Every concrete path on either side
refuses an image:
- **Maxim's registry.** `EncoderKind` is a closed `Literal["sensor_sum", "linguistic", "linguistic_affordance",
  "precomputed"]`, and its stamp is persisted (`ec.json` `encoder_provenance`, the bundle manifest), so a pixel
  encoder is a new kind and a persisted-format change. `AfferentEvent.payload` is "tagged by EncoderKind: sensor
  values+ranges | text; JSON-safe", and an image is neither. The registry is *derived* from the sensors declared on
  `Embodiment.root`'s entity tree (TR5, TR21). An SEM sensor is a clamped scalar in `vital_metrics`, written by
  `world_set_axis`, so no declared sensor can be a camera. Today's only "vision" is `PerceptionAgent` text (§2 gap 8).
  The one image source Maxim has, `VisionStreamMixin` / `CaptureManager`, is a realtime capture thread: in G3's
  terms a hardware edge posting into an inbox.
- **Overdrive's membrane.** `BoundFrame.value` is one `float64` per binding (`sem_stimuli.md` §4.2), and the push is
  `world_set_axis(emb, sensor, value)` per binding (§4.4). `boundaries.md` §8.1's SEM membrane surface (`Entity`,
  `Modulator`, `SensorReading`, `ModulatorResult`, `AffordanceSchema`) has no image entry point. O159 hands the
  renderer's placement to the third planning session, so neither the channel nor the adapter has an owner.

The draft does ask about the clock (Q4) and the image (Q5). It never asks whether the receptor is a pull reader or a
push edge, which Maxim surface an embedder calls to hand over a frame, or what an embedder that isn't a robot does.
Without those answers "same system for the Reachy and the game" has no seam to hold to.

**Failure scenario.** Maxim's sub-plan builds the receptor on the image path it has: a camera edge with a capture
thread and wall-stamped frames. Overdrive's worker records a thread-name baseline at `agent_ready` and fails any
agent whose thread set changes at a park (`sem_stimuli.md` §4.4; this is already how `LLMCall` fails every real NPC,
OD-EA7). So every sighted NPC ends `agent_failed(protocol)` at its first park. The wall stamps also break
`boundaries.md` §7.3's "no time field reaches cognition". The other branch: Overdrive, needing a path, encodes pixels
in its worker and writes EC through an encoder call. M39 (`outstanding.md`; "a call to `pattern_complete_or_separate`
... fails unless it is inside the relay module") goes red in Maxim, or Overdrive carries a workaround that CLAUDE.md
forbids.

**Fix (unverified):** add a question that names the crossing: a registered `Receptor` with which encoder kind, push
or pull, and which public Maxim call an embedder uses to hand over a frame on the embedder's clock with no thread of
Maxim's own. Say on Overdrive's side that the image is a new channel beside `BoundFrame` (or a new `BoundFrame`
version), and that `sem_stimuli.md` and `boundaries.md` §8.1 change in the renderer's design.

## AR2 (BLOCKER): G4 re-keyed three plans; the amendment addresses only the fabric, and the game's pixel path fires the placement plan's trigger

**Location:** draft §2 ("Searched ..."; only the fabric is cited among G4's plans), §3 (amendment); Maxim
`DECISIONS.md` G4 bullet 3; `thalamic_relay.md` §9 table; `deferred/modality_resolution_and_alignment.md` banner and
§2; `deferred/perception_pipeline_placement.md` banner, "The stage model", "Correction this plan records".

**Defect.** G4 re-keys three plans together: the fabric (GL3.B1 AND a rung needs binding), **modality resolution
(GL3.B1 alone)** and **placement (GL3.B1 AND a stage is placed across a wire)**. The draft searched neither of the
last two.
- **Modality resolution already revives at exactly the trigger the draft proposes.** It owns per-modality geometry
  and thresholds. `ec.py` has `pattern_complete_threshold = 0.44`, the text path, which `"vision"` uses today.
  `frozen_centroid_modalities = {"interoception", "audio", "world"}` excludes `"vision"`. `_EC_TRACE_MODALITY_TAG_MAP`
  maps `"vision"` to `"sensor"`, and `Hippocampus` accepts only `"text"` or `"vision"`. Q2 ("does the stream get
  renamed ... who owns that rename") is a question for that plan, and the plan isn't cited. Its §0 also already
  records that the fabric's Stage 0b overlaps it.
- **Placement's trigger is fired by the game.** Overdrive renders on the host, and agents run in worker processes
  (`sem_stimuli.md` §4.4). A frame rendered on one process and encoded in another is a "cut after capture"
  (placement's stage model): the payload `mesh_perception_transport.md` shipped as "raw frames never cross the wire",
  which placement demotes to a default with an opt-out. The draft promises Maxim that "the world renders ... on the
  server" and never says that this puts a stage across a wire.

So the draft argues a seam against one third of the decision it amends. Its two other plans either already sit at the
proposed trigger or are triggered by the proposal itself. That also misses CLAUDE.md's "an ask that duplicates a plan
Maxim already has becomes a question to that plan".

**Failure scenario.** Maxim's owner takes the amendment. At GL3.B1, a new visual-receptor sub-plan and the revived
modality-resolution plan both claim the `"vision"` tag's threshold and centroid policy, so there are two owners of
one EC geometry. Overdrive's first sighted-NPC run then ships raw frames across its worker pipe. That fires
placement's trigger with no plan of record and against the transport's default, so the placement type and the
frame transport are designed after the fact around a game that already depends on them.

**Fix (unverified):** search and cite both plans. Turn Q2 into a question to `modality_resolution_and_alignment.md`.
Add a question to `perception_pipeline_placement.md` on where the cut falls for an embedder that renders in another
process, and on whether that is a frame payload or a pre-substrate feature payload.

## AR3 (SHOULD-FIX): the proposed trigger and Q6 contradict each other, and Q6 misreads G8

**Location:** draft §3 ("gets its own trigger: **GL3.B1 ships**") vs Q6 ("Could the visual receptor be [GL3.B1's
consumer]?"); Maxim `DECISIONS.md` G8; `thalamic_relay.md` §6 GL3.B1 "When" and gate 1.

**Defect.** If the receptor's trigger is "GL3.B1 ships", it can't also be what GL3.B1 lands with. G8's consumers are
*consumers of provenance* (GL5's experiment, the forward model's contamination guard). A receptor produces percepts;
it doesn't consume provenance. GL3.B1's gate 1 is a selection golden that is byte-identical over three bodies, and a
new receptor registered in that stage breaks it by construction.

**Failure scenario.** A Maxim reviewer reads Q6 as asking to fold the receptor into GL3.B1. The fenced stage, whose
blast radius already fires T1-6, T1-10 to T1-15 (§7), gains a new EC modality's encoder. The fabric's lens then
rejects the whole amendment as scope creep in GL3.B1, and the split is lost along with Q6.

**Fix (unverified):** keep one trigger. Recast Q6 as "after GL3.B1, does the receptor need its own consumer, and
which (for example the fabric's Stage 0c, AR4)?"

## AR4 (SHOULD-FIX): §2 misplaces the fabric's encoder, and the fovea Q5 asks about is defined on binding's side of the seam

**Location:** draft §2 bullet 4 ("at its Stage 3, after the Stage 0c co-activation test"), Q5 ("whether a fovea is
a crop or a retinotopic code"); Maxim `cross_modal_perception_fabric.md` "Stages" (0c, 3), §B.

**Defect.** Stage 0c reads: "robot orients → **foveal encoder fires on what is centered** → does the `"text"` node
co-activate with a stable `"vision"` node ... **One** new encoder". So the fabric needs the encoder at 0c, its
pivotal pre-revival gate, not after it. That supports the split more strongly than the draft says. It also shows
where the seam actually is: §B defines the fovea as "one canonical region" produced by *orienting* (correspondence
by the body), which is part of the binding mechanism. A receptor whose fovea is designed apart from §B will be
redefined when Stage 3's orient-windowed binding arrives.

**Failure scenario.** The receptor ships with a fixed centre crop. Stage 3 changes it to a gaze-windowed region after
settling. The `"vision"` geometry changes (`encoding_geometry_tag` derives from it), so every stored `"vision"`
node is in a different space, and persisted agents (Overdrive's agent homes, the Reachy's EC) need a migration that
neither plan budgeted.

**Fix (unverified):** correct §2. State the split as "the encoder and its geometry are the receptor's; *where the
fovea points* stays binding's", and ask the fabric whether §B's fovea is a parameter of the receptor or its own.

## AR5 (SHOULD-FIX): both repositories claim resolution and cadence, and Q4 asks what G3 and Overdrive already decided

**Location:** draft Q4, Q5; O159 ("Its cost per NPC per tick is measured before its design fixes a resolution or
cadence"); Maxim `DECISIONS.md` G3, `thalamic_relay.md` §5.1 principle 3, §5.2 `ReceptorSpec.clock`; Overdrive
`npcs_and_sem.md` §7.3, `sem_stimuli.md` §4.1, §4.6 (D14).

**Defect.** O159 lets Overdrive's measurement fix resolution and cadence. Q5 offers size and field of view to Maxim as
"the receptor's contract". Neither says which side wins. Q4 ("is the visual track's cadence the loop's, with frames
as an inbox the loop drains") restates G3 as a question: tracks are logical channels on the loop clock, and edges
post into an inbox drained once per pass. `ReceptorSpec.clock` is already *derived* (`realtime` or `turn`) from the
experience-clock driver. "Who picks the frame a tick reads" is answered on Overdrive's side: a frame is pinned per
agent (`npcs_and_sem.md` §7.3), built every tick and delivered at the cognition rate under D14.

**Failure scenario.** Overdrive measures that 64×64 at the cognition rate is what the tick budget allows. Maxim's
sub-plan freezes 224×224 per pass, the input size of its only encoder (`clip-ViT-B-32`). Overdrive then either renders
at a cost it measured as unaffordable, or resamples on the host, and a host-side resample is a world-side processing
step that the receptor-side contract was meant to own.

**Fix (unverified):** say which side owns which number. One clean split: the embedder declares its eye's resolution
and rate, and the receptor's contract is a minimum and a format. Replace Q4 with the open part only: does a pushed
frame mint a pid per frame or per pass?

## AR6 (SHOULD-FIX): Q5 offers depth and colour handling as image options, against the draft's own "no world-side reduction" and Overdrive's transduction split

**Location:** draft Q5 ("colour and depth"), §4 "Won't do"; O159; Overdrive `sem_stimuli.md` §0 and §1 (the leak
tests), `boundaries.md` §4.3.

**Defect.** A depth channel isn't a physical stimulus at a retina. It's a geometric reduction the world computes and
no receptor senses, which is exactly what §4 says Overdrive won't hand an NPC. Colour has the same problem in a
subtler form. Overdrive's line is "the world computes the physical stimulus at the receptor's site; Maxim
transduces: thresholds, gain, adaptation". Exposure, tone mapping and a camera response curve are transduction.
The draft doesn't say whether the game sends radiance at the eye or camera-style RGB after exposure. The Reachy's
camera applies its own response, so "one contract for both bodies" isn't the same contract unless that is decided.

**Failure scenario.** The game eye ships an exact depth buffer, and NPCs learn from metric depth no human has. Or the
renderer applies auto-exposure while Maxim's receptor adapts as well, and the NPC adapts twice: `boundaries.md`
§4.3's "burned twice" in a new form.

**Fix (unverified):** drop depth from Q5. Add a question about where the photometric line falls (radiance in, or a
camera response in), tied to `sem_stimuli.md` §1's leak tests.

## AR7 (SHOULD-FIX): the "bit for bit" promise outruns Overdrive's determinism contract, and an image from cells depends on the grid

**Location:** draft §4 Brings ("renders each eye deterministically ... reproducible bit for bit"); CLAUDE.md
"Determinism"; `sem_stimuli.md` §5 (lanes), §7.2 (batch invariance, BLAS ban); `boundaries.md` §4.4 (`cell_size_m`
dropped); O159 ("from the physical spec").

**Defect.** Overdrive promises bit-identical state only on one machine; across machines it promises the outcome
class. The renderer has no design yet (O159). Its frames would be recomputed in replay (`sem_stimuli.md` §5) under a
lane keyed by a derivation version that doesn't exist. §7.2 bans BLAS matrix-vector calls and batch `einsum` in
`core/stimuli`, and a renderer probably needs them. The draft also says "from the physical spec", while damage, char
and glow live in fields. A render from cells changes with the grid spacing, and that is the leak `boundaries.md` §4.4
closed by dropping `cell_size_m`.

**Failure scenario.** Maxim pre-registers the "same object under changed light" check using game stimuli made on
the Mac mini. The Linux CI rerun produces different bytes, so the pre-registered stimulus hash fails, and the
evidence is unusable under Maxim's process. Or NPCs on 0.1 m and 0.2 m grids form different `"vision"` clusters for
the same crate.

**Fix (unverified):** promise "deterministic on one recording environment; outcome class across machines and grids",
and say that the renderer's design (third planning session) owns the image's grid independence and its digest lane.

## AR8 (SHOULD-FIX): "what crosses as sight" has four restatements and no owning design section, and the stimuli owner still says something else

**Location:** O159 (`owner_section: []`); `creator_content_note.md` §4 prose and the Q8 row; `roadmap.md` OD-C18 row;
draft §1 and §4; `sem_stimuli.md` §2.2 ("radiance after line of sight from **surface** temperatures only
(`luminance` the EARN stopgap)").

**Defect.** CLAUDE.md's one-owner rule: the pixel contract (rendered per eye, on the server, from the physical spec,
deterministic, never from decoration) is restated in four places, and no design section owns it.
`sem_stimuli.md`, which owns what crosses to NPCs, still freezes light as scalar later rows (radiance, and a
`luminance` stopgap). It wasn't amended by O159.

**Failure scenario.** The third planning session designs the renderer from O159, while the next stimuli fold adds the
`luminance` row §2.2 promises. NPCs get light twice, as an image and as a scalar row, with different clocks and
lanes. Or an edit to one copy (the deterministic clause after AR7) leaves the other three stale.

**Fix (unverified):** name the owning section (the renderer's design, or a `sem_stimuli.md` amendment), and replace
the restatements with links. Mark §2.2's luminance and radiance rows as superseded by, or subordinate to, it.

## AR9 (SHOULD-FIX): nothing tracks the long wait on Overdrive's side, which leaves room for a workaround

**Location:** draft §3 ("Its code waits for the fence"), §4; `roadmap.md` OD-C18 (trigger: "the third planning
session places the world's renderer"); CLAUDE.md "A future bar is tracked", "A fix ships with a caller".

**Defect.** The receptor can't exist before the fence lifts, GL3.B1 ships (with its own provenance consumer), and a
sub-plan passes review. The draft and the roadmap row name no strict red gate, flip trigger or interim rule for
Overdrive: what NPCs perceive of appearance until then, and that no Overdrive-side encoder stands in for one.
O162 already says "NPCs perceive no appearance until sight exists". The draft doesn't carry that as its interim
contract.

**Failure scenario.** The renderer is built in Phase 6 with no Maxim reader, so it is capability without a caller.
A slice then needs NPCs to tell crates from canisters, and the cheapest path is a host-side classifier feeding text
percepts. That is the label percept O159 refuses, now in the game, and it works around Maxim.

**Fix (unverified):** state the interim rule (O162's "no appearance until sight") in §4's Won't-do. Add a Phase 3 row
trigger (GL3.B1 merged in Maxim) and the strict red gate the future-bar rule requires.

## AR10 (NIT): the amendment changes wording that Maxim keeps in several places

**Location:** draft §3; Maxim `thalamic_relay.md` §9 ("This wording is the one used everywhere (banners, README,
roadmap, grounding.md)"), `perception_pipeline_placement.md` banner (the Dormant `src/` docstring).

**Defect.** The amendment would have to be applied at every site the trigger wording appears. The draft doesn't list
those sites, so the proposal underestimates its own edit.

## AR11 (NIT): the roadmap row and the draft cite different Maxim revisions

**Location:** `roadmap.md` OD-C18 ("Read at Maxim `b96c6bc09`") vs draft header (`1e5df996e`). The row also
paraphrases the draft's asks, a second copy that will drift. Cite the draft's revision and link the draft for the
asks.

---

**Checked with no finding:** rule 1's quote (`latent_forward_model.md:163`, "No CLIP, ImageBind or any imported
alignment") is accurate, and Q3 puts it to Maxim correctly. M39's scope matches the draft's "every percept enters
through the registry". GL3.B1's fence and "lands only with its consumer" status are as the draft says. The draft asks
Maxim to build nothing before the fence and places the decisions with Maxim's owner, so it doesn't propose working
around Maxim's process. AR1 and AR9 are about the gaps that would push Overdrive to work around it.
