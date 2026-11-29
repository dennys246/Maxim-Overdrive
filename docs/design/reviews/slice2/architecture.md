# Slice 2 plan: Architecture lens (round 1)

Reviewed: `docs/plans/slice2.md` at `25fae2a`. I read it against `docs/code_review.md` (Architecture lens and
"Design reviews"), CLAUDE.md, `docs/architecture.md`, `docs/roadmap.md`, `docs/plans/vertical_slice.md`,
`docs/design/npcs_and_sem.md` (§2.2, §4.6, §6, §7, §8), `docs/design/tile_and_client.md`, `docs/design/world_v2.md`
§7 and §10, and slice 1's code and notes on `phase1/slice-week4` (read with `git show`, never checked out).

Counts: **3 BLOCKER, 8 SHOULD-FIX, 5 NIT.** Every fix below is unverified unless it says otherwise.

## BLOCKERs

### A-B1. §3.1, §3.3: the room's only heat path can't carry the stake within a session

**Defect.** The room's air is "fed by the wall's inside face (through the heat field, which already conducts)". The
wall's burning is "what threatens the room", and burn-through, convection and collapse are out of scope (§3.3). The
only channel from the fire to the AI's stake is therefore conduction through at least 0.4 m of wood. With the repo's
wood (`data/materials/core.yaml:45-49`: ρ 600, c 1,700, k 0.15), α = 1.47×10⁻⁷ m²/s. The diffusion time across
0.4 m, L²/α, is about 1.1×10⁶ s (12.6 days). The penetration depth after a 15-minute session, √(αt), is about 12 mm.
Hand-computed from the table; the 0.2 m scheme's result is unverified, though not by orders of magnitude. Slice 1 recorded the same physics for air: "Conduction through air can't
spread fire (0.34 m in 90 minutes)" (`vertical_slice.md` §3.3, law 4).

**Failure scenario.** Week 1's exit, "the wall heats the room" (§4), fails on honest physics. Under the time-box, the
builder adds an unplanned shortcut: a wall-to-room coupling constant, or the fire's power fed straight into the room
node. That is an unreviewed band-aid that decides the AI's whole stake. The other outcome is that the room never warms, the AI never has a reason to act, and H2 and H3 go null
for a reason that has nothing to do with the question.

**Fix (unverified).** Name the threat channel in the plan before building: the radiated share through the open door,
the wall's char front reaching the inside face, or a rack that sits in the fire's line of sight. State it as the
dilemma's mechanism, not as a tuning knob.

### A-B2. §3.4, §3.5, §5, S2-1: two acts need world edits the applier doesn't offer

