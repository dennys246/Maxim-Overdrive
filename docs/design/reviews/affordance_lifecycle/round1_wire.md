# Wire integrity lens: affordance lifecycle (round 1, uncommitted on `phase3/affordance-lifecycle`, against `origin/main` `6573987`)

All statuses are `open`. Read-only. Checks run from the worktree's venv: `scripts/lint_standards.py --base origin/main`
PASS (0 findings); `scripts/check_plan.py` PASS (0 findings). Maxim claims spot-checked with `git show 2247994bd:...`
in the local Maxim clone (read-only): the executor guard (`executor.py:601`, handler call `:654`), the release prefix
match (`:808`), `on_acquire` only in the two cradle YAMLs, `SensePresenceTool` "all live entities", `minecraft_bread`
`acquirable: true`, and #1159's body (`gh issue view`) all hold as the draft states them.

## BLOCKER

**W1. `docs/lessons/70-...md::Consequence` and `affordance_lifecycle_DRAFT.md::§5` state an unruled 5b design, with an intent the registered vocabulary lacks, as settled.**
- **Defect:** lesson 70 says "in Overdrive the world applies a grab as a logged intent and tells the agent as a fact" (present tense, no hedge). The draft's §5 offers Maxim "step 5b's held items, the `grab` intent and a sighted NPC" as a testbed. But (a) the registered contract `intent.kinds` (`tile_and_client.md` §3.2, the `<!-- contract: ... -->` line) is `move move_to kindle strike douse imagine`, with no `grab`, and it "ships with 5b"; (b) `fire_model.md` §5.4 places `carry`, `drop`, `place` with item entities in **Phase 4**, not 5b; (c) the 5b row itself calls the owner's narrower idea "an idea, not a ruling", and the brief (`next_steps/5b_bodies_design.md` input 2) tells the 5b session to *ask the owner* whether held items belong in 5b at all; (d) O159 rules sight's ownership, not that 5b ships a sighted NPC (its renderer is "the third planning session's to place").
- **Evidence this failure is known:** `reviews/slice_week4/round1_architecture.md` A1 found exactly this on the 5b row: "5b's design session reads the row as owner rulings. It takes 'the world applies acquisition, not Maxim's executor' as settled and never reviews it." The fold split the row into "idea" and "recommendation, not ruled". Lesson 70 reintroduces the settled reading in a record the 5b session reads, and the draft exports it to Maxim.
- **Failure scenario:** the 5b session, or Maxim's plan reviewers, take `grab` in 5b as decided; 5b adds a seventh intent kind without the vocabulary contract edit and its version bump being reviewed as a choice, or Maxim schedules L1/L2/L4/L5 against a testbed date that the owner never set. If 5b declines held items, the filed draft's §5 is false on arrival.
- **Fix (unverified):** in the lesson, "if step 5b adopts the owner's idea, the world would apply a grab as a logged intent ... (not ruled; 5b row)"; in the draft §5, the same conditional, naming that `grab` is not in vocabulary v1 and that Phase 4 is where `fire_model.md` §5.4 currently puts carry/drop.

## SHOULD-FIX

**W2. `docs/plans/next_steps/5b_bodies_design.md::input 2` does not carry the extension the roadmap's 5b row now makes.**
- **Defect:** the 5b row adds "A narrower version (owner, 2026-12-12 ...): one held item, discovered in range, touched, grabbed, with two or three actions on fixed keys (M1, M2 and a modified M1) ... its Maxim half is OD-C19". The brief, which is the 5b session's prompt and lists its inputs exhaustively ("The inputs to place, each a contract line, a checklist test, or declined"), still lists only the 2026-12-03 idea (keys 1 to 0) and the dive.
- **Failure scenario:** the 5b session works the brief's six inputs, places or declines the 1-to-0 bar, and never places the narrower version or OD-C19's host-side half (perception-scoped discovery, host-confirmed acquisition), because the brief told it what its inputs are. The owner's latest version silently drops out.
- **Fix (unverified):** add one sentence to input 2 linking the roadmap row and OD-C19 (the brief is a plan, so it may grow within its 2,500-word budget; check its count).

