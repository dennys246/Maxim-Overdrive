CS-S6 acceptance survey for the owner (main a1b591d, 2026-12-18). Proposals are the author's; every ruling is yours. This is the survey as the owner ruled on it, before any record was written; the rulings are O202–O213.

Correction first: my brief to the bodies reader said #172 shipped step 5b's PR (1). It didn't: #172 (dc460e1) changed 21 files, all under docs/. No body code is on main.

THE FIVE THE SWEEP NAMED

1. boundaries.md: PROPOSE accept the world half (§2–§6, §9), with named open items, after one reviewer pass; agent half not yet.
- Built: the layers and import contracts, the sealed core's banned list, the window, frames, the gate registry, the handshake, tokens and sessions, strict JSON, and the intent log v1 with its header.
- Unbuilt: §7 (AgentPort, StepOutput), §5.3's agent rows, §8.2's content split, and the §3 profile-hook tripwire. The tripwire has no row tracking it.
- Rounds: O7 let the world half proceed and parked the agent half. Nothing accepts the document.
- Open:
  - The foundations delta-1 BLOCKERs (DD-B1, DD-B2, DTB-B1, Arch B1/B2, Wire B1/B2) have no fold record or status anywhere.
  - TB2-S9 is partial, and the fold audit's overclaims (Wire S10 among them) were never resolved.
  - Stale text: §5.2 still describes an import-linter rule where the code uses an allowlist; §11 is history ("main is still the initial commit"); O8's window owners name `World.advance` and `imagination.place`.
- Items to name: a reviewer's statuses on those delta-1 BLOCKERs, TB2-S9 and the audit overclaims; the tripwire built or dropped, with a row; §5.2 rewritten as built; §11 marked history; §7 handed to npcs_and_sem §6; the §13 OD items.

2. world_model.md: PROPOSE not yet as a whole; accept §1.1 (the verification rule) and §3's principle now.
- CLAUDE.md already treats those two as owners, and code builds on them everywhere.
- Rounds: the six-lens review on 66310f4 found 15 BLOCKERs and about 60 SHOULD-FIXes. It has no fold, no delta, no stop ruling and no acceptance.
- Several of those BLOCKERs still stand word for word:
  - X1: the 0.05 m speed claim, which the known gap "physics runs slower than real time" contradicts (0.1 m measures 1.4× slower than real time);
  - Arch B1 / Phys B2: "budget freedom" (:60);
  - Phys B4 / BM-2: fines into the gas;
  - Phys B3: strike decided at the cell mean (damage/strike.py).
- Built: tiers carry no physics, cross-grid tests, the band gate, heat conservation, region_id, batched topology and the frame grammar. Unbuilt: sleeping chunks, gas and fines, breach by thickness, the ledger, CSG footprints, the face table, and §7's reserved channels.
- Stale:
  - §10's order and step-8a triggers, which two known gaps still cite;
  - `lab_and_core_loop.md`, which doesn't exist;
  - D31–D38 and subcell_solids' §1.1/§2/§5/§6 revisions, never edited in.
- To accept the rest: a ruling that closes round 1 by supersession, giving each BLOCKER as overtaken (by which design) or open.

3. npcs_and_sem.md (15,805 words): PROPOSE accept the world-facing §1 and §9 with named items; agent half §2–§7 not yet.
- The agent half stays the frozen reference under O19 until phase1/agents builds it.
- Rounds: closed by O19; the §6 reopen under O36 was folded, and Maxim's v6 review says SOUND.
- The status line still says "§6 is reopened", and nothing records the reopen as closed.
- Built: §9's integer tick and the refusal of client tick fields. §9's day_length_ticks and epoch_us are absent. §2–§7 are unbuilt (bridge.py:192 still carries a TEMPORARY marker).
- Items to name:
  - close the O36 reopen on the record;
  - OD-A20's red gate, which the fold found can't go red (normalisation cancels its effect);
  - G2b, waiting on Maxim #1361;
  - §6.6 "measured effect" and §5.2, superseded by the sem_stimuli receipt but unmarked;
  - the receipt-key disagreement: sem_stimuli §6.2 says (pid, kind), boundaries §6.1 says (actor_id, seq);
  - Maxim citations pinned before 1.3.5, so they need a Maxim read.

4. inference_placement.md and inference_gateway.md: PROPOSE not yet; one reviewer pass would move both to accept-with-items.
- Their own check (check_other_lenses.md) reads: "not ready to hand off: one open BLOCKER-class status (B2/D7), one new contract BLOCKER (taint's transitive leg)".
- fold_check.md answers it, but with author claims only: it has no status column and nothing cites it.
- Nothing is built.
- Items to name after that pass: N4 (refused/cancelled versus tile_and_client §3.3); the OPEN divergences; the known gap npc-inference, which has no gate; re-citation against 1.3.5; IP §0's "11 rulings" against 13 records, one of them with no id.

