# Engine-components note, delta round: Wire integrity

## Scope

- **Fold under review:** `18dff99` against `5a2b2b6`, `git diff 5a2b2b6 18dff99 -- . ':!docs/design/reviews'`: the
  note, the roadmap (OD-C17 and "Engine components"), O161 (edited), O163 (new), lesson 66 (new), the body standard's
  R2 bullet, and the regenerated `boundaries.md` log, `decisions_index.md` and `lessons_maxim_in_games.md`. The merge
  at HEAD `216b98e` is out of scope.
- **Lens:** Wire integrity (`docs/code_review.md`), as a design review: every producer and consumer, outside the
  hunks, of a contract the fold touches or cites, and each restatement of a contract owned elsewhere.
- **Read:** `round1_wire_integrity.md`, the README's stop rule; at `18dff99`: `tile_and_client.md` §1.3, §2, §6.2,
  §8 (its divergence list) and its frozen status (T13); `client_objects.md` §5.4; `client_rendering.md` §3.1, §8;
  `boundaries.md` §4.3, §5.3, §6.1, §8.2; `world_model.md` §1.2; `npcs_and_sem.md` §12.2; `docs/known_gaps/`; the
  OD-C8 and OD-C17 rows; `scripts/check_plan.py`; on `origin/main`, `kinematics.md`; on `origin/phase1/creator-content-note`
  (`1465b02`) CC1, CC2, CC6, CC9, Q7 and O162; on `origin/phase1/remote-client` (`9806b43`) Phase 9.
- **Ran** (read-only, `PYTHONDONTWRITEBYTECODE=1`, the worktree at HEAD): `scripts/check_plan.py` PASS (0 findings);
  `scripts/lint_standards.py --base origin/main` PASS (0 findings; its id, record and generated-index checks included).

## Contract table (what the fold changes)

| Contract | Producer (before → after) | Consumer | Result |
|---|---|---|---|
| Decision id O163 (`boundaries` log) | none → record, `owner_section: []` | `records.py index`, `lint_ids`, `lint_records` | one record, indexes regenerated, lints pass. OK |
| Lesson 66 | none → record | `lessons_maxim_in_games.md`, `check_lessons` | 64–65 are #125's; lint passes with the gap. OK |
| OD-C17 row | rewritten | `check_plan.py`, `foundations_plan.md` | still listed; PASS. OK |
| "Engine components" heading | text in parentheses changed | `lint_markers.phase_sections` | not a `## Phase N:` heading; no phase section moves. OK |
| Scene format (`tile_and_client.md` §1.3) | EC1 now names itself a second producer, round trip and fixtures, §1.3's premise to amend | `inputs.py`, the authoring design | the owner is cited, not restated. OK |
| Scenario (`tile_and_client.md` §6.2) | EC2 now reuses §6.2's script, §6.1's pipeline | the authoring design | one format. OK |
| Player-only cues (`client_objects.md` §5.4) | EC3, Q4 add audio to it | the audio design | a visual list asked to hold a sound cue (DW2) |
| Planner divergence (ANALOG) | none → note §2, R2, lesson 66, O163 | the planner's design, `tile_and_client.md` §2/§8; step 5b | not recorded at the planner's owner (DW1) |
| Far-tile rule (`world_model.md` §1.2, D21) | EC5, O163 now defer to it | Phase 8's tile design | cited; paraphrased in two places (W6) |

## Round-1 status (read from the tree at `18dff99`)