**W3. `affordance_lifecycle_DRAFT.md::§2, L1, L5` misses the Maxim plans that own tool discovery and visibility, which lesson 46 already names.**
- **Defect:** the search list and the owner questions route discovery to the proximity plan, OD-C8 and OD-C11 only. At `2247994bd`, `deferred/sense_tool_registry.md` (1.0 MVP shipped: `Tool.auto_fire`, scene activation, *grayscale visibility* of inactive tools in `tools_block`) and `deferred/passive_sense_discovery.md` ("an ambient discovery channel"; it names `registry.activate_scene` and the auto-fire presence channel `SensePresenceTool` rides) own exactly L1's surface and L5's "a held item offers the ones this agent knows". `archive/sem_tool_discovery.md` is the archived predecessor. Overdrive's own lesson 46 names `sense_tool_registry.md:142` as the Phase 3 place for its question; the draft's §5 re-describes lesson 46's Maxim half ("knows which actions its held thing offers, and why one is unavailable") without linking that plan.
- **Failure scenario:** under CLAUDE.md "Search Maxim before proposing" (B22), an ask that duplicates a plan Maxim already has must be a question to that plan. L1 filed as proposed would be redirected by Maxim's reviewers to `passive_sense_discovery.md`, and the draft's "searched" claim would be shown incomplete; the search terms list omits "discovery", "sense_tools", "grayscale" and "activate_scene".
- **Fix (unverified):** add both plans to §2 and make them the first owner candidates in L1's and L5's owner questions; link lesson 46's named place.

