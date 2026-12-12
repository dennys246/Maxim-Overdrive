# NPC authoring note, round 1: Determinism and replay

**Diff:** `git diff origin/main...HEAD` on `phase1/npc-authoring-note` (HEAD `f6c505c`): `docs/plans/npc_authoring_note.md`,
O166, O167, the roadmap section "NPC authoring (proposed 2026-12-12)", regenerated indexes. Docs only; a planning
input, not a contract. Findings are judged against the contracts the note will inherit when NA1's design opens.

**Read against:** `docs/design/boundaries.md` §6.1–§6.3 (record kinds, log record, header, rerun manifest, the three
tiers), `docs/design/npcs_and_sem.md` §1 (three clocks; "every real-Maxim run is an OPEN divergence until tier A"),
§3.4 (seeded streams, the within-stream draw-shift cost), §4.1 (thought cost, dial), `docs/design/inference_placement.md`
§4.2–§4.3 (response cache, pairing, rerun manifest items), `docs/design/world_model.md` §1.2 (D21),
`docs/maxim_upstream/exp64_cradle_conduct_prereg_DRAFT.md` (arms, seeds, aborts), `docs/roadmap.md` lines 181–235
(Phase 4 waits on tier A's subset, O29), and CC7 on `origin/phase1/creator-content-note`. Nothing was run; this is a
paper review.

**Counts:** 0 BLOCKER, 4 SHOULD-FIX, 3 NIT. No BLOCKER because nothing here is on the shipped path and the note
says it proposes; each SHOULD-FIX below becomes a contract BLOCKER if it reaches `docs/design/npc_authoring.md`
unchanged.

---

## SF-1. NA5's twin is not well defined: no replication unit, no seed count, and "toggle off" breaks pairing

**Anchor:** `docs/plans/npc_authoring_note.md::NA5`, also `::NA1` step 6 and O167 Q2.

**Defect.** NA5 promises "the difference with its interval, or 'no measurable effect on these cues'", from one
NPC and one twin. Three things the contracts already fix make that undefined as written:

1. **Replication unit.** `inference_placement.md` §4.2 "Pairing": two runs that differ in one variable stay paired
   through the cache only over their shared prefix, and "a paired analysis estimates d_z, with the seed as the
   unit". `npcs_and_sem.md` §3.4: within a Maxim stream, draws are sequential, so the first change in draw count
   shifts every later draw in that stream. A twin that lacks an early formative episode diverges from that episode
   onward, in every stream that episode touched. One pair is one sample; it has no interval. The note never says
   N seeds per arm, nor that the seed is the unit.
2. **Null versus noise.** With N = 1 a "no measurable effect" report is indistinguishable from an underpowered
   comparison, and a "difference" is indistinguishable from seed noise. Exp 64 needs N = 20 seeds × 7 arms for 64a
   and about 150 seeds for 64b, with gates (G2: p < 0.05 **and** same direction in ≥ 70% of seeds). NA5 cites
   "the conduct measure Exp 64 defines" but not its replication or its decision rule, so the workbench's verdict
   on a creator's episode has no stated power and no stated false-null rate.
3. **"Toggled off" is not Exp 64's manipulation.** Exp 64 replaces the event with a **matched neutral** one
   (arm B) and aborts any seed "whose cradle bytes differ between arms except at the planned event". Deleting an
   episode changes the life's length and event count, so every later episode lands at a different world time and
   drive state (hunger, fatigue, sleep pressure drift over the gap), and the arms differ in more than the planned
   event. Exp 64 also equalizes drives at probe start; NA5 doesn't say whether the workbench does.

**Failure scenario.** A creator removes "betrayed by the guild" and runs one twin. The twin's remaining 30
episodes are lived 2 world-hours earlier, it reaches the probe hungrier, and its Maxim streams shifted at episode
3. It refuses the guild envoy where the original traded. The workbench reports "betrayal → refusal" with an
interval computed from turns within one pair (pseudo-replication). The opposite also happens: a real effect
reports "no measurable effect" because N = 1. Either way the "honest by construction" promise of §1's verdict is
not kept.

**What would fix it (unverified):** NA5 cites `inference_placement.md` §4.2's pairing rule and Exp 64's arm rule
(matched replacement, cradle-bytes abort, equalized drives) instead of "toggle off", states the seed as the unit
and an N per comparison derived from Exp 64's measured scatter, and names the decision rule that separates a null
from an underpowered run. The cost of N seeds × 2 arms of lived episodes belongs in NA3's budget (SF-3).

## SF-2. "Accelerated, through the real loop" is ambiguous between Overdrive's loop and Maxim's runners, and only one of them has a world log

**Anchor:** `docs/plans/npc_authoring_note.md::NA3` (first and last bullets), `::NA1` step 3.

**Defect.** NA3 says lived episodes run "as a short scripted scene the NPC lives through, the way
`cradle_mother.py` and `curriculum_runner.py` already do", and then that "its world half replays bit for bit".
Those are Maxim's runners. They have no `Simulation`, no integer tick, no intent log and no header: nothing replays
bit for bit, because there is no world half. If instead the scenes run in Overdrive's `Simulation` (an EC1 sandbox
scene, as NA1 step 4 suggests), "accelerated" must mean the dial, and the contracts put conditions on that the
note doesn't state:
- The dial is invisible to cognition only under a holding `latency_policy`; under `abandon` it changes outcomes,
  and the run is flagged tier 3 (`boundaries.md` §6.3; `npcs_and_sem.md` §3.1's negative control).
- Against real Maxim the dial-invisibility and prompt tests are strict red gates until tier A (`npcs_and_sem.md`
  §1, §3.1). Before tier A, Maxim's substrate runs on the wall clock (the 30 Hz Default Network, the
  0.5 s `llm_submit_interval`, the hippocampus's 30 s wall de-dupe window), so a life lived at 20× gets a twentieth
  of the Default Network ticks per world second and merges episodes a world-minute apart.
- Acceleration is bounded by thought cost: a late thought dilates the world (O4, D21's "the world dilates ...
  never hidden"), so a life of many talking episodes cannot run faster than the model's wall throughput.

**Failure scenario.** The interim slice (O167 Q2: "the inspector plus twins on the hand-built NPCs") is wired to
`curriculum_runner` because NA3 names it. The same life lived twice on a loaded and an idle machine produces
different hippocampus contents (wall de-dupe), the inspector shows different episodes, and there is no log to
replay to find out why. Or it runs in `Simulation` under `abandon` to go faster, and every twin result is tier 3
without the workbench saying so.

**What would fix it (unverified):** NA3 states which loop lives the life (Overdrive's host stepping an `AgentPort`,
given "through the real loop"), that "accelerated" is the dial under a holding policy, that a run under `abandon`
or with a machine-decided `thought_failed` is tier 3 and is labelled so in the workbench, and that no lived life
or twin runs on real Maxim before tier A's subset (O29), the same precondition Phase 4 has. The Maxim runners are
then cited as prior art, not as the mechanism.

## SF-3. NA3's tier-2 claim names no retained artefacts, and a stored agent home has no stated life across pymaxim versions

**Anchor:** `docs/plans/npc_authoring_note.md::NA3` ("Determinism" bullet).

**Defect.** "Its agent half is a tier-2 rerun" is a bit-identical claim (`boundaries.md` §6.3's table: tier 2
reproduces "the world and the agents, bit for bit"). Tier 2 needs, beyond the log: the rerun manifest (digests of
`data/agents/`, the roster, each agent home's **initial** state, the pymaxim version and config digest, the
inference items of `inference_placement.md` §4.3, the agent seed namespace, the syllabifier version) and the
response cache, which is "one cache per log segment, per save, never global" and exists only after tier A and the
barrier. The note keeps only "the resulting agent home". Without the cache and manifest a lived life is tier 3:
rerunning it calls the model again and yields a different NPC. The note's own sentence — "a shipped NPC is the life
that was inspected, not a rerun of it" — is right and is the actual guarantee; the tier-2 sentence overstates what
is kept.

Second gap: the stored home is the shipped artefact, but the rerun manifest refuses on a pymaxim version mismatch,
and Exp 64 lists "re-run on any change to ... the seed-memory path, consolidation, or `recommend_action`". The note
doesn't say what happens to a shipped home when pymaxim moves: migrate the home (a save-format migration, CLAUDE.md
"every format is versioned"), or relive the life, which is a fresh stochastic draw and not the NPC the creator
inspected.

**Failure scenario.** A creator ships an NPC lived on pymaxim 1.3.x. Pymaxim 1.4 changes the episode store. The
home won't load; the only recovery is to relive from the life document, and the relived NPC no longer refuses the
guild envoy. Nobody can say whether the change came from Maxim or from sampling, because the cache that would have
pinned the replies was never kept.

**What would fix it (unverified):** NA3 says which tier a lived life is (tier 2 only if the segment's cache and the
rerun manifest are stored with the home and no thought failed; otherwise tier 3), lists those artefacts as part of
what the workbench stores, and names the agent-home format's version and migration rule (the save v1 the
`npcs_and_sem.md` §3.4 stream state already depends on) as a question for NA1's design.

