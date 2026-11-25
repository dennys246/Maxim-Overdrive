# Person re-identification draft: Bio-faithful integration review

**Lens:** Bio-faithful integration (`docs/code_review.md`), with CLAUDE.md "Search Maxim before proposing to it",
"Push back on Maxim" and "Review finds; it doesn't design".
**Reviewed:** `docs/maxim_upstream/person_reid_DRAFT.md` at `af434a4` (branch `phase1/slice2-design`).
**Maxim revision read:** `0f50fdc9`, read only through `git show` and `git grep` at that revision. Maxim #1807 read
with `gh issue view`.

## Summary

The draft's gap is real: nothing at `0f50fdc9` keys state to one person across a lost track, and its §2 items 1, 2
and 5 check out against the source. But its central proposal is already in Maxim. `deferred/cross_modal_perception_fabric.md`
§B ("Emergent identity") designs identity as an EC cluster over a new visual modality ("the cluster *is* the
identity"). That plan has a revive trigger recorded in `DECISIONS.md` (G4), and it deliberately rejects the
per-detection binding the draft's §3.3 proposes. Filed as written, this would be the third public ask that claims a
gap Maxim's tree already answers. Two BLOCKERs, seven SHOULD-FIX, two NITs.

## Findings

### BR1. BLOCKER: the proposal duplicates the fabric plan's emergent identity, and Q3's "no trigger" is false

**Where:** draft §2 (the search list, item 6), §3 items 1–2, §5 Q3.

**Defect.** The searched terms ("re-identification, person identity, face recognition…") miss
`Maxim 0f50fdc9:docs/plans/deferred/cross_modal_perception_fabric.md`, which the draft reaches only indirectly
through RSC T2. That plan says:
- In its rev-2 table: "Identity needs a class vocabulary → Identity **emerges**", and "Vision as its **own encoder**
  → EC directly".
- In its §Target state: "Vision foveal | NEW fixed pretrained image encoder | `"vision"` | Identity (emergent)",
  plus `"audio_content"` for non-speech identity.
- In its §B: "Identity is never declared. Repeated (content, foveal-content) pairs pattern-complete into a stable EC
  cluster; the cluster *is* the identity. No class vocabulary, no labels."

That is the draft's §3 items 1 and 2 almost word for word. The fabric plan also carries a Stage 0c gate (the binding
must be present *and* decisive in selection) and a re-validation discipline. Its trigger is recorded:
`DECISIONS.md` G4 (around line 816) says "the fabric revives when GL3's registry+provenance stage ships AND a 1.4 rung
needs cross-modal binding". `thalamic_relay.md` lists the fabric as an input to GL3. So Q3's claim that "it has no
trigger today" is wrong. Overdrive's own roadmap row OD-C16 repeats the miss ("no home in Maxim's plans"). Under
CLAUDE.md, an ask that duplicates a plan Maxim already has becomes a question to that plan.

**Failure scenario.** Maxim's owner answers "this is fabric §B, deferred on G4's trigger", and the issue is corrected
in public, as #1807's predecessors were.

**Proposed fix (unverified):** re-scope the ask as questions to the fabric plan:
- Is a person an instance of §B's emergent identity?
- Does Overdrive's need count as G4's "1.4 rung needs cross-modal binding", or does a unimodal visual identity need
  its own trigger?
- Cite §B, the Target-state table, Stage 0c and G4 in §2, and correct roadmap row OD-C16 in the same commit.

### BR2. BLOCKER: "the track as the binding" (§3.3) is a new mechanism, and on the SEM path it is a hidden oracle

**Where:** draft §3 item 3 ("While a track lives, its frames update one cluster… at a new track, the EC decides").

**Defect, in three parts.**

(a) **The EC has no "update this node" path.**
`Maxim 0f50fdc9:src/maxim/similarity/ec.py::EntorhinalCortex.pattern_complete_or_separate` decides by cosine on
every call. It has no argument that sends an embedding to a node the caller chooses. "Frames of one track update one
cluster" therefore needs one of two things:
- a new assign-to-node API on the encode path, which is a mechanism and bypasses the EC's decision; or
- calling the EC per frame, in which case the track binds nothing.

