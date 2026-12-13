# OD-C18 vision draft, round 1: Executor

**Reviewed:** `docs/maxim_upstream/vision_DRAFT.md` and its `docs/roadmap.md` row (OD-C18), at branch head `e2ac70a`.
**Maxim tree:** read only at `1e5df996e` (2026-12-12 13:31 -0700), with `git show`, `git grep` and `git ls-tree`;
issues read with `gh issue view` / `gh issue list` (nothing posted). No Maxim code was run: every `src/` verdict
below is a code-read, and says so where it matters.

## Claim table

| # | Claim (draft §) | Verdict | Evidence at `1e5df996e` |
|---|---|---|---|
| C1 | `models/vision/engine.py::VisionEngine` and `ultralytics_engine.py` detect, track and estimate pose (§2) | CONFIRMED | `engine.py:157` "Abstract interface for vision detection and pose estimation"; `ultralytics_engine.py:8-9` "YOLOv8 detection + ByteTrack tracking and pose estimation" |
| C2 | `embodied_runtime/vision_stream.py::VisionStreamMixin` captures and logs (§2) | CONFIRMED | `vision_stream.py:4,20` "vision event logging via segmentation model inference", `VisionEventLogger` |
| C3 | Fabric audit table: vision is "YOLO detections → DefaultNetwork behaviors", reaches substrate "No. Nothing visual is encoded into EC at all" (§2) | CONFIRMED | `cross_modal_perception_fabric.md:138`, verbatim |
| C4 | `PerceptionAgent` tags percepts `modality="vision"` (§2) | CONFIRMED | `perception_agent.py:261,410,465` |
| C5 | "EC and Hippocampus accept `"text"` or `"vision"`" (§2) | WRONG (half) | Hippocampus: `hippocampus.py:1985` `retrieve_cross_modal` refuses anything but `text`/`vision`. EC: the modality is an open string; only a docstring (`ec.py:753`) says "text" or "vision", and `thalamic_relay.md` §2 gap 9 lists EC tags `interoception/audio/world/text/vision` |
| C6 | `thalamic_relay.md`'s 2026-10-24 correction (environment S7, citing §2 gap 8): "vision" is a sentence embedding of percept text, live only on a robot with detections (§2) | CONFIRMED | `thalamic_relay.md` §9 (lines 2053-2056); gap 8 at line 314 |
| C7 | Issue #1790 shows the two kinds of percept sharing one novelty measure (§2) | CONFIRMED | #1790 (open): `_compute_novelty` is a Jaccard over vision `track_id` sets, applied to text percepts too |
| C8 | `clip_encoder.py::VisionEncoder` wraps `clip-ViT-B-32` (512-dim) for P4 (§2) | CONFIRMED | `clip_encoder.py:1-6` |
| C9 | No `src/` module imports it; only P4's scripts and tests do (§2) | CONFIRMED | `git grep` over `src scripts tests`: importers are `scripts/p4_*.py`, `tests/substrate/p4_build_and_bind.py`, `tests/unit/test_clip_encoder.py`; `scripts/lint_http_surface.py:83` names the path, not an import; `models/vision/__init__.py` re-exports nothing |
| C10 | P4's Stage 2 measurements were withdrawn as construction identities (§2) | WRONG (partly) | `p4_stage2_v2_post_mortem.md`: v1 and v2 conclusions withdrawn as construction identities; status line: "RESOLVED (2026-04-16). Stage 2 v3 ran an honest measurement ... Option 2 lift = 0 ... DEFER". v3 is not withdrawn |
| C11 | Target state: "Vision foveal", "NEW fixed pretrained image encoder" into EC `"vision"`, for emergent identity (§2) | CONFIRMED | fabric line 198 |
| C12 | ...at its Stage 3, after the Stage 0c co-activation test (§2) | WRONG | Stage 0c itself uses the encoder: "robot orients → foveal encoder fires on what is centered → does the `"text"` node co-activate with a stable `"vision"` node ... **One** new encoder" (fabric line 365). Stage 3 (line 368) adds orient-windowed binding and attention around it. Relay §9: 0b/0c "run on the Reachy" |
| C13 | Open decision B asks pretrained vs hand-built V1 analog, keeps pretrained for now (§2) | CONFIRMED | fabric lines 461-467 |
| C14 | G4 (2026-10-07) re-keyed the fabric to "GL3's registry+provenance stage ships AND a 1.4 rung needs cross-modal binding" (§2) | CONFIRMED | `DECISIONS.md` 2026-10-07 entry, G4, verbatim; fabric banner lines 4-8 |
| C15 | Relay status: GL3.B0 built (#1201); "GL3.B1 onward still waits on the decomposition fence" (§2) | CONFIRMED | `thalamic_relay.md` lines 3-7, verbatim |
| C16 | TR27 leaves the trigger's wording open, strict direction "AND the join the binding needs exists", decided at GL3.B1 (§2) | CONFIRMED | `thalamic_relay.md` §11 TR27 (line 2127): At = GL3.B1, recommendation strict. §11's heading: "each asked at the named stage's start" |
| C17 | M39 lint "allows EC encoding only from the relay" (§2) | WRONG (tense, scope) | M39 is planned: `scripts/lint_relay_only_encode.py` and `src/maxim/perception/` do not exist at `1e5df996e`; the lint "lands in the GL3.B1 PR", allows `perception/` **plus an allowlist** of current callers, scans `src/maxim/` only; "Until GL3.B1 ships: process invariant" (line 1453) |
| C18 | GL3.B1 "lands only with its consumer" (§2, Q6) | WRONG (misquote, and the qualifier matters) | Heading: "(lands with its consumer)"; text: "only together with a consumer **of provenance** (owner decision G8): GL5's experiment, or the forward model's contamination guard" (line 1604). `DECISIONS.md` G8 names those two consumers |
| C19 | `latent_forward_model.md` carries G2's four rules; rule 1 reads "No pretrained cross-modal weights. No CLIP, ImageBind or any imported alignment." (§2) | CONFIRMED | `latent_forward_model.md:163`, verbatim; it continues "Sentence-transformers stays runtime infrastructure for the word block only." G2 in `DECISIONS.md` |
| C20 | Search scope: issues with "vision" in the title (§2) | CONFIRMED but insufficient | `gh issue list --search "vision in:title"` returns only #1790. #1810 (Overdrive's own, "Fabric §B questions", open) has no "vision" in its title; see EX1 |
| C21 | "G4 placed a visual encoder inside a plan whose purpose is cross-modal binding" (§3) | WRONG | The encoder was placed by the fabric's rev 2 (2026-08, "Vision as its **own encoder** → EC directly", line 97). G4 re-keyed the trigger; it placed nothing |
| C22 | Q2: the `"vision"` modality holds "the text-of-detections stream" (§3) | UNSUPPORTED (code-read contradicts) | `PerceptionAgent`'s three vision builders set `detections` but no `content`; `transcript_chunk` is `None` in `_on_captured_frame`/`process_captured_frame`, and in `_build_percept` holds the transcript only when the chunk is not new (a stale transcript on a vision-sourced percept). `MemoryHub.on_percept_received` returns when `transcript_chunk or content` is empty. So what lands under EC `"vision"` on this path is transcript text, not detection labels. Detection labels reach ATL by a different path (#1810 item 3) |
| C23 | Q4: G3 makes tracks logical channels on the loop's clock (§3) | CONFIRMED, and already answers half of Q4 | G3: "Real concurrency exists only at hardware edges, which post into an inbox the loop drains" |
| C24 | Draft read at `1e5df996e` (2026-12-12) | CONFIRMED | commit date 2026-12-12 |
| C25 | Overdrive citations: O159, lesson 64, JP1 | CONFIRMED | `docs/design/decisions/npcs_and_sem/O159-...md`, `docs/lessons/64-...md`, `joint_plan_DRAFT.md` JP1 row |

Totals: 25 claims; 15 CONFIRMED (two with a caveat), 7 WRONG in whole or part (C5, C10, C12, C17, C18, C21, and
C22's premise), 1 UNSUPPORTED (C22).

## Findings

### EX1 BLOCKER: Q1 repeats an open Overdrive question, #1810 Q2, and neither cites it

**Location:** `vision_DRAFT.md` §2 (search scope), §3 Q1 and the venue line.
**Defect:** #1810 (filed 2026-11-25 from Overdrive's `person_reid_DRAFT.md`, open, no reply at the time of reading)
already asks, as its Q2: "Does G4's trigger cover a game's need? ... Overdrive's need is single-modality identity on
the SEM path, with no camera. Does it count, does it need its own trigger, or does it wait for the fabric as it
stands?" Its Q3 asks which route (registry channel vs §B's own encoder). Q1 and Q6 here ask the same of the same
decision in the same plan. The draft's issue search used "vision" in the title, which misses #1810. Overdrive's
own rule (CLAUDE.md, "Search Maxim before proposing to it") makes an ask that duplicates an existing one a question
to it, not a new item, and Maxim's `CONTRIBUTING.md` §Issues warns against noise issues.
**Failure scenario:** Maxim's owner gets two open Overdrive issues asking whether a single-modality need can split
from G4, one framed by identity (#1810) and one by pixels (this), answers one, and the other stays open or gets a
contradictory answer. A Maxim session triaging either sees no link and re-derives the context. Worse, #1810's Q2
says "with no camera", the opposite premise of this draft's pixel renderer (O159), so the two are inconsistent on the
record.
**Fix (unverified):** cite #1810 in §2; either post Q1 as a comment on #1810 that updates its Q2 with O159 (the game
now renders pixels, so the need is the same as the Reachy's) or file this issue as superseding #1810's Q2 and Q3,
and say so in both. Add "issues referencing the fabric or G4" to the search terms.

### EX2 BLOCKER: the proposed trigger's real timing is hidden, and Q6 misreads G8

**Location:** §3 "Proposed amendment" ("**GL3.B1 ships**", "Its code waits for the fence like every other `src/`
change"), §2 last two bullets, Q6.
**Defect:** "GL3.B1 ships" is not a new trigger: G4 names GL3.B1 as "GL3's registry+provenance stage", so the
proposal is the fabric's first conjunct with the binding conjunct dropped. It is also already the whole trigger of
`deferred/modality_resolution_and_alignment.md` (G4). GL3.B1 does not wait only for the fence: G8 and relay §6
GL3.B1 say it lands "only together with a consumer of provenance: GL5's experiment, or the forward model's
contamination guard", and relay §8's row adds the post-fence resume stage (G17's pid and sequencer). So under the
amendment the receptor waits for the fence AND the resume stage AND GL5's experiment or `latent_forward_model.md`'s
guard. The draft's sentence "Its code waits for the fence like every other `src/` change" understates that. Q6 then
asks whether the receptor "could be one" of GL3.B1's consumers, but G8's consumer is a consumer of provenance; a
receptor is a producer. Making it one is an amendment of G8, which the draft doesn't name.
**Failure scenario:** Maxim's owner accepts the amendment believing vision is unblocked when 1.3.6's decomposition
slices land (`release_1_3_6.md` targets 2026-12-18); the receptor then sits behind GL5 with no date, and Overdrive's
third planning session (the roadmap row's trigger) schedules a renderer against a receptor that cannot land.
Alternatively the owner answers Q6 "yes" without realising it overturns G8's reason (the registry never lands
without something that reads provenance).
**Fix (unverified):** state the full chain (fence, resume stage, G8's consumer) next to the proposed trigger; say
plainly that it equals `modality_resolution_and_alignment.md`'s trigger; rewrite Q6 as a G8 question: "may a
receptor whose percepts carry provenance (camera `experienced`, game eye `experienced` or a new kind) count as
GL3.B1's consumer, amending G8, or does vision wait for GL5 / the guard?" Fix the misquote (C18).

### EX3 SHOULD-FIX: the fabric's vision encoder enters at Stage 0c, on the Reachy, not after it, and G4 did not place it

**Location:** §2 "The design that owns a vision encoder is deferred" (C12); §3 "The argument" (C21).
**Defect:** see C12 and C21. The fabric's pivotal test (0c) is the first build of the foveal encoder, and relay §9
says 0b/0c "never needed a second body ... they run on the Reachy". The argument's first sentence attributes to G4
a placement the fabric's rev 2 made.
**Failure scenario:** a Maxim reviewer answers "the encoder isn't behind binding: it's built in 0c, the test that
earns binding, on the Reachy", and the pushback reads as not having read the stage table. That fact actually helps
the draft (the owner's robot is where 0c runs), but only if stated correctly.
**Fix (unverified):** "The fabric builds its foveal encoder in Stage 0c, the co-activation test that earns
binding, run on the Reachy; G4 re-keyed that plan's trigger, so the encoder waits for a binding rung."

### EX4 SHOULD-FIX: existing Maxim design the questions should cite or be addressed to

**Location:** §2 and Q2, Q4, Q5.
**Defect:** missed or unused material that already answers part of the questions:
- `deferred/modality_resolution_and_alignment.md`: re-keyed by the same G4 to "GL3.B1 ships" alone, and a stated
  prerequisite of the fabric (its status line). A new modality's discriminability and threshold are its subject.
- `thalamic_relay.md` §5.4's proposed `extero_detail` track (bio mapping "V1→IT"; emitters "vision detections";
  latency 1 pass; refractory/coalesce "0 / latest"; "enter only with a consumer"), repeated in `grounding.md`'s track
  table (line 256). With G3's inbox rule (C23) this answers most of Q4: the loop's cadence, frames as an inbox, the
  latest frame per pass. What stays open is only whether "latest" suits a world renderer that can render on demand.
- Relay §2 gap 8: "Leave it alone until a vision receptor exists, and name it on the wiring page" is Maxim's
  current answer-in-waiting to Q2; Q2 should be put to gap 8, and gap 9 (three modality vocabularies, the lossy
  `_SUBSTRATE_MAP`) is the same question's other half.
- Fabric §B: "One canonical region, not N detections" and "'center' is a coarse region (FOV ~60–70°)" already fix
  part of Q5's fovea question.
- For Q3: the fabric's "Fixed pretrained encoder at the sensory boundary: YES. Already the house pattern
  (`LinguisticEncoder`)", Open decision C / `three_factor_credit_assignment.md` ("no pretrained-weight updates"),
  and rule 1's own second sentence ("Sentence-transformers stays runtime infrastructure for the word block only"),
  which shows rule 1 already distinguishes an imported alignment from a runtime encoder.
**Failure scenario:** Maxim answers Q4 and Q5 with "see §5.4 and §B", a round trip spent; or the owner rules on
the modality name (Q2) without the gap 8/9 context and creates a fourth vocabulary.
**Fix (unverified):** cite each, and narrow Q4 to "is `extero_detail`'s latest-per-pass right for a renderer that
can render on demand?" and Q5 to what §B leaves open (pixel size, colour, depth, one contract for both bodies).

### EX5 SHOULD-FIX: Q2's "text-of-detections stream" is not what the code carries

**Location:** Q2; also §2's "this 'vision' is a sentence embedding of percept text" (accurate as quoted) as the
draft paraphrases it.
**Defect:** C22. On the `PerceptionAgent` → `MemoryHub` path, a detection-only percept has no text and is not
encoded; a vision-sourced percept that carries a stale transcript is encoded under `"vision"` with the transcript's
words. Detection class names do not become the EC `"vision"` text on this path. This is a code-read at
`1e5df996e`, not a run; I did not trace every `Percept` producer (sim sources may set `content` with a SIGHT tag;
`git grep` found no `SensoryModality.SIGHT` producer outside `perception_agent.py`).
**Failure scenario:** Maxim's owner rules "rename the text-of-detections stream to `vision_label`"; the stream
being renamed is actually mis-tagged speech, so the rename preserves a different defect under a new name, and a
Maxim session later finds the issue's premise false.
**Fix (unverified):** describe it as "a `"vision"` tag over percept text (on the `PerceptionAgent` path, a stale
transcript on a vision-sourced percept; code-read)" and ask whether that is a defect to fix now (an issue of its
own, with a done state) separately from the naming question. Ideally confirm with a run of `PerceptionAgent` plus
`MemoryHub` with `MAXIM_SUBSTRATE_PATH=1` (CLAUDE.md, "Run Maxim when integration needs it").

### EX6 SHOULD-FIX: no done state, and the timing departs from TR27's without saying why

**Location:** venue line; §3.
**Defect:** Maxim's `CONTRIBUTING.md` §Issues: an issue is "a discrete defect, actionable now, with a definite done
state"; Overdrive's README restates it. This draft is a decision request plus six questions with code gated past
the fence; it names no condition that closes the issue. Precedent (#1807, #1810) shows Maxim accepts question
issues, so the venue is defensible, but only with a stated done state. Separately, relay §11 says its open
decisions are "each asked at the named stage's start", and TR27 is at GL3.B1; the draft asks Maxim's owner to
amend the same trigger now without saying why the question can't wait for TR27.
**Failure scenario:** the issue stays open indefinitely (answers arrive piecemeal in comments, nothing closes it),
which is the noise `CONTRIBUTING.md` warns about; or the owner defers the whole thing to GL3.B1 per §11, which
defeats O159's "now".
**Fix (unverified):** add "Done when: Maxim's owner records a G-numbered entry amending G4 (or declines it with a
reason), and Q2-Q6 are answered in the owning plans or recorded there as open with a trigger." Add one sentence on
why now: design paper may start before GL3.B1, and the game's renderer is placed by Overdrive's third planning
session.

### EX7 NIT: M39 is stated in the present tense

**Location:** §2 "Every percept enters through the registry".
**Defect:** C17. M39 does not exist at `1e5df996e`; it lands with GL3.B1, with an allowlist, and is a process
invariant until then. "Every percept enters through the registry" is the plan's target, not today's code.
**Fix (unverified):** "will allow ... once GL3.B1 lands (relay §10, M39)".

### EX8 NIT: EC does not restrict modality to "text" or "vision"

**Location:** §2, C5. **Fix (unverified):** "Hippocampus's cross-modal retrieval accepts `"text"` or `"vision"`;
EC's modality is an open string."

### EX9 NIT: P4 Stage 2 status

**Location:** §2, C10. **Fix (unverified):** "P4's Stage 2 v1 and v2 conclusions were withdrawn as construction
identities; v3 measured no lift and deferred (post-mortem status, 2026-04-16)."

### EX10 NIT: §1's Reachy sentence

**Location:** §1, "that name is all that reaches memory".
**Defect:** defensible for ATL (labels, #1810 item 3) but not for EC (EX5), and #1790 shows track ids reach the
novelty measure too. **Fix (unverified):** "a label, and nothing of what the mug looks like, reaches memory."

## Questions: answerable, with a done state?

| Q | Answerable? | Done state | Note |
|---|---|---|---|
| Q1 trigger | yes | an owner G-entry or a recorded refusal | duplicates #1810 Q2 (EX1) |
| Q2 modality name | yes, once its premise is fixed | a ruling in relay gap 8/9 | premise wrong (EX5) |
| Q3 rule 1 scope | yes | a ruling recorded in `latent_forward_model.md` or the fabric's Open decision B | cite rule 1's second sentence (EX4) |
| Q4 clock | mostly answered already | narrowed to "latest" for an on-demand renderer | EX4 |
| Q5 image contract | partly answered (§B) | a yes/no on one contract for both bodies | the size/colour half needs O159's measurement first, so it can't close now |
| Q6 GL3.B1 consumer | yes, as a G8 question | an owner ruling on G8 | misreads G8 (EX2) |

## Summary

BLOCKER 2, SHOULD-FIX 4, NIT 4. Quotes from G4, the fabric, TR27, the relay status and rule 1 are verbatim; the
errors are timing (Stage 0c, GL3.B1's consumer, M39) and the missed #1810.