## SF-4. "Only the resolved life is logged" names no log: a life is not a world-log record kind, and the response cache it cites is scoped to a play segment

**Anchor:** `docs/plans/npc_authoring_note.md::NA2` (first bullet), echoing CC7.

**Defect.** CC7's split works because an imagined object enters play as an `imagine` record that carries its
resolved spec inline, and `imagine` is in `boundaries.md` §6.1's closed `record.kinds` vocabulary. A life is not an
in-play input: it is authored before play and consumed when the NPC is lived. There is no `life` kind, and none
should be added, since the world log holds world inputs. So "logged" has no referent. Likewise "proposals stay in the
response cache": that cache is per log segment, written in live play and read on a rerun, keyed by thought request
ids (`inference_placement.md` §4.2); an authoring-time generator call has no segment and no thought request id.

The reproducibility the note needs is simpler and is not stated: the resolved life is a versioned document read
through a gate, and its digest is part of what the lived run records (the header if the life is world content, or
the rerun manifest beside each agent home's initial state), so a stored home can be traced to the exact life it
lived. The generator's model, prompt version and sampling for a proposal are provenance of the document, not of
the run.

**Failure scenario.** Two creators edit one life; the lived run's records don't carry the life's digest; a home is
later found to have lived an older revision of the timeline, and nothing in the manifest shows which.

**What would fix it (unverified):** NA2 replaces "logged" with "stored as a versioned life document whose digest the
lived run records", and says where generator responses are kept (the spec generator line's own store, if it has
one), without reusing the play-segment cache's name.

