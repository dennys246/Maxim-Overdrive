# Engine components, round 1: Architecture

Scope: `git diff origin/main...HEAD` on `phase1/engine-components-note` at 5a2b2b6 (base `origin/main` 20492e9):
the new plan `docs/plans/engine_components_note.md`, the roadmap's "Engine components" section and row OD-C17,
decision O161 (`docs/design/decisions/boundaries/O161-…md` and its index), the one-word change to
`docs/plans/foundations_plan.md`, and the five commit messages. Read: `docs/code_review.md`, CLAUDE.md,
`docs/architecture.md`, `docs/roadmap.md` whole; around the diff, `world_model.md` §1.2 and D21, D33,
`tile_and_client.md` §2.3 and its decision T6, `client_rendering.md` §3.1, §11, `long_term_features.md`
(Performance), `records_layout.md` §6, `tools/godot_probes/`, `docs/maxim_upstream/`, `docs/lessons/`. Maxim read only
with `git show`/`cat-file` at `b96c6bc09`.

Counts: 1 BLOCKER, 7 SHOULD-FIX, 1 NIT.

## Checked, nothing found

- **Authority.** EC1's editor writes documents, never cells; the server's file gates validate them and a refusal is
  shown in the editor; play-in-editor runs the real host. The editor is not a second authority. An in-game build
  mode is routed through `imagine`'s gate (Q1). Correct layering.
- **Tests.** EC2's NPC half is "never a pytest test, since tests make no model calls"; the world half is
  deterministic. Consistent with CLAUDE.md's testing rules (but see A4 on what the NPC half can promise).
- **Budgets.** The plan is 1,916 words (limit 2,500). O161's body is 256 words (decision budget 400,
  `records_layout.md` §6). The roadmap row and section are plan text; nothing in a design document grows.
- **Tables.** The plan's §1 and §4 tables are in a plan, not a design document; no fold or decision table enters a
  design.
- **Claims checked true.** `tile_and_client.md` §2.3: 0.1 m walk grid, 8-connected A\*, cap 4,800 nodes,
  replanning only on `imagine` and admin `set_material`. `client_rendering.md` §3.1 (T9): interpolate behind a
  100 ms buffer, never move a body by the client's own collision (commit 583e7cb's claim holds).
  `long_term_features.md`: `advance(0.5)` about 0.7 s CPU at 1.92 × 10⁶ cells. `client_rendering.md` §11 lists audio
  as unsettled, so EC3 fills a named hole. Phase 6 already plans procedural impact and burn sounds; EC3 agrees.
- **Maxim citations.** At `b96c6bc09`, `bio_faithful_roadmap.md` (row "Place/grid coding | OPEN … not before",
  line 42), `deferred/retrosplenial_spatial_frames.md`, `deferred/cross_modal_perception_fabric.md`,
  `src/maxim/memory/spatial.py` and `src/maxim/spatial/spatial_map.py` all exist.
- **Placement of the mental map.** OD-C17 is a Phase 3 row that goes through Maxim's process; nothing in this repo
  builds around it. Tier C already holds non-SEM bio-system asks (OD-C12, OD-C15, OD-C16), so the table is a
  defensible home.
- **Ids.** O161 (renumbered from O157 in 7e5d122) is unique; OD-C17 is listed once in the roadmap and added to
  `foundations_plan.md`'s "not in it yet" list.

## A1 BLOCKER: the far-tile policy already has an owner, and the note and O161 move it without amending it

**Anchor:** `engine_components_note.md::EC5`, `::§4 Q5`; `O161::(Q5)`; `roadmap.md::Engine components` (EC5 bullet).

**Defect.** EC5 says "World_model D21 rules out coarser far cells" and calls the far-tile question open. D21 says more
than that, and `world_model.md` §1.2 is its contract: a machine's budget "may coarsen or sleep only regions where the
outcome is provably unchanged"; "sleeping quiet chunks is the only budget lever that touches the simulation" (uniform,
no sources, uniform halo, bit-identical with sleeping on or off, held by a test); "when nothing safe is left to
trade, the world dilates", reported in the tick status. That is a far-tile policy. Q5's options "dormant until a body
or a field crosses the seam" and "caught up on entry" are both outside it (a dormant tile with live sources, and a
catch-up integration, each change outcomes), and the "lean" (dormancy only where a closed-form quiescence test
proves nothing changes) restates §1.2's rule in different words with a different test. O161 (Q5) then rules that the
policy "is decided in Phase 8's tile design", which gives a contract D21 owns a second owner, and does not say it
amends D21. The owner ruled Q5 without being shown that D21 had already answered it.

