# Roadmap (rough draft, 2026-11-15; reconciled with `v0.1.0`, 2026-11-23)

Long-term plan for Maxim Overdrive and the Maxim work it depends on. Phases are ordered by dependency, not by date.
Each has an exit test, so it is clear when a phase is done. Phases 2 and 3 can run in parallel.

Status key: **done**, **next**, **later**.

## The game's premise and objective (owner, 2026-11-24; O117, R9)

The novel ends with the creation of an AI; the game begins there. The player is a scientist with body modifications.
The AI reaches out through motherboards and the SEM components wired to them; slow or guarded networks cost it time,
and every push risks exposure. Objectives are missions that touch the world's entropy and the NPCs' homeostasis.
Slice 2 is its first test (`docs/plans/slice2.md` §9.1). Survival needs (air, food, water, warmth) are a layer under
the missions, never the objective on their own (O143).

## Phase 0: Foundations (done)

The world server v0: material cells authored in metres, heat conduction, damage, a turn loop, the SEM bridge for
environment regions, imagination specs, and render snapshots (`docs/architecture.md`).

- **Exit (met):** 42 tests pass at the laptop, rig and max profiles. Heat converges at second order against the closed
  form, and crater volume is within 5% of its closed form. Breach and fire outcomes agree across rigs (fire on structure retired for Phase 1, TP6).

## Phase 1: The first visible tile (next)

- A Godot 4 client that only draws and sends intents. It uploads snapshot arrays as 3-D textures for a cell shader,
  and draws fuel objects in a second pass (`docs/design/client_objects.md`).
- A local transport between client and server: a WebSocket carrying JSON intents and binary snapshots (decided
  2026-11-15; `docs/architecture.md`, "Transport").
- The first tile authored in metres: the alley. When the ripperdoc clinic is authored is D27's
  (`docs/design/decisions/world_model.md`).
- Save format v0: the world grid plus the scene spec. Agent homes join in Phase 4.
- The engine and game boundaries, before the verification harness: `phase1/boundaries` (structure) and
  `phase1/gates` (behaviour) (`docs/design/boundaries.md` §11).
- The agent foundations, after the clock and before the lanes: `phase1/agents` (`docs/design/boundaries.md` §11.1,
  `docs/design/npcs_and_sem.md` §6.2). Phase 1 has no NPCs; real Maxim stays a strict red gate until it ships the
  embeddable agent contract.
- Content identity (`docs/design/ip_and_licensing.md` §6: content-addressed spec ids, a provenance and licence
  record per placement), reviewed before 6c (O118, O137; `docs/design/reviews/content_identity/`). 6c's header gains
  no slot. **The content store step,** a core step of its own after 5b's code and before step 7, builds the store, references and
  provenance as checkpointed, digested state; step 7 sends the ids, step 9 saves them, and the step that builds spec
  v1's `Format` (6.0b) adds its version to the header (`docs/plans/checklists.md`, "Content identity"). Its brief is
  `docs/plans/next_steps/content_store.md`.
