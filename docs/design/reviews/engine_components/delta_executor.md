# Engine-components note, delta round: Executor

## Scope

- **Fold under review:** `18dff99` against its parent `5a2b2b6`, `git diff 5a2b2b6 18dff99 -- . ':!docs/design/reviews'`:
  `docs/plans/engine_components_note.md`, `docs/roadmap.md` (OD-C17 and the "Engine components" section), O161
  (edited), O163 (new), lesson 66 (new), one bullet in `docs/plans/body_standard_note.md`, and the regenerated
  `boundaries.md` log, `decisions_index.md` and `lessons_maxim_in_games.md`. The fold's commit message was read as a
  claim list and checked against the tree. HEAD `216b98e` (a merge of main) is out of scope.
- **Lens:** Executor (`docs/code_review.md`): is each claim the fold adds about this repository and about Maxim true at
  the cited revision?
- **Read:** `CLAUDE.md`, `docs/code_review.md`, the review README (stop rule), `round1_executor.md`; the cited
  sections at `18dff99`: `sim_core.md` §9 and §14, `world_model.md` §1.2 (D21), `client_rendering.md` §3.1 and §8,
  `client_objects.md` §5.4, `tile_and_client.md` §1.3, §2.2, §6.2 and §8, `boundaries.md` §5.3, §6.1, §6.3 and §8.2,
  `scripts/gate_rows.py` (T1-S6), B5, the OD-I13, OD-C8, OD-C11 and OD-C14 rows, `kinematics.md` on `origin/main`;
  `origin/phase1/creator-content-note` (`1465b02`: CC1–CC9, Q7, O162) and `origin/phase1/remote-client` (`9806b43`,
  Phase 9). Maxim read-only with `git show` and `git grep` at `b96c6bc09`, `cfc563733` and the local `origin/main`
  (`c56fb0e03`, of which `cfc563733` is an ancestor; none of the cited Maxim files changed between them). Nothing
  fetched or written in either repository.

## Checks run

- **Word budgets** (`wc -w` on the files at `18dff99`, front matter included): the note 2,080 (plan, 2,500); the body
  standard note 1,975 (plan, 2,500; it was 1,936); O161 316 and O163 284 (decision, 400); lesson 66 194 (lesson,
  500). All pass.
- **`scripts/check_plan.py`:** `check_plan: PASS (0 finding(s))`. **`scripts/lint_standards.py --base origin/main`**
  (`PYTHONDONTWRITEBYTECODE=1`, on the worktree at HEAD): `PASS (0 finding(s))`, 25 rules by a check and 26 by review.
- **Ids:** O163 is defined only on this branch (O162 is #125's). Lesson 66 is defined only on this branch; main ends at
  63 and #125 holds 64 and 65, so the numbering was coordinated and the gap on main, if #126 merges first, is one the
  lint accepts. T1-S6 is `scripts/gate_rows.py:344` ("partial: no cell budget before Scene.build allocates the grid,
  until step 5a's memory budget"). OD-I13 is the seeds-and-samplers row; its correction records that seeds exist per
  config, honoured per call only on the llama backend, which supports "seeds identify runs, they don't reproduce
  them".
- **True as written** (checked, no finding): `sim_core.md` §9's checkpoint "in memory … step 9's save serializes it
  (O113)"; `client_rendering.md` §8's "Input to photon ≤ 220 ms worst"; `client_rendering.md` frozen under T13;
  `tile_and_client.md` §2.2's events `arrived`, `path_blocked`, `pilot_ended`; §1.3's "scenes are repo-only";
  §6.2's versioned script; `boundaries.md` §8.2 (action limits and physical columns are the engine's) and §5.3's
  scene/save/log row; B5's client rows (`bricks` 14–46 ms and `region_cell_bounds` 98–166 ms against the 3 ms
  budget); OD-C14 (several agents and a human in one process); `world_model.md` §1.2's sleep, earned freedom and
  dilation bullets; O162 rules #125's Q7 ("per-object permissions, in Phase 9's design"); Maxim's retrosplenial §3
  ("Not a new bio-system with its own store. A **transform layer** …"), its §4 T1 and T3, `roadmap_1_4.md:456-457`
  (T3 "fires at E2's DESIGN"), `bio_faithful_roadmap.md:42` (place/grid coding OPEN, "not before"),
  `memory/spatial.py` dormant (D45 trigger), `SpatialMemoryBridge` restoring nothing (D45, `quality_burndown.md`),
  `place_code.py` default off behind `MAXIM_PLACE_CODE_EXTEROCEPTION` (Exp 46).

