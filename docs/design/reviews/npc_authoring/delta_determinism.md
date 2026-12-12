# NPC authoring note, delta round: Determinism and replay

**Diff:** `git diff 1ff1b95 170484a` (the fold of round 1): `docs/plans/npc_authoring_note.md`, O168, lesson 67,
OD-B14 to OD-B17, the roadmap's "NPC authoring" section, the foundations plan's id list, regenerated indexes.
**Read against:** `docs/design/boundaries.md` §5.3 (agent homes, response cache rows), §6.1, §6.3 (tier table),
`docs/design/npcs_and_sem.md` §1 (three clocks, today's wall-clock violations), `docs/design/inference_placement.md`
§4.2 (pairing), `docs/standards_backlog/B5-performance-budgets.md` and `docs/known_gaps.md` (physics slower than real
time). Paper review; nothing run. Maxim was not needed for this lens's delta.

**Counts:** round 1 statuses: 6 fixed, 1 open (narrowed). New: 0 BLOCKER, 2 SHOULD-FIX, 1 NIT.

## Round-1 statuses (set by this reviewer, O25)

| Finding | Status | Read from the tree |
|---|---|---|
| SF-1 twin not well defined | **fixed** | NA5 now: matched neutral replacement, never deletion; equalized drives; scripted probe sequence; "the unit is the seed", N seeds per arm, a null stated as "no effect larger than D" with D the detectable effect; N counted in the budget. `inference_placement.md` §4.2's pairing rule is not cited, but the seed-as-unit rule it carries is stated. One residue is new text and is D-N1 below. |
| SF-2 "accelerated" ambiguous; dial conditions | **open (narrowed)** | The loop ambiguity is fixed: NA3 says scenes run in Overdrive's world and Maxim's runners are prior art only, and acceleration is dropped until tier A. Not folded: that a run under `abandon` or with a machine-decided `thought_failed` is tier 3 and labelled so, and that a pre-tier-A run on real Maxim is an OPEN divergence (`npcs_and_sem.md` §1). The fold instead *allows* pre-tier-A lives ("Lives run at the experience clock's rate until tier A"), which turns the remaining half into D-S1 and D-S2. |
| SF-3 tier-2 claim names no artefacts; home across pymaxim versions | **fixed** | NA3 "Determinism" lists the life document by digest, the intent log, the rerun manifest and the per-segment response cache, and says that without them a life is tier 3. The version half is deferred by this reviewer: NA3 "Shipping" and O168 hand what a pymaxim move does to a home to Phase 4's save format and §5.3's agent-home row; trigger: save v1's design. (The "no thought failed" condition is missing; counted in D-S1, not here.) |
| SF-4 "logged" names no log; cache misused | **fixed** | NA2 now says nothing from the model reaches an agent, world or log before the life document's gate; the play-segment cache is no longer named for generator proposals; NA3 makes the life document's digest part of what a lived life is. Where the digest is recorded (header or rerun manifest) and where generator provenance is kept are left to the design, which is acceptable for a plan. |
| NIT-1 "on the recording environment" | **fixed** | NA3. |
| NIT-2 "same cues" under play | **fixed** | NA1 step 6 and NA5: "a scripted probe sequence, not interactive play". |
| NIT-3 model placement | **fixed** | NA5: "Each verdict carries the model placement it ran on". |

## New findings

### D-S1 (SHOULD-FIX). NA3 lets lives run before tier A and still promises a tier-2 rerun, whose artefacts exist only after tier A

**Anchor:** `docs/plans/npc_authoring_note.md::NA3` ("A scene runner does not exist" and "Determinism" bullets).

**Defect.** The fold added "Lives run at the experience clock's rate until tier A", so lives (the interim slice of
O168 Q2, and OD-B17's lived arm if run here) are now explicitly lived on real Maxim before tier A. The next bullet
says a lived life is tier 2 given the intent log, rerun manifest and "per-segment response cache". But
`boundaries.md` §6.3's table makes tier 2 available only "after tier A and the barrier", §5.3's response-cache row
says "after tier A", and tier 3 is "anything with live models, abandon, or machine-decided failures". Before tier A
the substrate also reads the wall clock (`npcs_and_sem.md` §1: about 880 host-clock reads, the 30 s wall de-dupe
window, the 30 Hz Default Network), so no stored artefact makes the agent half rerun bit for bit. The bullet reads
as if storing the four artefacts is sufficient; it is necessary, not sufficient, and the conditions that force tier 3
(pre-tier-A, `abandon`, a machine-decided `thought_failed`) are not stated.

**Failure scenario.** The third planning session schedules the interim slice (inspector plus twins) on the
hand-built NPCs before tier A, as O168 Q2 permits. The workbench stores log, manifest and an (empty or nonexistent)
cache with each home and labels the lives tier 2. A creator later reruns a life to debug an odd refusal; the rerun
differs from the shipped home, and the label told them it would not.

**Fix (unverified):** NA3's Determinism bullet states that a life is tier 2 only after tier A and the barrier, with
the four artefacts, under a holding `latency_policy` and with no machine-decided `thought_failed`; every other life
is tier 3 and the workbench labels it so.

### D-S2 (SHOULD-FIX). "The experience clock's rate" is undefined, and a pre-tier-A life at that rate depends on machine load, which confounds twins

**Anchor:** `docs/plans/npc_authoring_note.md::NA3` ("A scene runner does not exist"), `::NA5`.

**Defect.** "Experience clock" is not one of the three clocks `npcs_and_sem.md` §1 owns (world, body, perceived);
the nearest terms are Maxim's "experience time" (OD-B11) and the dial. The bullet's own premise defeats its
conclusion: it rejects compression because Maxim's substrate is on the wall clock, but it cites that the world runs
1.4 times slower than real time (B5; `known_gaps.md`: 1.2 to 1.45 s per 0.5 s step under heavy load, about 3.6 times
at 5×10⁶ cells). A world that dilates by a load-dependent factor gives wall-clock Maxim a load-dependent number of
Default Network ticks, submit intervals and de-dupe windows per world second, exactly the effect that made
compression unacceptable. So before tier A the life an NPC lives is a function of machine load, not only of its
life document and seed. NA5's twin design does not say how arms are protected from that: seeds as the unit handle
sampling noise, not a systematic load difference between arms.

**Failure scenario.** Arm A (original life, 20 seeds) runs overnight on an idle machine; arm B (matched neutral
replacement) runs the next day while a gate and a Godot golden run share the CPU. Arm B's world dilates more, its
hippocampus merges more episodes inside the 30 s wall window, and conduct differs. NA5 reports an effect of the
replaced scene that is an effect of load; with seeds as the unit and N chosen for power, the interval looks clean.

**Fix (unverified):** NA3 names the clock in §1's terms (the dial at 1×, presumably) and says a pre-tier-A life
depends on wall time and load (an OPEN divergence, `npcs_and_sem.md` §1); NA5 requires arms interleaved per seed on
one machine, with the measured dilation (`npcs_and_sem.md` §4.5) recorded per run and compared across arms, until
tier A removes the dependence.

### D-N1 (NIT). NA5's "byte check" has no object on the lived path

**Anchor:** `docs/plans/npc_authoring_note.md::NA5` (first bullet).

**Defect.** Exp 64's abort compares *cradle bytes*, which are written and fixed. On the lived path, the life
documents differ only at the replaced scene by construction, so a byte check over them cannot fail; and the lived
run's world log legitimately differs after the scene, because the NPC's own intents change the world (closed loop).
"A byte check confirms the lives differ only there" names neither object, so the guard either cannot fail or cannot
pass. **Failure scenario:** the design inherits the sentence, implements it over the life documents, and it is a
check that cannot fail (CLAUDE.md: a BLOCKER when it reaches code). **Fix (unverified):** say what is compared: the
life documents (trivially), plus the world log up to the replaced scene's first tick, which must be byte-identical
across arms of one seed.

## Checked and sound in the fold

- NA5's "conduct is the verdict; `substrate_diff` only explains it" matches the crucible evidence and keeps the
  verdict on a replayable observable.
- NA3 "Shipping" and O168 keep the inspected home as the NPC, and refuse moving it before pickle-free persistence;
  no rerun is the shipping path.
- NA2 keeps the generator off the replay path entirely.
- O168, lesson 67, OD-B14 to OD-B17 and the roadmap text make no determinism claim beyond the note's.
