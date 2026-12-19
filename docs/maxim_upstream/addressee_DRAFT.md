# Who was spoken to: a question to D5's "addressed by source" and to C5 floor-holding (DRAFT)

**Overdrive id:** OD-C24 (`docs/roadmap.md`, Phase 3, tier C; added on the owner's ruling, 2026-12-19). **Venue:** one
issue for Maxim's owner: a question to the decision behind #1928's `addressed=`
(`waiting_input_consume_1928_approach.md`, D5) and a scope question to C5, floor-holding
(`overdrive_refactor_candidates.md` tier C; Overdrive's OD-H5). **Maxim tree read:** `origin/main` `2f6aeb16`
(2026-12-19). **Source:** Overdrive's lesson 79 and slice 2's session 1. Slice 2 is Overdrive's second playable
prototype, with scripted (not Maxim) characters. **Not filed;** the owner posts it, or gives the go.

## 1. What is asked against

**D5 (Session R, owner, 2026-10-24):** being addressed is "read from the source, never from which field carries the
text" (`runtime/loop_perception.py::_addresses`: true when the observation's `source` is in `ADDRESSED_SOURCES` =
`{"cli", "voice", "speech", "transcript"}`, or has none). #1928 builds on it: `PerceptionAgent.publish_arrival` takes
a required `addressed: bool`, and an addressed arrival gets D5's always-enrich and the salience of what a person says.
So whoever builds the percept decides whether the agent was addressed; the agent never infers it. For a robot with one
operator, or a chat window, the channel is a fair proxy. In a world where several agents hear the same words, every
listener's speech percept arrives on a `speech` source, and each would take the words as meant for it.

**Searched (B22) at `2f6aeb16`:** `docs/plans/` (active, `deferred/`, `archive/`), `DECISIONS.md` and `src/` for
addressee, addressed, `ADDRESSED_SOURCES`, joint attention, turn-taking, audition, vocative, who is spoken to; Maxim's
issues (with `gh`) for addressed and turn-taking. Found: `src/` has no addressee, joint-attention, turn-taking or
audition model; the SOUND/`speech` modality is a stub (`agents/modality.py`, "future audio pipeline"), already
carrying `spatial_source` and `entity_source`; turn-taking is settled by push-to-talk in `reachy_dm_app.md` and
`maxim_ui.md`; joint attention appears only as a dropped framing in an archived plan; C5 covers when to reply, not to
whom words were meant. Overdrive's own read of the same code at `fb34a4b0d` (slice 2's session 1) found the same.

## 2. Evidence

In slice 2's session 1 the server gave the player's words to the nearer listener. All 8 lines meant for the AI went to
the vendor, whose stall stands under the AI's camera, and nothing showed the player who heard
(`docs/design/reviews/slice2_build/session1_forensics.md`). The player read the silence as a rule ("maybe only one
use?"). Overdrive then made the player name the listener and showed who heard: a prototype's simplification, not the
answer. **Limits:** one designer, scripted listeners; no Maxim agent was in the loop.

## 3. Questions

1. **To D5.** For an embodied agent among several listeners, should "addressed to me" be the listener's inference
   (from the speaker's gaze or facing, a name or vocative, distance, and who holds the floor), with the source as one
   cue among them? If D5 stands, which layer outside the agent is expected to decide it?
2. **To #1928's seam.** Is `addressed: bool` the right shape for an inference, or does it need a graded value and
   its cues, so a misjudged address can be learned from?
3. **Scope, to C5.** Floor-holding decides when the agent replies. Does who holds the floor, and so to whom the next
   words are likely meant, belong to the same plan, or to the audio pipeline the SOUND stub names?

## 4. What Overdrive does meanwhile

The world delivers speech to every listener in earshot and always shows the player who heard. It does not pick a
recipient for Maxim NPCs, and a slice that needs one says so as a finding. The speaker's half (what the player
chooses to address) is Overdrive's contract to write; the listener's half is this ask.
