# Engine components, delta round: Architecture

## Scope

The fold commit 18dff99 against its parent 5a2b2b6, `git diff 5a2b2b6 18dff99 -- . ':!docs/design/reviews'`: the
note `docs/plans/engine_components_note.md`, the roadmap's "Engine components" section and OD-C17, decision O161's
edit and the new O163 with the boundaries index, lesson 66 and the lessons index, and the body standard's R2 bullet.
The six round-1 reports and the README were read as input. The merge at HEAD (216b98e) is not reviewed. The commit
message's claim list was checked against the tree at 18dff99.

Read around the diff at 18dff99: `world_model.md` §1.2 (D21), `client_objects.md` §5.4, `tile_and_client.md` §1.3,
§2.1, §2.3, §6.2 and §8, `boundaries.md` §2.1, §5.3, §6.1, §6.3 and §8.2, `client_rendering.md` §7 and its T13
status line, `records_layout.md` §4, O152 and O153's records and index rows, `scripts/gate_rows.py` (T1-S6),
B5's backlog row, `docs/generated/decisions_index.md`. Nothing was run; every point below is about what the text
says and where.

Counts: 9 round-1 findings: 8 fixed, 1 open. New: 0 BLOCKER, 4 SHOULD-FIX, 3 NIT.

## Status of round-1 findings

| Id | Status | Evidence at 18dff99 |
|---|---|---|
| A1 BLOCKER | fixed | EC5 now cites `world_model.md` §1.2 (D21) and states it accurately: sleep only where bit-identical, law-by-law budget freedom from the convergence test, otherwise the world dilates, reported. Q5's options are withdrawn ("Superseded by D21 (O163)"), and the open question is the one A1 asked for (does dilation scale to many tiles, or must D21 be revisited). O163 (1) rules it. The record relation is not encoded, though: see DA1. |
| A2 | fixed | §1's header and table mark #124 and #125 as open PRs; the roadmap splits "Owned on main" from "Proposed in open PRs"; O161 (Q1) now cites "CC9 in PR #125, routed to Phase 9". `architecture.md`'s out-of-scope line is left to #124, as the fix suggested. The edit to O161's text is DA1's concern. |
| A3 | fixed | The section header reads "ruled 2026-12-11 and 2026-12-12" and cites O161, O163; owned vs proposed vs gaps are split; the exit still says "(proposed)" and now names its Phase 4 and #124 dependencies. |
| A4 | fixed | EC2: "Recorded seeds identify runs; they don't reproduce them (OD-I13)", links `boundaries.md` §6.3, names Phase 4's NPCs and OD-C14. |
| A5 | fixed | EC1 lives "in `client/addons/`, excluded from export", under the typed-warnings gate, sharing the real renderer. A new layering defect came with the fold (DA3), and the export exclusion leans on a preset that main lacks (DA6). |
| A6 | open | The player-only direction now has an owner, `client_objects.md` §5.4, which is the right owner: its title and its "named divergences" are exactly that list. But the rule round 1 flagged had two directions, and O161 ruled Q4 "as recommended", with the recommendation "NPCs must not get a channel the player lacks, nor the other way round, without a record". The fold deleted that sentence, and the NPC-only direction is now stated nowhere (DA2). |
| A7 | fixed | OD-C17 says the 1.3.6 plan "is committed in neither repository" and was delivered in conversation. It also names the timing tension ("E2's trigger moves it earlier") and says the owner decides when to file. The row still has no "Trigger here:" as other Phase 3 rows do, but the owner holding the filing decision is stated, which meets the finding. |
| A8 | fixed | Lesson 66 added, in section "Perception and the body", regenerated into `lessons_maxim_in_games.md`. It records both halves: Maxim plans no paths by design, and the body's planner knows the map. (Its claim strength is a Bio-faithful matter: `delta_bio_faithful.md` DB2.) |
| A9 NIT | fixed | EC1: "a support rule for authored objects (D33 covers imagined ones, after Phase 2)", now a build precondition per O163 (4). |

Checked and holding (not findings): `simcore/core/inputs.py` exists; `boundaries.md` §5.3, §6.1, §6.3 and §8.2 are
the sections the note names; `tile_and_client.md` §1.3 does say scenes are repo-only and §6.2 is the versioned input
script; T1-S6 is registered "partial" in `scripts/gate_rows.py` as the note says; B5's row records the 3 ms client
budget broken by `bricks` and `region_cell_bounds`; `client_rendering.md` is frozen under T13. The note is 2,080
words (plan budget 2,500). O163 is 279 words in its body. The "Save and load" row now cites `sim_core.md` §9 and
§14 with save to disk at step 9 (E2), consistent with the roadmap. O163 rules what the note says it rules for Q5,
OD-C17, the divergence and EC1; the Q2 recommendation's added "EC1's preconditions" follows O163 (4). I found no
statement in the note or roadmap that claims a ruling O163 or O161 does not make, apart from DA2's deletion.