- Fires that go out when their fuel is gone, so a burnt-out crate's fire stops instead of heating air to millions of
  degrees (`docs/known_gaps.md`; the red gate is
  `tests/test_cross_tier.py::test_a_fire_that_has_burned_its_fuel_stops_heating`). Needed before the Phase 1 exit
  (the slab) is gated. **Requirement:** fuel burns as sub-grid objects with geometry in metres, coupled to the cells
  by overlap (`docs/design/fire_model.md` §0, point 3; `docs/design/fire_solid.md` §1), well enough at the coarsest
  rig to pass the exit's gates (`docs/design/torch_pilot.md` §9.2). Converging is not enough: today's law converges, slowly,
  and the coarse rig still sits far off, because the measured cause is a threshold on a cell's mean temperature
  (the crate's mean temperature agrees across rigs within 1 °C while the degradation driver differs 1.3–1.5×). A
  per-cell ignition or pyrolysis threshold would inherit it. The strict red gate
  `tests/test_act_validation.py::test_the_fiercest_allowed_fire_has_the_same_outcome_at_every_rig_on_every_turn` and
  the other `ignite` gates close by deletion at 6.1b, the torch pilot (`docs/design/torch_pilot.md` §9.4, TP6), which
  also removes the marked band-aid in `data/world/actions.yaml`, whose ceilings keep fires at the powers the current
  physics has been measured at.
- The SEM membrane submits through a submit-and-step port with no log, a marked band-aid in
  `src/simcore/adapters/sem/bridge.py` (`docs/design/boundaries.md` §6.4): `phase1/agents` makes `execute` only parse,
  check the bound actor and append the intent to the stepping agent's outbox.
- **One file per record: done** (steps 1a and 4 of the next steps; #76, #84, #86). Each lesson, decision, Known gap
  and backlog row is its own file, every index is generated, and id collisions are caught mechanically
  (`docs/design/records_layout.md`). The migration's converter is deleted (the 4 clean-up step, O115).
- **Exit (the fire fallback, owner, 2026-11-20):** walk into the alley, light a slab with the torch, and watch it
  char, burn and flame out. It must look the same, apart from detail, at the laptop and rig profiles. The crate moves
  to Phase 2 (`docs/design/research/solid_spike/results_rerun1.md` §7).

### Phase 1 at `v0.1.0` (reconciled 2026-11-23)

The steps are `docs/plans/foundations_plan.md` §2's; this table is their status, read from `git log v0.1.0`, the
merged PRs and the tree at `41036dc`, reconciled at `ff80d15` (2026-12-04) by the second planning session (O113,
O115), and again at `91120b1` (2026-12-12) by the third (`phase1/planning-3`, after 6c merged, O118), which briefed
the steps after 6c. Their order and triggers are the next-steps table's (below); the reasoning and the owner questions are
`docs/design/reviews/planning_3/README.md`'s. Each item is done, with its PR and merge commit, or open, with an owner and a trigger.

| Step | State at `v0.1.0` | Owner and trigger of what is open |
|---|---|---|
| 0a–0c | done: a venv per worktree (each brief makes one); the open questions answered 2026-11-17 apart from copyright (Open questions, below); `erratum_1.md` sent 2026-11-18 | — |
| 0d | done: the tile spec and the client spec, frozen at v3 (#5, `52cfeb4`) | — |
| 1 | done: #1 `5a03d7b`, #2 `e70ffa3`, #3 `52557b9`, #4 `8c36da5`. The planning sweep retired `checklists.md`'s "Step 1", "Step 3b" and "Step 4", each item closed or re-homed (`docs/design/reviews/planning_sweep/checklist_sweep.md`). CS-S6 is ruled: O202–O213 accept, accept with named items or name what moves each design (`checklists.md`, "Design acceptance"). One stays open: four lessons design v2 owed are unwritten (ST-S11) | the owner (the sweep's PR asks) |
| 2 | done: the Godot skeleton, its gate and the Linux golden job (#9, `c212370`) | — |
| 3a | done: `simcore` in layers, import contracts (#15, `fa27d5f`) | — |
| 3b | done: the membrane (#18, `67e96ad`); one schema per format, scene v1, refusal codes (#32, `5c054f6`); units and provenance on `Field` (6.0a, #114, `27a36da`). Not built: loaders for body archetypes and items | 5b (archetypes and items) |
| 4 | done: the verification harness and the verification rule (#28, `8ba049d`; #30, `d1f1443`) | — |
| 5a | open, the SEM half only. Done: the design (#36, `2e67af2`), PR 1 (#39, `073abdc`), PR 2 (#44, `c95e861`), PR 3 (#45, `bfb12f8`), PR 4a (#49, `1fa7f9d`; #59, `b578761`; #69, `03e1346`), and PR 4b cut in three (O113): 6a (#110, `2109aa1`), 6b (#112, `0a92ba0`), 6c (#120, `cf6f01b`), both `TEMPORARY(phase1/sim-clock)` markers gone. Open: the SEM 5a half (checklist "Step 5a"; cut by O177, its intent log v1 and slot policy O191), with 6c's carried items (per-lane typing, `Replay.sem`'s replaying side, 6c's BF4) and content identity's BD3 | the SEM 5a half (`docs/plans/next_steps/sem_5a_half.md`); trigger: the next-steps table |
| 5b | open. The design merged (#140, `0e8a025`): `docs/design/bodies.md` (O115; brief `docs/plans/next_steps/5b_bodies_design.md`), with round 1 and its fold; its questions 1–4 (`docs/design/reviews/bodies/README.md`) and `bodies.md` §14's Q1–Q3 and Q5 were ruled in O172–O174, its delta round folded (fold 3, `phase1/bodies-delta`), and its paper rounds stopped (O175). Ruled since (O171, 2026-12-12): one held thing per body, no world rule on known acts, direct control; the inventory, the bar and the sense key are a later extension 5b declines. Its Maxim half is OD-C19 (O170), and Maxim's bug D86 (OD-I14) means `action_bar_dive.md`'s account of pick-up is optimistic. O176 (one unit vocabulary, permanent item numbers) followed | The code: `docs/plans/next_steps/5b_code.md`, after the SEM 5a half, whose intent log v1 makes 5b's v2 (O191) |
| 6 | open. Done: the ladder and the solid (#20, `35a1702`), the solid spike (#22, `a710193`), sub-cell solids S0 (#51, `d7b6233`), the torch pilot's design (#67, `cf2168e`), 6.0a (#114, `27a36da`: fire's data files, loaders, `FuelCatalogue`, the reserved fuel tables; chemistry shipped empty, O125). Every `ignite` red gate and `data/world/actions.yaml`'s marker wait on 6.1b, which also fixes W-N1 (the marker's reason cites `docs/architecture.md`) | Chemistry v1, 6.0b, 6.1, 6.1b: their briefs in `docs/plans/next_steps/`; triggers: the next-steps table |
| 7 | open. Done: the half before 5a's clock (#57, `5960606`), guest text's rulings (#65, `c7f081a`; #66, `cf9886a`). The rest is `checklists.md`'s "Step 7", with 6c's carried items | `docs/plans/next_steps/7_protocol.md` (an audit may cut it); trigger: the next-steps table |
| 8 | open. Done: the cell shader and goldens (#31, `738d6d7`), the fuel-object design (#40, `00d9e53`), the fuel pass (#46, `2586ed7`; #56, `7500a85`). Open: the game package, the alley, the exit script, the playtest | `docs/plans/next_steps/8_tile.md` (an audit may cut it); trigger: the next-steps table |
| 9 | open, not started | `docs/plans/next_steps/9_save_v0.md`; trigger: the next-steps table |
| 10 | open. Done: the plan and weeks 1–3 (#25, `c1847b0`), playtest numbers from a log (#35, `34c20ee`), the slice on step 5a's `Simulation`, with its tests in the gate (#68, `c95ab24`). Week 4 done (#103, `ff80d15`): four playtests, three of them on the current rules, and the verdict (`docs/plans/vertical_slice_verdict.md`): fun because of the NPC, not the heat, and heat debt needs an objective. Item 1 of `reviews/vertical_slice/port_fold.md` measured at `6e105cc`: `src` branch coverage is 100.00% with and without `spikes/slice/tests`. Item 3 done: B47's slice part landed (no slice test waits on the real tick). Open: (2) `Voice.ready()` after `close()` can lose lines, which is latent because the shipped path never calls it after `close()`. Slice 2 (`docs/plans/slice2.md`), a spike with the door cut until K1 (O115, O117): seven playtests, all the owner's, and the verdict (`docs/plans/slice2_verdict.md`): heat still not spent (H1 null), no stake chosen (H2 null; the owner explored the minds), the minds mattered on the owner's account, budgets held; the owner's next priority is integrating Maxim | Slice 2: the next steps' slice 2 brief. Item 2: whoever moves the voice out of the spike, or adds a caller of `ready()` after `close()` |
| K1, K2 | open, design only: `kinematics.md` (D38), merged with #89 (`dbdb405`). K1: cell regions slide in whole 0.2 m steps, slice 2's door. K2: objects take poses of any distance, with rotation (the alternative D38 keeps), so the dumpster can be pulled, and K2's review revisits the 0.2 m step | K1 (`docs/plans/next_steps/k1_shift.md`), K2 (`docs/plans/next_steps/k2_poses.md`, design first): triggers: the next-steps table |
| Imagination budget | built on `phase1/imagine-budget`: the budget is `data/world/actions.yaml`'s `imagine:` section (action limits v1, O178 Q5), held by `ActionLimits.imagine`; stage 2, the header's `budget` digest and `restore`'s document check read the world's, and `validate` and the spec generator's `place_verdict` take it from their callers. Open: `imagination.DEFAULT_BUDGET` and `Budget`'s field defaults in `src/simcore/core/imagination.py` stay as a marked test-only copy of the data's values (`TEMPORARY(phase1)`), which `tests/test_imagination.py` holds equal, because stage 1c's `parts.py` and its parts, sentences and view tests read `DEFAULT_BUDGET` and stage 1b's `tests/test_specgen1b_loop.py` builds `Budget()` from the defaults; per-actor values are the agent line's (O184), as bodies' capability under the `imagine:` ceiling (`boundaries.md` §12 item 4). Stage 1's committed runs are now scored only from their recorded commit, as stage 1b's are: `spikes/specgen/score.py::read_run` refuses a run whose data file's bytes differ, and the `imagine:` section moved `actions.yaml`'s. 5b's code takes action limits v2 | Stage 1c's next build step moves its readers, and stage 1b's loop test, to the data's budget; then `DEFAULT_BUDGET` and the field defaults go. Per-actor values: checklist "The agent line's PR". Step 7 derives `max_primitives`' ceiling and step 9 cross-checks a checkpoint's limits against its identity, each an item in its `checklists.md` section |
| Content store | open, no code: `ip_and_licensing.md` §6 is the reviewed contract (#117, `da21113`; O137) | `docs/plans/next_steps/content_store.md`; trigger: the next-steps table |
| S1 | open, design done: `subcell_solids.md` (D34–D37), S0 merged (#51, `d7b6233`). S1 lands the representation, the store and ownership (§13: §2, §3.1–§3.2, §4, §7.4, §11), so a part thinner than a cell is an object, not cells; `data/world/limits.yaml` and the scene format move a version, and an `imagine` refused as `too_small` before it is a recorded replay break (§11). S2–S6 follow, each its own step. Until S1, 36–78% of an imagined object's primitives fill no cell (`spikes/specgen1b_diag/voxel_survival.json`) | scheduled by the owner (O156 (6)): its own step, beside 6.1; trigger: the next-steps table. Its brief: planning_3 question 7 |
| Off the path | done: the LLM spike (#11, `62e749f`), the spec generator spike's plan and code (#42, `aaebc1b`; #50, `c6d4f10`; its run chain is session -18's), the generation harness's design (#54, `06c2774`). Open: the agent line, as tests. The spec generator's stage 1 (#85, #91, #93) and stage 1b (#97–#102, #108, #109, #122) are done: stage 1b's final test is labelled and scored (`docs/design/research/specgen_spike/stage1b_results.md`; R rule 3, S rule 2 with H3 adopted, no caller candidate), scored from its recorded commit, since its scorer refuses a moved `src_tree`, lockfile or data file (`spikes/specgen1b/provenance.py`). Next, stage 1c (O154, O157; `docs/design/research/specgen_spike/stage1c_brief.md`): R&D in small batches on local models, one question per step (local thinking, a parts list before geometry, a look-and-revise loop that reads a text view of its object, then decomposition with assembly), kept or dropped by the owner's judgement; then one final test of readiness, on held-out object types, in a local and a hosted lane. It optimises specs the world can't yet hold: at 0.1 m cells 36–78% of the primitives of a test cell's M1 passes fill no cell (R 55–65%, S 36–49%, C2 78%; `spikes/specgen1b_diag/voxel_survival.json`), until `subcell_solids.md` S1 lands (the S1 row). Open, stage 1b's: `spikes/specgen1b/serve.py` is the last host module B47's scan exempts (it reads the clock only to measure; B47's general scan stays waiting on its own trigger, which slice 2's copy must not fire), and five of its default-tier tests take 9–34 s each unmarked `slow` | the agent line (`phase1/agents`): an audit that cuts it first (`docs/plans/next_steps/agent_line.md`; planning_3 question 8); trigger: the next-steps table. Stage 1c: its brief (#123, `1377266`) and build piece 1 (#127, `43ed88a`) merged; step 3 is #128. Stage 1b's two open items: stage 1c's build (O157; its harness replaces `serve.py`) |

### The next steps after `v0.1.0` (O79)

O79 owns the order, what may run together and the ids each parallel step reserves, as amended by O81: step 5 runs
now, beside step 1a, and writes no record file until step 4 merges. Steps 1a to 5 are done. The second planning
session (2026-12-04) amends it: O113 cuts step 6 in three, O114 puts 6.0a before the first golden, O115 names what
runs beside step 6, O116 reserves each step's ids, and O118 adds the content-identity review before 6c and the third planning session; the rules those steps follow are
`docs/plans/next_steps/rules.md`'s. The third planning session (2026-12-12) adds the steps after 6c below; this table owns
their order and triggers, and its record holds the reasoning (`docs/design/reviews/planning_3/README.md`). Each step is one short session
on its own branch and worktree, from a committed brief that is the one owner of its done: an exit test a script can
check, the files the step may touch, its review rounds and its stop rule. A session ends when its PR is handed to
the owner.

| # | Step | Brief |
|---|---|---|
| 1a | `phase1/records-layout`: fold the records-layout design's round-1 BLOCKERs, and record the owner's rulings. Done: #76 (`cf289a2`), rulings RL1–RL14 | `docs/plans/next_steps/1a_records_design.md` |
| 2 | `phase1/drift-and-lock`: the drift job's own bug (#60–#63), the lock to 1.3.4 (O78), O75's red gates. Done: #73 (`7cb15b1`) | `docs/plans/next_steps/2_drift_and_lock.md` |
| 3 | `phase3/upstream-sync`: the upstream lane's first reconciliation (O77), the world-clock draft first. Done: #74 (`1268f4e`), #77 (`7adc604`), #79 (`3b3999c`) | `docs/plans/next_steps/3_upstream_sync.md` |
| 4 | `phase1/records-build`: the folded design's R1 to R3, the migration included. Done: #84 (`2b5a0b2`), #86 (`fcbecf7`). State: R1 and R2 built (#84); R3's two commits moved the four families into records and switched the generated files to §6's forms, and the R1–R2 markers are gone. Both late branches migrated and merged (#88, #89), and the one older unmerged branch never merges (O115), so RL17's trigger fired: the 4 clean-up step deleted the converter (`migrate`, `migrate-branch` and their six files) with its tests and its markers | `docs/plans/next_steps/4_records_build.md` |
| 5 | `phase1/slice-week4`: the owner's tuning and playtests, the verdict, step 10's coverage item. Done: #103 (`ff80d15`) | `docs/plans/next_steps/5_slice_week4.md` |
| 6a | `phase1/sim-digest`: the per-tick digest, `region_id` and a loaded state's tick and frame 0 (O113). Done: #110 (`2109aa1`) | `docs/plans/next_steps/6a_digest_and_load.md` |
| 6b | `phase1/imagine-intent`: `imagine` as an intent kind and the per-record batch boundary (O113). Done: #112 (`0a92ba0`). Its open budget item is the imagination budget step | `docs/plans/next_steps/6b_imagine_intent.md` |
| 6.0a | `phase1/fire-data`: fire's data files, loaders and catalogue (O114). Done: #114 (`27a36da`) | `docs/plans/next_steps/6_0a_fire_data.md` |
| Content id | `phase1/content-identity-review`: the content-identity proposal reviewed, before 6c (O118). Done: #117 (`da21113`), rulings O137 | `docs/plans/next_steps/content_identity_review.md` |
| 6c | `phase1/intent-log`: the intent log, replay and the first golden (O113, O118). Done: #120 (`cf6f01b`), rulings O123, O152, O153. Open: the writer's shipped caller is step 7's host loop; the outcome-class check `boundaries.md` §6.3 promises is the known gap `replay-across-environments-checks-no-outcome-class` | `docs/plans/next_steps/6c_intent_log.md` |
| 5b design | `phase1/bodies-design`: step 5b's design, on paper (O115). Done: #140 (`0e8a025`), #146 (`4209780`); rulings O172–O176, rounds stopped (O175) | `docs/plans/next_steps/5b_bodies_design.md` |
| Slice 2 | `phase1/slice2`: slice 2 as a spike, the door cut until K1 (O115, O117) | `docs/plans/next_steps/slice2.md` |
| 4 clean-up | `phase1/records-converter-cleanup`: delete step 4's converter (RL17, O115). Done: #137 (`e28b94e`): the six files, `migrate` and `migrate-branch`, their tests and fixtures, and the converter-only `slugify` are gone; `records.py` keeps `index` and `renumber` | `docs/plans/next_steps/records_converter_cleanup.md` |
| Lock 1.3.5 | `phase1/lock-135`: the lock to pymaxim 1.3.5 and O75's gates retired, OD-I1, OD-I3 and OD-I6 closed (O78). Done: #111 (`721df8c`) | `docs/plans/next_steps/2r_lock_135.md` |
| Sweep | `phase1/planning-sweep`: stale `place` names, `SpecId` restatements, the outlived checklist sections; after the third planning PR, beside anything | `docs/plans/next_steps/planning_sweep.md` |
| Budget | `phase1/imagine-budget`: the imagination budget as game data through a gate (O23); after planning_3 question 5, before 6.0b, 7 and `phase1/agents` | `docs/plans/next_steps/imagination_budget.md` |
| Chem v1 | `phase1/chemistry-v1`: chemistry v1, after Physics D2 is ruled (planning_3 question 1), before 6.1 (O125). Done: #159 (`6e48771`), rulings O190 | `docs/plans/next_steps/chemistry_v1.md` |
| Floor | `phase1/exact-catchup`: the cited validity floor in place of the cutoff (O197), on paper and reviewed; then `phase1/validity-floor`, its build (chemistry v2, `t_valid_k`, the bounds retired), after #164, before 6.1's code. Done: #164 (`7cdde39`), #169 (`1d776db`), the build #175 (gated at `291f337`) | `docs/plans/next_steps/validity_floor_build.md` |
| Load | the fuel catalogue's load time (known gap `fuel-catalogue-load-time-inside-the-file-budgets`): a verdict cache keyed by content digest, with the Store; a world's declared recipe set, with 6.0b's scene format; the per-corner work vectorised. Before game content ships (owner, 2026-12-17) | — |
| 5a SEM | `phase1/sem-5a`: the SEM stimulus contract's 5a half (O113, O118); after planning_3 question 3, before 5b's code and `phase1/agents` | `docs/plans/next_steps/sem_5a_half.md` |
| 5b code | `phase1/bodies`: step 5b's code, after the SEM 5a half, in four PRs (O201): data and loaders; world state and formats; needs and body physics; the wire. Merged: (1), #178 (`251819e`); (2), #191 (`2df838ae`). (3) is cut in two, stacked (O260): (3a) `phase1/bodies-physics`, the needs machinery; (3b) `phase1/bodies-heat`, the body heat laws. Open: the interim sphere deposit of `kindle` in `src/simcore/core/kindle.py` and `src/simcore/core/body/held.py`, and vocabulary v0's region-aimed `ignite` and `douse` kept for unlogged hosts in `src/simcore/core/intents.py` and `src/simcore/core/applier.py` (O221 R4), each a `TEMPORARY(phase1/torch-pilot)` marker 6.1b removes; the body types on the core's surface in `src/simcore/core/checkpoint.py` and `src/simcore/core/frames.py`, a `TEMPORARY(phase1/bodies)` marker PR (4) removes | `docs/plans/next_steps/5b_code.md` |
| Mass ledger | `phase1/mass-ledger`, unmerged: destroyed solid mass and heat go to an inert, world-level debris pool, and the air that fills a destroyed cell to its air fill (O249, O251), booked by `MaterialGrid.destroy`, digested and checkpointed; the known gaps `destroyed-solid-mass-leaves-the-books` and `destroying-a-cell-removes-its-heat` closed, their gates flipped, the heat case for destruction by fire added (O250) and a Hypothesis property over strikes and fires at 0.2, 0.1 and 0.05 m. Merged 5b's code in (O238) and took `sha256/raw-3`, whose member 4 carries the pool and the air fill; the replay session destroys cells and its golden is re-recorded on CI's Linux image (O152) | runs beside 5b's code (O236) and merges after it (O251) |
| 6.0b | `phase1/fuel-objects`: fuel objects, contact coupling and spec v1, in six stacked PRs (O265), beside 5b's PR (3) (O264) and after the mass ledger step (O226), the budget step and fire_solid's status pass (O208) and its amendment (O215–O220), each BLOCKER reviewer-set `fixed` or `deferred` or overruled by the owner (the brief's gate), beside the store and K1 | `docs/plans/next_steps/6_0b_fuel_objects.md` |
| Store | `phase1/content-store`: spec ids, references and provenance, after 5b's code, before step 7 (O137) | `docs/plans/next_steps/content_store.md` |
| K1 | `phase1/kinematics-k1`: cell regions slide, after 5b's code | `docs/plans/next_steps/k1_shift.md` |
| 6.1 | `phase1/solid`: the 1D solid, verified against FDS and graded, after 6.0b, chemistry v1, the Floor's build and the owner's world_model ruling (O203), beside S1 and 7 | `docs/plans/next_steps/6_1_solid.md` |
| S1 | sub-cell solids S1, beside 6.1 after 6.0b (O156 (6)); brief per planning_3 question 7 | — |
| 6.1b | `phase1/torch-pilot`: the torch's pilot, after 6.1 | `docs/plans/next_steps/6_1b_torch_pilot.md` |
| 7 | `phase1/protocol-2`: the host loop and protocol, after 5b's code, 6.0b, the store, the budget and the boundaries status pass (O202), leaving no BLOCKER unruled | `docs/plans/next_steps/7_protocol.md` |
| 8 | `phase1/tile`: the tile, the exit script and the playtest, after 6.1b and 7 | `docs/plans/next_steps/8_tile.md` |
| 9 | `phase1/save-v0`: save v0, after 8 | `docs/plans/next_steps/9_save_v0.md` |
| K2 | `phase1/kinematics-k2`: K2's design, then its code, after S1 | `docs/plans/next_steps/k2_poses.md` |
| CS-S6 | the design acceptance passes and rulings (O202–O208) and the inspector's overdue §9 promises (O82), each before the step its row names; the coordinator schedules them | `docs/plans/checklists.md`, "Design acceptance" |
| Lock | `phase1/openai-lock`: `openai` into `constraints/`, so `openai_compatible` builds (O229); before agent parts 6–7. Done: `phase1/openai-lock` (O256, O257; #192 45b3880a) | — |
| Agents | `phase1/agents-audit`: the agent line measured and cut, after the SEM 5a half and before 7 (O223); cut into twelve parts (O228, `docs/design/reviews/agents_audit/audit.md` §3): part 0 (the agent half's design) accepted (O245), #193; part 2 (the NPC worker, sealed and measured) on `phase1/agents-worker`, built in `simcore.host` per the contract (O253); part 1 (the stimulus contract's core half) on `phase1/agents-stimuli`, its held rows moved to 5b PR (4) (O270); part 4 (the log's SEM side: log v3, per-NPC lanes, O271–O273) on `phase1/agents-log`; parts 1–7 after O205's status pass (merged, #181) and its fold (`phase1/inference-fold`; O229), parts 6–7 after the openai lock above, parts 1 and 4 after 5b PR (2) (merged #191, 2df838ae), part 1 after 5b PR (3); parts 8–10 after 7, briefed when 7 merges; part 11 (restore) in Phase 4 | `docs/plans/next_steps/agent_line.md`; parts 0–7: `docs/plans/next_steps/agents_*.md` |

## Phase 2: Physics breadth (later; in parallel with Phase 3)

Each new field ships with a closed-form test and a cross-grid test, under the verification rule.

- **Sound:** a propagation field feeding Maxim's audio localization (`world_set_axis`).
- **Light and visibility:** what an agent can see, and the light the shaders draw.
- **Gas and radiation:** smoke, toxins and Fallout-style rads, as diffusion plus sources.
- **Convection:** an approximation so rooms heat realistically and fires don't have to sit on a material.
- **Structural support:** cells left unsupported fall as debris.
- **Load and moving bodies** (owner, 2026-11-22, D31, D32): objects bear load and fail under it, and intact objects
  move as physical bodies if that can be done honestly. Research first, in the Structure and motion entry of
  `docs/plans/long_term_features.md`. Imagined objects meet the support rule when placed (D33).
- **Scale:** move the hot loops to numba or C if profiling says so (never coarser far cells: world_model D21).
- **Close the known gap:** the coarsest rig's late-burn lag (`docs/known_gaps.md`). Its gate closes by deletion at 6.1b
  (TP6), so the 6.2 design restates the crate's bar.
- **Moved from Phase 1 by the fire fallback (2026-11-20; after VS5):** crate and rungs 6.2–6.4 (flame object,
  two bodies, crib).
- **Moved from Phase 1 by D26:** zones and vents, combustion per zone and its products, phase change other than
  fusion, and the CSG footprints. Pyrolysis, the fuel's regression, fusion and the lab (as the ladder's rigs) came
  back to Phase 1 with the fire ladder (`docs/design/fire_model.md` §10.1; `docs/design/fire_solid.md` §4.2–§4.3).
- **Plasma, slowly, aiming at plasma as a state of matter** (owner, 2026-11-19). The reason is what Maxim's NPCs can
  sense, learn and use from environmental effects:
  - an arc is a flash in the light field, a crackle in the sound field and ozone in the gas field;
  - its electromagnetic interference touches cyberware sensors.

  In order, each step a law in step 5a's list and a field in the registry:
  1. **Plasma effects:** plasma cutters, weapons and welders as very hot, bright sources. This step needs the light
     field.
  2. **Electric fields and arcs:** a potential field solved locally around active charges, conductivity per material,
     and breakdown as a band-gated binary outcome. The breakdown is evaluated on the reconstructed field at sharp
     features, never on a cell mean (D25), with stochastic channels drawn from the world's seeded RNG.
  3. **Ionised gas:** an ionisation fraction (Saha), conductivity and radiative cooling, coupled to gas and zones.
     This step needs both.

  Out of scope for good: first-principles plasma physics (magnetohydrodynamics, particle-in-cell). Its scales are
  about 10⁵ finer and 10⁸ faster than the grid, and no player could perceive it.

## Phase 3: Maxim upstream, in three tiers (later; in Maxim, through its own process)

These go to the Maxim repo, each through Maxim's own process:
- **an issue** for a discrete defect;
- **a plan** for engineering work, with a three-lens plan review and a code review per PR, but no pre-registration
  and no ledger row;
- **for an experiment only:** a four-lens design review, a pre-registration frozen before data, and a ledger row.

None is patched here. The drafts, their index and the split into issues and plans are in `docs/maxim_upstream/README.md`,
first read against Maxim `origin/main` `7084f561` (2026-11-16); tier A and the issues re-checked on `6fee7377` (2026-11-17), the agent rows on `f0b1cea4` (2026-11-19).

**Owner and status (owner, 2026-11-23, O76 and O77).** Every open row in this phase is owned by the upstream lane,
which reconciles them all at each Overdrive tag and each Maxim release; a row's own trigger, where it states one,
comes first. A row's status names the Maxim issue or PR, the release that holds the fix, and where the lock is, and
Maxim's issue is the one owner of anything more. Each status names the Maxim `origin/main` it was read at: `2fb497a1` by
the planning session after `v0.1.0`, `5bcc2cf0` by the upstream lane's first run (step 3).

**Owner decisions (2026-11-16):**
- **SEM refinement is a priority** of Overdrive's foundations work, which runs in parallel with Maxim. That includes
  types Maxim marks shape-frozen, as long as changes stay bio-faithful and go through Maxim's process. Under Maxim's
  CC3 text, a trailing defaulted field is additive, so no major version is proposed.
- **O6: tier A's core is an embeddable agent, one that a host drives.** The host calls it with world time and a
  frame. It returns intents, memory writes and thought requests as values, never calls a model itself (it returns
  requests, which the host's thinking lane runs; O6a), uses only declared tools, and keeps state only in a home the host names.
  - Overdrive builds no interim mode in which Maxim's agent runs its own loop beside the world.
  - **Phase 4's NPCs wait for tier A's named subset (O29),** plus OD-B1 to OD-B7 for Exp 64a.
- **After Maxim's answers (2026-11-17, `docs/design/reviews/maxim_response_1/`):** Maxim has no inner tool loop, so
  `think` is host-called and resumable and the host executes its model requests (O6a), through gateways
  (`inference_gateway.md` §2). The engineering seams are accepted on engineering grounds behind parity guards, and
  the stepped `think` lands **after Maxim's 1.4.0 cut** with the agent-loop decomposition slices (O15a), so Phase 4's
  real NPCs wait for that too. Maxim's design session will write a ranked candidates doc that re-checks every
  citation on a fresh `origin/main`; the rows below are proposals until it lands.

Both decisions are recorded in Overdrive. The Maxim-side record is proposed in
`docs/maxim_upstream/decisions_entry_DRAFT.md`.

**Ids** carry an `OD-` prefix, because Maxim already uses `A1`/`A2`, `B1`–`B4`, `T1`/`T2`, `E1`–`E3` and `S0`–`S6`.
"Was" gives the id in this roadmap at 35b9c3e, or the older number where that is what documents cite.
**Additive first, in 1.x:** under Maxim's own reading of CC3 (`AffordanceSchema`'s marker, `sem.py:113-116`),
appending a field with a default is non-breaking (precedents: `always_active` #403, `speech_param` #1261), and a
rename follows the alias-plus-deprecation precedent. Only `Modulator.execute`'s signature is a real break, and it can
be opt-in (from `boundaries.md` §9.3).

### Issues now

| Id | Item | Was |
|---|---|---|
| OD-I1 | `x or time.time()` turns a world time of 0.0 into the wall clock, at five sites: `attention/salience_map.py:227`, `salience/salience_network.py:222`, `models/language/cost_tracker.py:376`, `:469`, `:480` (in 1.3.4). **Moot at v1.3.5** (O141): the two salience sites (`salience_map.py:227`, `salience_network.py:222`) read `is not None`, so a world time of 0.0 is honoured; the three `CostTracker` sites (`record`, `get_totals`, `get_per_provider_totals`, at `cost_tracker.py:383`, `:489`, `:502` in 1.3.5) no longer take a caller time and use the wall clock by design (D-WC5, Maxim #1769), and Overdrive's `src/` calls no `CostTracker`. On 1.3.5 O75's gate failed on the `DeprecationWarning` its setup's `record(timestamp=…)` raised, not as an XPASS. **Done:** the lock moved to 1.3.5 (O78) and the gate came out in `phase1/lock-135` | A9; filed by Maxim as #1684 |
| OD-I2 | `embodiment/sem.py::ModulatorResult` has no CC3 declaration. Downgraded to a docstring nit: it is an in-process return value, never persisted or sent (Maxim's answer) | C7 (half), P6 |
| OD-I3 | The only pickle-capable load in `src`: `MemoryHub._restore_on_open` → `EmbeddingStore.load` → `np.load(allow_pickle=True)` on the global `~/.maxim/util/semantic_embeddings.npz`; dormant unless `enable_semantic`, and must land before `AgentHome` (OD-A12) makes it reachable from saves. **Fixed in v1.3.5** (#1773 closes #1685; its gate went `XPASS(strict)` on 1.3.5). **Done:** the lock moved to 1.3.5 (O78) and O75's gate came out in `phase1/lock-135` | OD-A13; filed by Maxim as #1685 |
| OD-I4 | `ARCHITECTURE.md:182` is stale: the DM runtime doesn't build NPCs through `AgentFactory` (`create_npc_agent` has no caller). **Done** (read 2026-11-24 at Maxim `origin/main` `2fb497a1`): #1771 (`a80d9c5a`) closes #1686. It fixes Maxim's documentation only, so nothing here waits on the lock | new (Maxim's answer); filed by Maxim as #1686 |
| OD-I5 | A security issue in cloud redaction, held by Maxim as a private advisory; details in private notes, not here. **Fixed in v1.3.4** (its release notes, Security). **Done:** the lock moved to 1.3.4 (O78) in #73 | new (TBR-11) |
| OD-I6 | pymaxim pins `rich>=13.0.0,<14.0` (`pyproject.toml` on Maxim `origin/main` 10888fec), and every embedder inherits it: Overdrive's import contracts can't use import-linter 2.7+ (which needs `rich>=14.2`) and stay on 2.6 / grimp 3.13 (step 3a, 2026-11-19). Ask: lift or widen the cap, or say why it's needed. Searched Maxim's `docs/plans/` for `rich`: nothing found. **Fixed in v1.3.5** (#1773 closes #1768; its gate went `XPASS(strict)` on 1.3.5). **Done:** the lock moved to 1.3.5 (O78) and O75's gate came out in `phase1/lock-135` | new (step 3a) |
| OD-I7 | `ModulatorSpec.apply_damage` (`embodiment/spec.py:1034-1036` at `043eab8f`) returns 1.0 and applies nothing on a modulator with no sub-sensors, with no log or error: a flat body's burn changes nothing (`sem_stimuli.md` delta 1, Bio-faithful SF-2). **Fixed in v1.3.4** (read 2026-11-24 at Maxim `origin/main` `2fb497a1`): PR #1725 (`4b9641d9`) closes #1719. **Done:** the lock moved to 1.3.4 (O78) in #73; `spec.py` there raises `DamageRefused` on a modulator with no sub-sensors (read in the installed 1.3.4). `sem_stimuli.md` §3.3 still describes the silent 1.0; Phase 4's first-body build reads it against `DamageRefused` (review A3, delta N2) | new; sent to Maxim's session for 1.3.4 triage, 2026-11-21 |
| OD-I8 | `Embodiment.evaluate_failures` takes drive drift from `time.time()` (`embodiment/body.py`, about `:293` at `043eab8f`); a question to route to #1361's plans, not a fix. **Status** (read 2026-11-24 at Maxim `origin/main` `5bcc2cf0`): the A-pre plan (`world_clock_a_pre.md`, #1787, merged) places it in #1361 S4 (open); in no release | new; sent with OD-I7, 2026-11-21 |
| OD-I9 | **Pushback** against `plans/archive/llm_path_fast_failover.md:43` and `:769` (cloud retries by design) and `docs/architecture/llm_routing.md`'s empty-content legacy path, which breaks Maxim's own rule at `:771` ("Backend failures raise typed exceptions, not return empty content"): the cloud backends turn almost every failure into `LLMResponse(content="")` (`anthropic_backend.py:377`, `:384-409`; `openai_backend.py:358-360`, `:505` at `043eab8f`), retry inside the call (`max_retries`, `capacity_max_retries`, 4 hard-coded gateway retries at `openai_backend.py:391`, and the SDK clients' own, `:450`), and drop cache-write tokens from `LLMResponse` (`anthropic_backend.py:416-422`). Ask: typed `BackendError`s, configurable retry budgets with defaults unchanged, complete usage counts, so a host gets one call, one outcome and can tell load from failure (`inference_placement.md` §1.3, §2.7, §9). Not in O29's subset | new (2026-11-21) |
| OD-I10 | **Question** to Maxim's 2026-09-28 decision that "the proxy wins for operator paths" (`DECISIONS.md:1150-1192`, `utils/http.py:830`): Overdrive's gateways set `NO_PROXY=*`, which stops httpx's environment lookup from mounting any proxy and urllib's from consulting macOS System Settings (verified with httpx 0.28.1; `inference_gateway.md` §2). Ask: keep that honoured on the backends' path, since it rests on httpx's private `get_environment_proxies` (`DECISIONS.md:1188`), and expose `HTTPEndpoint.strict_address_check` (`utils/http.py:228`, `:875-881`) to backend callers. Not in O29's subset. **Answered in 1.3.5** (read 2026-12-19 at v1.3.5 `36b4fd95`; `inference_placement.md` F9): D16 (#1782, fixed by #1822) honours `NO_PROXY`, and `strict_address_check` (now "never route through an env proxy") is set per provider on `openai_compatible` and `maxim_peer`, not on `anthropic`. Left: confirm and pin it at the agent line's part 7 | new (2026-11-21) |
| OD-I11 | A blocked `base_url` can fail open to the cloud, because the refusal is keyed on the provider's **name**, not its **type**. `_OpenAIBackend._get_base_url` (`models/language/openai_backend.py:231-243` at `b98954f7`) warns "Blocked base_url … (SSRF protection)" and returns `None`. `_ensure_client` (`:273-275`) refuses only when `self._provider_key` is `openai_compatible` or `openai_compat`, while the router dispatches on the provider's type (`router.py:467-474`). So a provider of type `openai` (or `openai_compatible` under any other key) with a blocked URL builds a client with no base URL, and the OpenAI SDK takes `OPENAI_BASE_URL` or its default, api.openai.com. Run on pymaxim 1.3.4, 2026-11-22: a provider keyed `local`, type `openai`, pointing at a loopback llama-server, sent its prompt to api.openai.com, refused 401 (lesson 36). Searched Maxim's issues ("SSRF base_url fallback", "Blocked base_url"; again 2026-11-24, "SSRF", "base_url"): nothing found. **Filed** 2026-11-24 as a draft private security advisory, GHSA-rjg9-f5r9-7x7p, per Maxim's `SECURITY.md` (UP1); its details were public in this row before it (UP5). Still live at `5bcc2cf0` (`openai_backend.py:273`); in no release. **Read at the locked v1.3.5** (2026-12-21, O256): `_ensure_client` refuses a blocked configured `base_url` before the SDK's default, keyed on the URL, not the provider's name (`openai_backend.py:307-315`); whether that closes the advisory is the upstream lane's to confirm, at its next run. The fix is to refuse on the type, so a local-first game's NPC prompt can't leave the machine on one misconfiguration | new (2026-11-22) |
| OD-I12 | **Question** to the deferred `plans/deferred/vllm_self_hosted_servers.md`, which calls `chat_template_kwargs` a "vLLM-only payload field" justified only by a dedicated backend (`:62`) and treats thinking as a parsing problem: `--reasoning-parser` keeps `<think>` text out of `content` (`:155-156`), but nothing bounds the tokens it spends. llama-server takes the same field. Run on pymaxim 1.3.4, 2026-11-22: `_OpenAIBackend` against llama-server (`--jinja`, build 10621) serving Qwen3.5 4B returned empty content, 512 of 512 tokens, `stop_reason` `length`: the template's thinking went to `reasoning_content` and spent the whole budget. Nothing in the backend can switch it off (`enable_thinking`, or Ollama's `think`). Does a reasoning model on a self-hosted lane need a per-provider thinking switch, and does this meet the plan's revive trigger? Searched issues ("thinking reasoning local qwen"): nothing found | new (2026-11-22) |
| OD-I13 | **Ask:** seeds and samplers on Maxim's backends. `backend_protocol.py::complete_with_usage` (at `origin/main` 16aaf664) takes `temperature`, `stop` and `thinking`, with no seed, top-p, top-k, `min_p`, `repeat_penalty` or response format, which IP §1.3 F6 records and the generation harness needs to run through the gateway (`generation_harness.md` §4). Searched `docs/plans` for "seed" with backend and sampling terms: archived plans only, nothing live. Until it lands, the harness keeps its own marked client. **Corrected** (read 2026-11-24 at Maxim `origin/main` `5bcc2cf0`): Maxim already has the samplers per config (`LLMConfig`'s `top_p`, `top_k`, `repeat_penalty` and `seed`, `models/language/config.py:733-738`), per call on the llama backend only (the seed at load), and records `seed_honoured` per call (`router.py:1245`); an earlier search missed them because it skipped `src/`. The gaps are per-call values on the protocol, the OpenAI-compatible backend, and whether a recorded `seed_honoured` meets a seeded run's need. **Filed** 2026-11-24 as a comment on #1305 (open), then corrected (UP1, UP3); no issue of its own; in no release | new (2026-11-22) |
| OD-I14 | Evidence for Maxim's open bug D86 (acquisition unreachable in production; wiring held for the Slice-1 merge window): the handler runs only on the credit path (`if self._tool_pain_bridge is not None and not suppress_nac`), so with no bridge, in interactive mode or on a speculative call a `pick_up` holds nothing; a booking exception also skips it; and a drop leaves `read_*` tools registered. Findings one and three were run in this branch's review at Maxim `2247994bd` (`design/reviews/affordance_lifecycle/round1_executor.md`), the second read. Text in [affordance_lifecycle_DRAFT.md](maxim_upstream/affordance_lifecycle_DRAFT.md) §6. For an Overdrive NPC, NAc rules out only the missing bridge; interactive mode and speculative calls remain, though no acquirable tool runs under either today. Status: filed as Maxim #1969 (2026-12-12, owner's go), a bug issue naming D86, since D86 has no issue | new (OD-C19's review) |
| OD-I15 | Imagined-link tagging matches by substring, so it discounts world-real links (content identity BF5). `NAc.tag_imagined_links` (`decisions/nac.py:2122`, the match at `:2144–2146` at `2f6aeb16d`) tags every causal link whose signature contains an imagined ref anywhere, where its docstring means a name and its extensions (`crystal_dragon` in `crystal_dragon_bite`); `sim_teardown.py:770–773` then halves the tagged links on each teardown that has an imagination trigger. Run, not read (B44): imagining `imagined/cat` halved `tool:use:scatter_seed` as well as `cat_food_eat` (0.5 to 0.25) and left `dog_pet` alone (`docs/design/reviews/agents_audit/audit.md` §4). **New evidence, a question to a deferred plan:** Maxim's `docs/plans/deferred/substrate_learns_from_experience.md` Phase 2 (`:152–163`) already calls the matcher fragile and replaces it with a write-time `imagined` flag, recording that it mostly misses; the false match (a world-real link discounted) is evidence for that plan's revive trigger (`:5`), not a new defect. **Known to Maxim, a question only:** the compounding across teardowns, which `sim_teardown.py:752–756` names and sends to a follow-up in `docs/plans/archive/console_handle_campaign_injection.md:62–72` that no live plan or issue carries, while `experience_clock_decay.md:250` (#1361) keeps the halving as "a provenance penalty" (searched `tag_imagined`, `imagined link`, `imagined_links` in `src/`, `docs/` and `DECISIONS.md`). Whether an embedded NPC reaches the teardown waits on the entry point's roster (OD-A11). Not filed; filing is the owner's go. Trigger here: before the agent line lets an NPC imagine | new (agents audit) |

### Tier A: an agent a host drives (Phase 4 waits on a named subset)

**The subset Phase 4's first NPC needs (O29):** OD-A1 (only #1361 S3a, S3b and S4), OD-A2 to OD-A11, OD-A12's
host-driven ConceptExtractor thread, OD-A14 to OD-A18, and OD-A20 (needed, declined: Phase 4's replay exit carries a
known divergence, `npcs_and_sem.md` §12.2), with the issues OD-I1 and OD-I3. Each is needed for host stepping, world
time only, bit-identical replay, one intent door or the single-player worker boundary, through OD-WC1, OD-EA4,
OD-EA5, OD-EA7 (Maxim's `1263.thread-guard`, configured), OD-EA10 to OD-EA12 and OD-EA14 to OD-EA16, or by O30
(OD-A16). **OD-A18's invocation pid depends on an unbuilt Maxim stage:** `PhysicalEventId` and the per-agent
`EventSequencer` come from Maxim's autonomic plan, post-fence resume stage (G17), not in `src` at 95af47d2 (nor at
c28b2681). Until it lands, real Maxim sends a null `invocation` and only the double's checked pids fill it (`boundaries.md` §6.2,
agent line part 0) (`checklists.md` step 5b). **OD-EA12 is ours** (Maxim's owner, 2026-11-19: #1361 does not widen G2b, which checks one trace against
its anchor at two poll rates): an Overdrive-side test against S3b, written in this phase once S3b ships and run
again on Phase 4's first real NPC. Exp 64a also
needs OD-B1 to OD-B7. Not blocking: #1361 S5 and S6, and OD-A21. OD-A12's store routing waits for two agents in one
process. So the subset is most of tier A, and its long pole, OD-A15, stays.

**Open questions from Maxim's A-pre plan (UP4, UP6; 2026-11-24).** The owner rules (a) to (c); trigger: Maxim's answer
on #1787, or Phase 4's start, whichever is first.
- (a) The plan lands OD-A4's stamp half with OD-A12, behind a clock-domain marker, while this subset leaves out OD-A12's
  store routing. Asked on #1787; answered (issuecomment-7140363527): the marker has no technical tie to the routing,
  each subset still moves its whole reader set, and the placement is our owner's call.
- (b) OD-WC1 digests ids, which are OD-A7's, after the 1.4.0 cut, so no plan passes it before then.
- (c) With the port the host's or none, Phase 4's first NPC has no coarse time readout: OD-B9 is tier B.
- (d) SCN registration and the persisted EC `temporal_hash` (`similarity/signature.py`, `datetime.fromtimestamp`) bin
  on host-local time. Asked on #1787; answered: OD-A20's decline covers SCN registration, so our "didn't name" was
  wrong for it; `temporal_hash`'s calendar is unchosen, a gap Maxim's plan now records, and re-binning it needs a
  migration or a `hash_scheme` stamp. `npcs_and_sem.md` §3.3 and §12.2 and `realtime_lanes_coop.md` row 10 are
  read against this answer in those documents' next session.
- (e) A save that holds an agent home records its stamps' clock domain and refuses a mismatch (lesson 42): an open item
  for Phase 4's save design.
- (f) Hippocampus `context_index` and NAc `outcome_index` are serialised from a set, so a saved home isn't
  byte-stable across processes (Maxim's world-clock session, 2026-11-24; a writer fix is coming). A Phase 4 save or
  replay test that compares homes byte for byte waits on it; trigger: the fix's release.

**Timing, from Maxim (2026-11-19, `reviews/maxim_response_1/response_4.md`; a planning range, not a commitment):**
1.4.0 earliest February 2027, planned March to May 2027, after 1.3.4 to 1.3.6 and 1.4.0's release gates (#1305's
owned RNG; cand. A2's per-agent key is a new gate item after the cut, Maxim's owner, 2026-11-19). The stepped `think` (cand. B1) comes after 1.4.0, in the 1.5 hybrid line's `src`
phase, with no range yet, so Phase 4's first real NPC is after mid-2027 at the earliest. **Update (2026-12-19, Maxim `release_1_3_7.md`, its owner's cadence of 2026-12-10):** 1.3.7 mid-January, 1.3.8 mid-February, 1.3.9 mid-March, 1.4.0 April 2027; B1 stays after the 1.4.0 cut, undated (`overdrive_refactor_candidates.md` §Order item 5). Maxim accepted the world-seam
front gate (the case for a host-driven runtime mode) and reviewed `embeddable_agent_DRAFT.md` v3 (SOUND WITH
CONDITIONS, `docs/design/reviews/agent_draft_v3/maxim_review.md`); v4 folds it (O38–O40), v5 folds its delta
review of v4 (SOUND WITH CONDITIONS, `maxim_delta_review.md` beside it), v6 its review of v5 (SOUND WITH
CONDITIONS, `maxim_review_v5.md`: the pid's owners and dependency, the settle invariant, O43), and v7 its review of
v6 (SOUND, `maxim_review_v6.md`: a log segment per restore, O45; a refusal's pid in no GL3.B2 row).

**A mutual wait (found 2026-12-19, read at Maxim `2f6aeb16`; ruled below, not posted).** The draft says "No Maxim `src/` lands for the contract until you accept it", while Maxim's `overdrive_refactor_candidates.md` §Order item 3 says A4 is "built once Overdrive's embeddable-agent plan passes review". That line dates from 2026-11-19 (`33c95e91`), the day of v6's SOUND verdict, and is unchanged since; no embeddable-agent plan is in Maxim's `docs/plans/`. Proposed: Maxim's owner rules either that v6's SOUND (folded as v7) is the passed review, and the line is updated to say so, or that the plan must enter `docs/plans/` as a sub-plan with Maxim's three-lens review (`CONTRIBUTING.md`), naming who moves it. The message: [embeddable_agent_acceptance_DRAFT.md](maxim_upstream/embeddable_agent_acceptance_DRAFT.md). **Ruled (b)** (owner, 2026-12-19, O227): the plan enters Maxim's `docs/plans/` with its three-lens review, carried by a Maxim session that folds it into Maxim's 1.4.0 roadmap; the note is its evidence and is not posted. Trigger: the upstream lane's next run (a tag or a Maxim release, O77) checks that the plan is in Maxim's `docs/plans/` and that candidates §Order item 3 says so; if not, it tells the owner the wait is back.

**Maxim `src/` before 1.4.0 (Maxim's plan review, under its M89):** the draft's build steps 1–4 may land before the
cut, on two conditions: cand. A4's entry point exposes no `think`, `Pending` or continuation before the cut, and the
draft's basis and staleness stay out of B2. A2's per-agent key before the cut would be a new gate item, Maxim's owner
call; its owner put it after the cut (2026-11-19).

Drafts:
- `world_clock_release_DRAFT.md`: two plans. **A-pre** goes on its own clock, touching no fenced file. **A-post**
  lands with Maxim's 1.3.6, Session A. Brought in line with this table by step 3 (2026-11-24). Maxim's 1.3.5
  world-clock session (D9 in `release_1_3_5.md`) wrote the A-pre plan, `world_clock_a_pre.md`, merged as #1787 (`5bcc2cf0`),
  reading this table and `maxim_response_2` with the draft as background. It reports back the OD-A ids it
  takes and moves, below, to the upstream lane (O77).
- `default_network_stepped_DRAFT.md`.
- `embeddable_agent_DRAFT.md`.
- `propose_settle_amendment_DRAFT.md`, an amendment to Maxim's `tool_failure_credit.md`.

| Id | Item | Plan | Was |
|---|---|---|---|
| OD-A1 | #1361's S3–S6: a dependency, not duplicated. S3–S6 were planned for 1.3.6, which shipped on 2026-12-17 without them: at Maxim `2f6aeb16` `experience_clock_decay.md` is still PROPOSED with no `src/`, `advance_experience` is absent from `src/`, #1361 is open, and `release_1_3_7.md` doesn't schedule them (rechecked 2026-12-19). S2 coordinates with Session V; S0 and S1 shipped. | — | A1 |
| OD-A2 | `AgentTime`, split in two (with a **static** AST ban on `time.*` and `datetime.now` in Maxim's step-path set and a long-horizon scripted run, since dynamic plants miss consolidation, sleep and decay paths; BD-14.2): a **machinery clock** (epoch seconds as today, microseconds; decay, cadences and stamps) and a **perceived-time port**, the only time a prompt may contain. For robots the machinery clock is Maxim's `ExperienceClockDriver` (cand. A3), and the static ban extends M72 rather than adding a second lint. Keyed RNG substreams and `IdSource`. The voice rate cap's 60 s window counts wall seconds (`agents/autonomy.py:935-951` at 1.3.6; `npcs_and_sem.md` §12.2): it moves to the machinery clock too. Host defaults read at call time, so `_StepClock` still works. Tests: a planted wall-clock read under an advancing fake clock, and a **planted-render test** (a sentinel in the machinery clock, TZ pinned, checked in raw, clock and date forms; an origin offset end to end; offset and scale only at render level on a frozen store, since a scaled clock legitimately changes decay). **Status** (read 2026-11-24 at Maxim `origin/main` `5bcc2cf0`): taken by the A-pre plan (`world_clock_a_pre.md`, #1787, merged); in no release. Placements: `world_clock_release_DRAFT.md` §3.7 | A-pre | A2 |
| OD-A3 | Prompt and observation time only through the perceived-time port, or omitted, with a lint banning `datetime.now`, `strftime` and `localtime` in prompt-reaching modules. Covers, for example, `prompt_builder`'s datetime and identity sections (`build_datetime_section`, `build_identity_section`; `datetime.now()` at about `:1202` and in `_build_engage_prompt`, about `:2389`), `context_pool`'s `[HH:MM:SS]` stamps (`:468`, `:493`), two tool results that hand the model a raw epoch (`tools/introspection.py::_format_episodic_memory`, `SceneSummaryTool.execute`) and the SCN-derived renders; the plan's census is authoritative. `llm_fallback`'s canned answers went with #1689. **Status** (read 2026-11-24 at Maxim `origin/main` `5bcc2cf0`): taken by the A-pre plan (`world_clock_a_pre.md`, #1787, merged); in no release | A-pre | A6 |
| OD-A4 | Live-path stamps outside the fence, passed explicitly with defaults kept; `SensorReading` stamping; a tool's duration supplied by the host in world time, wired to `_observe_energy_cost` (`runtime/tool_dispatch.py:698`, NEGATIVE NAc valence above 2.0 s), which never runs today: `record_outcome`'s one caller (`:883`) passes no `elapsed_s`, so `execute_and_learn`'s wall `exec_elapsed` reaches only a log (Maxim #1788; corrected 2026-11-24, our row said the wall read drove valence). Maxim's #1769 (open), `CostTracker`'s month on the wall clock, is routed by Maxim to the world-clock plan. **Status** (read 2026-11-24 at Maxim `origin/main` `5bcc2cf0`): moved to A-post by the A-pre plan (`world_clock_a_pre.md`, #1787, merged); #1769 (open); in no release. Placements: the draft's §3.7 | A-post | A5 (part) |
| OD-A5 | The hippocampus's 30 s wall window, attention and salience stamps, and `TemporalSignature`'s phase source. **Status** (read 2026-11-24 at Maxim `origin/main` `5bcc2cf0`): the window is taken by the A-pre plan (`world_clock_a_pre.md`, #1787, merged); in no release; open question (d) below. Placements: the draft's §3.7 | A-pre (window), A-post (the rest) | A5 (part), A7 (source half) |
| OD-A6 | Reaction and pain dispatch gates on the injected clock under embedding. Motor and IO limits stay on the wall. Lands after #1200. **Status** (read 2026-11-24 at Maxim `origin/main` `5bcc2cf0`): planned by the A-pre plan (`world_clock_a_pre.md`, #1787, merged) for 1.3.6, after #1200 (open); in no release | A-pre | A8 |
| OD-A7 | Randomness and ids outside the fence: keyed substreams by Maxim's `utils/seeding.py::make_agent_rng(base_seed, agent_id)` with a stream argument, derived as `npcs_and_sem.md` §3.4 says (O40); a new release-gate item after the 1.4.0 cut, not a widened `1305.owned-rng` (Maxim's owner, 2026-11-19); `semantic.py:205`'s `or 42` made an explicit seed; `seed_all` never called on the embedded path; `time.time_ns()` event ids (`decisions/nac.py:1163`). **Status** (read 2026-11-24 at Maxim `origin/main` `5bcc2cf0`): #1305 (`1305.owned-rng`, milestone 1.3.5) is open and keeps the global-RNG half; in no release | after the 1.4.0 cut | A5 (part) |
| OD-A8 | Fenced ids and stamps (`agent_loop`, `orchestrator`, `tool_dispatch`), NAc stamps and anchors, and `FailureMode.last_fired` (with S4) | A-post | A5 (rest), C8 (half) |
| OD-A9 | `DefaultNetwork.step(now)`, with the thread a caller of it, coordinated with #1263's remainder; salience and gaze move with it, since the Default Network feeds them (the A-pre plan, #1787) | A-post | A3 |
| OD-A10 | The embedded entry point on `AgentFactory`, every collaborator required; the DM runtime builds NPCs through it | embeddable | A10 |
| OD-A11 | A closed tool roster for embedded agents, sealed with the advisor's patterns, refused at construction, with no workspace manifest. Engineering, on its own clock; making capability rosters the robot default stays experiment-gated | embeddable | new (TB2-B1) |
| OD-A12 | `AgentHome`: one per-agent object over `AgentFactory`'s `persistence_dir`, routing the ten still-global store families; the ConceptExtractor thread made host-driven, which belongs to cand. A4's closure through `build_memory_hub(start_background_workers=False)` (`runtime/bio_stack.py:489`, `:654`), not A1. No Maxim plan has taken it (read 2026-11-24 at Maxim `origin/main` `5bcc2cf0`); #984 (open, milestone 1.3.5) is its related issue. The A-pre plan (`world_clock_a_pre.md`, #1787, merged) lands OD-A4's stamp half with it (open question (a) below) | embeddable | new (TB2-B2) |
| OD-A13 | *Moved to OD-I3*, an issue now | — | new (TB2-B2) |
| OD-A14 | The request/reply cut: the request as a value (rendered text, sampling, the caller's declared function name, never a hardware-resolved tier: a new field, since no call site declares one today (`submit_function` and `get_backend_for_function` have no callers, `_complete_text` takes no function), so B1 tags each call site it lists; deadline field, `tools is None`), produced at `LLMRouter._complete_text` without building an `LLMRouter` in the embedded agent, with the host supplying the function's envelope (`total_budget`, `response_reserve`, a pure `token_counter`, `thinking`) to the `PromptBudgeter` (`inference_placement.md` §2.1), and asking B1 to render stable text in `system` and volatile text in `user` so prompt caches hit (Maxim's `docs/lessons/sim-n-ctx-config-drift.md`); the reply with reserved `cancelled(prefix)` and `truncated` variants that bypass the parse-failure template, and speech as a field emitted first. Not an `LLMBackend` capability | embeddable | new (DR-B2, Arch B3); was "streaming and cancellation on `LLMBackend`" |
| OD-A15 | The stepped `think` on §A.1b's seam, one design for the submit path (OD-A14, OD-H6 and the cancelled-reply bypass land as parts of it): a continuation split into a host-owned header and an agent-owned body, with `basis_seq` (the agent's afferent-scheduler high-water seq, `thalamic_relay.md::preempted_since`; the host holds a copy, never computes it; LLM-proposal staleness waits on GL3.B7) and staleness per hybrid §A.1b.5 (O38); writes only as returned values, retrieval strengthening included; multi-call PFC cycles, `next_actions`; the robot path drives the same `think` (robot parity: OD-EA14); isolation between agents in one process. Lands after the 1.4.0 cut with the agent-loop decomposition slices | embeddable | A4 |
| OD-A16 | Credit for effects measured later: receipts, the cerebellum observing at settle, exactly-once credit, `stale`, `call_error` and `wrong_target` kinds, a per-modulator valence default. Evidence from step 3b(b): `ModulatorResult` has no kind, so a SEM refusal's `error_kind` is `None`; the pain detector books it as an external failure (`executor.py:789`) and the replan path prompts "Failure type: None" (`loop_state.py:248`) (`docs/lessons_maxim_in_games.md` §31). From step 5a's PR 4a: pymaxim 1.3.3's cerebellum learns from the read-back after `execute` (`tool_bridge.py:885`), and the LLM reads it (`:908`), so through a stepped world's port a douse's forward model learned the heating a physics tick on its call delivered (§37). Evidence from the torch pilot (lesson 38; `docs/design/torch_pilot.md` §12): a held act's effect lands after the call retires, and Maxim's `tool_failure_credit.md:80` removes the pending window that `docs/maxim_upstream/propose_settle_amendment_DRAFT.md`'s "Slow effects" paragraph relies on, so that paragraph is revised before the draft goes upstream; 6.1b records the two delays. Rides on OD-A18 | amendment | C1, C2, P2, P3, P7 |
| OD-A17 | The embedded-path leak closure: prefetch off and the working directory at the agent home; the short-question shortcut is deleted in Maxim for everyone, matcher and fallback (#1689, PR #1694; after #1691 a fallback reply books no NAc credit, but `generate_llm_fallback` still echoes `triggering_input`); no `force=True` logging; paths under the agent home; a static import ban on `utils/audit.py` with `lint_dead_imports`' resolver (blind spot: `importlib` strings), naming `maxim.embodied_runtime`, the internet tools, `build_tool_registry`'s module and `runtime.prefetch`, plus the advisor's three closure tests; no env reads (A4 waits for A1, no `MAXIM_DATA_HOME` exception); no reply reaches the parse-failure template (it echoes the input; its bypass lands with cand. B1, as OD-A15's cancelled-reply bypass); no model backend in the embedded agent, so the model calls outside `think` (`AdaptivePlanner`, the `ToolPainBridge` reflection, `FearAgent`) fail closed | embeddable | new (Maxim's second answer; TBR-3, TBR-7) |
| OD-A18 | Split `execute_and_learn` into dispatch and settle, folding in the parallel and agent-fallback side doors; generate vs apply for memory writes (cand. A6: applied at settle, published through the agent bus; O39), D53 `outcome_valence` and OD-A16's keys; settle feeds NAc's existing traces; memory writes carry provenance by source actor; each dispatched intent carries its invocation pid, and the host stamps it on every receipt and frame event the intent causes (the embedded efference copy, GL3.B2's join). B2 owns the call site (its dispatch is the `Executor._run_started` equivalent, drawing from the agent's own `EventSequencer` inside the worker and putting the pid on the intent value), the sequencer owns the mint, GL3.B2 the contract; the host's side of the pid is `agent_channel.md` §9's. The pid waits on G17 (above). The settle invariant (OD-EA16): each minted pid comes back in exactly one terminal receipt, executed or a typed refusal; a receipt of an intent sent with a pid carries it; refusal receipts count as the pid's outcome, not a physical event, and a refusal's pid never appears in a GL3.B2 row (Maxim's review of v6); the host's refusals, deferrals past a budget and drops all end in one; when a worker dies, the host settles each of its unlogged intents as an `agent_down` receipt (O44; `sem_stimuli.md` §6.2). `session_id`, log segments and the host-minted seq are `boundaries.md` §6.2–§6.3's (O43, O45, O243; Maxim's Q1 alternative, so nothing is asked of its resume stage); GL3.B2's gate holds unchanged (Maxim's Q2 answer); robots settle right after dispatch (OD-EA15); `environment.step` (`tool_dispatch.py:1574`): our position is Maxim's suggestion, that the embedded roster passes no environment and the follow-up arrives in receipts (B2's call). After #1361 S3a and S3b and cand. A3 A-post, behind a bit-identical state-digest parity guard | embeddable | C1 (generate vs apply) |
| OD-A19 | *Withdrawn 2026-11-17:* it duplicated Maxim's own `docs/plans/experience_clock_decay.md` (#1361 S3a), which we already track as OD-A1; the temporal-anchor fallback's age and expiry move in #1361 S3b, and its similarity's host-calendar read (`nac.py:3629`) is OD-A20. Was: Step-size-invariant decay: NAc's eligibility traces decay ×0.9 per loop tick today (`decisions/nac.py:3707`, from `_loop_bio_tick_maintenance`, `runtime/agent_loop.py:800-840`, with five sibling decays), so credit depends on the tick rate; decay as `exp(−Δt/τ)` on the machinery clock, with an exit test crediting one delayed receipt equally at two rate divisors (OD-EA12). Argues against the per-tick decay contract; corrects Overdrive's earlier claim that the traces decay on the wall clock (`correction_1.md`) | A-post | new (npcs_v3 BF3-1) |
| OD-A20 | *Declined by Maxim's owner 2026-11-19 (noted, not adopted):* event similarity stays on the host calendar, and events and anchors age on the experience clock; kept as a known divergence, recorded from Maxim's code and our arithmetic, not from a run; two strict red gates will carry the evidence once the agent PR lands them (`npcs_and_sem.md` §12.2, `checklists.md`). Maxim's delta review widened it, correcting our v4 text, which said the calendar moves only how credit is shared: (a) it can drop an anchor below the 0.01 threshold (`0.3 × similarity × activation`), so a receipt whose only node drops books nothing; (b) anchors set at different host times split differently; (c) `TemporalSignature.from_timestamp` uses local time, so the replay machine's timezone and DST move credit, a cross-machine effect. No pinned `TZ` in production. Our v3 lean put the read on the machinery side; that was wrong, since SCN features reach the model through `temporal_patterns` and `[TEMPORAL]`. Was: Anchor similarity off the host calendar for embedders: after #1361 S3b, `TemporalSignature.now()` (`nac.py:3629`) still scores anchor similarity on host time of day ("host calendar by design", #1361 §(c), §(g)), so a replay at another hour credits differently and an NPC's learning depends on the player's clock. Read it from the perceived-time port. Maxim said it will raise this as a question on #1361 (`response_3.md`); #1361's plan still reads "host calendar by design" in §(g). Our evidence is in `erratum_1.md` | A-post | #1361 question |
| OD-A21 | τ_elig from the striatal window, an argument against #1361's decided Q1 (2026-10-17: "taus in world-seconds, anchored on Exp 30's fixture regime; tune the turn quantum, never per-runtime taus"; 4.75 s at any rate after S3a): NAc's dopamine eligibility window is about 0.3–2 s (Yagishita et al. 2014); longer delays belong to the anchor path, which is why OD-A20 matters. An owner decision with its own experiment in Maxim, not a doc edit; S3a records the rationale first | A-post | #1361 Q1 |
| OD-A22 | How a publish between cognition passes is keyed (`sem_stimuli.md` M4, which absorbs M16): a host's `evaluate_failures()` between passes, on the injected clock, joined to the situation it occurred in, not the last cluster stash. A question to `autonomic_layer.md` §3.1.4's out-of-band producer (G9; `CauseRef.cause_pid`, `drain_outcomes()`) and #1176 for the in-pass half; GL3.B0's census is evidence. **Future bar:** T16c (`xfail(strict=True)`), triggered when G9's producer lands; its world-side test, T16b, passes now | embeddable | M4 (2026-11-21) |
| OD-A23 | A question to cand. B1's cancel clause ("ride on `utils/cancellation` plus `LLMRouter._complete_text_abandonable`"): does the abandonable path free the transport, or only the caller? Not a backend capability (OD-A14). Overdrive bounds a call by killing its placement's gateway meanwhile (`inference_placement.md` §2.5). Not in O29's subset. **Partly answered in 1.3.5** (#1902; `inference_placement.md` F5): a bound cancel cuts a read on Maxim's own clients (`maxim_peer`, any scheme), not on `openai_compatible`'s SDK client over `https://`, nor on `anthropic`'s own client; `openai_compatible` then returns empty content, not a typed error (OD-I9). Left: the two uncut transports | embeddable | new (2026-11-21) |
| OD-A24 | **Pushback** against `docs/agents/llm-routing.md`'s invariant that placement "rides on `LLMRouter`'s existing `provider_priority`/`_try_provider` failover — NOT a new resolver" (from `plans/archive/lane_capability_placement_split.md`): an embedder that owns deadlines, slots, consent and spend resolves placement outside `LLMRouter` and calls one backend per dispatch, so the multi-call hazard can't arise. Evidence: `inference_placement.md` §1.2, §2.5 (O46, O52). Not in O29's subset | embeddable | new (2026-11-21) |
| OD-A25 | **Question** to cand. B1, whose reply type plans "the token iterator … later" (`overdrive_refactor_candidates.md:268-270`): when, and at which layer? Every backend collects a stream and returns one `LLMResponse` today (`anthropic_backend.py:473-480`, `openai_backend.py:547-559`, `maxim_peer_backend.py:987` at `043eab8f`). A chunk sink on `complete_with_usage` would lift O50 (no first-token streaming for NPC speech; `inference_placement.md` §6.3). When it lands, chunks after a cancel need a rule (Concurrency N2, `reviews/inference_placement/check_other_lenses.md`) | embeddable | new (2026-11-21) |

### Tier B: the 1.4 line (NPCs that remember, and a coarse sense of time, earned by experiment)

Each mechanism enters Maxim as `[engineering]`, and earns `[behavioral]` only through a pre-registered experiment run
as a Maxim cradle, with BF2's `tabular_q` and `random` floors. Draft for the time items: `time_sense_DRAFT.md`.
OD-B1 to OD-B7 are also Exp 64's prerequisites.

| Id | Item | Was |
|---|---|---|
| OD-B1 | NPC replies recall memory: `runtime/agent_pool.py::_generate_llm_response` never reads the hippocampus | B1 (1) |
| OD-B2 | A persona hook in the full loop: `agents/prompt_builder.py` hard-codes "You are Maxim, a robot assistant." | B2 (2) |
| OD-B3 | A seed-memory API: backdated `experience_us`, salience taken from the event | B3 (3) |
| OD-B4 | Bus messages reach the receiver's memory (`AgentPool._handle_message` only logs them) | B4 (4) |
| OD-B5 | Save affordance effects (#1159: `to_dict` drops `params`, `requires`, `self_effect` and `target_effect`) | B5 (6) |
| OD-B6 | The arc YAML loader keeps `act`, `world_entities` and `mother_scaffold` | B6 (8) |
| OD-B7 | An install-augment API: attach a modulator and regenerate its tools in one call | B7 (9) |
| OD-B8 | The oscillator steps by elapsed time, and light entrains the circadian scale. Opt-in until earned (OD-X1). Argued against the bio-roadmap's SCN gate and ANALOG row, by name. | A7 (oscillator half), B8 |
| OD-B9 | Coarse time for cognition: interim bins now for embedders, later the oscillator's and interval sense's estimates | B9 |
| OD-B10 | An interval sense: scalar noise, retrospective duration from salient events (OD-X2) | B10 |
| OD-B11 | Consolidation without ending the session, on experience time, with idle replay | B11 (14) |
| OD-B12 | A mental-fatigue drive that rises with deliberation load (not a depleting reserve), and the ask that `CouplingSpec`'s threshold step can't carry it (OD-X2) | C5 |
| OD-B13 | The weekly, monthly and annual oscillator scales are cue-driven or off for embedders, never read from a calendar | new (BF2-7) |
| OD-B14 | **Proposal:** component NPCs' `persona_prompt` (`_data/components/npcs/*`) and the lightweight turn's "Your personality:" prompt carry a role and a voice, never a disposition, by `docs/plans/archive/persona_cleanup_and_mode_transition.md`'s own principle; its "do not touch" covers only campaign NPCs (O166, O168) | new (2026-12-12) |
| OD-B15 | **New ask:** per-agent NAc gains threaded through `bio_stack` and the pool (`create.nac` builds one standalone; `bio_system_plugin_plan.md` Phase 4 toggles whole systems), and a verified range per exposed knob (`docs/plans/npc_authoring_note.md` NA4) | new (2026-12-12) |
| OD-B16 | **Question** to GL3.B1 (`grounding.md` G6, G16, G24): the open `reported` kind for told content, a kind for seed-memory writes (OD-B3), and how an embedder declares the kind of a write it makes; until it lands a shipped NPC gets no written facts (O168) | new (2026-12-12) |
| OD-B17 | **Question** to the persona crucible (`deferred/persona_convergence_crucible.md`): run its Roy-1 Adversarial design, a lived betrayal, in an embedder's world on Phase 4's cradle writer, after GL4 S1 ships, as a pre-registered Maxim experiment (workbench runs stay off the ledger). Its verdict gates the NPC-authoring design and O166's revisit clause (O168). Draft in `docs/maxim_upstream/` when filed; trigger: GL4 S1 shipped and Phase 4's cradle writer built | new (2026-12-12) |

Experiments (drafts in `time_sense_DRAFT.md`):
- **OD-X1:** does an entrained clock carry what an exact one does?
- **OD-X2:** does state-dependent timing change what is learned?

They were T1 and T2, which collided with Maxim's 1.4.0 release thresholds.

### Tier C: SEM additive after tier A, and the hybrid line

Drafts: `sem_breaking_change_plan_DRAFT.md` (now an additive refinement plan; the file keeps its name) and
`hybrid_1_5_line_DRAFT.md` (now Overdrive's contribution to Maxim's own hybrid arbitration line, `DECISIONS.md`
2026-11-11, whose rule is no `src/` before 1.4.0).

| Id | Item | Was |
|---|---|---|
| OD-C1 | Drive drift states its time base (docstrings and a test; optional rename with an alias) | SEM S1 |
| OD-C2 | `SensorReading.timestamp` is the body's clock, never rendered in a prompt | SEM S2 |
| OD-C3 | `acts_on: str = "by"` on `AffordanceSchema`, a trailing defaulted field | C3, P1 |
| OD-C4 | The acting entity reaches `execute`, opt-in through `accepts_actor` | C4 |
| OD-C5 | `ModulatorResult.settles`, a trailing defaulted field, after OD-I2 | C1 (pending half) |
| OD-C6 | Reserved membrane keys: a metadata key can't overwrite `success` in the tool output | new (BF-10) |
| OD-C7 | `ModulatorResult` and `SensorReading` must not be mutated (documented and tested; freezing deferred) | new (deep-freeze) |
| OD-C8 | Percepts and instruments, shrunk: instruments are in-world objects perceived through an existing `modality:` | C6 |
| OD-C9 | A written version rule for the SEM vocabulary, on the existing `ENTITY_FORMAT_VERSION` | C7 (half) |
| OD-C10 | `world_set_axis` for sub-sensors (unverified) | C8 (half), P4 |
| OD-C11 | Egocentric locomotion and targets: a body affordance `move {forward, turn}` and target-by-percept-id, since Maxim's bodies offer a compass, a GPS and a position oracle no body has (`legs.move {direction: str, speed: str}` takes any string; `avatar.move_to {x, z}`; bench57's offset sensors; full paths in `reviews/tile_v1/fold.md` §1). The wire's direction stays allocentric, and Phase 4's adapter reduces the egocentric command to it (`tile_and_client.md` §2.3, §3.1). Decided to file (T6); no draft yet. Owner: the upstream lane (O77). Trigger: step 5b's movement vocabulary | T6 |
| OD-C12 | Thermoregulation's controller in Maxim: effector outputs (skin blood flow, sweat rate, metabolic rate, as `sem_stimuli.md` §3.1 reserves them) and `autonomic_layer.md` §3.3's two-sided need (R-2: heat yields no corrective need). Searched `docs/plans`, `DECISIONS.md` and `src` at `043eab8f` for thermoreg, shiver, sweat, vasoconstrict, vasomotor, perfusion and core_temp: only the `core_temperature` drive. A question to `autonomic_layer.md` §3.3. **Future bar:** T17 (`xfail(strict=True)`), triggered when Maxim drives the effectors; its world-side test, the plant's closed forms, passes once the plant lands. **Addition (2026-12-19, run, not read):** at Maxim `2f6aeb16` (pymaxim 1.3.6) a root homeostatic drive named `thermal` at +0.8 (hot) makes `NAc.recommend_action` pick `warm_by_fire`, as at −0.8; lesson 81 holds the evidence, the probes and the `body_temp` control. The ask: a hot `thermal` drive must not pull toward warmth through `decisions/nac.py::_DRIVE_TOOL_AFFINITIES` (fed raw by `runtime/substrate_proposal.py::_read_drive_states`); §3.3 as written adds a `"heat"` need but keeps the raw `"thermal"` entry, so a hot body would get both pulls. Searched Maxim's issues for thermal, `_DRIVE_TOOL_AFFINITIES`, `_read_drive_states`, `warm_by_fire`, overheat: none (#1161, #1125 and #1156 are neighbours). It bites a drive named exactly `thermal`, not ours: Overdrive's is `core_temperature` in °C, which the table doesn't match and `NAc.recommend_action`'s scoring skips above 1.0. Venue: a comment on #1977 (our §3.3 questions), or a bug issue if the owner prefers (it would need an id); not posted | M20 (2026-11-21) |
| OD-C13 | A FailureTrigger onset latch: `FailureMode.evaluate` returns True every tick a mode holds (persistent modes too, by the `return True  # still active` branch), so a held failure floods the PainBus. Status: Maxim #1802, milestone 1.3.5 line 5, recorded as D19 in `release_1_3_5.md` (docs PR in review); its guard test is N held ticks → one pain event, and a restored active mode doesn't re-fire on load; no owner session yet. Read at Maxim `origin/main` by the 1.3.5 lane, 2026-11-25 | new (slice 2 review, BF) |
| OD-C14 | `_human_is_driving()` is process-global, so one human-driven agent marks every agent in the process as driven. Status: Maxim #1803, filed, out of 1.3.5; deferred for an owner decision on who owns "a human is driving" per agent. Trigger here: Overdrive's first process with two agents and a human player (slice 2's server, R1) | new (slice 2 review, BF) |
| OD-C15 | Positive valence keyed to the person who caused the relief (slice 2 R6). Read at Maxim `b7380ee7`: `autonomic_layer.md` §3.4 plans cause-keyed valence rows (positive at GL2c) keyed by the cause's YAML noun, a class, and rated oracle attribution, never citable as learned; no reader for positive rows is proposed; §3.5's routing (the cluster-keyed relief store, `roadmap_1_4.md` Phase 5, or a Reaction) is open. Status: filed as Maxim #1807 (2026-11-25), five questions with two pushbacks (§3.4's bystander invariant; G16, `narrated` and Recovery for another agent's physics-mediated relief), for GL2c's start; [person_valence_DRAFT.md](maxim_upstream/person_valence_DRAFT.md), reviewed in `design/reviews/person_valence/`. Q1's perception half (re-identification) is OD-C16, Maxim #1810 | new (slice 2 R6) |
| OD-C16 | Re-identifying a person across encounters, so a value can attach to *who* someone is. Maxim's nearest design: `deferred/cross_modal_perception_fabric.md` §B, emergent identity as an EC cluster (deferred, zero code; revives on `DECISIONS.md` G4's trigger; read at `0dd412e4`). Whether §B covers a person across encounters is #1810 Q1. The 1.3.5 lane's "no home" answer missed §B (lesson 44). Status: filed as Maxim #1810 (2026-11-25), seven questions to §B; [person_reid_DRAFT.md](maxim_upstream/person_reid_DRAFT.md), reviewed in `design/reviews/person_reid/`. The re-ID probe (`design/research/person_reid_probe/results.md`) is its candidate evidence (a labelled diagnostic, no rung), posted to #1810 on 2026-11-28 (JP13). Since O159 and O162, sight crosses as pixels and NPCs perceive no appearance until Maxim's visual receptor exists; Q2 and Q3's routing half moved to #1967. Follow-up comment (and pointers on #1967 and #1971): [person_reid_followup_DRAFT.md](maxim_upstream/person_reid_followup_DRAFT.md), read at Maxim `24c8c6847`, reviewed in `design/reviews/person_reid_followup/`: which questions stay on #1810, the probe's two-sided bar (merge and miss at a population) as what carries to an image embedding, Q1 extended to places (#1971), and Q6 with Overdrive's own region-name evidence (the region name reaches Maxim as `Entity.name`; known gap `a-region-s-authored-name-reaches-maxim-as-its-entity-s-name`). Posted 2026-12-13 on the owner's go: [#1810 comment](https://github.com/dennys246/Maxim/issues/1810#issuecomment-7687076651), with pointers on [#1967](https://github.com/dennys246/Maxim/issues/1967#issuecomment-7687077923) and [#1971](https://github.com/dennys246/Maxim/issues/1971#issuecomment-7687078176). Replies checked 2026-12-19 (read-only): none from Maxim; every comment on #1810 is Overdrive's | new (slice 2 R6) |
| OD-C17 | A mental map of places (O161, reshaped by O163): an NPC knows places from its own motion, recognises them by sight, labels them with the names people use and relates them. Now **questions to Maxim's place-map plan** (maxim-69, owner conversation 2026-12-11/12; committed in neither repository: a 1.5 candidate, perception first, oracle-free worlds, Overdrive its third world) and to `deferred/retrosplenial_spatial_frames.md`, which it extends. Draft: [mental_map_DRAFT.md](maxim_upstream/mental_map_DRAFT.md), read at Maxim `ccc57918a`, reviewed in `design/reviews/mental_map_upstream/`. A **pushback**, narrowed (lesson 66, lesson 70): the plan's oracle-free condition binds its own worlds, not `roadmap_1_4.md` E2, whose design fires T3 in 1.4 (if it ships in 1.4.0, conditional on its T5, after Phase 5's relief store), nor place-keyed recall on bench57's position channel. Game side: draft §4. Addition (2026-12-13, found reviewing OD-C16's follow-up): §4 names two of the three routes a region's name takes to an agent (`SensorReading.entity_name`, the `structure` target) and misses the third, `Entity.name`, from which Maxim builds every tool's name, so the world cannot withhold it alone (known gap `a-region-s-authored-name-reaches-maxim-as-its-entity-s-name`); the follow-up's pointer on #1971 adds it. Its vision half rides on OD-C18 (#1967). **Filed as Maxim #1971** (2026-12-12, Maxim `origin/main` unchanged at `ccc57918a`), with comments on #1967 and #1810. Replies checked 2026-12-19 (read-only): none from Maxim; every comment on #1971 is Overdrive's | new (O161, O163) |
| OD-C18 | Sight for every Maxim agent, read from pixels (O159). The owner wants vision built in Maxim now, in parallel with this game's side and tested on the Reachy; the game's world renders a small image per NPC eye on the server, from the physical spec. Draft: [vision_DRAFT.md](maxim_upstream/vision_DRAFT.md), read at Maxim `1e5df996e`, reviewed in `design/reviews/vision_upstream/`; it carries #1810's Q2 forward. **Filed as Maxim #1967** (2026-12-12, re-checked at Maxim `2247994bd`: cited files unchanged), with a comment on #1810 handing over its Q2 and Q3's routing half. A **pushback** on two triggers: `deferred/substrate_native_orienting.md`'s physical-robot trigger, which G4 never re-keyed, and the fabric's binding rung (G4). Overdrive's side is the renderer's design, which amends `sem_stimuli.md` §2.2 and `boundaries.md` §8.1. Until Maxim's visual receptor exists, NPCs perceive no appearance (O162) and nothing stands in for it. Owner: the upstream lane (O77), through Maxim's process. Trigger: the third planning session places the world's renderer; recheck when Maxim's GL3.B1 merges. Replies checked 2026-12-19 (read-only): none from Maxim; every comment on #1967 is Overdrive's | new (O159) |
| OD-C19 | The affordance lifecycle, the agent's half of finding, feeling, holding, using and learning the acts of things (O170: it belongs in Maxim). Questions L1 to L7, each to the Maxim plan that owns it (read at `2247994bd`): what an agent may act toward and learns about a thing is what its senses delivered (`sense_tool_registry.md`, `passive_sense_discovery.md`; with OD-C11); one writer of "held", the host's (D86's owner; with OD-B7); a touch felt through a receptor with a provenance credit honours (`autonomic_layer.md` GL2b, `thalamic_relay.md` GL3; with OD-C10); transfer between held things by consequence (`grounding.md` GL4/GL5, offered as evidence, no mechanism asked); acts found by doing (`intrinsic_motivation_1_3.md`; with OD-B5); acts learned by watching (correspondence and action recognition; after OD-C18); item-bound chunking (owner unknown since E7 moved to GL4). Draft: [affordance_lifecycle_DRAFT.md](maxim_upstream/affordance_lifecycle_DRAFT.md), reviewed in `design/reviews/affordance_lifecycle/`; lesson 71. Owner: the upstream lane (O77). Status: filed as Maxim #1970 (2026-12-12, owner's go), with #1969 for D86; watch both for the owning plans' answers Since filing, O171 (2026-12-12) rules step 5b: the draft's "not yet ruled" (§1), its Phase 4 carry and drop, and its line that a player's known acts are host state are superseded here; the questions to Maxim are unchanged. Evidence for the next lane run (6.0b PR (3) review, Bio NIT 3, `design/reviews/fuel_objects/occupancy_biofaithful.md`): Maxim's presence lists an entity with no sensors and no modulators as sensed, and `SensePresenceTool` drops a sensor failure (`except Exception: pass`), which would hide `subcell_solids.md` §7.3's unavailable instrument. | new (O170) |
| OD-C20 | The body tick overwrites a drive the world owns: `Embodiment.tick_vital_drift` writes `sem.drift_step`'s result into every drive-spec sensor, `live_world_set_sensors` included, and `drift_step` clamps a rising entropic drive to [0, 1] even at `drift_rate: 0`, so a world-set `water_deficit_l` of 2.4 becomes 1.0 (bodies review BF-S1, run at Maxim `20230c22`, `design/reviews/bodies/README.md`). Not a new item: a **question to #1361's S4** (`experience_clock_decay.md` §(d), which makes `Embodiment.advance` the single drift caller; see OD-A1, OD-I8): should `advance` skip drive specs on the root entity named in `live_world_set_sensors`? It argues against the rule "a world-set sensor takes `drift_rate: 0`". Two questions go to `autonomic_layer.md` §3.3 (GL2b(i)): reuse `sem.drive_pressure`/`drive_span` for a rising drive's need, and `water` to `thirst`. Related: #1156. Draft: [vital_drift_world_owned_DRAFT.md](maxim_upstream/vital_drift_world_owned_DRAFT.md), read at Maxim `5a041bf02`; review `design/reviews/vital_drift_upstream/`. Meanwhile no workaround; step 5b's water need stays unbound to a Maxim drive. Owner: the upstream lane (O77). Status: **filed** 2026-12-14 (owner's go): the S4 question as a comment on #1361 (open), the §3.3 questions as #1977 (open); in no release | new (BF-S1) |
| OD-C21 | A model of another agent: what it perceives of another's state, can do and will likely do, so an AI can choose to help or to test the player (slice 2's verdict; the owner's go, 2026-12-18). **A pushback** on Maxim's only recorded stance, the archived `realtime_refinement_plan.md`: "no new subsystem … theory-of-mind emerges (or doesn't)" from NAc, deferred "until user-state sweep parameters prove insufficient", sweeps that were never built, so the trigger can't fire. Read at Maxim `2f6aeb16`: nothing models another agent's mind. Nearest: `agents/permissions.py::PerceivedAuthorityTracker` (its three consumers deferred in the archived `cleanup_wave.md`, "Pending B1"; only its test calls it); Exp 61 (T1-14, EARNED), shared fear moved by bundle transfer, not by perceiving another's distress; NPC components' unkeyed `trust`; `SocialAttention` (gaze); #1807 and #1810, its prerequisites. Evidence: slice 2's AI read nothing of the player but a mapped request, and could not help unasked as the player tripped beside it (session 6); a design need, not a measured failure (one designer, H2 null). Draft: [other_agent_model_DRAFT.md](maxim_upstream/other_agent_model_DRAFT.md). Meanwhile no workaround: scripted minds declare their inputs, and whether the AI tests the player waits on it. Owner: the upstream lane (O77). Status: not filed | new (slice 2 verdict) |
| OD-C22 | An agent's speech from its own state: **a question** on which live Maxim plan owns what the voice is told about its body, since `integration/memory_hub.py::body_state_prompt_enabled` (off by default) names, as the only route to default, an ablation archived because its trigger (the Acting Coach's row T3-11, dropped) can never fire; auto-sense is the carrier meanwhile, on percept ticks. Asks for lesson 46's input-side contract, **not** an output-side speech checker (declined on Maxim's band-aid stance, not on data); replaces lesson 46's question. Evidence: lesson 46; session 7's levers (the persona took body-state lines from 6 of 120 to 0; the instruction, never isolated, did not help); Maxim's E4, the clean measurement of an instruction; lesson 82. Read at Maxim `2f6aeb16`, run on its own venv ([slice2_asks_probe.md](maxim_upstream/slice2_asks_probe.md)). Draft: [speech_from_state_DRAFT.md](maxim_upstream/speech_from_state_DRAFT.md). Meanwhile slices keep the typed snapshot. Owner: the upstream lane (O77). Status: not filed | new (lesson 46, slice 2 session 7) |
| OD-C23 | A legible refusal, "I heard you; I won't": the agent declines a request as a typed outcome with its reason, voiced to the one who asked, and the other party can tell not heard, not understood, declined and unable apart. Read at Maxim `2f6aeb16`: **a question to #1743's decision** (owner, 2026-11-24): under opt-in planning liveness (D13) a no-action answer is "a turn deliberately declined" on the deliberation path and corrected on §2's (`PLANNING_CORRECTIONS`); with liveness off, the default for the AUT and the CLI, both paths drop it and record the `_deliberation_noop` marker an error or a stale drop also records, so a decline has no type, reason or addressee and can't be told from a failure; #1796 (open) shows the narrator reading the marker as a success. The why exists as `decision_provenance.md`'s `score_components`, never voiced; C5's account (our OD-H5) is content-free, so a refusal's account is a scope question to C5. Evidence: session 6 (the decision "available and invisible"); session 1 corrected: the AI never heard the player, and "maybe only one use?" was the vendor's charge, so it shows not heard reading as declined. Draft: [legible_refusal_DRAFT.md](maxim_upstream/legible_refusal_DRAFT.md). Whether a listener judges itself addressed is OD-C24. Owner: the upstream lane (O77). Status: not filed | new (slice 2 verdict) |
| OD-C24 | Who was spoken to: the listener's half of being addressed. **A question to D5** (Maxim, Session R, owner 2026-10-24: being addressed is "read from the source", `loop_perception.py::_addresses`, `ADDRESSED_SOURCES`), on which #1928's `publish_arrival(addressed=)` builds (`waiting_input_consume_1928_approach.md`): among several listeners each `speech` percept would read as addressed to it; and **a scope question to C5** (floor-holding; our OD-H5) on who holds the floor. Read at Maxim `2f6aeb16`: no addressee, joint-attention, turn-taking or audition model in `src/`; the SOUND modality is a stub. Evidence: slice 2's session 1 (all 8 lines meant for the AI went to the vendor, unseen); lesson 79. Draft: [addressee_DRAFT.md](maxim_upstream/addressee_DRAFT.md). Overdrive's half (the world delivers speech in earshot and shows who heard; what the speaker chooses to address) is lesson 79's contract to write here. Added on the owner's ruling (2026-12-19), which corrected the brief's "leave it". Owner: the upstream lane (O77). Status: not filed | new (lesson 79, slice 2 verdict) |
| OD-C25 | An embedded agent that can act on what it hears: what origin a speaker in a world binds as. **A question to #1729's plan** (`voice_turn_gate_1519_approach.md`; Maxim DECISIONS, "UNKNOWN counts as VOICE … fail-closed"). Read at Maxim `466290dab`: `utils/input_source.py` has `VOICE_GATED_ORIGINS = {VOICE, UNKNOWN}` and `VOICE_CEILING_APPROVERS = {OPERATOR}`; Maxim's own `runtime/agent_pool.py` `npc_turn` binds `UNKNOWN`; every membrane affordance declares `Effect.ALL`. So an NPC whose every speaker is `UNKNOWN` (`npcs_and_sem.md` §5.2: players, NPCs and narration, since `SIM` approves) refuses any act a heard line prompts, and a worker has no typed channel to confirm one. The question: an origin for an in-world speaker, gated by what it may ask rather than by a microphone, or a ceiling read per affordance's real effect. Evidence: agent line part 0's review (BIO-B1, BIO-S1). Draft: later, in `docs/maxim_upstream/`. Owner: the upstream lane (O77). Status: not filed; no filing without the owner's go (O241) | new (part 0, BIO-B1) |
| OD-H1 | The game as a test bed for the hybrid's questions (OD-HX1 to OD-HX5; HX2 is calibration only) | C11 |
| OD-H2 | Pushback: in an embedded world, the hold's waiting cost uses modelled world-time latency, not observed latency | new (DR-B5, BF2-8) |
| OD-H3 | Re-key the deferred reflex runtime's trigger, argued against owner decision G4 at GL3's start | C10 (cited M76 in error) |
| OD-H4 | *Folded into OD-H5*: deliberation triggered during the other speaker's turn | new (BF2-2) |
| OD-H5 | A turn-taking substrate, as a fifth split-out plan under `hybrid_arbitration.md`: gaze, backchannels, a filler from the predicted delay, an account, then a yield, thresholds as per-world parameters; no claims, structurally; a social cancel source for partner barge-in in `sem_interruptibility.md`. Folds in OD-H4. A paper plan in the 1.5 line; any claim needs a pre-registration (owner decisions OA3, O11a) | new (foundations delta, Bio-faithful; Maxim's answer) |
| OD-H6 | Under a host-called `think` the submit cadence is the host's, so the 0.5 s wall `llm_submit_interval` (`loop_controller.py:154`) needs no change for embedders; it lands inside cand. B1 (OD-A15), not as its own ask, since #1361 §(g) keeps it on the wall for robots on purpose. Triggering deliberation by escalation is the later, experiment-earned change | new (Arch 4.3, BD-18) |

**Retired:** C9 (cancellable SEM actions and deliberation). Mid-action cancel is Maxim's own `sem_interruptibility.md`,
and cancelling a model call is a `cancelled(prefix)` reply under OD-A14.

- **Exit:**
  - Tier A's subset (O29) has shipped, and Overdrive's agent port drives a real Maxim agent bit-identically under the world clock
    (exit tests OD-WC1, OD-EA5, OD-EA10, OD-EA11 and OD-EA12), except for OD-A20's declined divergence, which a
    strict red gate will hold once the agent PR lands it.
  - Every minted invocation pid resolves exactly once (OD-EA16): each comes back in exactly one terminal receipt,
    executed or a typed refusal, including intents the host refused, deferred past a budget or dropped and those in
    flight when a worker died (`agent_down`, O44); a receipt of an intent sent with a pid carries it; a refusal receipt is the
    pid's outcome, not a physical event, and its pid never appears in a GL3.B2 row. A restore opens a new log
    segment, so no new pid equals a logged one (O45).
  - Robot parity holds before either seam is built: OD-EA14 (B1's bit-identical state digest on recorded replies,
    Exp 49 and Exp 60) and OD-EA15 (B2's robot path settles immediately, bit-identical on a fixture of recorded
    replies plus recorded or injected tool durations from Exp 49 and Exp 60; the duration is in the fixture, or
    excluded and named; the digest covers B2's side-effect list).
  - Wall-clock forgetting is held by a strict red gate once the agent PR lands it (recorded from Maxim's code and
    arithmetic, not a run): `Hippocampus.sleep` scores retention on `time.time()`, so what an
    NPC forgets depends on wall time (`npcs_and_sem.md` §12.2). It stays with #1361 Q5 (Maxim, 2026-11-19); no
    workaround here, and Phase 4's replay exit carries it beside OD-A20.
  - OD-A16 has landed before Phase 4: stale's divergence is closed for v1 (owner, 2026-11-22), and `call_error`
    and `wrong_target` still need it.
  - Exp 64a's prerequisites (OD-B1 to OD-B7) are met, and its pre-registration is frozen.
  - The Exp 64 draft is in `docs/maxim_upstream/` and moves to Maxim's `docs/experiments/`.

## Phase 4: Cradles and the first NPCs (later)

- **Restored binding tables move into the save** (`TEMPORARY(phase4/agent-save)`): until part 11's save v1 carries
  each joined body's table, `Simulation.restore` takes them beside the checkpoint, in
  `src/simcore/core/simulation.py`.
- **Retire the generation harness's own inference client** (`TEMPORARY(phase4/inference)`, `generation_harness.md`
  §4) when the gateway path can carry its protocol: IP §4.2's request fields and §2.3's caller without speakers, IG
  §3's engine proof, and the Phase 3 asks OD-I11, OD-I12 and OD-I13. Its file is listed here once the code exists.
- **Starts on tier A's subset** (owner decisions O6, O15a and O29): no real Maxim NPC runs before the subset under
  Phase 3's tier A heading ships (OD-A1's #1361 S3a, S3b and S4; OD-A2 to OD-A11; OD-A12's thread; OD-A14 to OD-A18;
  OD-A20, declined, so the replay exit carries its divergence; the issues OD-I1 and OD-I3), and before Maxim's 1.4.0 cut with the agent-loop decomposition slice that
  carries the stepped `think` (OD-A15). OD-A21, #1361 S5 and S6, and OD-A12's store routing don't block it.
- **Guest sessions with real NPCs (Phase 5 or later, O28) wait for O14's gates,** held by a runtime refusal of guest joins while
  real-Maxim NPCs are live (owned by `phase1/protocol`), lifted only when each gate below, a strict red test until then, passes:
  - the worker process and its channel gate (`agent_channel.md`);
  - a no-effect test (no file reads or writes, sockets or spawns outside the agent home);
  - a dialogue-level bypass test driving guest speech through a real worker (prefetch, the parse-failure template,
    phrase commands, which trigger on "maxim", the name of our world, and the shortcut Maxim deleted, #1689, as a
    regression);
  - the guest-text gate refusing line separators and format characters on decoded text;
  - memory provenance with a purge that survives relay and extraction.
  - O18's local model by default, remote only with the guest's informed consent.
  - a cap on connections that haven't sent `hello` (`docs/plans/checklists.md`, step 7's deferrals);
  Deferred by name (O30): a worker OS sandbox, decided before guest sessions open.
- The cradle writer: an arc's fixed event pool plus handcrafted inflection points, assembled per NPC in code.
- Three NPCs on the first tile (the ripperdoc, a fixer, a street kid), each cradled from an authored life.
- Their lives are lived as scenes in the world through the membrane, never written into memory, and they get no
  written facts until O168's conditions hold (O166, O168); the cradle writer is the scene runner OD-B17 runs on.
- A dialogue screen and turn order; movement is substrate-primary (no LLM), speech is the LLM's; no NPC meets fire
  before its body has a pain path (`docs/design/sem_stimuli.md` §4.6's test).
- Save format v1: the world plus each NPC's agent home, including the agent's `EventSequencer` high-water seq, so a
  loaded save continues the sequence; `session_id` is `boundaries.md` §6.3's (O43, O45).
- **Slice 2's four gaps are Phase 4 bars** (`docs/plans/slice2_verdict.md`; recorded by the agent line's part 0), each
  a perception and learning bar on the first NPC, its trigger, with its Phase 3 item: knowing who it was spoken to
  (the listener's half is Maxim's, lesson 79; OD-C24); saying only what its body holds (lesson 46; OD-C22); a model of
  another agent (OD-C21); a legible refusal (OD-C23).
- **Exit:** Exp 64a runs and its verdict is published, pass or an honest null. If it passes, 64b (the gradient) and
  64c (ordering) follow.

## Phase 5: The player's body and the Overdrive mechanic (later)

- The player's body is an SEM entity with the same body grammar as the NPCs.
- Cyberware is installed and removed at the ripperdoc. Hacking is a `target_effect` on another body's sensors.
- **Overdrive:** forcing an action through a part below its integrity limit, paid in heat debt and then pain
  (`docs/design/world_v2.md` §10 owns the cost; O117, R4).
- **Action energy and homeostasis** (owner idea, 2026-11-15): what a body can do comes from its energy, not from a
  fixed cap. A bodily action (a strike, a lift) draws on a metabolic store that feeds Maxim's drives (fatigue,
  hunger), so an NPC's own homeostasis steers it away from exhausting itself; Overdrive is spending past it. A fire is not powered by the body: the actor supplies a spark, and the power comes from the fuel (the Phase 1
  fuel model). It replaces "refuse or clamp" for NPC requests beyond their means, and it is tested as homeostasis: do
  NPCs regulate, or run themselves into the ground? Until then, `data/world/actions.yaml` holds physics-safety
  ceilings only, and requests past them are refused for every caller.
- **An economy of needs** (owner, 2026-11-24; O117, R9): an NPC earns money, buys food and turns it into the energy
  its actions draw on. Needs-driven NPCs with open goals did harm in shipped games until they were bound, so the
  first test is a closed scene with numbers, before any NPC in the open world runs on needs
  (`docs/plans/slice2.md` §9.3).
- **The AI's reach** (`docs/plans/slice2.md` §9.2; O117, R9 gives it to a design document): a motherboard as an SEM
  entity whose components it controls, its reach set by network, its pushes paid in rack heat. Owner: Phase 5's
  design; trigger: slice 2's verdict.
- Rumour: fear and reputation spread between NPCs through hivemind merges of learned state, never of episodes.
- **Exit:** an NPC who never met the player avoids them because another NPC got hurt.

## Phase 6: Imagination as a generative engine (later)

- In-game imagination, bound to the materials table and a power budget. The world validates every spec before the
  object exists. A generator on the world's side writes the spec, never the agent's imagination (O57), on local
  models first (O58). The research line is the spec generator spike (`docs/design/research/specgen_spike/plan.md`,
  O56). Its stage 1 is scored and labelled (`docs/design/research/specgen_spike/results.md`, #85, 2026-11-28; labels
  2026-11-29): §6 decides rule 3, neither, and the owner chose stage 1b, structure and support (O97,
  `docs/design/research/specgen_spike/stage1b_brief.md`). Stage 1b found no local caller: a hosted model met the bar
  that no local arm came near (`stage1b_results.md`, lesson 63), and stage 1c follows (O154). The base game works on local models; a hosted caller
  stays the player's opt-in, kept efficient and within the provider's rules (O158). Imagined objects hold their thin parts only once
  `subcell_solids.md` S1 lands (the S1 row: after 6.0b, O156 (6)). When this phase's design starts, ask Maxim the two questions
  O57 defers.
- Content standards (O158): a gate on the spec beside the IP gate, with rules per region where the game is played,
  designed before any hosted caller ships; a lawyer reviews the rules before release.
- An IP gate in front of `simcore.core.imagination.judge`, shipped with the LLM caller that feeds it, never after it
  (design: `docs/design/ip_and_licensing.md` §3, once reviewed).
- Assets are derived deterministically from specs: meshes from cells, procedural impact and burn sounds from
  material properties. Image-model art is cached decoration only and never decides physics.
- **Exit:** a player imagines an object mid-scene, and it burns, breaks, and stands or falls like an authored one, at
  every rig (D33).

## Phase 7: Book to world (later; the pipeline lives in Maxim)

See `docs/book_to_world.md`. Extraction, timeline and the perspective split, then cradles, scene specs and object specs.

- **Exit:** a public-domain book (first candidate: *The Machine Stops*) becomes a tile whose characters remember only
  what they witnessed. Then Denny's novel becomes Maxim Prime.

## Phase 8: Expand and ship (later)

- More tiles and a world map. **Tiles that combine** (owner, 2026-11-24; O117, R9): before a second tile is built,
  the tile design (`docs/design/tile_and_client.md`) states the seam's contract (what crosses, in what units, each
  tick), and two stitched tiles must give the outcome one tile of their union gives (`docs/plans/slice2.md` §9.5). The same design
  answers whether D21's whole-world dilation scales to many tiles (`docs/plans/engine_components_note.md` EC5).
- **Steam:** the Steamworks SDK in a private module, a trademark search and filing for the name, and the WashU OTM
  question settled before any store page.
- **A creator marketplace, decided, not assumed** (what to build before then: `docs/plans/creator_content_note.md`).
  Once players exist, decide whether to run one, from the costs in
  `docs/design/ip_marketplace.md` §3 (copyright takedowns and the safe harbour a cut puts at risk, EU seller
  verification, payouts through a merchant of record, Steam's rules on purchases and trading, curation, unit
  economics). Nothing for a marketplace is built before that decision; content identity (Phase 1) and the IP gate
  (Phase 6) are needed with or without one.
- **Exit:** a store page.

## Phase 9: Hosted and public servers (later; O155)

Players host worlds that others join, and strangers find them in a central listing server (owner, 2026-12-11). The
authoritative host already fits: lockstep is out, since two machines' worlds part within ticks
(`docs/known_gaps/replay-across-environments-checks-no-outcome-class.md`), so guests receive the host's frames.

- **Before this phase:** step 7 starts the host as its own process and step 8 gives `NetClient` the host's address
  (O155); Phase 4's guest gates pass for trusted guests (O14, O28, O30). Until then a second machine plays through an
  ssh tunnel over a private network, and the bind stays the literal `127.0.0.1`
  (`docs/known_gaps/a-second-machine-plays-with-the-host-token-over-a-tunnel.md`).
- **Design first, reviewed before code** (Trust boundary, Bio-faithful integration, Wire integrity, Performance,
  Concurrency and lanes). It states the contract for:
  - the bind beyond loopback; what replaces the per-launch token for a guest on another machine (an invite, O55's
    guest keys or accounts); who supplies the host's address, the launcher or the player, which is then untrusted
    input with its own row in `boundaries.md` §5.3;
  - `wss://` and certificates for servers players host, with step 7's deferred cap on connections before `hello`
    (`docs/plans/checklists.md`) built first;
  - the listing server: registration, heartbeat, what a listing may claim, and abuse;
  - reachability: port forwarding, hole punching through the listing server, or a relay someone pays for;
  - bandwidth: the alley's full frame at 0.1 m is about 1.4 MB, sent up to 2 Hz to each guest (`client_rendering.md`
    §4.1, §4.2), so `delta` frames and compression (reserved in the frame header) are measured first, and whether
    frames stay encoded once for every session or are cut to what each guest sees;
  - time with strangers: pause and the dial are host-only today, and a vote is reserved (`boundaries.md` §5.3);
  - NPC cost and safety: a guest's words spend the host's compute or spend cap and reach its NPCs' memories, so the
    guest gates, budgets per speaker and the worker sandbox hold for strangers too;
  - licensing: the world's content is all rights reserved (`ASSETS_LICENSE.md`), so a player's server loads the
    player's own licensed copy or ships under a licence that allows it; who holds the copyright is still open;
  - creator assets: the asset-transfer budget and per-object permissions, and how a host streams a decoration its
    guests lack (O162, Q4 and Q7; `docs/plans/creator_content_note.md` CC4 and CC9);
  - scale: one host runs one grid in one simulation lane, which already runs slower than real time at a tile
    (`docs/known_gaps/physics-runs-slower-than-real-time-at-tile-scale.md`), so a server holds tens of players.
- A host with real NPCs runs on macOS or Linux until the owner decides on Windows NPCs (`docs/plans/checklists.md`);
  clients run on Windows too: every pull request draws the shaders through ANGLE on Direct3D 11 (O169), and the
  owner's PC drew them once on native OpenGL (B40 item 4).
- **Exit:** a player on another network finds a server in the listing, joins it over `wss://`, and plays a scene with
  the host's NPCs live and every guest gate green.

## Before the repository goes public

The repository was private until Maxim published its fix for OD-I5 (owner, 2026-11-21). It is public again since
2026-11-22 (owner), after the disclosure and Maxim 1.3.4's release. The plan was one branch, `phaseN/go-public`, doing
all of this before visibility flipped. Items 1 and 3 hold (item 3 read from the repository settings on 2026-11-22:
no runners, approval for first-time contributors, read-only default token). Items 2 and 4 are done (reconciled at
`v0.1.0`), and item 5 holds only because no asset exists yet:

1. **Disclosure:** Maxim's advisory for OD-I5 is public and its fix released. Until then, stay private; the history is
   not rewritten (the mentions span 202 commits and GitHub keeps PR refs).
2. **CI restored:** `.github/workflows/test.yml` runs Linux and macOS on every pull request again (public repositories
   get free minutes), reversing option B. The pinning test is rewritten as
   `tests/test_check_lock.py::test_linux_and_macos_run_on_githubs_runners_for_every_pull_request_and_the_weekly_drift`
   (PR #48). **Done:** #48, `53cd42c`.
3. **No self-hosted runner** is registered (Settings > Actions > Runners lists none), and the repository settings
   require approval for workflow runs from first-time contributors.
4. **Personal paths:** absolute paths under the owner's home in seven files (three spike scripts and four documents,
   found 2026-11-21) become relative or are removed. **Done:** #48, `53cd42c`, and #58, `a55a810`, which added
   `scripts/lint_paths.py`.
5. **Assets and licences:** `ASSETS_LICENSE.md` and the asset manifest (B8) are current. The tree holds no
   non-code asset at `v0.1.0` (no `assets/`; the client's images are rendered goldens), so B8's trigger, the first
   non-procedural asset, still owns it.

## Engine components (across phases; ruled 2026-12-11 and 2026-12-12)

Godot is the presentation engine, and this repository owns the simulation. `docs/plans/engine_components_note.md`
maps each component a general engine ships to its owner here; the owner ruled its questions (O161, O163). It is an
input for the third planning session, which places these in the step order. Nothing below is scheduled until then.

- **Owned on main:** navigation (`docs/design/tile_and_client.md` §2, step 5b; Maxim plans no paths, note §2; the
  planner's map knowledge is a named divergence, O163) and animation and bodies (the body standard).
- **Owned since #124 and #125 merged:** creator scripting and asset import (the creator-content note) and
  multiplayer netcode (the remote-play phase, Phase 9).
- **Gaps the note proposes owners for:**
  - a level editor as a Godot editor plugin in `client/addons/` that writes world documents the server validates,
    built only after its preconditions (a thin-feature check, a scene cell budget, authored-object support) (EC1);
  - a content test harness, with a deterministic world half and a statistical NPC half (EC2);
  - audio playback on the client, kept apart from Phase 2's sound field (EC3);
  - B5's budgets before any tool runs the simulation live (EC4);
  - whether D21's whole-world dilation scales to many tiles, for Phase 8's tile design (EC5).
- **Exit (proposed):** a collaborator builds a room in the editor, plays it against the real host, and the
  harness reports its world checks; the NPC rates follow once Phase 4's NPCs exist, and a collaborator on another
  machine needs remote play (#124).

## NPC authoring (proposed 2026-12-12)

A shipped NPC's dispositions are lived, not typed (O166); the note's questions are ruled (O167, amended by O168).
`docs/plans/npc_authoring_note.md` proposes a no-code workbench that fronts Phase 4's cradle writer, the NPC
inspector and a twin design: sketch, life, live in Overdrive's world, talk, inspect, compare. Its design waits on a
lived-path verdict (OD-B17), its build on Phase 4's three NPCs; the third planning session schedules the first slice,
the inspector plus twins. It also proposes a node graph over the creator-content note's mechanism format (CC6) for world
scripting. It is an input for the third planning session, and nothing is scheduled until then.

## Standing rules

The engineering standards (no band-aids, testing, the pre-push review, determinism, formats, budgets, client
rules) live in `AGENTS.md`, each with the check that enforces it; unenforced ones are rows in
`docs/standards_backlog.md`. The rules below are the design rules.

- **The verification rule:** stated in `docs/design/world_model.md` §1.1.
- Physics parameters are per unit volume. Scenes are authored in metres, never in cells.
- Energy lands by exact cell average or by volume overlap, never by whether the cell centre is inside.
- The world server is authoritative. The client never simulates anything that feeds back into the world.
- Game runs stay off Maxim's results ledger. Only pre-registered experiments go on it.
- Licences are `docs/design/boundaries.md` §8.2's.

## Open questions

- Turn length: answered by T3 (owner, 2026-11-18): a 0.1 s tick, and the 6 s turn is retired.
- Does the world server become a pip-installable dependency of Maxim experiments (cradles in real physics), or stay
  game-only?
- Who holds copyright: Denny or RMDig LLC?