**Failure scenario.** Phase 8's tile design, following O161, writes a dormancy or catch-up rule into
`tile_and_client.md`. Two documents now state the simulation's budget levers, they disagree, and the bit-identity
test §1.2 promises does not cover the new lever. Or the Phase 8 author reads §1.2, finds the answer, and O161's Q5
is a dead ruling. The real open question, whether whole-world dilation is acceptable when one busy far tile slows
every player's world, is never put to the owner.

**Fix direction (unverified):** EC5 links `world_model.md` §1.2 and states D21's answer; Q5 becomes "does D21's
sleep-or-dilate rule scale to many tiles, or should D21 change?", re-put to the owner; O161 (Q5) is amended by the
owner (or a new record) to say D21 stays the owner unless that ruling changes it.

## A2 SHOULD-FIX: the roadmap and a live decision cite owners that are not on `main`

**Anchor:** `roadmap.md::Engine components` ("Owned already"); `engine_components_note.md::§1` table, `::header`
("Checked"); `O161::(Q1)`.

**Defect.** "Owned already" names "creator scripting and asset import (the creator-content note)" and "multiplayer
netcode (the remote-play phase)". On `origin/main` (20492e9) there is no `docs/plans/creator_content_note.md` (PR
#125, unmerged) and no Phase 9 anywhere in `docs/` (PR #124, unmerged). `docs/architecture.md:107` still says
real-time internet multiplayer is "Out of scope". O161 (Q1) is a live decision that rests on "Phase 9's per-object
permissions" (CC9), also unmerged. CC1–CC9 are cited as anchors throughout.

**Failure scenario.** This PR merges first. `main`'s roadmap claims netcode is owned while `architecture.md` excludes
it, and a reader following "the remote-play phase" or CC6 finds nothing. If #124 or #125 changes its numbering or
scope in review, O161 and the note keep dangling citations that no lint checks (CC ids are not a registered family).

**Fix direction (unverified):** merge after #124 and #125, or reword as "proposed in PR #124 / PR #125" until they
merge; the PR that adds Phase 9 amends `architecture.md`'s out-of-scope line (not this one).

## A3 SHOULD-FIX: the roadmap section is stale against O161 and adds an exit nobody ruled

**Anchor:** `roadmap.md::Engine components`.

**Defect.** The section, written before the rulings, still says "proposed 2026-12-11", "gaps with no owner yet" and
"nothing below is scheduled until then", and does not cite O161, which ruled Q1 to Q5 the same day. It also adds
"**Exit (proposed):** a collaborator builds a room in the editor, plays it against the real host, and the harness
reports both its world checks and its NPC rates." That exit is in neither the note nor O161. It depends on real
Maxim NPCs (Phase 4, which waits on tier A's subset and Maxim's 1.4.0 cut, O29, O15a) and, for a collaborator on
another machine, on remote play (A2). Neither dependency is stated.

**Failure scenario.** The third planning session reads the roadmap, sees an exit for a cross-phase section, and
schedules EC1/EC2 against it; the exit cannot be met until Phase 4, so the section either sits open indefinitely or
its exit is quietly redefined.

**Fix direction (unverified):** cite O161; split the exit into a world-half exit (editor, real host, world checks)
reachable after 5b and B5, and an NPC-half exit whose trigger is Phase 4's first NPCs; or drop the exit until the
owner rules one.

## A4 SHOULD-FIX: EC2's NPC half promises reproducibility the stack does not give

**Anchor:** `engine_components_note.md::EC2` ("runs N times with recorded seeds").