The draft calls the proposal "an input and a key, not a mechanism", which is not true of this item.

(b) **The per-person cardinality doesn't fit the shipped seam.** In
`Maxim 0f50fdc9:src/maxim/embodiment/sensory_streams.py`, one `ModalityChannel` is "one sensor stream = one
`encode_sensors(modality=tag)` call = one entry in the `{modality: cluster_id}` set". That set feeds
`recommend_action` and `record_outcome`. A dict keyed by modality holds one person, not N. The fabric plan chose
"Fixed-cardinality encoding. One canonical region, not N detections" precisely so that "the variable-cardinality fork
disappears". The draft proposes the fork without naming that decision, so either adopt the foveal form (one attended
person, which `SocialAttention`'s single tracked target already supplies) or push back on it with evidence, per
"Push back on Maxim".

(c) **On the SEM path there is no tracker at all.** `IoUTracker` runs on camera boxes. An SEM world delivers
`SensorReading`s whose `entity_name` the world sets. The only per-person continuity an SEM NPC could get is that name
or a per-entity slot index, and either is the world's identity: the oracle §4 says Overdrive won't hand over.
Spatiotemporal continuity as an identity cue is biologically sound: object files (Kahneman, Treisman & Gibbs 1992)
make continuity outrank features. But it must be *perceived* continuity, such as a position sensed frame to frame.

**Failure scenario, code-read:**
1. Two people are in view in one tick.
2. Person A's features are encoded through `similarity/encoder.py::SensorEncoder.encode_sensors` under a `"person"`
   modality.
3. Person B's are encoded next, under the same `(agent_id, modality)` stash key.
4. The delta gate compares B with A's stored reading. Where every feature is within `min_delta` (0.05), it returns
   A's node id **without scanning**.
5. Otherwise the stash is overwritten, so the next tick's comparison for A runs against B.

Identity then depends on encode order, not on the EC.

**Proposed fix (unverified):** state that per-track binding needs a mechanism, and say why, per the front-gate rule.
Alternatively, adopt the fabric's fixed-cardinality foveal form. Either way, require the SEM path's continuity to be a
perceived reading, never `entity_name` or a slot.

### BR3. SHOULD-FIX: adding a modality is itself a measured, reviewed change in Maxim, and the draft prices it at zero

**Where:** draft §3 ("the proposal is an input and a key, not a mechanism").

**Defect.** Maxim treats a new modality as a selection-dynamics and geometry event, and the draft cites none of
this:
- **Channel registry and re-baseline.** In `Maxim 0f50fdc9:src/maxim/runtime/substrate_proposal.py`, the comment on
  `_SUBSTRATE_CHANNELS` says "adding a channel here is a selection-dynamics change; re-check gate calibration". The
  world channel "was RE-BASELINED, not assumed" (`archive/world_seam_1_1_4.md` §PR 2).
- **Declared tags.** `DECLARABLE_MODALITY_TAGS` must be extended in the same commit.
- **Centroid policy and gain are measured.** In `similarity/encoder.py::SensorEncoderConfig`: "Membership is
  measured, not assumed" and "Flipping a modality in is a GEOMETRY change … measure first". `ECConfig`'s
  `frozen_centroid_modalities` was set for `"world"` "BEFORE the channel's first caller exists".
- **Thresholds differ by path, and merge can't follow them.** The sensor path uses 0.85 and the text path 0.44.
  `deferred/modality_resolution_and_alignment.md` records that `ec_merge` hard-codes 0.44 and "cannot express
  per-modality thresholds".
- **The registry is moving.** `thalamic_relay.md` (GL3.B1): `_SUBSTRATE_CHANNELS` "becomes the core of the
  registry". Gap 8 says a `"vision"` EC tag already exists over *text* embeddings ("leave it alone until a vision
  receptor exists").
