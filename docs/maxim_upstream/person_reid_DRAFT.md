# Recognizing a person across encounters: questions to the fabric plan's emergent identity (DRAFT)

**Overdrive id:** OD-C16 (`docs/roadmap.md`, Phase 3, tier C), the perception half of OD-C15 (Maxim #1807, Q1).
**Venue:** questions to `deferred/cross_modal_perception_fabric.md` §B ("Emergent identity"), filed as one Maxim
issue. The plan already designs identity as an EC cluster, and it revives on a recorded trigger (`DECISIONS.md` G4:
GL3's registry and provenance stage ships AND a 1.4 rung needs cross-modal binding). Overdrive's search rule makes an
ask that a plan covers a question to that plan, so this is not a new sub-plan. Game runs never go on Maxim's ledger.
**Maxim tree read:** `origin/main` `0dd412e4` (2026-11-25). Re-check against a fresh fetch before filing. Review:
`docs/design/reviews/person_reid/`.

## 1. The need, in one scenario

A vendor NPC watches a player put out the fire beside its stall. The player walks round a corner and comes back a
minute later. The vendor should be able to tell that this is the same person, from what it perceives, not because the
world handed it an id. Without that, any value it learns about "this person" (#1807) is either class grain (every
person shares it) or lost when the track is lost. Recognition comes before valuation.

## 2. What Maxim has and plans (searched)

Searched at `0dd412e4`, in `docs/plans/` (deferred and archive included), `DECISIONS.md` and `CLAUDE.md`: identity,
emergent identity, re-identification, face, person, familiar, `track_id`, source, cast member. In `src/maxim`: the
same terms plus `detected_people`, `find_or_create`, `pattern_complete`, `activate_substrate_node`,
`threshold_override`, `DECLARABLE_MODALITY_TAGS`, `hivemind/identity`.

1. **Emergent identity is designed.** `cross_modal_perception_fabric.md` §B: "Identity is never declared. Repeated
   (content, foveal-content) pairs pattern-complete into a stable EC cluster; the cluster *is* the identity. No class
   vocabulary, no labels." It fixes cardinality on purpose: "One canonical region, not N detections". The table in
   its rev 2 notes routes vision as its own encoder, straight into the EC. The revive trigger is G4's.
2. **Within an encounter, state is per track.** `models/vision/tracker.py::IoUTracker` matches boxes frame to frame
   and retires a track after `max_age` unmatched frames. It holds no appearance.
   `default_network/behaviors/social.py::SocialAttention` keeps dwell and habituation per `track_id`, and bridges
   track fragmentation with spatial hysteresis. `attention/salience_map.py` works around a `track_id` that "fragments
   during head movement".
3. **Every cluster already has a concept.** `memory/atl.py::ATL.activate_substrate_node` gives each EC cluster an
   ATL concept, and NAc keeps eligibility on it. What's missing is the edge from such a concept to a person concept. Detected people
   reach ATL only by label (`agents/memory_agent.py` defaults it to `"person"`; `memory/concept_extractor.py`), and
   the binding graph is inert (ATL docstring, bugs ledger D6), planned under the 1.4 grounding line.
4. **A modality is a measured change.** `runtime/substrate_proposal.py`'s channels ("a selection-dynamics change"),
   `embodiment/sensory_streams.py::DECLARABLE_MODALITY_TAGS`, the centroid policy that `SensorEncoderConfig` says is
   "measured, not assumed", and per-path thresholds that `ec_merge` can't follow
   (`deferred/modality_resolution_and_alignment.md`). `thalamic_relay.md` (GL3.B1) makes the channel list the core of
   the Receptor registry. `retrosplenial_spatial_frames.md` §5 holds a new modality to a re-validation table.
5. **Value widens matching.** `similarity/ec.py::EntorhinalCortex.pattern_complete_or_separate` takes
   `threshold_override`, which NAc uses to widen the recognition radius of rewarded nodes. The text path passes it
   and the sensor path doesn't.
6. **Sharing.** `maxim_hivemind.md` ships EC centroids by default after identity-bearing detection, and
   `hivemind/identity.py` detects identity from text labels; `hivemind/bundle.py` drops EC nodes whose domain is
   `IDENTITY_DOMAIN_MARKER`.
7. **Clusters don't expire** on the experience clock.
8. **The SEM path names entities.** `SensorReading.entity_name`, `Entity.name` and `CauseRef.entity` all carry a
   world-assigned name (#1807 Q1).

## 3. The questions

**Q1. Does §B's emergent identity cover a person across encounters?** §B binds a sound to what is at centre. A person
re-met after a gap is the same decision on one modality: the foveated person's appearance pattern-completes into the
cluster it formed last time, or separates as someone new. That is fixed cardinality, as §B chose. Overdrive doesn't
propose per-track binding. Making frames of one track update one cluster would need a path that adds a frame to a node the
caller chooses. The EC decides the node itself, and `register_substrate_node` replaces a centroid rather than adding
to it. And `{modality: cluster_id}` holds one cluster per modality per tick. Is the person case in §B's scope,
or a separate plan?

**Q2. Does G4's trigger cover a game's need?** The trigger names a 1.4 rung needing cross-modal binding. Overdrive's
need is single-modality identity on the SEM path, with no camera. Does it count, does it need its own trigger, or
does it wait for the fabric as it stands?

**Q3. Which route, and with what measurements?** Through the Receptor registry as a channel, or through §B's own
encoder? Either way, item 4 applies: a measured centroid policy (a running mean drifts look-alikes together; a frozen
first sighting can't learn a face's variability; averaged appearance supports identity, Burton et al. 2005), a
threshold of its own pre-registered on Maxim's side, and a re-validation walk.

**Q4. Should value widen recognition of a person?** By item 5, the route decides it. If the person path takes reward
overrides, a person the NPC values absorbs look-alikes, and #1807's test can't separate learned value from wider
matching. There is biology on both sides. It is Maxim's call, and we ask that the plan state it.

**Q5. Is a person cluster identity-bearing by construction?** By item 6, a face or body centroid has no text label
and no identity domain unless one is set, so on a camera body it could be exported to an Oasis, and in a game it would share one NPC's
private recognition with every agent. Should a person cluster carry the identity marker from birth and never be
shared?

**Q6. A naming rule for SEM worlds.** By item 8, a world can hand identity through any of three names. Should the
SEM contract state that a perceived person's features are the observer's own sense readings (its own body's
`entity_name`), and that `Entity.name` and `CauseRef.entity` name kinds, never individuals?

**Q7. Forgetting.** By item 7, every stranger seen once leaves a permanent cluster. Does the person case need the
experience clock's forgetting?

## 4. What Overdrive brings, and what it won't do

- **A world that can withhold identity.** Overdrive won't name a person to Maxim in any of item 8's fields. Each body
  has physical, perceivable features (height, build, clothing colour, voice pitch, gait), sensed through distance,
  light and smoke, as readings of the observer's own senses. The world produces every signal an NPC uses (Overdrive's
  standing rule). Features are drawn so that look-alikes exist, because a test without them can't fail.
- **Continuity only as perceived.** Where an NPC follows someone frame to frame, it does so from sensed position, never
  from a slot or name. Object files are addressed by spatiotemporal continuity (Kahneman, Treisman & Gibbs 1992), but
  the continuity has to be perceived.
- **One person at a time, chosen by the observer.** When several people are in view, the person whose features the
  observer reads is the one its own attention selects from perceived positions, never a slot order the world sets
  (`seen_0_height`, …), which would bring the oracle back under the observer's own `entity_name`.
- **A baseline:** an NPC given the oracle id, beside one that has to recognize, on the same bit-identical replay.
- **Errors are the point.** Two people who look alike will sometimes merge, and one person will sometimes split. An
  NPC that never confuses people is being handed identity. The comparison data are on matching unfamiliar faces,
  where people err often (Megreya & Burton 2006; Burton et al. 2010). Familiar-face identification is a later stage
  (Bruce & Young 1986), with person-identity coding in the medial temporal lobe (Quian Quiroga et al. 2005).
- **What isn't built:** no Overdrive sensor perceives another body; `src/simcore/adapters/sem/` exposes region
  quantities only. That sensor is Overdrive's half of R6, built and reviewed on our side before anything is claimed.
  Until Maxim can recognize, the test is a strict red gate naming this item, beside a passing test that the membrane
  hands Maxim the features.
- **No workaround here.** Overdrive won't keep a person table and feed Maxim its ids.
