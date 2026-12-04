# Person re-identification draft: Bio-faithful delta round 1

**Lens:** Bio-faithful integration, delta round. This reviews only the text the fold added.
**Reviewed:** `docs/maxim_upstream/person_reid_DRAFT.md`, working tree on `phase1/slice2-design`, uncommitted. The
fold is `git diff af434a4 -- docs/maxim_upstream/person_reid_DRAFT.md`.
**Maxim revision read:** `0dd412e4`, read only through `git show` and `git grep`. Between `0f50fdc9` and `0dd412e4`,
`git diff --stat` is empty for every Maxim file this review relies on: `similarity/`,
`embodiment/sensory_streams.py`, `runtime/substrate_proposal.py`, `memory/atl.py`, `hivemind/`, the fabric plan,
`thalamic_relay.md`, `bio_faithful_roadmap.md`, `maxim_hivemind.md` and `DECISIONS.md`. The round-1 evidence
therefore stands at the new revision.

## A correction to my round-1 wording comes first

In BR2 (a) I wrote that `pattern_complete_or_separate` "has no argument that sends an embedding to a node the caller
chooses". That is true of that method. The draft widened it into "an assign-to-node path the EC doesn't have", and
that wider claim is false. `similarity/ec.py::EntorhinalCortex.register_substrate_node` is documented as
"Register or update a substrate node's embedding". When the caller passes an existing `node_id`, it overwrites that
node's centroid and resets its count to 1. My wording invited the overstatement. DL1 below fixes it.

## Status of round-1 findings (read from the folded text)

| Finding | Status | Where it is now, or why |
|---|---|---|
| BR1 (draft half) | fixed | The title, venue and §2 item 1 make this questions to fabric §B. G4's trigger is quoted. Q2 asks whether it covers the game's need. |
| BR1 (roadmap half: OD-C16 says "no home in Maxim's plans") | deferred | The owner ruled that record files are not edited before step 4. Trigger: step 4 merged. The row must then be corrected to cite fabric §B. Until then, the row contradicts the draft. |
| BR2 | fixed | Q1 declines per-track binding and keeps fixed cardinality. §4 adds "Continuity only as perceived". DL1 corrects one clause the fold introduced. |
| BR3 | fixed | §2 item 4 and Q3: the channels, `DECLARABLE_MODALITY_TAGS`, the centroid policy, `ec_merge`, GL3.B1, RSC §5. |
| BR4 | fixed | §2 item 3 cites `activate_substrate_node`, the edge to the person concept, D6 and the grounding line. |
| BR5 | fixed | The ANALOG label is removed, and the draft makes no bio-mapping claim. In a set of questions, leaving the tag to Maxim is acceptable. |
| BR6 | fixed | Familiarity and identification are separated, medial temporal lobe coding is named, the human data are cited, and averaging feeds Q3. DL3 has a citation NIT. |
| BR7 | fixed | §2 item 6 and Q5. DL4 has a NIT. |
| BR8 | fixed | §2 item 5 and Q4. |
| BR9 | fixed in part | Q6 and §4 cover `entity_name`. DL2 is a gap the fold left open. |
| BR10 | fixed | `seen_tracks` is dropped and the spatial hysteresis is cited. |
| BR11 | fixed | §2 item 7 and Q7. |

## New findings in the folded text

### DL1. SHOULD-FIX: Q1 says the EC has no assign-to-node path, and its own tree contradicts that

**Where:** draft §3 Q1, "would need an assign-to-node path the EC doesn't have".

**Defect.** `Maxim 0dd412e4:src/maxim/similarity/ec.py::EntorhinalCortex.register_substrate_node(node_id, embedding,
modality, …)` says it will "Register or update a substrate node's embedding". It is public, and a re-registration
replaces the stored centroid (`self._substrate_nodes[node_id] = (embedding, modality)` and
`self._substrate_node_counts[node_id] = 1`). What the EC lacks is narrower: no path *accumulates* an embedding into a
node the caller chooses. Only `pattern_complete_or_separate`'s own match applies the running mean.

**Failure scenario.** A Maxim reader points at `register_substrate_node` in the public issue, and the issue is
corrected for claiming a gap Maxim's tree doesn't have. That is the exact pattern this review exists to stop.

**Proposed fix (verified by reading `ec.py` lines 1030–1073 at `0dd412e4`; the wording itself is unverified):**
"would need a path that adds a frame to a node the caller chooses. The EC decides the node itself
(`pattern_complete_or_separate`), and `register_substrate_node` replaces a node's centroid rather than adding to it."

**Checked and correct:** the cardinality half of the same sentence. `runtime/substrate_proposal.py::_encode_current_clusters`
returns `dict[str, str]` keyed by channel tag, one cluster each, and `sensory_streams.py` says "one entry in the
`{modality: cluster_id}` set".