5. npc_inspector.md: PROPOSE no new record. O82 already calls itself "This acceptance".
- O82 accepts the end of the paper rounds, not the folds: "decides nothing about whether a fold is right", and phase1/agents' first round sets their statuses.
- Fix: the status line cites O82, and the two lines that call #81 "unmerged" are corrected (it merged as ecca3a4).
- Overdue (raising it now): §9 promised a Maxim upstream draft, an OD- id and a lesson once step 4 merged. Step 4 merged 2026-11-28, and none of the three exists.
- Nothing is built. phase1/agents' checklist has no inspector items yet, though O84 says they enter it.

OTHERS NOT MARKED ACCEPTED

6. generation_harness.md: PROPOSE not yet; it needs a ruling, not a review.
- §2 hard-codes "Batch jobs never use a hosted model". Stage 1b found no local caller (R precision 0.58–0.65 against a 0.8 bar; hosted 0.89), and the harness's first consumer is stage 2's data job.
- The document was never revisited after the spike results it said it would wait for.
- Its header still lists preconditions as unmerged, though all have merged.
- Its 2026-11-22 owner rulings live only in reviews/generation_harness/owner_rulings.md, with no O-ids. NS7 is the author's decision "for the owner to confirm", unconfirmed.
- Nothing is built.
- Needs: a ruling on local-only for the stage-2 job in light of 1b/1c; a trigger to replace "after the spike's results"; the rulings filed as records.

7. fire_model.md: PROPOSE leave as "the direction". The label is deliberate and correct; its 12 delta BLOCKERs are assigned to fire_solid, client_objects (accepted), the 6.2 design (Phase 2) and an NPC fire note that doesn't exist yet.
- Raising this now: fire_solid.md, which those BLOCKERs moved to, has no status line, and its round-1 fold has 98 rows, all `open`.
- No reviewer ever set a status on fire_solid, and it has no delta round, yet code is being built from it: 6.0a's data merged, with 6.0b and 6.1 next.
- That is the real CS-S6-shaped gap. PROPOSE: a reviewer status pass on fire_solid's fold before 6.0b's code.

8. bodies.md: PROPOSE accept with named items.
- O175 stopped the rounds, and the owner ruled O172–O176 and O201 and authorised building from it.
- Items to name: fold 4 ("no reader has checked this fold"); BF-S1, waiting on OD-C20; the deferred "5b's code" rows (DE8, DD-S1, DD-N2, Wire S6/N2/N3 and others); D-BF4/5, waiting on agents.
- The status line needs a refresh: it mentions neither O175's stop nor fold 4.

9. ip_marketplace.md: PROPOSE leave as a note. It is unreviewed by design and waits for the Phase 8 decision.

10. ip_and_licensing.md: PROPOSE accept §6 with its named deferrals, once one conflict is ruled; the rest stays research until the Phase 6 gate review.
- §6 was reviewed and ruled in O137.
- The conflict: §6 item 2 allows one licence value, first-party/all-rights-reserved ("a reader refuses others"), but O151 makes content/poc/ CC BY 4.0. A PoC object placed in the world would be refused.

11. world_v2.md and realtime_lanes_coop.md: PROPOSE status lines saying "superseded"; not accepted.
- The banners name their successors correctly.
- But live text still cites sections of both as contract:
  - sim_core.md:31 (ledger owner "world_v2 §2.6"), :141 and :180;
  - roadmap.md:459;
  - npcs_and_sem.md:993 and :1053;
  - docstrings in topology.py, grid.py, grammar.py, frame_header.py, limits.py, server.py, sessions.py, tokens.py and scripts/wire_fixtures.py.
- That is a one-owner-per-contract clean-up. Either the banners read "superseded except §§…, until moved", or those clauses move to live owners.

ALREADY ACCEPTED, FROZEN OR RULED (not proposed): client_objects, client_rendering, tile_and_client, sem_stimuli, sim_core, verify_harness, records_layout, kinematics, torch_pilot, subcell_solids, validity_floor, contracts.

FORM OF THE RECORDS: once you rule, one decision record per document ruled on: accept, or accept-with-items, each item named with its trigger. I mint each id with next-id at writing time, after telling the coordinator. Status lines follow the rulings. Every "not yet" gets a row saying what moves it.