- **Precedent for re-validation.** `retrosplenial_spatial_frames.md` §5 makes a new modality wait on a re-validation
  table, because it changes "EC cluster assignment, which is upstream of cluster-keyed reward bias".

**Failure scenario.** Maxim scopes the issue as small. The person channel then lands with an unmeasured centroid
policy. One possibility is running-mean drift: the Exp 26 lesson, where look-alikes slide into one mega-node. The
other is a frozen first sighting, which cannot learn a face's variability. Either moves the Earned rows that ride on
cluster-keyed bias.

**Proposed fix (unverified):** say the change goes through the Receptor registry (or the fabric's own-encoder route)
and that it carries:
- a measured centroid policy;
- its own threshold, pre-registered and never tuned on the outcome;
- a re-validation walk.

Ask, as a question rather than a design, which centroid policy a person modality should get (see BR6 (d)).

### BR4. SHOULD-FIX: §3 item 2's key already exists; the gap is the link, which the grounding line owns

**Where:** draft §2 item 3, §3 item 2 ("ATL's person concept is `find_or_create` on the cluster").

**Defect.** Every EC node that an encoder resolves already gets an ATL concept keyed by its node id:
`similarity/encoder.py` calls `ATL.activate_substrate_node(node_id=…)` after every `pattern_complete_or_separate`.
The same call updates NAc eligibility on that node (`self._nac.update_eligibility(agent_id, result.node_id, …)`). So
a person cluster would be an ATL concept and an NAc credit target with no change to `find_or_create`.

What is missing is the edge from that substrate concept to the named `"person"` concept. The ATL docstring says
there is no such edge: "no edge links a text node to a sensor-cluster concept (… the binding graph is inert, bugs
ledger D6). Planned: the 1.4 grounding line (`docs/plans/grounding.md`)." Item 3 also omits the EC route: with
`MAXIM_SUBSTRATE_PATH=1`, a vision percept's *text* is embedded under `"vision"` (`thalamic_relay.md` census row and
gap 8), so every "person" lands on one node there too.

**Failure scenario.** Maxim builds a new `find_or_create(cluster)` path next to `activate_substrate_node`, which gives
two concept records per person. Or the issue is corrected for proposing what the encoder already does.

**Proposed fix (unverified):** cite `activate_substrate_node` and the NAc eligibility update as the existing key.
Ask the grounding line whether the substrate-to-named-concept link (D6) is in scope for person concepts.

### BR5. SHOULD-FIX: "ANALOG" is the wrong vocabulary for a bio-mapping

**Where:** draft §3 ("Bio mapping, as we read it (Maxim sets the label): ANALOG").

**Defect.** In `Maxim 0f50fdc9:docs/plans/bio_faithful_roadmap.md`, EARN, ANALOG and OPEN form the "Gap-intent
vocabulary", and "every declared 'NOT implemented' gets exactly one". They label *gaps*. A mechanism's
`Bio-mapping:` tag is FUNCTIONAL, MECHANISM or NAME-ONLY; the EC is FUNCTIONAL. The EC's row already declares the
cosine-versus-attractor gap as ANALOG: "Attractor-based completion (vs cosine threshold) | ANALOG | The frozen-centroid
+ threshold contract is load-bearing (drift lesson)".

**Failure scenario.** A Maxim reader takes "ANALOG" to mean that implementing person recognition faithfully is
"NOT a goal", forever, which the draft doesn't intend.

**Proposed fix (unverified):** say the person path inherits the EC's FUNCTIONAL tag. Cite the existing ANALOG row for
cosine-threshold matching. List the new gaps for Maxim to label, for example:
- face- and body-selective ventral representation;
- the familiarity-versus-identification split;
- recollection of context.

### BR6. SHOULD-FIX: the biology sentence is roughly fair, but it conflates familiarity with identification and omits the MTL and the human error data

**Where:** draft §3, the paragraph beginning "Errors are the point".

**Defect.** Four problems; the citations below are from the reviewer's knowledge, and the author should check them.