### DL2. SHOULD-FIX: on the SEM path, nothing says which person the observer's one reading is of

**Where:** draft §3 Q1 ("the foveated person's appearance"), Q6, and §4 ("as readings of the observer's own
senses").

**Defect.** Q1 relies on §B's fixed cardinality: one attended person. Q2 says the SEM path has no camera, and so no
fovea. §4 then moves person features onto the observer's own sensors, but never says how one person is chosen when
several are in view. The natural SEM encoding is one sensor set per person in view (`seen_0_height`,
`seen_1_height`, …). Its slot index is assigned by the world, and that brings back the round-1 oracle (BR2 (c)) under
the observer's own `entity_name`.

**Failure scenario.**
1. Overdrive's person sensor fills slot 0 with the nearest person in entity order.
2. The world's ordering keeps the player in slot 0 across the corner.
3. The NPC's "recognition" passes because of the slot index, not because of the features.

**Proposed fix (unverified):** state in §4 that the observer reads one person at a time: the one its own attention
selects, from perceived positions and salience. The SEM analog of the fovea is an attention choice the agent makes,
never a slot order the world sets. Ask in Q1 whether §B's foveal selection has an SEM form.

### DL3. NIT: Kahneman, Treisman & Gibbs 1992 is cited for a stronger claim than it makes

**Where:** draft §4, "Object-file research has spatiotemporal continuity outrank features (Kahneman, Treisman &
Gibbs 1992)".

Kahneman, Treisman & Gibbs (1992, *Cognitive Psychology* 24) show object-specific preview benefits that follow an
object through motion, which is spatiotemporal addressing of object files. That continuity *outranks* surface
features is shown more directly by later work. For example, Mitroff & Alvarez (2007, *Psychonomic Bulletin & Review*),
"Space and time, not surface features, guide object persistence". This is from my knowledge and unverified, so check
it before citing. Either add that citation or soften the clause to "object files are addressed by spatiotemporal
continuity".

The other five citations are stated correctly, as far as I know (from my knowledge; author to confirm the details):
- Burton, Jenkins, Hancock & White 2005, *Cognitive Psychology* 51, "the power of averages": averaged images improve
  identification.
- Megreya & Burton 2006, *Memory & Cognition* 34, "Unfamiliar faces are not faces": unfamiliar matching is
  error-prone.
- Burton, White & McNeill 2010, *Behavior Research Methods* 42: the Glasgow Face Matching Test.
- Bruce & Young 1986, *British Journal of Psychology* 77: face recognition units, then person identity nodes, then
  names. That supports "a later stage".
- Quian Quiroga et al. 2005, *Nature* 435: invariant single-unit responses in the human medial temporal lobe.

### DL4. NIT: §2 item 6's "text labels only" omits the domain marker

**Where:** draft §2 item 6.

`hivemind/bundle.py` also drops EC nodes whose `domain` is `IDENTITY_DOMAIN_MARKER`. Q5 implies this ("no identity
domain"), but item 6 reads as if no non-text mechanism exists.

**Proposed fix (unverified):** "detects identity from text labels, and drops EC nodes only when their domain carries
the identity marker".

### DL5. NIT: "CLAUDE.md's search rule" is ambiguous in a Maxim issue

**Where:** the draft header.

Maxim has its own `CLAUDE.md`, so a Maxim reader will look for the rule there. Write "Overdrive's search rule
(Overdrive `CLAUDE.md`)".

### DL6. NIT: "NAc credits it" overstates what happens at encode

**Where:** §2 item 3.

At encode, NAc updates *eligibility* on the node (`NAc.update_eligibility`). Credit lands only when an outcome is
distributed. Write "NAc keeps eligibility on it".

## Checked in the fold and correct at `0dd412e4`

- The G4 quote: `DECISIONS.md`, around line 820, "the fabric revives when GL3's registry+provenance stage ships AND a
  1.4 rung needs cross-modal binding". Q2's reading is correct, and its single-modality point is a fair question.
- The fabric plan's §B quotes, "One canonical region, not N detections", and the rev-2 "own encoder → EC directly".
- §2 item 5: `LinguisticEncoder.encode` passes `threshold_override` and `SensorEncoder.encode_sensors` doesn't.
- §2 item 4's citations.
- §2 item 8: `CauseRef.entity` is the world's YAML noun.

## Verdict

**File after one more fold.** DL1 and DL2 must fold: DL1 is a false public claim about Maxim, and DL2 reopens the
oracle the draft promises to close. DL3–DL6 are one-line edits worth taking in the same pass. After that, a check of
the diff on those sentences is enough; no new round is needed. The deferred roadmap half of BR1 has to be corrected
at step 4, whatever happens to this draft.