| Finding | Status | Evidence in the tree |
|---|---|---|
| W1 (build mode's owner doesn't exist) | fixed | O161 Q1 and note Q1 cite CC9 and #125's Q7; O162 (`1465b02`) rules Q7: "per-object permissions, in Phase 9's design". `9806b43`'s Phase 9 still has no permissions item (`grep -i permission` finds none); O162 now owns that routing, and adding the item is #124's. |
| W2 (proposals called "owned") | fixed | Roadmap splits "Owned on main" from "Proposed in open PRs: … (#125) … (#124)". |
| W3 (second scene producer) | fixed | EC1 "What it writes": "a second producer of the scene format, so the design adds a Python and GDScript round trip with committed fixtures, and amends `tile_and_client.md` §1.3's 'repo-only' premise"; zones and spawns are no longer claimed as output, and authored objects wait on a precondition. |
| W4 (scenario restates a format) | fixed | EC2: "A scenario is `tile_and_client.md` §6.2's versioned input script with expectations, never a new format. Its intents pass `boundaries.md` §6.1's pipeline". |
| W5 ("player-side divergence" has no owner) | fixed | EC3 "Parity" and Q4 name `client_objects.md` §5.4 as the list. O161 Q4 still says "a named player-side divergence" (CC1's term); the note now names where it goes. See DW2 on whether §5.4 can hold it. |
| W6 (restated values) | open | §2's walk-grid numbers are gone. The 100 ms buffer is still restated (note line 147–148, "interpolating behind a 100 ms buffer"); the author's reason, "kept as a citation", is not one: a citation links §3.1 without the number. EC5 (line 139) and O163 (1) also paraphrase `world_model.md` §1.2's three bullets. NIT, one-owner rule (B36). |
| W7 ("fire channels") | fixed | EC3: "the fuel tables' `ignited_fraction` and segments"; Q4 drops "fire channels". |
| W8 (D21, D33 stretched) | fixed | EC5 cites §1.2 (D21) as a rule with its conditions; EC1 says "D33 covers imagined ones, after Phase 2" and lists an authored-object support rule as a precondition. |
| W9 (OD-C17's plan source; OD-C18 link) | deferred | The source half is fixed ("delivered … in conversation … committed in neither repository"). The OD-C18 link is deferred: reason, OD-C18 is not on main; trigger, the second of #125 and #126 to merge. The trigger is recorded only in the fold's commit message, so this report is its record. |

Counts: 7 fixed, 1 open, 1 deferred, 0 rejected.

## New findings

### DW1 (SHOULD-FIX). `tile_and_client.md::§8` (not changed): the planner's ANALOG divergence is named everywhere except at the planner's owner

The fold names "A\* over the true walk grid" as an ANALOG divergence in the note (§2), the body standard's R2 bullet,
lesson 66 and O163 (3), and O163 rules that "the planner is restricted to the NPC's own map once place memory lands".
The planner's contract is `tile_and_client.md` §2.3 (walk grid, A\*, cap), and that design's divergence list is §8
("**Divergences named:** the actor table as a direct view (ANALOG); receptors under two coarse cells (Known gap);
`kindle` credit (OPEN …); allocentric locomotion (OD-C11)"). §8 does not carry it, `docs/known_gaps/` has no entry,
`npcs_and_sem.md` §12.2 has none, and O163's `owner_section` is empty, so no design section is amended. The two plans
are proposals ("nothing here is a contract"), and a lesson is evidence, not a contract. `tile_and_client.md` is
frozen (T13), which is likely why it wasn't edited; that is a reason to say so, not to leave the owner silent.

**Failure scenario.** Step 5b's builder works from `tile_and_client.md` §2 and §8 (and `kinematics.md`, which says
nothing about planning) and ships A\* over the true grid with no seam for "plan only over places the agent knows";
nothing records the divergence where a red gate would be attached once there is code (the convention of
`npcs_and_sem.md` §12.2). Later a Phase 4 return-to-place bar is written from the design, and it measures the
pathfinder, which is exactly the outcome lesson 66 warns about. The restriction O163 rules has no owner that a check
or a build step reads.

**Fix (unverified).** Either a known-gap file (`docs/known_gaps/`, one owner: `tile_and_client.md` §2.3, numbers: the
walk grid is the true map) whose trigger is OD-C17's place memory, or the owner's unfreeze of §8 to add "route
planning over the true walk grid (ANALOG, O163)"; and set O163's `owner_section` to whichever is chosen.

### DW2 (NIT). `engine_components_note.md::EC3 "Parity"`, `::§4 Q4`: `client_objects.md` §5.4 is a list of visual cues tied to sight

EC3 says §5.4 "owns what the player perceives that no NPC does; an early crackle is added there". §5.4 is titled
"What the player *sees* that no NPC senses", lists four visual cues, and classes them "OPEN against OD-C8" with "the
NPC fire note decides whether sight needs an albedo or flame channel". A burn crackle is an auditory cue whose NPC
counterpart is Phase 2's sound field, not OD-C8 or sight. `client_objects.md` is an accepted design; adding a row
grows it and changes its scope.

**Failure scenario.** The audio step adds the crackle to §5.4 under OD-C8, so the divergence closes against the wrong
item (sight), and "removed or matched when the sound field lands" (Q4) has no trigger tied to the sound field.
**Fix (unverified):** the audio design keeps its own player-only list with the sound field as its trigger, or §5.4 is
widened by its owner to "perceives" with a per-row closing item; the note says which.

## Verdict

No BLOCKER. Seven of nine round-1 findings fixed, W6 open (NIT), W9 deferred with its trigger recorded here. One new
SHOULD-FIX (DW1: the planner divergence has no record at its owner, `tile_and_client.md` §8, nor a known gap) and one
NIT (DW2: a sound cue filed in a sight list). Every id the fold adds is consistent with its generated consumers, and
`check_plan` and `lint_standards` pass.