(a) **Familiarity is not identification.** Re-identification is *which* person, not "seen before". Bruce & Young
(1986) separate face recognition units (familiarity) from person identity nodes. A nearest-centroid choice among
clusters is an identification. The draft calls it "the familiarity side only", which undersells what it decides and
mislabels it.

(b) **"Hippocampal and separate" overstates the split.** Person identity that holds across views and modalities is
found in the medial temporal lobe (MTL), hippocampus included (concept cells: Quian Quiroga et al. 2005).
Familiarity is commonly placed in perirhinal cortex, beside the EC. The ventral-temporal-to-ATL account (Haxby et al.
2000; the temporal-pole familiar-face patch, Landi & Freiwald 2017) is fair as the core system, not as the whole
story.

(c) **No human data is cited.** The draft says thresholds are tuned against "cited human data" but cites none.
Overdrive's features (height, build, clothing, voice pitch, gait) are body and voice cues, not faces. The relevant
data:
- unfamiliar matching is error-prone (Megreya & Burton 2006; the Glasgow Face Matching Test, Burton et al. 2010);
- familiar recognition is robust;
- unfamiliar observers lean on clothing and body.

"A change of clothes" splitting a person is the *unfamiliar*-observer error.

(d) **Averaging bears on the centroid policy.** Averaging over exposures supports a running-mean centroid (Burton et
al. 2005, "the power of averages"), against Maxim's frozen-centroid default for sensor modalities. That tension is a
real question for BR3.

**Failure scenario.** Maxim's bio lens rejects the mapping, or accepts a threshold with no data behind it.

**Proposed fix (unverified):** make the claim narrower:
- ventral-temporal core and ATL person knowledge, with MTL identity coding;
- cosine nearest-centroid as a FUNCTIONAL stand-in for identification;
- the unfamiliar-matching error data named as the bar's source;
- the averaging point raised as a question.

### BR7. SHOULD-FIX: person clusters are identity-bearing, and the hivemind filter can't see them

**Where:** the draft has no section on it; it belongs in §3 or §5.

**Defect.** `Maxim 0f50fdc9:docs/plans/maxim_hivemind.md`'s shareability table ships EC centroids by default,
"Low (after identity-bearing detection)". `src/maxim/hivemind/identity.py` detects identity from a *textual label*
("scan a label string for identity-bearing surface features"). `bundle.py` drops EC nodes only when their `domain` is
`IDENTITY_DOMAIN_MARKER`. A person cluster is UUID-keyed, and its ATL label is a sensor snapshot
(`SensorEncoder._format_label`). It carries no proper noun and no identity domain unless someone sets one.

**Failure scenario, code-read:** on a camera body, `compose_bundle(apply_identity_filter=True)` exports a face- or
body-embedding centroid, which is biometric data about a real person, to an Oasis. In a game, it shares one NPC's
private recognition of a player with every agent.

**Proposed fix (unverified):** ask whether a person-identity cluster is identity-bearing by construction (domain
marker at birth) and is never shared. Cite `identity.py` and the shareability table.

### BR8. SHOULD-FIX: value widens recognition, an unnamed coupling with #1807

**Where:** draft §3 and §5; it links to #1807.

**Defect.** `pattern_complete_or_separate` takes `threshold_override`: "Used by P2 reward modulation to widen the
recognition radius for rewarded nodes". `NAc.get_threshold_overrides` clamps it to [0.1, base] (`ec.py`
`_ModalityMatrix.scan` docstring). `LinguisticEncoder.encode` passes it; `SensorEncoder.encode_sensors` does not.