## New findings

### DA1 SHOULD-FIX: O163 changes O161 by editing O161's text, not through a relation, so O161 is derived "live"

**Anchor:** `docs/design/decisions/boundaries/O163-engine-components-rulings-after-review-round-1.md::front matter`;
`docs/design/decisions/boundaries/O161-…md::body`; `docs/design/decisions/boundaries.md::O161 row`.

**Defect.** `records_layout.md` §4: `supersedes`, `amends`, `confirms`, `corrects` are "held by the later ruling",
and a decision's status "is **derived** from these fields across every record, never stored. So a new ruling changes
an old one's status without editing it." O163 withdraws O161's Q5 options and reshapes Q6, but its front matter has
no `amends` (or `supersedes`) entry, so the generated index shows O161 as plain `live` (O152, amended by O153's
`amends`, shows "live; amended by O153"). Instead the fold hand-wrote the status into O161's body ("Review round 1
changed Q5 and Q6's form; O163.") and also reworded the owner's ruling itself: Q1's "Phase 9's per-object
permissions" became "per-object permissions (CC9 in PR #125, routed to Phase 9)", and the lead's "§4 'overall'"
became "the recommendations of … §4, 'overall' in their words". The lint allows this only because O161 is not yet on
main; from merge on, "a decision file never changes". Neither edit is marked as the author's, and O163 does not rule
the Q1 rewording.

**Failure scenario.** After merge, a reader or a session filtering `decisions_index.md` for live rulings finds O161
`live` and applies its Q5 ("decided in Phase 8's tile design", the dormancy/catch-up options withdrawn by O163) or
Q6 ("a new bio-system, likely its own memory system") as standing. The only pointer to O163 is prose inside O161
that no tool reads. A later review cannot tell which words in O161 are the owner's of 2026-12-11.

**Fix (verified by reading O153's record and O152's index row; the regeneration is unverified):** add
`amends: [O161]` to O163's front matter and regenerate the index; restore O161's body to the owner's ruling as
recorded on 2026-12-11, or keep the Q1 citation correction marked as the author's (it is a citation fix the owner
can confirm, which O163 could state in one clause).

### DA2 SHOULD-FIX: half of the parity rule O161 ruled was deleted, and the NPC-only direction has no owner

**Anchor:** `docs/plans/engine_components_note.md::§4 Q4`, `::EC3 Parity`; `docs/design/client_objects.md::§5.4`.

**Defect.** Before the fold Q4's recommendation ended "NPCs must not get a channel the player lacks, nor the other
way round, without a record", and O161 ruled "Q1 to Q5 as recommended". Round 1's A6 asked for one owner for that
rule. The fold gave the player-only direction to `client_objects.md` §5.4 ("What the player sees that no NPC
senses") and removed the sentence; no document states the NPC-only direction (searched `docs/design/` and
`architecture.md` for "player lacks", "no player", "player can't see": only review files). O163 does not rule the
deletion.

**Failure scenario.** Phase 2's sound field gives NPCs hearing through walls, or a future NPC sense (smell, a gas
reading) has no presentation on the client. No record names it, so a playtest where an NPC reacts to what the player
could not perceive reads as an NPC bug, and the owner's O161 rule is lost without a decision.

**Fix (unverified):** restore the rule in the note with an owner for the NPC-only direction (a short section in
`npcs_and_sem.md` or `sem_stimuli.md`, the sensing side, is the natural one; or a Known gap per channel), or put the
deletion to the owner. Separately, §5.4 is a sight list whose divergences are "OPEN against OD-C8"; adding the
crackle there needs its own trigger (the sound field), and the heading's "sees" should cover hearing (NIT within
this finding; §5.4 grows by one bullet, which the no-growth rule allows only if text moves out).

### DA3 SHOULD-FIX: EC1 places the editor in the engine half and has it read the game half's palettes

**Anchor:** `docs/plans/engine_components_note.md::EC1` ("It is engine half; it reads the game half's palettes").

