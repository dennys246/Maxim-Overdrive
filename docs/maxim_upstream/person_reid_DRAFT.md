# Recognizing a person across encounters: a proposal that rides on the EC (DRAFT)

**Overdrive id:** OD-C16 (`docs/roadmap.md`, Phase 3, tier C), the perception half of OD-C15 (Maxim #1807, Q1).
**Venue:** one Maxim issue proposing a sub-plan. If Maxim's owner takes it, it becomes a plan with Maxim's three-lens
plan review, and each PR gets a three-lens code review (Maxim `CONTRIBUTING.md`). Any experiment it needs has its own
pre-registration on Maxim's side; game runs never go on Maxim's ledger. **Maxim tree read:** `origin/main` `0f50fdc9`
(2026-11-25). Re-check against a fresh fetch before filing.

## 1. The gap, in one scenario

A vendor NPC watches a player put out the fire beside its stall. The player walks round a corner and comes back a
minute later. The vendor should be able to tell that this is the same person, from what it perceives, and not because
the world handed it an id. Without that, any value the vendor learns about "this person" (#1807) is either class
grain (every person shares it) or lost when the track is lost. Recognition comes before valuation: an NPC can't value
someone it can't recognize.

## 2. What Maxim has (searched)

Searched at `0f50fdc9`, in `docs/plans/` (deferred and archive included), `DECISIONS.md` and `CLAUDE.md`, for
re-identification, person identity, face recognition and embedding, known or familiar people, identity across, and
`track_id`; in `src/maxim`, for the same terms plus `detected_people`, `find_or_create` and `pattern_complete`.

1. **Tracking, within an encounter.** `models/vision/tracker.py::IoUTracker` matches detections frame to frame by
   box overlap and retires a track after `max_age` unmatched frames. It holds no appearance, so a track that is
   lost is gone; a person who returns gets a new `track_id`.
2. **Per-person state, keyed by the track.** `default_network/behaviors/social.py::SocialAttention` keeps dwell and
   habituation per `track_id` (`_person_dwell`), and so do `spatial/spatial_map.py` (`_track_index`) and
   `agents/memory_agent.py` (`seen_tracks`). All of it dies with the track, and tracks break even within one encounter:
   `attention/salience_map.py` works around a `track_id` that "fragments during head movement".
3. **People in semantic memory are one concept.** `agents/memory_agent.py` builds an episode's `detected_people` from
   each person detection's `label`, defaulting to `"person"`. `memory/concept_extractor.py` registers each as
   `atl.find_or_create(name, "person")`, so every person maps to one ATL concept. Its docstring names the right
   biology ("the ventral visual stream feeds object/face recognition into the ATL"), but no stage of it recognizes an
   individual.
4. **The SEM path names entities.** An SEM `Entity` carries `name`, and cause and percept keys read it
   (`autonomic_layer.md` §3.4; #1807 Q1). A world that names each person uniquely hands Maxim identity as an oracle,
   and one that names them by kind gives class grain. Either way, recognition is the world's work, not the agent's.
5. **The match-or-new decision exists.** `similarity/ec.py::EntorhinalCortex.pattern_complete_or_separate` decides
   "whether an input matches an existing representation or warrants a new one", by cosine-threshold clustering over
   embedding centroids, per modality (bio-mapping FUNCTIONAL; its docstring corrects the attribution to dentate gyrus
   and CA3).
6. **Identity is a named trigger elsewhere.** `deferred/retrosplenial_spatial_frames.md` §4's trigger T2 is
   "multi-vantage identity": one identity for a source seen or heard from several poses. Its open questions note
   that T2 across sessions likely needs an anchor. `deferred/modality_resolution_and_alignment.md` adds that
   session-relative bearings make T2 unreachable without a world anchor. Both are about one source across poses, not
   one person across encounters.
7. **Nothing found** keys a value or a memory to an individual person across encounters.

## 3. The front-gate answer: ride on the EC, not a new mechanism

Maxim's front-gate rule (`CLAUDE.md`) asks whether this needs its own mechanism. We think it mostly doesn't:
- **Not the tracker.** It matches by box overlap between consecutive frames, by design (its docstring: "sufficient
  without Kalman prediction"). It holds no appearance and can't bridge a gap; extending it would turn a frame-to-frame
  tracker into a memory.
- **Not `SocialAttention`.** Its job is where to look: a priority and habituation over people in view. Identity
  across encounters is memory's job, and keying its dwell table by person would make an attention behaviour own
  long-term state.
- **The EC already makes the decision.** Re-identification is "does this appearance match someone I've seen, or is
  it someone new": exactly `pattern_complete_or_separate`, over an appearance modality. So the proposal is an input
  and a key, not a mechanism:
  1. **A person-appearance modality** into the EC. Its embedding comes from what the body senses (on camera, a face or
     body embedding; in an SEM world, the person's perceivable features, §4). Its matches are the person clusters.
  2. **The cluster as the individual's key.** ATL's person concept is `find_or_create` on the cluster, not on the
     label `"person"`, and #1807's cause key can name it. That gives individual grain from perception, which #1807 Q1
     asks for.
  3. **The track as the binding.** While a track lives, its frames update one cluster (a track is one person); at a
     new track, the EC decides match or new. That links item 2's per-track state to the individual without the
     tracker holding memory.

**Errors are the point, and they must stay possible.** Two people who look alike will sometimes be merged and one
person will sometimes be split (lighting, distance, a change of clothes). An NPC that never confuses people is being
handed identity. The thresholds are learned or tuned against cited human data, never set so the test passes. Bio
mapping, as we read it (Maxim sets the label): ANALOG. Primate face and person recognition is a familiarity
judgement over stored appearance in ventral temporal cortex, feeding person knowledge in the anterior temporal lobe.
Recollecting *where we met* is hippocampal and separate. A cosine-threshold match is a functional stand-in for the
familiarity side only.

## 4. What Overdrive brings, and what it won't do

- **A world that can withhold identity.** Overdrive will not name a person entity uniquely to Maxim. Each body has
  physical, perceivable features (height, build, clothing colour, voice pitch, gait speed), sensed through distance,
  light and smoke as readings, the way every Overdrive percept is built from the world (Overdrive's rule that the
  world produces every signal an NPC uses). Features are drawn so look-alikes exist; a test without them can't fail.
- **A scripted baseline:** an NPC given the oracle id, beside one that must recognize, on the same replay
  (bit-identical, Overdrive's determinism rule).
- **What isn't built:** no Overdrive sensor perceives another body yet. That sensor is Overdrive's half of R6, built
  on our side and reviewed there before anything is claimed. The future-bar rule then applies: if Maxim can't
  recognize yet, the test is a strict red gate naming this item, beside a passing test that the membrane hands Maxim
  the person's features.
- **No workaround here.** Overdrive will not keep a person table and feed Maxim its ids.

## 5. Questions for Maxim

1. Does re-identification ride on the EC as §3 proposes, or does Maxim see a reason (a mechanism, a review finding)
   that needs its own?
2. Is item 6's T2 the same need from another side? If so, should one plan serve both, and does a person key need the
   world anchor T2's notes expect?
3. Which release line takes it? It has no trigger today, and #1807 Q1 makes it the precondition for any individual
   person value.
4. Should the SEM path's `Entity.name` gain a declared rule (identity names are kinds, never individuals), so that no
   world hands Maxim an oracle by accident?