So which encoder path carries person identity decides whether a person the NPC values (#1807's aim) absorbs
look-alikes. The fabric's "own encoder → EC directly" route mirrors the `LinguisticEncoder` path, where the override
applies.

**Failure scenario.** The vendor comes to value the player. The player's cluster radius widens, and a stranger in
similar clothes is "recognized" as the helper and approached. Recognition errors then grow with value, and the R6
test can't tell learned value from widened matching.

**Proposed fix (unverified):** name the coupling and ask whether a person modality should take reward overrides.
There is plausible biology on both sides (a familiarity bias toward valued faces), so it is Maxim's call.

### BR9. SHOULD-FIX: §4 doesn't say how person features cross the membrane without `entity_name` leaking identity

**Where:** draft §4 (the first bullet), and §5 Q4.

**Defect.** Maxim's frozen `SensorReading` requires `entity_name` (Overdrive
`src/simcore/adapters/sem/_compat.py`). Overdrive's bridge stamps every reading with its region's name
(`bridge.py`, `entity_name=self._region`), and region names are unique under `entity_key`. If person-feature readings
carry the observed person's entity name, the oracle reaches Maxim through every reading's `entity_name`, whatever the
features are. Q4 asks for a rule on `Entity.name` only. The draft's honesty claim, that no Overdrive sensor perceives
another body, is true (verified: `src/simcore/adapters/sem/` exposes region quantities only).

**Failure scenario.** A future Overdrive person sensor emits `SensorReading(entity_name="person_7", …)`, and the
"recognizing" NPC passes while reading a label.

**Proposed fix (unverified):** commit in §4 to a rule: person-feature readings belong to the observer's own sense
organ (its own body's `entity_name`), never to the observed person. Widen Q4 to cover `SensorReading.entity_name` and
`CauseRef.entity`. Note the cardinality consequence (BR2 (b)).

### BR10. NIT: two of item 2's citations are weaker than stated

**Where:** draft §2 item 2.

- `agents/memory_agent.py::_extract_detected_objects`'s `seen_tracks` is a local de-duplication set over *objects* in
  a percept window, not per-person state. Drop it.
- `SocialAttention._person_dwell` decays and is pruned while the track still lives, so it is shorter-lived than "dies
  with the track".
- `SocialAttention.evaluate` already bridges fragmentation with spatial hysteresis (`state.get_tracking_bonus`, "This
  handles track_id fragmentation when head moves"). That is the within-encounter bridge, and worth citing.

**Failure scenario.** A Maxim reader checks `seen_tracks`, finds an object dedup, and discounts the rest of item 2.

### BR11. NIT: cluster lifetime is unaddressed

**Where:** draft §3.

The EC has no decay or eviction on experience time (`ec.py` has removal only through explicit prune and invalidation
paths), so every stranger seen once becomes a permanent cluster. Human memory of once-seen unfamiliar people fades.
That makes it a gap for Maxim to label (OPEN?), and a growth term on the O(Nd) scan.

**Failure scenario.** A long Overdrive session crowds the person modality with single-sighting clusters, and the
match margins shrink.

**Proposed fix (unverified):** one line in §5 asking whether person clusters forget on the experience clock.

## Checked and correct

- `IoUTracker`: IoU and Hungarian matching, `max_age`, no appearance, "sufficient without Kalman prediction".
- `SocialAttention._person_dwell` keyed by `track_id`.
- `spatial_map._track_index`.
- `memory_agent` `detected_people` defaulting to `"person"`.
- `concept_extractor` `(person, "person")` → `find_or_create`, and its ventral-stream docstring.
- `salience_map`'s "fragments during head movement".
- The EC docstring: FUNCTIONAL, with the DG/CA3 correction.
- RSC §4 T2 and its open question.
- `modality_resolution_and_alignment.md`'s world-anchor note. It reads "across agents", so T2 is wider than "across
  poses"; worth one clause in item 6.
- Maxim `CLAUDE.md`'s front-gate rule is quoted fairly.

## Verdict

**File after folds; don't file as drafted.** BR1 changes what the issue *is*: a set of questions to
`cross_modal_perception_fabric.md` §B and its G4 trigger, not a new sub-plan. BR2 removes the claim that per-track
binding needs no mechanism. Fold BR3–BR9 into the re-scoped text, then run a delta round on the diff before filing,
against a fresh fetch of Maxim `origin/main`.