---

## NIT-1. "Bit for bit" without "on the recording environment"

**Anchor:** `docs/plans/npc_authoring_note.md::NA3`. CLAUDE.md and `boundaries.md` §6.3 promise bit identity only on
the recording environment; an environment mismatch downgrades replay to an outcome-class check. A shipped NPC's
home moves between machines, so the qualifier matters to a reader. Add it.

## NIT-2. "Same cues" is undefined when NA1's step 4 is interactive play

**Anchor:** `docs/plans/npc_authoring_note.md::NA5`, `::NA1` step 4. A creator "playing against" an NPC never
presents the same cue twice, and the twins' own actions change their world (closed loop). Exp 64 uses a probe
harness offering the same SEM affordances every turn, in a fixed counterbalanced order. NA5 should say twin cues
are a scripted probe sequence, not play; play is for step 4 only. (Part of SF-1's well-definedness; listed apart
because the fix is one sentence.)

## NIT-3. The model profile is a stated non-promise the comparison should carry

**Anchor:** `docs/plans/npc_authoring_note.md::NA5`. `npcs_and_sem.md` §4.1 records that "the outcome class is not
promised across model profiles", and placement is a recorded, never-refused manifest item. A twin verdict on the
creator's local model says nothing about a player's placement. The report should carry the placement digest it ran
on (Exp 64 pins `single` per arm).

---

## Checked and found sound

- **LLM output captured, not regenerated.** NA2 keeps proposals behind a validating gate (O57) and makes the
  resolved life, not the generator's output, the input to living; the generator is never on the replay path.
- **Shipped NPC is the inspected life.** NA3's last sentence stores the lived home rather than rerunning it: the
  right guarantee given that agents are tier 2 at best.
- **No clock reaches the world.** Nothing in the note feeds wall time, arrival order or a generator result into
  `World` unrecorded; NA6's graph keeps CC6's sorted-by-id firing order and coupling through fields.
- **NA5's deterministic membrane check** (each rate paired with a check that the membrane carried the cue) matches
  CLAUDE.md's future-bar evidence rule.
- **Schedule.** O167 Q2 puts design after Exp 64's first verdict and build after Phase 4's NPCs, which wait on tier
  A's subset (roadmap, O29), so the tier-A precondition in SF-2 is consistent with the ruled schedule; SF-2 asks
  only that the note say so, since the interim twin slice is the one place it could slip.
- **Roadmap and decision records** make no determinism claim.

## Outside this lens (passed on, not counted)

NA3 makes formative episodes lived (`experienced`), while Exp 64 writes its cradle through the seed-memory path
(OD-B3, which the note itself classes `narrated`). O167 Q2 gates the design on Exp 64's verdict, which then measures
the path the workbench does not ship. For the Bio-faithful integration reader.