**W4. `affordance_lifecycle_DRAFT.md::L7` upgrades the action-bar note's inference to a finding.**
- **Defect:** L7: "Overdrive's action bar research found that an authored composite tool inherits none of its parts' learning". The source (`reviews/slice_week4/action_bar_dive.md`, "What already exists" bullet 2) says "The author **infers** that a composite tool would get its own NAc credit key ... (`sem_motor_binding.md:12` shows a renamed tool losing its learning)". Nothing was run.
- **Failure scenario:** Maxim's E7 owner cites Overdrive as having found it; the claim enters Maxim's record as evidence when it is an inference from the exact-match key (which the draft's §2 already states directly from `nac.py`).
- **Fix (unverified):** "follows from the exact-match credit key (§2), as the action-bar note inferred".

## NIT

**W5. `docs/roadmap.md::OD-C19` conflicts textually with open PR #131.** #131 rewrites the OD-C18 row; this branch inserts OD-C19 on the next line. Checked with `git merge-file` on the three versions: one conflict in `roadmap.md`; `maxim_upstream/README.md` merges cleanly; the lessons index conflicts by design (`records.py index`). The roadmap is hand-edited, so whichever merges second resolves by hand. No id collision: no branch, remote or local, nor any other worktree, holds lesson 70, OD-C19 or OD-I14; #131 takes lesson numbers `68` and `69`, so 70 is the right next number.

**W6. `affordance_lifecycle_DRAFT.md::L6` cites "OD-C18, Maxim #1967"; on `origin/main` the OD-C18 row names no #1967 and README has no `vision_DRAFT.md` row.** Both arrive with #131. If this branch merges first, a reader following OD-C18 finds no #1967. Say "(#131)" or merge after it.

**W7. `affordance_lifecycle_DRAFT.md::§5` cites `docs/lessons/46-...`** (a truncated path no reader can follow). Link `../lessons/46-an-npc-s-words-must-come-from-what-its-body-did-and-can-do.md`.

**W8. `affordance_lifecycle_DRAFT.md::§2, L5` cite #1159 without OD-B5**, the roadmap row that owns it. Its field list differs from OD-B5's (the draft: "latent affordances"; OD-B5: "`target_effect`"); #1159's body names both, so both are right but each is partial. Link OD-B5.

**W9. Overdrive-internal ids in an outward draft have no link or gloss:** "rule B-13" (L1; its owner is `npcs_and_sem.md` §7.1 / `boundaries.md` §4.4), "Overdrive JP1" (L5; not filed, so the "game-evidence ruling" is not yet a Maxim record; README's own prose says game runs stay off the ledger *until* Maxim records it). A Maxim reader cannot follow either.

**W10. The owner's direction "Maxim should have this inherently" (2026-12-12)** is cited in OD-C19, the draft's "Why now" and implicitly lesson 70, but has no decision record, unlike the comparable owner directions O159 and O161. A later reader citing "(owner, 2026-12-12)" lands nowhere. Owner's call whether it needs an O-record.

**W11. `reviews/slice_week4/action_bar_dive.md` bullet 1** states unconditionally that the executor reparents and `drop` undoes it; OD-I14 shows that holds only on the credit path. The note is a dated record and should not be edited, but the 5b row sends the 5b session to it. A pointer from the 5b row ("acquisition conditions: OD-I14") would keep a reader from building on the stale reading.

**W12. `affordance_lifecycle_DRAFT.md::L4` "Why"** says lesson 65 means "its NPCs' tools would carry kind names anyway". CC2 binds NPCs to engine *kind* names, while Maxim names tools by *entity instance* (`{entity}_{affordance}`). If Overdrive names instances by kind, two crowbars collide and get prefixed, which is the problem L4 describes, so the sentence partly undercuts the example. Reword so it says the kind name is what Overdrive would supply as L4's key.

**W13. Draft line 12 cites `docs/design/reviews/affordance_lifecycle/`, which does not exist yet.** Expected after this round; confirm it is created in the same commit.

## Neighbours read

| Neighbour | What it owns or says | Verdict |
|---|---|---|
| `scripts/lint_standards.py --base origin/main` (ids, lessons, roadmap ids, records generated) | record id rules | PASS |
| `scripts/check_plan.py` | foundations plan id coverage | PASS; OD-C19, OD-I14 added to "Not in it yet" |
| `docs/lessons_maxim_in_games.md` (generated) | lessons index | matches the record (title, section, body); hash regenerated |
| Open PRs #128, #131, #132 and every remote branch and worktree | lesson numbers `68`–`69`, O164–O169, B40, B47 | no collision; roadmap textual conflict with #131 (W5) |
| `docs/maxim_upstream/README.md` table | drafts and venues | row agrees with the draft; placed below the joint plan, which correctly does not claim it |
| `docs/plans/next_steps/5b_bodies_design.md` input 2 | 5b session's inputs | not updated (W2) |
| roadmap 5b row | 5b inputs | extension hedged correctly ("an idea, not a ruling") |
| `tile_and_client.md` §3.2 `intent.kinds` contract | vocabulary v1 | contradicted by `grab` claims (W1) |
| `fire_model.md` §5.4 | `strike` with a held thing; carry/drop in Phase 4 | `strike` agrees; Phase-4 placement contradicted (W1) |
| `reviews/slice_week4/action_bar_dive.md` | research, unruled recommendations | L7 overstates it (W4); its executor claim now stale (W11) |
| `reviews/slice_week4/round1_architecture.md` A1 | prior finding on settled-vs-idea | repeated by lesson 70 (W1) |
| OD-B5 (#1159) | save drops affordance fields | agrees; unlinked (W8) |
| OD-B7 | install-augment API | L2's question to it is accurate |
| OD-C8 | instruments through `modality:` | L1 cites accurately |
| OD-C10 | `world_set_axis` sub-sensors (unverified) | L3 cites accurately; the push path's owner is `sem_stimuli.md` §4.4 |
| OD-C11 | egocentric moves, target-by-percept-id | L1's routing agrees |
| OD-C17 | mental map | not cited; no conflict |
| OD-C18 / O159 | sight as pixels, Maxim #1967 (on #131) | L6 agrees once #131 merges (W6); O159 doesn't place a sighted NPC in 5b (W1) |
| Lesson 24 | true read-outs can be oracles | the whole-scene list as an oracle is a fair extension |
| Lesson 46 | voice must see affordances and results; names `sense_tool_registry.md` | draft's re-description drops the named plan (W3) |
| Lesson 62 | drive steering by tool-name substrings (`pick_up` under hunger) | not cited; no conflict, though L4's kind-keyed names interact with it |
| Lesson 65 / `creator_content_note.md` CC2 | NPCs bind kind names | cited loosely (W12) |
| `joint_plan_DRAFT.md` JP1 | game-evidence ruling as a Maxim entry, not filed | cited as if in force (W9) |
| `npcs_and_sem.md` §7.1 (B-13) | percepts through physical channels | cited without link (W9) |
| O6, O77 decision records | host-driven agent; upstream lane | exist and agree |
| Maxim `2247994bd`: `executor.py`, `discovery.py`, item YAMLs, #1159 | the cited mechanisms | as stated |
| Maxim `2247994bd`: `deferred/sense_tool_registry.md`, `deferred/passive_sense_discovery.md` | tool discovery and visibility | missing from the draft (W3) |

Counts: BLOCKER 1, SHOULD-FIX 3, NIT 9.