**Defect.** `boundaries.md` §2.1: "the engine never imports the game"; `client/addons/engine/` is Apache-2.0 and
`client/game/` is rights reserved (its table). Round 1's Client SF8 named exactly this failure ("a generic editor …
refers to `Palette` by `class_name`; it parses, B25 has no check, and the engine half now cannot ship without the
game's rights-reserved data") and proposed that each piece name its half and that B25's check become a precondition.
The fold's sentence states the inverted dependency as the design, and B25 is not among EC1's build preconditions.
The commit message's claim "SF8: the editor is engine half and reads the game half's palettes" restates the defect as
its fix.

**Failure scenario.** `authoring.md` is designed from this line: the plugin under `client/addons/` loads
`palette.tres` and `cutaway.tres` from `client/game/`. A split of the engine (boundaries §2.1's split trigger) or an
outside creator using the Apache-2.0 half gets an editor that cannot run without rights-reserved files, and nothing
flags it because B25 has no check.

**Fix (unverified):** either the editor is game half (rights reserved) and may read the palettes, or it is engine half
and the palettes are handed to it by game-half code at registration, as data; in both cases B25's check joins EC1's
build preconditions.

### DA4 SHOULD-FIX: "plans only over places the NPC knows" implies an interface with no owner and two incompatible readings

**Anchor:** `docs/plans/engine_components_note.md::§2` ("A divergence, named"); `docs/plans/body_standard_note.md::R2`
(new bullet); `docs/roadmap.md::OD-C17`; O163 (3) ("restricted to the NPC's own map").

**Defect.** The planner lives in the host (`tile_and_client.md` §2.3); the NPC's place memory would live in Maxim.
"Places the agent knows" has two readings with different owners and different contracts: (a) a game-side mask of
geometry the membrane has delivered to that NPC (no forgetting, so itself an ANALOG of memory, but inside this repo
and replayable); or (b) Maxim's own place memory, which needs a channel from Maxim's memory to the game's planner.
The membrane today is handed a port and a frame view and flows percepts in, affordances out (CLAUDE.md, "The SEM
membrane is handed a port and a frame view"); (b) is a new interface crossing it, and nothing names it. OD-C17's asks
do not include it, though it is something only Maxim can answer. O163 ruled the restriction, not its mechanism, so
the text is faithful; the gap is that the choice is unowned.

**Failure scenario.** Phase 4 or the OD-C17 draft assumes (b) and asks Maxim for an export of known places, which the
RSC plan (a bearing transform, "not a metric map") cannot give; or step 5b's successor builds (a) and a reviewer reads
it as "the NPC's own map" in O163's sense while forgetting never reaches the planner. Either way the return-to-place
bar's isolating evidence (CLAUDE.md, "A future bar is tracked") is ambiguous about which side failed.

**Fix (unverified):** name both readings in §2 and add the question to OD-C17's asks (does Maxim expose what it
knows of places, or does the body keep an observed-geometry map), with the trigger OD-C17's draft; the choice is the
owner's.

### DA5 NIT: the planner's divergence is stated in four places, none of them the design that owns the planner

**Anchor:** `docs/design/tile_and_client.md::§2.3`, `::§8` ("Divergences named"); the note's §2, R2, lesson 66, O163.

The walk grid and A\* are `tile_and_client.md` §2.3's, and its §8 lists the design's named divergences (the actor
table's ANALOG, receptors under two coarse cells). The new ANALOG is in a plan, a plan's rule, a lesson and a
decision, but not in §8, which is where step 5b's builder will read. Not a restated contract (the design never stated
the opposite), so NIT. **Fix (unverified):** deferred to step 5b's design pass, trigger step 5b: §8 gains one line
citing O163, with text moved out to keep the design from growing.

### DA6 NIT: "excluded from export" rests on an export preset that main does not have

**Anchor:** `docs/plans/engine_components_note.md::EC1` ("Where it lives").

Main has no `export_presets.cfg` (the Windows preset is #124's, proposed). The exclusion is a filter in a file that
does not exist yet, with no check that keeps the plugin out of a build. This is mechanism, not contract, so it goes to
EC1's build checklist as a test to write (an exported build contains no `client/addons/<editor>/` path), citing #124.
**Fix (unverified):** one clause naming #124's preset and the test.

### DA7 NIT: the roadmap still lists §4 Q5's withdrawal only through the note

**Anchor:** `docs/roadmap.md::Engine components` (EC5 bullet).

The bullet now reads "whether D21's whole-world dilation scales to many tiles, for Phase 8's tile design (EC5)",
which is right, but Phase 8's own section (its seam bullet) is not touched, so the Phase 8 author reading Phase 8 finds
no pointer to the one question O163 hands it. **Fix (unverified):** one cross-reference in Phase 8's seam bullet to
EC5 and O163, or leave it to the third planning session and say so.
