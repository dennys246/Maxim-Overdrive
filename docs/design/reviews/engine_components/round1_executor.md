# Engine-components note, round 1: Executor

## Scope

- **Commit:** `5a2b2b6` on `phase1/engine-components-note`; base `origin/main` at `20492e9`. Diff
  `git diff origin/main...HEAD`: `docs/plans/engine_components_note.md` (new), `docs/roadmap.md` (the "Engine
  components" section and the OD-C17 row), `docs/design/decisions/boundaries/O161-…md` (new), one line in
  `docs/plans/foundations_plan.md`, and the regenerated `boundaries.md` decision log and `decisions_index.md`. The four
  commit messages (`4f83ac5`, `583e7cb`, `cf5c699`, `7e5d122`) were read as claims too.
- **Lens:** Executor, as a design review (`docs/code_review.md`, "Design reviews"): are the document's claims about
  the existing code, documents, ids and numbers true?
- **Read:** `docs/code_review.md`, `CLAUDE.md`, the whole diff; the cited sections of `client_rendering.md` (§3.1,
  §4.2), T9's record, `tile_and_client.md` §2.3 and §3.1, `sim_core.md` §9, §10, §14, `boundaries.md` §6.2–§6.3,
  `world_model.md` §1.2 and D21/D33, `client_objects.md` §1, `body_standard_note.md` R2/R3,
  `long_term_features.md` "Performance", B5, B24, `fire_solid.md` §4.2, `reviews/fire_data/delta_physics.md` D2,
  `src/simcore/core/{inputs,imagination,checkpoint}.py`; the creator-content note at `origin/phase1/creator-content-note`
  (`9ac5a82`) and the remote-client roadmap at `origin/phase1/remote-client` (`9806b43`). Maxim read-only at
  `b96c6bc09` and `origin/main` (`cfc563733`) with `git show` and `git grep`; nothing fetched or written there.

## Checks run

- **Word budgets:** `wc -w` gives the plan 1,916 words (budget 2,500) and the O161 record 295 words with its front
  matter (decision budget 400, `records_layout.md` §6). The roadmap is exempt (B24, O41). Pass.
- **`scripts/check_plan.py`** (`/opt/homebrew/bin/python3.12`): `check_plan: PASS (0 finding(s))`, so OD-C17 is
  listed in `foundations_plan.md` as `7e5d122` says. `test_check_plan.py::test_the_real_plan_passes` exists.
- **`scripts/lint_standards.py --base origin/main`**, run with another worktree's venv interpreter (no install; system
  Python lacks `yaml`), `PYTHONDONTWRITEBYTECODE=1`: `PASS (0 finding(s))`.