**Defect.** Recorded seeds imply a rerun can be reproduced. OD-I13 records that Maxim's backend protocol carries no
per-call seed (only the llama backend seeds, at load; `seed_honoured` is recorded per call), and a hosted caller
honours none. `boundaries.md` §6.3 already owns what an agent rerun is (tier 2) and what it promises. The NPC half
also cannot run before Phase 4's NPCs exist, and OD-C14 (process-global "a human is driving") bites in exactly the
harness's configuration, a process with several agents. None of this is stated, so Q3's ruling ("a statistical NPC
half with a cost budget") is placed without its preconditions.

**Failure scenario.** EC1/EC2's design (`authoring.md`) takes "recorded seeds" as a reproducibility contract and
builds a report that offers "rerun this failing NPC run", which reproduces nothing on a hosted or OpenAI-compatible
lane.

**Fix direction (unverified):** EC2 links `boundaries.md` §6.3 for what a rerun is, says seeds are recorded "where
honoured" (OD-I13), and names Phase 4's NPCs and OD-C14 as triggers of the NPC half.

## A5 SHOULD-FIX: EC1's separate tools project cannot use "the real client code"

**Anchor:** `engine_components_note.md::EC1` ("a separate Godot tools project, in the same way `tools/godot_probes/`
is separate" against "draws its frames with the real client code").

**Defect.** `tools/godot_probes/` is a standalone project (its own `project.godot`; every script loads only its own
`res://` paths). A Godot project cannot load scripts outside its root, so a separate editor project gets the
client's decoders and raymarch shader only by copying or linking `client/addons/engine/`. A copy is a second renderer
that drifts from the shipped one, which is exactly what play-in-editor is meant to avoid; a symlink is a repository
convention nobody has stated or checked.

**Failure scenario.** The editor project vendors `addons/engine/`; a wire-format bump updates the client and its
fixtures but not the copy; creators preview against stale decoding while the real client differs, and no gate
notices because `godot_check.py` runs the client project only.

**Fix direction (unverified):** state the mechanism. Either the plugin lives in `client/addons/<editor>/` and is
excluded from export by the preset's filter (the usual Godot way; it then loads under the same gate), or the separate
project's link to `addons/engine/` is named and `godot_check.py` gains a step for it.

## A6 SHOULD-FIX: Q4 creates a rule with no owner and no record to hold its exceptions

**Anchor:** `engine_components_note.md::EC3`, `::§4 Q4`; `O161::(Q4)`.

**Defect.** Q4 states a perceptual-parity rule ("NPCs must not get a channel the player lacks, nor the other way
round, without a record") and rules that presentation sound is "recorded as a named player-side divergence". No
design section owns that rule (searched `docs/design/*.md` for "divergence" and parity wording: nothing), and no
record family holds divergences. EC3 gives the audio section to `client_rendering.md`, which is the drawing side
only; the rule binds NPC perception too.

**Failure scenario.** The client step adds fire crackle and records the divergence somewhere ad hoc (a comment, a
review file). When Phase 2's sound field lands, nobody finds the record to remove or match it; the next
player-only cue (a glow hint, a UI ping) has no rule to be checked against.

**Fix direction (unverified):** give the parity rule one owner (an `architecture.md` or `npcs_and_sem.md` section)
and record each divergence as a Known gap file in `docs/known_gaps/`, whose trigger is the sound field.

## A7 SHOULD-FIX: OD-C17 cites a Maxim plan nobody can read, and hides a conflict with the ruling

**Anchor:** `roadmap.md::OD-C17` ("its plan went to the owner on 2026-12-11"); commit 7e5d122 ("record the
mental-map plan in OD-C17").

**Defect.** The row's status summarises the 1.3.6 merge-train session's plan, but cites no location: no Maxim issue,
PR or document, and no draft in `docs/maxim_upstream/` (none matches map, place or spatial). Phase 3 rows name "the
Maxim issue or PR" and Maxim's issue is "the one owner of anything more"; this row has nothing for that role. The
summary also conflicts with O161 without saying so: the owner asked to explore mental maps "now, as a development
step parallel to this game's", and the plan answers "a theme after 1.4.0 (a 1.5 candidate), paper until then".
"The owner decides the next step" is true but does not name the choice.

**Failure scenario.** The upstream lane reconciles OD-C17 at the next tag (O76/O77) and cannot verify its status
against anything; the "now vs after 1.4.0" conflict is settled by default (paper) without the owner ruling it.

**Fix direction (unverified):** cite where the plan lives (a Maxim issue or doc, or file it there); state the open
choice in the row ("O161 asked for now; the plan proposes after 1.4.0: owner to rule") and give the row a trigger.

## A8 SHOULD-FIX: no lesson recorded for what this work taught

**Anchor:** the diff (no file under `docs/lessons/`).

**Defect.** The note establishes, from Maxim's source, that Maxim leaves walking to the body by design
(`avatar.move_to {x, z}` is the game library's pathfinder; a long path times out as an unknown outcome; Maxim has no
world map or place coding), and the owner reversed the note's Q6 recommendation into a parallel Maxim line. Both are
findings about putting Maxim into a game, and CLAUDE.md asks for a lesson in the same commit as the work that taught
it. `docs/lessons/` has no lesson on navigation or place coding (searched for pathfind, navigation, place cod,
mental map: nothing).

**Failure scenario.** The finding lives only in a plan that the third planning session consumes and that later
edits may cut; the evidence base for OD-C11 and OD-C17 pushbacks loses it.

**Fix direction (unverified):** one lesson with the Maxim citations of §2 and the consequence (the walker stays
below the agent; place memory is Maxim's, OD-C17).

## A9 NIT: EC1 applies D33 to authored scenes

**Anchor:** `engine_components_note.md::EC1` ("the support rule (D33)").

**Defect.** D33 is about imagined objects, and only "once Phase 2's support lands". Authored documents have no
support rule today. **Fix direction (unverified):** "the support rule, once Phase 2 lands it (D33 states it for
imagined objects)", or drop it.