## Round-1 status (read from the tree at `18dff99`)

| Finding | Status | Evidence in the tree |
|---|---|---|
| E1 (T9 is Phase 1 only) | fixed | Note §3 "What this note leaves" (lines 147–149): "T9 rules out client-side prediction in Phase 1 … so Phase 9 decides prediction, not only a latency number". |
| E2 (save "built") | fixed | Note §1 table, "Save and load": "replay and in-memory checkpoint built; save to disk is step 9", which `sim_core.md` §9 supports. |
| E3 (no thin-feature or support gate) | fixed | Note EC1 "Preconditions of the build, none of which exists today: a thin-feature check, a scene cell budget … (T1-S6, partial …), and a support rule for authored objects (D33 covers imagined ones, after Phase 2)"; roadmap EC1 bullet and O163 (4) say the same. |
| E4 (Phase 9 permissions) | fixed | O161 Q1 and note Q1 cite CC9 and #125's Q7; Q7 is ruled by O162 on `1465b02` ("per-object permissions, in Phase 9's design"). Phase 9 on `9806b43` still lists no permissions item; that is #124's section to add, and O162 now owns the routing. |
| E5 (owners on unmerged branches) | fixed | Roadmap "Owned on main" (navigation, bodies) and "Proposed in open PRs" (#125, #124); the note's "Checked" paragraph says the same. |
| E6 (Maxim read missed prior plans) | open | Fixed in part: OD-C17 and note §2 now cite the retrosplenial plan's T1/T3 and E2, and §2's search terms add "place" and "location". Still missing: 2S-d's built place tier (`memory_2s_d_situation_cue.md`, "every same-place memory is in the place tier", present at `cfc563733`), which a `docs/plans/` search for "place" returns, so §2's "Found:" list is incomplete for a term it now claims to have searched; "landmark" is not among the terms. |
| E7 (dormancy already owned by D21) | fixed | EC5 cites `world_model.md` §1.2 (D21) as the rule and narrows to "does whole-world dilation still work with many tiles"; Q5 is withdrawn (O163). The quiescence test and the D2 mis-citation are gone. |
| E8 (deep dive has no citable source) | fixed | OD-C17 Status: "delivered a plan to the owner in conversation on 2026-12-11 … committed in neither repository". |
| E9 ("overall" quote) | fixed | O161: "agreed with the recommendations of … §4, 'overall' in their words". |
| E10 (OD-C11 "already asks") | fixed | Note §2: "OD-C11 decided to ask Maxim … (no draft yet)". |
| E11 (fire is not a cell channel) | fixed | EC3: "Burn crackle can come from the fuel tables' `ignited_fraction` and segments today." |

Counts: 10 fixed, 1 open, 0 deferred, 0 rejected.

## New findings

### DE1 (SHOULD-FIX). `roadmap.md::OD-C17` and `engine_components_note.md::§2`: only T3, not T1, is tied to E2's design

OD-C17 says the retrosplenial plan's "T1 (place memory across motion) and T3 (return-to-place) triggers fire at
`roadmap_1_4.md` E2's design"; note §2 says its "§4 triggers include T1 … and T3 …, which `roadmap_1_4.md` says
'fires at E2's DESIGN'"; the fold's commit message repeats "T1, T3 fire at roadmap_1_4 E2's design". At `cfc563733`
(and `b96c6bc09`, and `origin/main` `c56fb0e03`) `roadmap_1_4.md` names only T3: "`deferred/retrosplenial_spatial_frames.md`'s
T3 trigger IS E2's question verbatim and fires at E2's DESIGN" (lines 456–457); `git grep` finds no T1 and no "Place
memory across motion" in that file. O163 states it correctly ("Its return-to-place trigger fires at Maxim 1.4's E2
design"), so the note and the row now disagree with the decision they cite.

**Failure scenario.** The owner's goal in OD-C17 is "an NPC knows places from motion", which is T1's scope, not T3's.
A reader of the row believes T1 is already scheduled at E2 and frames the ask as "does E2 take that scope"; the
Maxim reviewer finds T1 has no firing point at all, and the question that actually matters (who fires T1, and when)
is never asked. It is also a false Maxim citation in an upstream item, which the "Verify claims" and "Search Maxim"
rules exist to prevent.

**Fix (verified by `git grep` at the three Maxim revisions above):** say only T3 fires at E2's design
(`roadmap_1_4.md:456-457`), that T1 has no scheduled firing, and make "what fires T1" one of OD-C17's asks; fix
note §2 to match.

### DE2 (NIT). `roadmap.md::OD-C17`, `engine_components_note.md::§2`: two Maxim descriptions are stretched

1. OD-C17 and §2 describe the retrosplenial plan as "a transform layer over `memory/spatial.py`" and ask whether E2
   "takes that scope" (path integration "as place and grid cells do", places related to each other). The plan's §3
   puts the layer "between percept production and substrate encoding", joining `memory/spatial.py`'s *types*, and
   says outright "**What it is NOT:** not SLAM, not a metric map, not grid cells. One angular frame transform plus a
   modality channel. Range/position come later, if ever." The row leaves out the plan's own exclusion of the scope it
   asks about.
2. §2 calls `similarity/place_code.py` "a head-direction code". Its docstring: "Place-cell population coding for
   scalar sensors (direction, initially)", an azimuth tuning-curve encoding, and "a tuning-curve *encoding* is not
   the *mechanism*. The head-direction system is a ring attractor … MECHANISM-tier would require … path integration
   from commanded yaw". It is not a heading code.

**Failure scenario.** A Maxim reviewer reads the ask as unaware of the plan's stated limits; a later Overdrive reader
counts `place_code.py` as an existing head-direction (path-integration) substrate it isn't. **Fix (unverified):**
quote the plan's "What it is NOT" line in OD-C17 and ask whether that limit stands; call `place_code.py` "a
population code for a sensed direction (azimuth), FUNCTIONAL, no path integration".

### DE3 (NIT). `O161`: the author's edits to an owner's ruling are not marked as the author's, and cite a PR number

O161 is `who: owner`. The fold rewrote its Q1 to "waits for per-object permissions (CC9 in PR #125, routed to Phase
9)" and its opening sentence, which reads as the owner's 2026-12-11 words; the owner ruled Q1 "as recommended" before
CC9's routing was cited. The same text names "PR #125", which stops being the place CC9 lives once #125 merges.
**Failure scenario.** A later reader can't tell what the owner said from what the author added (the O25 concern, for
decision text), and the permanent record points at a merged PR rather than `creator_content_note.md` CC9.
**Fix (unverified):** mark the citation as the author's ("Q1's permissions: CC9 and O162, cited by the author after
round 1"), and cite `creator_content_note.md` CC9 / O162 rather than the PR.

## Summary

Ten of eleven round-1 findings are fixed in the tree; E6 stays open for 2S-d's place tier. One new SHOULD-FIX (DE1, T1
is not tied to E2 at Maxim's revision, while O163 says it correctly) and two NITs (DE2 stretched Maxim descriptions,
DE3 unmarked author text in an owner record). No BLOCKER. Budgets, ids, `check_plan` and `lint_standards` pass.
