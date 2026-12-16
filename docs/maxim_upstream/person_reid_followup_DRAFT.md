# Person re-identification, after sight became pixels: a follow-up comment on Maxim #1810 (DRAFT)

**Overdrive id:** OD-C16 (`docs/roadmap.md`, Phase 3, tier C). Follows [person_reid_DRAFT.md](person_reid_DRAFT.md),
filed as Maxim #1810 (2026-11-25), and the probe's results comment on it (2026-11-29 UTC).
**Venue:** one comment on #1810, plus two pointer comments (texts below): on #1967 for the probe point that bears on
routing, and on #1971 for the place questions and the third name route. No new issue: the comment says which of #1810's questions still live there, what the probe still supports now that sight
crosses as pixels, Q1 for places, and Overdrive's own evidence for Q6.
**Done when:** Q1, Q3's measurement half and Q4 to Q7, with the place forms of Q1, Q4, Q5, Q6 and Q7, are each
answered in §B or the plan that takes the person or place case, or recorded there as open with a trigger. #1810 itself states no
completion rule; this is Overdrive's. Q2 and Q3's routing half are #1967's.
**Maxim tree read:** `origin/main` `24c8c6847` (2026-12-13). `deferred/cross_modal_perception_fabric.md` is unchanged
since #1810's read at `0dd412e4`. Several files #1810's §2 cites have changed since; the symbols it relies on
remain (`ATL.activate_substrate_node`, `EntorhinalCortex.pattern_complete_or_separate`, `register_substrate_node`).
§B was searched for place, landmark and scene: it has no place identity (the fabric's population code for bearing
sits outside §B). `embodiment/tool_bridge.py` read for Q6. Review:
`docs/design/reviews/person_reid_followup/`.

## The comment

**What changed on Overdrive's side.** Sight now crosses Overdrive's world–agent boundary as pixels rendered per NPC
eye (Overdrive O159), and until Maxim's visual receptor exists NPCs perceive no appearance at all (O162): no declared
features, no stand-in. So a person is re-identified from what an encoder makes of an image (and, for voice or gait,
of whatever receptor carries them), and Q1's "the foveated person's appearance" now means that encoder's output.
Until then an Overdrive NPC cannot tell two people apart by appearance, and the slice test that first needed it waits.

**Where each question now lives.** Q2 and Q3's routing half are #1967's, as its comment here says. Q1, Q3's
measurement half, and Q4 to Q7 stay here, unanswered.

**What the probe still supports.** The probe handed people's features to `SensorEncoder` perfectly, by design, so no
number in it binds an image encoder. What carries over is the bar's shape for Q3's measurement half: a person
threshold judged against **both** a per-person merge rate and a miss rate over a population of regulars (the probe's
game bar: median merge ≤ 0.10 and median miss ≤ 0.20 at P = 20), not the pairwise band
([results comment](https://github.com/dennys246/Maxim/issues/1810#issuecomment-7248084639): 0.95 met the pairwise
band but merged 0.31 of non-twins at P = 20; about 0.98 met the bar). A merge bar alone is met by a threshold that
never recognises anyone. Every condition that met the bar had low within-person noise (σ_w 0.1), none had the
clothing-change stress, and within a condition 1 to 8 of the mechanism combinations met it, so it says nothing yet about a noisier image
embedding. We ask that the threshold and the centroid policy (#1810's item 4: running mean, frozen first sighting or
averaged appearance) be pre-registered on Maxim's side against that two-sided bar, on the embedding the receptor
produces. The probe's other point, that `world`'s A4 gain cost a person block its identity, is evidence for the
routing question #1967 now owns; a pointer there links it.

**Q1, for places.** The place-map plan Maxim's owner discussed (relayed in #1971) takes place re-identification as
the same problem as person re-identification. §B, as written, has no place identity, and the two differ: §B decides
by what is at centre, while a place is the surround, and animals tell places apart with self-motion and context as
well as appearance. Does the plan that answers Q1 take places, and on what input? If it does, Q4 (does value widen
matching for a valued place), Q5 (is a private place identity-bearing for export) and Q7 (does a corridor seen once
leave a permanent cluster) apply to places too, beside #1971's questions to the place-map plan.

**Q6, with Overdrive's evidence.** Q6 asked that a world name kinds, never individuals. Overdrive's bridge makes each
environment region a Maxim `Entity` named by the region's authored name (`to_maxim_entity`). The name then reaches an
agent three ways: Maxim's `generate_tools_for_entity` builds every tool's name from `Entity.name`; the readings and
results those tools return carry `entity_name`, which the bridge fills with the region name; and the bridge's
`structure` modulator asks for its target by that name. No Overdrive NPC acts through this path yet, but once one
does, the first route is Maxim's own tool layer, which the world cannot change alone. Does Q6's rule extend to places, and how should an agent's tools address an entity it has not been
told the name of?

**What Overdrive brings.** #1810 §4 stands, with two changes. Its visible features (height, build, clothing colour,
gait) are no longer declared readings (O162): they reach an NPC only as rendered images, once the receptor exists;
voice pitch waits on a hearing receptor of its own. And the sensor Overdrive owed for its half is now the NPC eye
(#1967), so the strict red gate waits on that receptor. Ground-truth person and place ids stay on the evaluation
side, except through the name routes Q6 asks about, which no NPC uses yet.

**Posted** 2026-12-13 on the owner's go, as the
[#1810 comment](https://github.com/dennys246/Maxim/issues/1810#issuecomment-7687076651), with paragraphs unwrapped and
a one-line opener. The two pointers below are as posted; two words changed from the reviewed draft: the #1967 pointer
names #1967's own Q3 ("the crossing"), and the #1971 pointer says it adds to §4 rather than corrects it, since §4 was
incomplete, not wrong.

**Pointer comment on #1967** ([posted](https://github.com/dennys246/Maxim/issues/1967#issuecomment-7687077923)):
"#1810 has a follow-up from Overdrive. The person re-ID probe found that `world`'s A4 gain cost a person block its
identity. That is evidence for the routing half of #1810's Q3, which this issue took over (its Q3, the crossing):
[link]."

**Pointer comment on #1971** ([posted](https://github.com/dennys246/Maxim/issues/1971#issuecomment-7687078176)):
"#1810's follow-up asks whether the plan that answers person re-identification takes places (Q1), with place forms
of Q4, Q5 and Q7. It also adds to this issue's §4: besides `SensorReading.entity_name` and the `structure` target, a
region's name reaches the agent through `Entity.name`, from which Maxim's tool layer builds every tool's name: [link]."