- **Ids:** O161 and OD-C17 are free on `origin/main` and on every branch and worktree I listed (creator-content holds
  O159, O160, O162 and OD-C18; specgen1c holds O156–O158; remote-client O155). `7e5d122`'s renumbering account holds.
  `19688e1` (the note's "Checked at") is #109's merge on `origin/main` and already holds `simcore/core/inputs.py`.
- **True as written** (checked, no finding): `tile_and_client.md` §2.3's 0.1 m walk grid, 8-connected A\*, cap of
  4,800 nodes, and replanning only on `imagine` and admin `set_material`; T6 at §3.1; body standard R2's "spinal and
  brainstem role that … Minecraft's pathfinder play"; `client_rendering.md` §3.1's 100 ms buffer and "may not move the
  drawn body by its own collision"; `tools/godot_probes/` as a separate project; `npc_inspector.md`; `work.py`'s
  counters (sim_core §10); B5 open; `long_term_features.md`'s 0.7 s of CPU per `advance(0.5)` at 1.92 × 10⁶ cells;
  Phase 2's sound field and Phase 6's "procedural impact and burn sounds"; Phase 8's seam bullet; `boundaries.md`
  §6.3's tiers (a live run reproduces only the outcome class); `#124`'s `client/export_presets.cfg`; CC2, CC5, CC6
  ("an objective is an observer"), CC8 and CC9 as the note uses them, at `9ac5a82`.
- **Maxim at `b96c6bc09`, true as written:** `minecraft_player.yaml`'s `move_to {x, z}` "Pathfind to the given x/z
  coordinates"; `simulation/minecraft.py` names `pathfinder.goto` and Mineflayer; `embodiment/backends/minecraft.py`
  books a timeout as unknown; `spatial/spatial_map.py` is a grid over normalized image UV (640×480) for reach and gaze;
  `bio_faithful_roadmap.md` "Place/grid coding | OPEN | … robot 1.3 perception fabric); not before"; the retrosplenial
  plan's "What Maxim actually lacks is any *persisted* spatial frame"; `memory/spatial.py` "Dormant since 2026-12-05 …
  Resurrection trigger: the landmark-anchored symbolic location of the 1.2 spatial scoping (D45)"; 1.3.6 is Maxim's
  current release line (`release_1_3_6.md`). None of the cited Maxim files changed between `b96c6bc09` and
  `origin/main`.

## Findings

### E1 (SHOULD-FIX). `engine_components_note.md::§3 "What this note leaves to its owners"`: T9 rules out prediction in Phase 1 only

The note says "Client-side prediction is already ruled out: `client_rendering.md` §3.1 (T9) … Phase 9 revisits only
the buffer's length over internet round trips, a latency number, not a new rule." T9's record is titled, and reads in
full, "No client-side prediction in Phase 1" (`decisions/client_rendering/T9-no-client-side-prediction-in-phase-1.md`).
`583e7cb` removed the routing of prediction to Phase 9 on this premise.

**Failure scenario:** Phase 9's design author (remote play over the internet, where round trips of 100–300 ms sit on
top of §3.1's derived 170–220 ms) reads this note, takes prediction as a settled rule, and designs only the buffer
length. Whether a remote player's own body is predicted is the classic netcode question for that phase, and nothing
on main decides it past Phase 1. **Fix (unverified):** say T9 rules it out for Phase 1, and route "prediction or not,
over internet latency" to Phase 9's design as an open question; the commit's premise should be corrected in the fold
note.

### E2 (SHOULD-FIX). `engine_components_note.md::§1` table, row "Save and load": "built (tier 1)" overstates

A checkpoint is held "in memory … step 9's save serializes it (O113)" (`sim_core.md` §9);
`src/simcore/core/checkpoint.py` has no format or writer, and `boundaries.md` §5.3's row lists "save v0" as a future
version. What is built is the intent log, tier-1 replay and an in-memory checkpoint. **Failure scenario:** the third
planning session, for which this note is an input, reads save and load as built and drops step 9's save from the
gaps, so play-in-editor (EC1) is planned to "save the edited world" against a format that doesn't exist. **Fix
(unverified):** "replay built (tier 1); checkpoint in memory; the save format is step 9's".

### E3 (SHOULD-FIX). `engine_components_note.md::EC1 "Validation is the server's"`: no gate enforces the thin-feature or support rule

"It passes the same file gates, the thin-feature rule and the support rule (D33)." `git grep -i thin src/` finds no
thickness or minimum-feature check in `scene.py`, `imagination.py`, `inputs.py`, `geometry.py` or `loaders.py`; the
thin-feature rule is a verification-rule statement (`world_model.md` §1.1), not a gate. D33 applies to *imagined*
objects at `place`, and only "once Phase 2's support lands". **Failure scenario:** the `authoring.md` designer budgets
EC1 as "reuse the server's validation" and finds two of the three named checks don't exist; an editor-made 0.1 m wall
loads today. **Fix (unverified):** say the editor's output passes the file gates that exist, and that a thin-feature
gate on authored scenes and D33's support rule for authored geometry are still to be built (owner: EC1's design, or a
backlog row).

### E4 (SHOULD-FIX). `O161::(Q1)` and `engine_components_note.md::§4 Q1`: "Phase 9's per-object permissions" exists nowhere on main, and its routing is an open question

O161, a live owner decision, says "an in-game build mode waits for Phase 9's per-object permissions". On
`origin/main` there is no Phase 9. On `origin/phase1/remote-client` (`9806b43`) Phase 9's contract list (bind, guest
credential, `wss://`, listing, reachability, bandwidth, time, NPC cost, licensing, scale) has no permissions item
(`grep -i permission` finds none). The only routing is the creator-content note's CC9 ("Owner: Phase 9's design for
permissions") and its Q7, which is not ruled at `9ac5a82` (Q3 and Q8 are the ruled ones). **Failure scenario:** if
#124 merges as is and Q7 is ruled differently or not at all, O161 names a dependency no phase owns; a reader of the
decision log can't find what the build mode waits for. **Fix (unverified):** cite CC9 and its open Q7 in the note's
Q1 row, and have O161 say "per-object permissions (CC9; routed to Phase 9 if the creator note's Q7 is ruled so)" or
make the ruling conditional; alternatively add the item to Phase 9 on the branch that owns it.

### E5 (SHOULD-FIX). `roadmap.md::"Engine components" "Owned already"`: two of the four owners are unmerged