**Defect.** "Pull the dumpster away from the wall" (`use`, §3.4) moves a fuel object, and a fuel object is cells in
the scene (slice 1's `alley.py::scene` authors the crate and pallet as `Box`es). A door that is opened, closed or
locked is either cells in the wall or a flag. The applier applies only `Strike`, `Ignite` and `Extinguish`
(`src/simcore/core/intents.py:48, :70, :84`), and world edits belong to `simcore.core.topology`, the core's one owner
of them (CLAUDE.md, Layout; `tests/test_ownership.py::test_only_topology_edits_the_world`). The lane keeps "no file
under `src/` changes" (S2-1, `vertical_slice.md` §2) and "Actions change cells through `simcore.core.applier`". The
dumpster pull can't keep both.

**Failure scenario.** In week 1 the builder must pick one: change `src/` (a new intent kind, which breaks S2-1 and
lands in step 5a's territory while PR 4b is reshaping the intent log), or write the dumpster's cells from spike code
outside the window, which breaks a rule the lane keeps.
Separately, §5's test "the AI's acts change the world only through the applier" can't fail for the fan or the door.
Both act on spike-owned lumped nodes (§3.3), which never reach the applier, so the test passes whatever those acts
do. That makes it a test that cannot fail for three of the four acts (CLAUDE.md, "Prove a guard by deleting what it
guards").

**Fix (unverified).** Say per act what it changes (cells through the applier, or spike state), and drop or re-scope
the acts that need a world edit. Scope §5's test to the acts that reach the world.

### A-B3. §2 H1: the baseline is misread, so the bar can't discriminate

**Defect.** §2 sets H1's bar at "slice 1's highest free-play value (0.2 s/min)", and the preamble says Overdrive was
held "0.15 to 0.2 s a minute in two sessions". `playtests.md:109-110` records session 2, a free playtest, at **13.1
s per minute**. Session 1's 0.2 s/min was played under the old rule, where heat gated on moving (`playtests.md:94-103`).
The rule changed before session 2, and session 1 now replays only on `a147467`. On the current rules, the free-play
values are 13.1 (session 2) and 0.15 (session 3's free part).

**Failure scenario.** Slice 2 measures 1 s/min. That "passes" H1 against 0.2 and is a tenth of session 2's value on
the same rules. The pre-registration, the one thing the verdict is meant to be held to, would confirm the objective
hypothesis on noise. Mainly the Executor's ground; raised because the plan's shape depends on it.

**Fix (unverified).** Derive the bar from the current-rules sessions only (2, 3 free, and 4 once played), and say
which spread is used.

## SHOULD-FIX

### A-S1. §6: "extend or copy" is framed on the wrong axis

**Defect.** §6 says "copying keeps slice 1's verdict reproducible". Reproducibility is already per commit and per
log, not per tree. Session logs are gitignored (`spikes/slice/.gitignore`: `sessions/`), so the playtest logs live
only on the mini. Session 1 already replays only on `a147467`, and the scene is code (`alley.py`), not log data. The
verdict stays reproducible under either option if it cites its commit. The real costs are elsewhere, and §6 names
none of them:
- **Extend.** Step 10's close (deleting `spikes/slice/`, `foundations_plan.md:33`, the roadmap's step 10 row and
  its open items 2 and 3) moves to slice 2's end. Main's gate fixture `session_slice-log-2` is rebuilt once the
  alley changes, and the log format bumps.
- **Copy.** `pyproject.toml:59` `testpaths` and the ruff per-file ignores (`:81`) grow a second spike, which
  `tests/test_tooling_config.py` holds to. Main's gate then carries two suites and two replay goldens. About fifteen
  modules exist twice, and only one copy gets each later fix.

**Failure scenario.** Under either option, slice 2's three weeks overlap step 6 (5a PR 4b: the intent log, `imagine`
as an intent kind; roadmap "Next steps" table). The slice lane merges `main` weekly (`vertical_slice.md` §2), so
PR 4b moves the slice's replay. With a copy, PR 4b's author rebuilds two goldens, and a gate goes red in a session
that doesn't own either spike.

**Fix (unverified).** Decide on these costs. Extending with slice 1's verdict pinned to a tag or sha looks like the
cheaper path, but the owner's call on step 10's close comes first.

### A-S2. §1 S2-1, S2-6: slice 2 has no place in the step queue

**Defect.** O79 owns the order of steps, what may run in parallel and the ids each reserves, and the planning session
writes the next brief when step 5 merges (roadmap "The next steps after `v0.1.0`"). S2-6 starts slice 2's clock "the
day slice 1's verdict merges", which is the same trigger as planning. §9 proposes roadmap entries for five ideas but
none for slice 2 itself: no row in the next-steps table, no lesson or backlog id reservation, no statement of what it
displaces or runs beside. The plan also pre-registers against slice 1's numbers before slice 1's verdict exists
(session 4 isn't played, and the verdict is due 2026-12-18).

**Failure scenario.** Planning schedules step 6 and the 5b, 6 and 7 line while slice 2 starts on its own clock. Two
sessions then take the next lesson number, or slice 2 merges `main` mid-migration.

**Fix (unverified).** Add slice 2 as a row for planning to place, with its trigger and its reserved ids.

### A-S3. §3.5, S2-5: the AI's senses are unstated, and its costs set a pattern the real build must unlearn

**Defect.** Slice 1 said in so many words that the vendor "senses by oracle, on purpose ... They stay in `spikes/`
and set no precedent for SEM sensors" (`vertical_slice.md` §3.5). Slice 2 says nothing about how the AI senses
the fire, the room or the player. `say` "near the door or the camera" is a proximity oracle. S2-5 also frames the
acts in SEM terms ("the SEM components wired to its motherboard"). Two of its mechanisms contradict the real
architecture:
- **Rack heat as a self-charged cost of each act.** In the real build, a body's temperature is world-owned and never
  modelled twice (`npcs_and_sem.md` §2.2, "Overdrive never models a drive twice"; §7.2). An act's heat would be a
  source in the rack's cells, and the agent would sense it.
- **Exposure as a counter the AI accrues.** That is a number no one perceives through a channel (code_review,
  Bio-faithful lens: "a number it could never sense").

**Failure scenario.** The verdict reads "the AI felt right acting through its motherboard, paying rack heat and
exposure", and §9.2 turns that into a Phase 5 item. The design then starts from a mechanism that is a `self_effect`
by another name, which is the shape `docs/design/research/sem_stimuli/5_contract.md:178` already ruled out for
hacking ("an intent that changes world state ... never a write into B's frame").

**Fix (unverified).** Add slice 1's sentence: the AI senses by oracle, its rack and exposure are spike accounting,
and none of it sets precedent for the membrane.

### A-S4. §9.2: Overdrive's cost gets a fourth home, built on a phrasing already ruled out

**Defect.** What Overdrive costs is stated in three places today, and they disagree:
- "paid for in pain", twice (roadmap Phase 5, lines 409 and 412);
- "the heat budget (what Overdrive spends)" (`npcs_and_sem.md` §4.6, line 443);
- heat debt (`world_v2.md` §10, superseded, and the slice).

§9.2 adds "any SEM embodiment component can be overcharged, paid in heat" as another Phase 5 bullet, so the
contradiction grows rather than resolves. Other designs depend on this value, which makes it a contract (CLAUDE.md,
"One owner per contract").

§9.2 also starts from "Phase 5 already holds hacking as a `target_effect`". That phrasing conflicts with the
membrane's rule that world entities declare no `target_effect` (`world_v2.md` §7 N3, carried into
`fire_model.md:245`). `research/sem_stimuli/5_contract.md:178` already says Phase 5 hacking must be a world-state
intent instead. §9.2 doesn't cite either. Nor does it cite the existing research on reach, where network and power
are "a graph, not a field" and radio has a ray kernel with jammers (`research/signals/world_fields.md`, the
Electricity and Radio rows).

Finally, an agent whose body is a set of devices that changes with network reach is a new kind of embodiment. Per-actor
binding (`npcs_and_sem.md` §6.5) and the shared body grammar (roadmap Phase 5, first bullet) assume one body per
agent. That is an architecture change, which needs a design and a review before code (code_review, "Design reviews").
§9.2 makes it a roadmap bullet.

**Failure scenario.** The Phase 5 designer reads "hacking is a `target_effect`" next to "pushes paid in rack heat"
and builds the AI on frame writes. Or two sessions edit two different statements of Overdrive's cost, and one goes
stale.

**Fix (unverified).** Name one owner for Overdrive's cost, and let the roadmap link to it. Record §9.2 as "needs a
design (embodiment by device graph), reviewed with Bio-faithful", citing 5_contract and world_fields.

### A-S5. §9.5: the tile seam is a multi-simulation architecture, not an edit to a frozen spec

**Defect.** `tile_and_client.md` is "v3, frozen (owner T13)" (its status line), and an existing design doesn't grow
(CLAUDE.md, word budgets). Stitching two tiles so that "both can be played across the seam" means two grids stepping
together, or one grid decomposed:
- `Simulation` owns one integer clock and one write window per tick (CLAUDE.md, Rules);
- the verification rule's owner is `world_model.md` §1.1;
- "two stitched tiles give the outcome one tile of their union gives" is a new invariance claim of exactly that kind.

Phase 8 already holds "More tiles and a world map". `long_term_features.md` is the tracker for features of this
kind.

**Failure scenario.** The seam contract is written into the frozen tile spec without a review. Or it is written now,
before streaming, zones or the protocol's multi-region story exist, and fixes units and cadence that the real
decomposition contradicts.

**Fix (unverified).** Put it in `long_term_features.md` with Phase 8 as its home, with a trigger ("before a second
tile is authored") and its own design review. The invariance belongs to `world_model.md` §1.1's owner.

### A-S6. §9.1: one premise, two proposed homes

**Defect.** §9.1 puts the premise in `docs/roadmap.md` "as a short section ahead of the phases" and in
`book_to_world.md`'s handoff. The handoff already says "The book's last page is the game's first turn"
(`book_to_world.md:29`), and the project's one-line pitch lives in `architecture.md:3` and CLAUDE.md. The premise now
carries weight: slice 2, §9.2 and §9.4 depend on it. The roadmap is ordered by dependency, not by narrative.

**Failure scenario.** The premise is refined after the next playtest, one copy is updated, and the roadmap's copy
contradicts the handoff's.

**Fix (unverified).** One owner, probably `book_to_world.md`'s handoff, with a link from the roadmap.

### A-S7. §9.4: the baseline is deleted, and the proposal precedes its required search

**Defect.** "Slice 2's scripted value table is the baseline it is compared with", but the table lives in a spike
that is deleted at its close (§6; `vertical_slice.md` §2, "Nothing graduates by copy"). §9.4 also schedules the
Maxim search for later. CLAUDE.md requires the search before any proposal ("Search Maxim before proposing to it":
cite what was found, or "searched, nothing found" with the terms). Game runs never go on Maxim's ledger, and §9.4
doesn't say how a game-side comparison becomes evidence under Maxim's pre-registration.

**Failure scenario.** The Phase 3 item is filed, Maxim turns out to have a plan on valuing external agents, and the
item becomes a duplicate (B22). Or the spike is deleted and the baseline exists only in prose.

**Fix (unverified).** Record the value table and its measured behaviour in the verdict as numbers. Run the search
before §9.4 is proposed, or drop §9.4 from this plan.

### A-S8. §2: a null is credited to "objective", while the owner named readability

**Defect.** "A null on H1 or H2 ... says the objective is not the missing piece." The owner's answer to question 3 was
that the state "definitely needs to be better illuminated visually/audibly ... enable users to perceive the state"
(`playtests.md:188-190`). The heat view was found not to show what hurts the player (`playtests.md:78-81, :134-137`).
Slice 2 adds no perceivability work, and §3.3 cuts smoke, sound and light.

**Failure scenario.** H1 is null because the player still can't see the heat, and the verdict concludes that
objectives don't matter.

**Fix (unverified).** Name readability as the competing explanation in §2, and record what would tell the two apart.

## NITs

- **A-N1. §1 ids.** `S2-1` doesn't parse under `scripts/lint_ids.py::_ID_CELL` (line 49: an optional `LETTERS\d*-`
  prefix, then letters, then digits). A row filed as-is in `docs/design/decisions/` would be skipped, not checked for
  uniqueness. The `S` family is also taken (`decisions/sem_stimuli.md:26`, S4). Trigger: when step 4's layout files
  these rows.
- **A-N2. S2-5's attribution.** "owner, 2026-11-24, shaped here" mixes the owner's ruling with the author's additions.
  The owner said "risk of exposure" and overcharge in heat (`playtests.md:99-100, :205-208`). "Each push costing heat
  in its rack" is the plan's. Mark the author's part as the author's (O25's spirit).
- **A-N3. §9.3.** Most of it restates Phase 5's action-energy bullet and `npcs_and_sem.md` §2.2 (entropic drives:
  hunger) and §4.6 (the three limits). Money is the only new part, and an economy is a world system (prices, wages, a
  ledger) with no owner named. Amend the existing bullet rather than add a parallel one.
- **A-N4. §3.7.** The extended log needs a new format name (slice logs are "refused by name", README). Name it, so
  `slice-log-2` fixtures aren't silently reinterpreted.
- **A-N5. §3.2.** Slice 1's law 4 radiates from one point per object. A wall several metres long burning as a point
  at its centroid misplaces the flux on the stall and the door. Physics lens to confirm. Trigger: week 1's exit run.

## Answers to §10, from this lens

1. **Is slice 2 the right vehicle?** For H1 and H2, yes. Whether a stake makes heat worth spending is a game-design
   question a throwaway lane answers in weeks. Phase 2's fields and Phase 4's NPCs can't answer it before Maxim's tier
   A ships (O6, O15a, O29). For H3, mostly no. Slice 1 already found that the LLM-voiced scripted vendor is the
   highlight (`playtests.md:191-197`), and a scripted AI with the same voice measures the voice again, not what a
   mind adds. The plan is only worth building once A-B1 (a stake that can actually move) and A-B3 (an honest bar) are
   fixed.
2. **Extend or copy?** See A-S1. The stated reason for copying is wrong, and the real costs (step 10's close against
   two gate suites during PR 4b) aren't on the page.
3. **Missing physics.** Outside this lens, except that A-B1 shows the dilemma lacks a heat channel more than it lacks
   smoke or sound.
4. **Is a scripted AI a fair stand-in?** As a pressure source, yes. As evidence about Maxim, no, and A-S3 is the risk:
   its accounting (self-charged rack heat, a private exposure counter) is the pattern the membrane forbids, and
   §9.2 would carry it forward.
5. **Are H1 to H3 measurable?** H1's bar is misderived (A-B3). The rest is Executor's.
6. **Is §9 the right home for each idea?**
   - §9.1: two homes for one statement (A-S6).
   - §9.2: duplicates and contradicts existing text, and needs a design (A-S4).
   - §9.3: mostly a duplicate (A-N3).
   - §9.4: proposed before its search, on a baseline that gets deleted (A-S7).
   - §9.5: an architecture change aimed at a frozen spec (A-S5).

   §9.2 and §9.5 each change the architecture and need their own design review, Bio-faithful included, before any
   build.

## What I checked and found sound

- S2-1 and S2-3 keep the lane's rules and Phase 4's gate.
- The sprinkler reuses `Extinguish` through the applier.
- The voice stays outside the simulation ("a line can't become an act").
- The wall meets the thin-feature rule.
- §9 defers its records until step 4, as O81 asks of the slice line.
- Decision tables in `docs/plans/` are outside `lint_contracts.py::structural`'s scope (line 42).