"creator scripting and asset import (the creator-content note), and multiplayer netcode (the remote-play phase)" are
stated as owned already, but `docs/plans/creator_content_note.md` and Phase 9 exist only on `phase1/creator-content-note`
(#125) and `phase1/remote-client` (#124). The note itself marks them "proposed" and "not yet merged"; the roadmap
section drops that caveat. **Failure scenario:** this PR merges first; `docs/roadmap.md` on main then names owners a
reader can't open, and the third planning session leaves netcode and asset import unscheduled as "owned". **Fix
(unverified):** say "proposed in" with the PR numbers until they merge, or merge after #124 and #125.

### E6 (SHOULD-FIX). `roadmap.md::OD-C17` and `engine_components_note.md::§2`: the Maxim read omits the plan that already registers this need

OD-C17 cites `deferred/retrosplenial_spatial_frames.md` only as "(no persisted spatial frame)". At `b96c6bc09` that
document is a deferred plan with registered revive triggers (§4): "T1 — Place memory across motion" and "T3 —
Return-to-place"; `docs/plans/README.md` lists them. Those triggers are what OD-C17 asks for. The read also misses
Maxim's existing place-keyed memory: `memory_2s_d_situation_cue.md` (built; recall ranks "every same-place memory"
first, a place being a world cluster) and `roadmap_1_4.md` Phase 3, "E2, the air-pocket rung: relief keyed to a
place". The note's §2 search terms (pathfind, navigat, … place cell, grid cell, cognitive map) don't include "place"
or "location", which is why. **Failure scenario:** CLAUDE.md's "Search Maxim before proposing" says an ask that
duplicates a plan Maxim already has becomes a question to that plan. A reader of OD-C17 sees a new bio-system line
with no link to the retrosplenial plan's triggers or to 2S-d's place tier, and a Maxim reviewer finds the overlap the
row should have named. (Whether maxim-69's deep dive covered these isn't checkable from either tree; see E8.)
**Fix (unverified):** add the retrosplenial plan's T1/T3 triggers, 2S-d's place tier and E2 to OD-C17's "Read at"
list, and add "place", "location" and "landmark" to §2's searched terms.

### E7 (SHOULD-FIX). `engine_components_note.md::EC5` and `§4 Q5`: part of the far-tile policy is already owned, by a stricter rule

EC5 calls the far-tile question open ("contract question open", §1) and Q5 leans to "dormancy only where a
closed-form quiescence test proves nothing changes". `world_model.md` §1.2 (D21's section) already states it:
"Sleeping quiet chunks is the only budget lever that touches the simulation… It wakes the moment a neighbour, an
action or a source touches it. Results are bit-identical with sleeping on or off, and a test holds that." That is a
bit-identity bar, not a closed-form quiescence test, and it is the owner of dormancy. Q5's cited precedent is also
mislocated: "fire_solid's quiescence question" is `reviews/fire_data/delta_physics.md` D2, which finds `fire_solid.md`
§4.2's "a cooled profile is exactly quiescent" false for its own PMMA set; `fire_solid.md` asserts quiescence and asks
no question. **Failure scenario:** Phase 8's tile designer follows Q5, writes a second dormancy criterion weaker than
§1.2's bit-identity, and two contracts for one rule exist (CLAUDE.md, "One owner per contract"); and D2's finding (no
exact quiescence at room temperature for real kinetics) means a cold fuel object never qualifies under either test.
**Fix (unverified):** cite `world_model.md` §1.2 as the owner of dormancy, narrow EC5 to what §1.2 doesn't settle
(running tiles nobody watches that aren't quiet), and cite D2 by its file.

### E8 (NIT). `roadmap.md::OD-C17` status: the deep dive's result has no citable source

"its plan went to the owner on 2026-12-11: a theme after 1.4.0 (a 1.5 candidate), paper until then; place
re-identification from vision first…" `git grep -i "mental map"` on Maxim `origin/main` finds nothing, and `7e5d122`
cites only "maxim-69's deep-dive result (sent to the owner 2026-12-11)", a session name. A later reader can't check the
row's status. **Fix (unverified):** cite where the plan lives (an issue, a branch, a file) once it exists, or mark
the summary as the owner's report.

### E9 (NIT). `O161`: "agreed with … §4 \"overall\""

The note's §4 contains no "overall" (`grep -n overall` finds none). A reader searching for the quoted text finds
nothing. **Fix (unverified):** drop the quotation marks, or say "with §4's recommendations".

### E10 (NIT). `engine_components_note.md::§2 "What it means here"`: "OD-C11 already asks Maxim"

OD-C11's row reads "Decided to file (T6); no draft yet". Nothing has been asked of Maxim. **Fix (unverified):** "OD-C11
is to ask Maxim (decided, not filed)".

### E11 (NIT). `engine_components_note.md::EC3 "The early case"`: fire doesn't reach the client as cell channels

"Fire already reaches the client as channels." The cell channels are `material`, `region`, `crack` and
`temperature_c` (`client_rendering.md` §4.2); `client_objects.md` §1 removed `burning` from them, and fuel state,
`ignited_fraction` included, travels in fuel tables. **Failure scenario:** EC3's client section is written to key
crackle on a `burning` channel that is reserved and unsent. **Fix (unverified):** "as the fuel tables'
`ignited_fraction` (`client_objects.md` §3)".

## Summary

No BLOCKER. Seven SHOULD-FIX: one rule misread (E1, T9's Phase 1 scope), three "exists" claims that don't hold on main
(E2 save, E3 the editor's validation, E4 and E5 owners only on unmerged branches), one incomplete Maxim read against
the search rule (E6), and one owner the note missed (E7, `world_model.md` §1.2). Four NITs. Budgets, ids, the plan
check and the standards lint pass, and every Maxim quotation the note makes is accurate at `b96c6bc09` and unchanged
on `origin/main`.
