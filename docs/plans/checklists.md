# Checklists the foundations plan points at

For whoever runs the step. Each item names the review finding it comes from (`reviews/fold.md` has the key). The plan
(`foundations_plan.md`) keeps the order and the decisions; this file keeps the items, so the plan stays inside its
word budget. An item is done when its test exists and passes, or its text has landed. This file is exempt from
O22's budget (O42), and each step's section is deleted when that step's PR merges.

## Terms the plan uses (CS-S4)

- **Tier A / B / C:** Maxim-side work in Phase 3, by what it enables: A, an agent a host can drive (Phase 4 waits on
  it); B, Maxim's 1.4 line; C, SEM additions after A (`docs/roadmap.md` Phase 3).
- **The 1.4.0 cut:** Maxim's next minor release; the stepped `think` comes after it, in the 1.5 hybrid src phase (O15a).
- **The scripted double:** a fake agent with Maxim's interface, scripted per test, run in a real worker process, so
  the agent line is tested before real Maxim can be.
- **B-numbers (B19, B20):** rows in `docs/standards_backlog.md`, rules held by review until a check exists.
- **OD- ids:** Overdrive's proposals to Maxim (`docs/roadmap.md` Phase 3). **O, OA, D:** owner decisions in the
  design docs' §0.
- **Strict red gate:** `pytest.mark.xfail(strict=True)`; it goes red the day the fix lands, so someone removes it.

## Machine assumptions for any session (CS-S8)

Python 3.10 or later; GPG signing configured, with someone present to answer its passphrase prompt; `gh`
authenticated for the private repository; Godot 4.7.2 at `/Applications/Godot.app` from step 2; a per-worktree
`.venv` (step 0a).

## Design acceptance (CS-S6, O202–O213)

Each design the owner hasn't accepted yet, what moves it and when. Each record names its own items and their
triggers; a row here only schedules the work that moves the design, and the roadmap's "CS-S6" row points here.
- [ ] **`fire_solid.md`'s fold (O208):** the status pass merged (#176) with 8 BLOCKERs open; the fire_solid amendment
  (O215–O220) folds them, and its delta round sets their statuses. Before step 6.0b, whose brief won't start without
  it.
- [ ] **`boundaries.md`'s world half (O202):** a reviewer sets the statuses O202 names, checks §2.2's `World.advance`
  text against the tree and takes §10 into the pass; a clean pass accepts §10 too (O222). Before step 7, whose brief
  won't start without it (owner); a BLOCKER the pass leaves open goes to the owner.
- [ ] **`world_model.md` beyond what O203 accepts:** each round-1 BLOCKER prepared as overtaken (naming the design) or
  open, for the owner's ruling. Before step 6.1, whose brief won't start without it (owner).
- [ ] **`inference_placement.md` and `inference_gateway.md` (O205, O206):** a reviewer sets `fold_check.md`'s statuses.
  Before `phase1/agents`' code; the agent line's audit carries it into its part briefs; a BLOCKER the pass leaves
  open goes to the owner.
- [ ] **`npcs_and_sem.md` §2–§7 and `boundaries.md`'s agent half and §8.3 (O204, O202):** folded by the agent line's
  part 0 (`reviews/agents_design/`); accepted at 22c11507 (O245).
- [ ] **`generation_harness.md` (O207):** the owner's ruling on local-only batch jobs, once stage 1c's results are in.
- [ ] **`npc_inspector.md` §9's promises (O82), overdue since step 4 merged (2026-11-28):** the §6 question's draft in
  `docs/maxim_upstream/`, the two pushbacks' drafts, an `OD-` id and Phase 3 row, and the lesson. The roadmap's "CS-S6"
  row schedules it.
- [ ] **`world_v2.md` and `realtime_lanes_coop.md` (O212, O213):** each clause live text cites moves to a live owner, at
  the next edit of each citing section.
- [ ] **Sections not for acceptance (O202, O204):** `npcs_and_sem.md` §8 and §10 and `boundaries.md` §8.4 move with
  the roadmap's Phase 3 rows (the upstream lane's trigger); `npcs_and_sem.md` §12's items stay tracked where they are.

## Step 5a, the simulation core (O34)

The contract is `docs/design/sim_core.md`; its reviews and fold tables are in `docs/design/reviews/sim_core/`. The
items 5a's PRs and the SEM 5a half (#165) closed are recorded in `../design/reviews/planning_sweep/checklist_sweep.md`
(O178 Q12); what is still open stays here.

- **The SEM fold rows 5a settles** (owner, 2026-11-21: each build step names them; 5a's reviewers set each status):
  round 1 Executor S2 and A-S3; delta 1 X2, A-S10 and A2-S4; delta 2 A-S10 (the composition note cites §11.1), Y5, Y7,
  A3-S4, A3-S5, A3-N3, DP3-N2, DP3-N3 and W11; final S-F3, S-F4, N-F5, N-S2, N-S3, A3-S5 (final), DP-F-S3 and DP-F-N1.
  #165 built most of their work, but the fold tables in `../design/reviews/sem_stimuli/` still read `open` for them: a
  reviewer sets each status from the tree (O25).
- **§5.1, the flow (B43):**
  - `set_material`, when the host's admin edit is built, produces `Topology` requests as `imagine` does (the rest of
    the item holds: `test_ownership.py::test_only_topology_edits_the_world`); no step names the edit yet;
  - `contact_exchange` (reserved and saved by #165): a test that the solid law resets it at its physics step; contact
    and tissue share their operator through a module that is not a law, and `sem_stimuli.md` §7.1's module table is
    edited by name (DA-S6, DA-S7);
  - keyed-table rows and the id counter (`fire_solid.md` §1.4, O216) go through `Topology` (DA-S3);
  - then cite these checks in AGENTS.md's rule in place of B43.
- **§7:** a region reduction reads the current temperature after a physics step with no topology change (X-S1 delta):
  moot until `sim_core.md` §7's reduction cache exists, and that cache's test.
- **§11, bar 7** records 0.2 m and 0.1 m and gates 0.1 m (Perf S2): measured in #49's review, gated by nothing yet,
  since B5's regression gate names no bar 7 baseline.
- **The v0 migration's x86 rerun:** the cross-environment known gap's x86 dispatch measurements, rerun on `v1/`
  (trigger: the next regeneration on CI's image, delta E5).
- **From step 6b's review (A3):** whether a second per-record law sees the first's edits, and whether a load's mask
  sees a same-record paint, are not stated in `sim_core.md` §5.1: the next per-record law's step settles them with
  the owner.
- **Bar 2b's tail:** the strict red gates it can't hold, and `test_act_validation.py`'s fiercest allowed fire, join bar
  2b when their gates flip.
- **Deferred from PR 4a's review (`reviews/sim_tick/fold.md`), each to the trigger that owns it:**
  - Incremental cache rebuilds, triggered by B5's turn-time budget (owner, 2026-11-22, `reviews/sim_tick/fold.md`
    D-S2): every tick that changes `material` rebuilds heat's face conductances and bound over the whole grid, 2× on
    a strike every tick at 0.1 m (363 against 183 ms per 20 ticks on the T3 tile; delta 2 measured 2.0–2.5×, about
    8 ms per extra rebuild at 230,400 cells, so about 170 ms per strike tick at 5×10⁶ cells if it scales linearly).
    A fire re-lit every tick for 20 ticks, cycling through 5 radii on the same tile, counts `heat/deposit` 40 times
    against 10, at the same run time: the warm that ends a physics tick keeps only the live source values, so a
    radius the previous step already used rebuilds. Keep the per-cell arrays and recompute only around Topology's
    edits, bit for bit the full rebuild, with a test holding the two equal.
  - `rho_cp` is recomputed every substep (round 1 Exec N2): a cache beside the face conductances, triggered by B5's
    profile pass (`reviews/sim_tick/fold.md`).

## Step 5b, bodies and movement (`tile_and_client.md` §2, §3, §4.1; `../design/bodies.md`)

- From step 3b part (b)'s review (Determinism N7): a spawn maps to a cell in integers (`at_mm * 1000 // dx_um`), with
  a stated side for a point on a cell face; the alley's spawn sits on the floor's top face at every grid.

- The actor table, body motion, the walk grid and A*, the "move bodies" stage (AR-B1).
- The planner over the true walk grid is an ANALOG divergence (O163, lesson 66): its docstring names it, and no
  test of NPC memory reads a route it chose until it plans only over places the NPC knows (OD-C17).
- Body heat exchange per skin point (`sem_stimuli.md` §3.1, which supersedes BF-B2's volume reduction), with
  closed-form and cross-grid tests.
- `move` and `move_to` as ordinary intents (AR-B2).
- The Frame's cells part and per-tick body table, and the dial-invariance test (BF-B1).
- The alley fixture and its B5 meters (EX-S1).
- The pilots table and `path_version`; the Frame publication rule (DC-S2). The pilots table brings the wire's `i32`
  dtype, a protocol bump and the refusal of a tick past 2³² − 1 (TP11).
- Body radiation (skin view factors, the flame as a point source) with its closed forms: a clamped two-capacity box
  and a fixed point source (DPH-S4).
- From the SEM 5a half (O177): the `body_points` container (A3-S4) and the `agent_ready` and `agent_failed` record kinds
  (`sem_stimuli.md` §4.5, `boundaries.md` §6.1), keyed as `join` is with the joined `actor_id` (`boundaries.md` §6.2's
  ranks), carrying `body_key` (O201), a vocabulary bump. At most one of each per actor per tick; they are in digest
  member 5 (plant: drop one from a replayed log, and its tick's digest goes red).
- The first per-tick law (from the SEM 5a code round, Executor E4, Bio-faithful BF-5, O195): its input contract
  (`Physics.run_tick` passes empty inputs and calls no `prepare`), a stability check at `tick_seconds`, and a test
  that §4.1's order (contact, tissue, needs, couplings) is the law tuple's. A per-tick law writing outside the cells
  (contact's `contact_exchange`) is refused until this step gives it a store token it holds on every tick (O195 item
  3; delta D2-BF-2), with a test that its write lands under that token on a tick with no cell window.
- Intent log v2 (O191): a v1 log migrates (`sim_core.md` §14); a test reads `tests/fixtures/replay/v1/` whole and
  refuses it on replay by its vocabulary (`bodies.md` §6.1); the first golden with non-null `lanes` (Determinism D6).
  The reader admits a kind only in a vocabulary that has it, apart from the core's rank table (owner sections D1;
  plant: a `join` line in a vocabulary-0 log is refused by name, never a `KeyError`). The recorder and reader refuse
  a second lifecycle line of one kind for one actor in one tick (plant: two `agent_ready`); member 5 holds a lifecycle
  line's presence, and whether its row also carries the actor and reason is settled in PR (2)'s owner-section edit
  with its test (owner-sections delta D6, N1). PR (3)'s registry change re-records the `v2/` golden on CI's image as
  a named break (delta D5).
- A lane difference confined to a tick whose publication raised (from the SEM 5a code round, Determinism N1; owner,
  2026-12-18): that tick is never chained, so the difference is lost, not carried forward. `sim_core.md` §14 states
  the loss, or the chain carries it, and a test plants a lane difference on a raising tick and shows which. Trigger:
  the first golden with non-null `lanes`, above.
- `join` and `leave` (`bodies.md` §6.2, `boundaries.md` §6.2; from the SEM 5a half, O177): a golden per line kind; two
  joins stamped before their tick applies get distinct ids from the host's counter and apply in `actor_id` order (plant:
  stamp from the world's `last_actor_id`, and the recorder refuses the tick); a join and a leave of one actor in one
  tick apply join, then leave (§6.2's ranks); a rejoin gets a new `actor_id`, and its first intent is no
  `duplicate_key`; join and leave lines stay out of `TickRule`'s intent-id set and are no `cause`, so a first join whose
  first intent has `seq` 0 applies (delta1_determinism DD-S1); a refused join (no spawn, clearance; O184) is logged,
  consumes its id and creates no item; a restore seeds the host counter from `last_actor_id`; `leave` drops the held
  item at the body's feet.
- The efference-copy fields (`tile_and_client.md` §3.1): bodies-part events and pilots rows carry `cause = (actor_id,
  seq)`; the intent record carries `invocation` (`boundaries.md` §6.2). A test: a `move_to`'s `arrived` and a
  `kindle`'s pilot row name their intent.
- Done (6c, `test_intent_log.py`): `invocation` stays null until Maxim's G17 stage (`boundaries.md` §6.2); a uuid,
  an executor-style `invocation_id` and any other non-null value are refused (`not_a_pid`). When the type exists, the
  refusal narrows, with its own test.
- Action vocabulary v1 with `actions.yaml`'s next version (tile §3.2), an older one refused by version, not migrated
  (DC-S5), and an interim sphere-overlap `kindle` deposit: a marked band-aid, its file listed under Phase 1 in the
  roadmap, removed by 6.1b. The `ignite` red gates' precondition moves to it here (`torch_pilot.md` §9.4): three
  moved in PR (3a) (`tests/_kindled.py`); the hollow-centroid gate stays on `ignite` until 6.1b, since a `kindle`
  can't land in a doorway (owner, 2026-12-22), and the aimless strike's half is its own gap and gate.

- **The SEM stimulus contract's 5b half** (`sem_stimuli.md` v5 §3.1, §4.5, §7.1, §7.3): `body-protected` with layer 6's
  modules (`Simulation`, the applier, the frame publisher) as allowed importers, `body-layers` in the order `contact`,
  `tissue | irradiance | needs`, `store`, `need_files`, `spec | sites`, `geometry` (`need_files` imports `spec`, O214
  R6; verified on a toy before `needs` joined: every needed import kept, `spec → store` broken; rerun the toy with it;
  split `spec | sites` if `sites` imports `spec`), and `CORE_PUBLIC_SURFACE` gaining `body.spec` and `body.need_files`
  with `MEMBRANE_SURFACE` subtracting them (A3-S2, A3-S6, A3-N1; `body-protected` and the surfaces done, PR 1, with
  `item_types`, O214 R4); the store's writer allowlist and its ownership scan (A3-S6); `store.py` implementing
  `body_points` with no copy, and a save–load plant of a carried field marked `derived` (A3-S4).
- **Warmth's plant, its stand-in and the skin sinks** (moved from "The SEM stimulus laws" by O201): one skin node per
  point over the column's declared depths, its capacity the points' area × deepest depth × ρc and the core tile §2.1's store
  less it, so the three-layer column later keeps the core's capacity; that surface's slowness a Known gap with its
  number. The stand-in on: the idle steady state, the `bodies` ledger closing to its tolerance over one world hour,
  dropping the metabolic source turns both red, a cross-tier test of the plant at three grids, validation against
  published two-node data a Known gap if it misses. Sinks: convection to a fixed reservoir, radiation to the fixed
  ambient with the exact secant coefficient (plant: one fixed at rest); evaporation is booked by warmth's exchange (O277). A
  joined body's skin, its profile solved by tissue at step 3 of the join tick from the archetype's initial exchange,
  doesn't move in its first second at ambient (PH2-N3; plant: land a zero exchange on that step); a checkpoint taken
  on the join tick restores bit-identical (Wire W-2); the join term closes the ledger at join (delta Physics N1); a data test holds each archetype's
  initial exchange to warmth's steady value. With effectors fixed,
  the two-node steady state in closed form. `bodies.md` §11's worked figures (13.3 kJ/K skin; now in
  `reviews/bodies_code/pr3_heat/`) are re-derived for a node over the deepest depth and the partitioned scheme
  before measuring (B30; owner-sections delta N-2). The stand-in reads
  only perceivable fields, one tick late as an agent does, from the store step 3 leaves (D3; plant: the tick's start goes red), and (plant: a
  non-perceivable read handed to `ControlStep` goes red); its read through the rows' pooling, units and rounding is
  a strict red gate, reason "The SEM stimulus laws step (checklists.md)", `raises=` narrower than a missing
  module, flipped by "The SEM stimulus laws" row below (O277 amendment 6). 3b freezes `tissue_temperature`'s valid
  range and rounding (`sem_stimuli.md` §2.2): the rounding derived from the skin solve's error at the step, written
  before measuring; the depth named with a citation, or the surface node named as the nearest representable depth
  with its offset in mm, checked by a Bio-faithful reader. 3b freezes `core_temperature`'s valid range and rounding likewise, derived from
  warmth's core-node solve error at the step, written before measuring (O278 amendment 2); agents part 1 starts once
  both rows are frozen. O277's
  mechanisms: the stand-in is Gagge 1986's two-node control (O277 amendment 8) (skin blood flow a ratio of the warm core and cold skin
  signals, shivering their product, as Gagge combines them, BF-8), set points and
  gains in `warmth.yaml`'s `stand_in`; tissue reads every exchange registered into `tissue.skin` and none by name
  (plant: a second test-only exchange is summed), in sorted key order (plant: three exchanges, need order reversed,
  bit-identical); an exchange is J per landing (plant: a cadence-N writer's exchange lands all its energy);
  `warmth.skin` is saved and digested (plant: drop it from the checkpoint, and the restored run diverges); a need
  file v2's `exchanges:` target that isn't a body-law field is refused. O274: body irradiance is its own unfunded ledger term, and the `bodies` ledger closes with it (plant: double
  perfusion near a flame goes red); world plus bodies without it is a strict red gate (narrowest `raises=`) in a
  named fire scene with a derived tolerance, naming 6.1b's χ_r split, and a Known gap carries its number per body
  and per scene (PHYS-4: 12 bodies on a 1 m ring create about 109 kW at ε 0.98, 46% of the source's radiant output). Radiation's integrated coefficient is
  validated against de Dear 1997's whole-body h_r 4.5 W/m²·K (O279) at de Dear's conditions and area basis, its
  tolerance derived from de Dear's scatter before measuring (delta Physics N3), a Known gap if it misses (predicted
  1.30–1.37×). The sweat gap's number: the commanded latent loss against E_max at 100% relative humidity at the
  stand-in's set points (delta Bio-faithful N3). Deferred here by the delta round: whether a landed exchange enters
  at tissue's first substep or spread over the step, stated with the partitioned scheme's term (Physics N6); the
  lag counted in the writer's or the target's steps (Architecture N5); the stand-in sampling every tick where Maxim
  under D14 acts at the cognition rate, named an ANALOG beside the read rule (Bio-faithful N4); per-point convection
  against de Dear's per-segment values (PHYS-7). O276: `blocked` and
  `blocked_at` refuse a head above the extent's top; `room_for`'s top-face skip becomes an assertion only once every
  vertical move is shown to pass the top test: a posture change, a join's spawn and a re-rest onto a raised support
  near the top, each tested refused or held (PHYS-10), else the client can crash the server; the goldens don't move.
- **The core node** (§3.1; N-F2; `bodies.md` §11): its transient against the two-node closed form, the law's step
  refined apart from the tick through `simcore.verify`, the bar (Δt/2)·∫|T″| dt for a first-order step, order 1
  observed, the exchange's one-law-step lag refined with the step and its own term derived before measuring (O277
  amendment 2a); plants: a 10× capacity, and a cadence-N law stepping one tick, each go red (the steady state catches
  neither); drop the metabolic source, and the `bodies` ledger's residual goes red.
- **Posture, gaze and the effector kind `regulate`** (W12, §3.1; `bodies.md` §6.1, which moves breath to the air
  need): stage-1 integer checks, ceilings per `bodies.md` §6.4, a gate-registry row each, every rejection path
  tested, a Hypothesis "never crashes" property; plant: a non-integer gaze is refused `not_int` and the world
  advances (W-N4). `regulate` is refused `no_regulation` until a body declares agent regulation.

**From the bodies design (`../design/bodies.md`), each citing its section:**
- §2: need order forward and reversed is bit-identical; a checkpoint mid-walk restores to the live run's next tick
  (motion state is saved); a body field changed through the window changes the digest (no stale rehash key).
- §3.2: grid-dependent posture outcomes agree at 0.2 / 0.1 / 0.05 m: `space_taken` for a change under a ceiling,
  per-point flux on a crouched body behind cover, each scenario placed more than one coarse cell (0.2 m, the surface
  quantisation) from its threshold, the band inside gated with an outcome margin; the predicate uses the posture's
  height and reach its shoulder sites and `reach_m` (plants: standing's height while crouched; reach measured from the
  axis segment, which a point above the head, beyond `reach_m` of both shoulders, turns red); the loader refuses a step
  not below the radius, a posture whose site points differ, and one without both shoulder sites or with a `reach_m` not
  above zero (done, PR 1, `test_body_spec.py`); a posture change replans a live path on its grid.
- §3.2 and O194: `reach_m` and the shoulder sites' heights come from a cited anthropometric source, its percentile and
  population named beside each number; a standing body's `reach_m` is below its shoulders' height (the loader refuses
  otherwise; the loader done, PR 1; the lean and crouch open, O214 R1 and its Known gap), so a floor point beside its
  feet is out of reach standing and in reach crouched (R4); a held item leaves reach unchanged (R5).
- §3.3: a gaze past the archetype's range is refused, never clamped; (0, 0) looks along `facing`; walking turns
  the gaze with `facing`.
- §4: an authored scar is refused as reserved (done, PR 1); appearance fields are registered not perceivable (plant: a
  stimulus model reading one fails the leak scan); a session that connects after a join gets every appearance row.
- §5.1 (done, PR 1, `test_item_types.py`): the item-type loader refuses more than three acts, a non-held act, more than
  one consumable, a unit outside the vocabulary; every rejection path tested, with a gate-registry row.
- The unit vocabulary (`sim_core.md` §6, O176; done, PR 1, every format, the wire's and the frames' units by
  `test_formats.py` (O214 R3), `test_fields.py`, `test_needs.py`, but for stimulus rows, `phase1/agents`):
  `fields.UNITS` lands here, its first checker being this loader, and holds every unit 5b carries (the registry's,
  `celsius`, `mm`, `mrad`, CIELAB hundredths, `index`, `flag`, each consumable's); `fields.md` prints it; the item
  loader, need files and stimulus rows take units only from it (plant: a unit outside it in a need file fails).
- Item numbers (`bodies.md` §5.1, O176): `content/items/type_index.yaml`'s loader refuses a type the list lacks and a
  duplicate name; a test holds the list to a committed golden that only ever grows at its end (plant: insert a name
  mid-list) (done, PR 1, `test_item_types.py`); `held_type` and the items table's `item` column carry the same number.
- §5.2: every `grab` and `drop` refusal in check order, each changing nothing; two `grab`s on one item in one tick
  (the second `no_item`), and a `grab` then a `drop` in one tick (applied); a point on a cell face takes the positive
  side; a dropped item rests within one cell (dx) of its authored support at each grid, and re-rests when an imagined
  object removes that support; no SEM entity the bridge builds is `acquirable`, and no bridge affordance named `pick_up` or
  `drop`, nor `use`, carries a `target` or `object` parameter (scans over built entities and affordances).
- §5.3: `empty_handed`, `act_not_offered` and `item_spent` in order (a kindle's first is its igniter's); an extinguisher's
  charge falls by its per-act amount on each applied `douse {point_mm}`. At `phase1/agents`, which builds receipts: layer 6's
  mapping of the held acts' and `regulate`'s refusals (`sem_stimuli.md` §6.2), each case tested; T11
  sweeps a grab at each target variant, then each held act.
- §6.1: the vocabulary refusal reads a log v2 fixture with `vocabulary: 0` and names `vocabulary` (plant: delete the
  check); the bridge's `ignite` and `extinguish` are gone; a crouch and a step in one tick step crouched; an act in its
  actor's `leave` tick is `no_body`.
- §7: a session gets needs rows and `charge` for its own actor and held item only, others' `charge` as −2³¹ (plant:
  send another's); a leak scan fails a perceiver that reads the needs table, appearance or `charge` (the held-thing
  rows excepted); the tables' bytes are a B5 meter.
- §7.1, the `bodies` message (`client_rendering.md` §4.1, O172 R4; delta1_client D1-C-S3, D1-C-N3,
  delta1_wire_integrity S5, S6): a round trip and golden wire fixtures in the shared manifest, read by
  `tests/test_wire.py` and `test_wire_fixtures.gd`; `welcome`'s layout, radii and acts by kind name; refusals in
  both decoders for a posture, item or store index past `welcome`'s list, `actor_id` not rising, a `holder`
  naming no row, a short or overlong message, a `regions_version` ahead of the map, and `i16` and `i32` at their
  extremes; the check order stated once, in `grammar.py`'s docstring; the v0 wire fixtures kept as protocol-refusal
  fixtures and a `hello` at `protocol: 0` refused, never rewritten in place; the parse cost per message a B5 meter
  (D1-C-B1's 4.45 ms JSON header as the baseline). Step 7 sends it (its checklist).
- The held-thing rows (`sem_stimuli.md` §2.2, O174): `held_type` and `held_charged` reflect step 1's grab, drop and
  act of the same tick; `held_charged` is 0 exactly when `item_spent` would refuse that act (plant: a level instead
  of the flag fails the leak scan).
- §8.2: a need file's every rejection path (unknown unit, missing bounds, a band with no hysteresis margin; done, PR 1,
  `test_needs.py`);
  registration, in code, refuses an unknown law name and a coupling that declares an effector write; a store past its bound after a law step fails loudly; a `linear`
  sink stops at an empty store; a cadence-10 law reads a square-wave effector's integral (plant: read its value at the
  law's tick); warmth's exchange `warmth.skin` closes the `bodies` ledger (plant: compute perfusion in tissue too; O277); a
  literal need, store or effector name in a consumer fails the lint.
- §8.2, couplings (delta1_determinism DD-S4, delta1_architecture DA-S2), with the first coupling: they run after the
  need laws; need and coupling order forward and reversed is bit-identical; each coupling's name, version and
  cadence are in the header; the world reads `data/needs/couplings/` through its own gate, and `read_need_documents`
  admits that one directory, which it refuses until then (3b delta 1, Architecture SF-1).
- §8.4 and `sim_core.md` §6: a test-only need, a module passed in its test's `NeedRegistry` at construction, reaches
  the needs table and `welcome`, the header's `registry` digest, member 8 and replay, bit-identical, and runs past
  its depletion; constructing without it changes the `registry` digest and refuses the log; `fields.md` is generated
  from the shipped needs only.
- Ownership (`boundaries.md` §6.4; delta1_executor DE8): the store's writer scan is built from that table alone,
  couplings and the save's loader included.
- Refusal classes (delta1_determinism DD-N2, delta1_wire_integrity N3): `duplicate_id`'s new stage-2 producer joins
  §6.3's class-string moves.
- Scene v2 items (delta1_wire_integrity N2): the code and stage that refuse an unknown `type`
  and an `at_m` inside a solid cell, each tested; member 9 seeded at construction, before step 2 first rests an item.
- Digest bytes (`sim_core.md` §9; delta1_wire_integrity N1): members 7 and 9's row and trailer bytes, held by the
  `v2/` golden.
- Not 5b's, tracked here: whether a refused agent build is a `join` line plus `agent_failed(build)` or its own stamped
  line (`boundaries.md` §6.2; trigger: `phase1/agents`, owner-sections delta S3); a regulated body's effectors when its
  agent is inert or failed (delta1_bio_faithful D-BF4): O214 R2 sets their value (the archetype's initials); open is the
  residual, a failed worker's body back on fixed initials, not regulation, under heat or cold stress, and per-body
  against per-need regulation (trigger: the first body that declares agent regulation, M20, OD-C12); the douse Known gap
  names NPCs too and runs in its window seed no lived memory (D-BF5; trigger: the first seeding of NPC memory, Phase 4).
- From PR 1's review (`reviews/bodies_code/pr1_data/`), each with its trigger: a join's body instance at the
  header's version, not an inline one, settled before join lines are golden-fixtured (Wire S4; PR 2); a join's
  initial stores held to the registered needs' stores and bounds, refused at stage 2 (Trust S6; PR 3's registry);
  a law's `cadence_s` a whole number of ticks, refused at registration (Trust N5; PR 3); the tissue node's capacity
  (about 72 kJ/K over 2.007 m², unverified) in O201 R2's Known gap, and the archetype's mass beside the core store's
  84.6 kg (O279) (Physics SF4, note 1; PR 3); no need law and no stand-in reads a band, and no plant law reads `stand_in`
  (plant: a recording reader; Bio-faithful SF-2, SF-3; PR 3b, O263 R3); a per-archetype floor on `metabolic_rate` at basal
  (Bio-faithful N-2; PR 3); the 58-point count converged before a region outcome is gated (Physics note 2).
- From PR 1's delta round (`reviews/bodies_code/pr1_data/delta_*.md`), each with its trigger: every archetype that
  joins has an initial value for every store and effector of every registered need, refused at the join (Bio-faithful
  SF-B, Executor X2; PR 3's registry), and the `metabolic_rate` floor covers its initial too (Bio-faithful N-2); a
  need's law version cross-checked against its registered module, beside the unknown-name refusal (Architecture N2;
  PR 3); which units a store, effector, parameter or consumable may take, so a count (`characters`), `-`, `id` or
  `K, quantity` can't be a charge (Architecture N5, Trust N3; PR 3's registry, and item types with it); `inputs` as a
  `body-protected` importer (Architecture N-b; ruled by O221 R2, landing in PR 2); two archetype or item
  files whose names differ only in case on a case-folding disk (Trust; PR 2's content store); the epidermis's 0.1 mm
  against Torvi's 80 µm and the 1.4 m/s walk read at their sources (Physics N7, N8; PR 3's validation); PR 2's grab
  tests put an item at the crouched floor band's far edge, about 0.42 m from the feet's centre, as well as at 0.3 m
  (Physics delta note); the reach envelope's shape (O214 R8; ruled by O221 R1: two spheres, the Known gap stays).
- §12: the v0 and v1 goldens migrate, are refused by vocabulary and stay committed (O191); the `v2/` golden is
  recorded on CI's Linux image; each break is named in the commit.

Landed in PR (2), `phase1/bodies-state` (O201 R4; its review and O224 in `docs/design/reviews/bodies_code/pr2_state/`):
the actor table, body motion, the walk grid and A\* and the "move bodies" stage, with walking held across the three
grids outside O224 R1's band; `move` and `move_to` as intents; the per-tick body table and the publication rule; the
pilots table, `path_version` and the refusal of a tick past 2³² − 1; the lifecycle kinds, keyed and digested (O221 R3),
and what `agent_failed` does to a body (O224 R2); intent log v2, its v0 and v1 migrations and goldens, and the `v2/`
golden; held acts, kindle's interim deposit and pilots, `regulate` refused; the planning meters (`WorkCounters`). Still
open in step 5b: body heat exchange and radiation (PR 3b; `body_points` and the first per-tick law are 3a's); the
dial-invariance test; the first golden with non-null `lanes` and the lane difference on a raising tick; the pilots' wire
`i32` and the protocol bump (PR 4); the content store's case-folding check; the hollow-centroid red gate still uses
`ignite` until 6.1b (three moved to `kindle` in 3a); the motion property test (every per-tick step passes the predicate)
and "at most one plan per actor per tick" as a check (Performance S3); the host's actor-id counter, whose module had no
caller and went (Executor N6), until step 7's host joins bodies.

Deferred from PR (2)'s review rounds, each to its PR (`docs/design/reviews/bodies_code/pr2_state/fold.md`):
- **PR (3):** the four `ignite` red gates' precondition (Physics F6); `Applier.apply` made private and `_body_act`'s two
  dispatches made one (Architecture N2, N3); the `v2/` golden's re-record reaches a replan, a slide, an expiry and a
  re-rest (Determinism N1); the body layers' `sem_stimuli.md` §7.3 seal; the third kindle-limit check (Executor N3);
  a plan past a crater arrives at 0.05 m as at 0.2 and 0.1 m, flipping the strict red gate
  `test_rest_cross_grid.py::test_a_planned_walk_past_a_crater_arrives_at_0_05_m_as_at_the_coarser_grids` (delta 3
  Physics; owner, 2026-12-21).
- **PR (4):** the header's version and vocabulary paired (Trust N3); `TickRule` admits by kind, not by word (Wire N1);
  the `bodies` members of `checkpoint.py` and `frames.py` typed, removing their `TEMPORARY(phase1/bodies)` markers
  (Architecture S4, D5); the store writer scan (A3-S6) holds every writer of the body store (Architecture D4);
  `Frame.bodies` made required and `part.py`'s default `BodiesPart` tables removed: no shipped code builds them, and
  until then only `test_frames.py::test_the_feed_publishes_frames_in_order_only` covers them (6.0b PR (3) mini gate).
- **The B5 budget pass:** the walk-grid cache rebuilt on a rollback, `Solids` built for a world with nothing to place,
  no A\* expansion cap below the grid's nodes, the predicate's cost per body, and `clear_calls` counting segments, not
  samples (Performance N1–N4, delta N2, N3).

Deferred from PR (3a)'s review round, each to its trigger (`docs/design/reviews/bodies_code/pr3_physics/fold.md`):
- **PR (3b), with warmth:** a need's step split into plant and stand-in controller, each handed only its part of
  the file, with PR (1)'s two deferred Bio-faithful tests, no law or stand-in reads a band and no plant law reads
  `stand_in` (O263 R3, Bio-faithful S3; done, aae00927, structural: neither step type carries them); a need field
  declared perceivable through its own module (O278), for
  `core_temperature` (Bio-faithful N1), and `tissue.skin` through tissue's registration, citing the slower-surface
  Known gap (BF-12); every digested `body_points` field is `<f8`, a non-`<f8` field refused at registration, each
  member-8 array named for its field, in registry order as `sim_core.md` §9 owns (ARCH-15, Wire W-8, WS-1); a v1
  archetype file refused, not migrated, and where the thermal fields sit in its schema settled before it changes
  (Wire W-7); the current `v2/` golden kept, renamed, as a refusal fixture beside `alley-raw2.log` (Wire W-6); from O25's status check
  (`reviews/bodies_code/pr3_heat/status_*.md`): a `tissue.yaml` key edited refuses a log on `content` (W-1); the
  J-per-m² initial matches warmth's steady value only if that value per m² is equal at every point, else the data test
  is per point, at named conditions (W-3, Physics); dropping tissue's reset from its declared writes goes red (W-5);
  §9's member 8 says "named for it" (W-8); the join term's reference point; tile §2.1's 260 W retaken at 34 °C; the
  named fire scene checked not to overdraw, and the O274 gate's reason naming the open overdraw question; the stand-in's
  read tick stated in `sem_stimuli.md` §4.1, its owner for reads; a per-term ledger plant holding perfusion apart from
  evaporation; a fixed starting guess for the join-tick solve; whose step the core-node lag counts; the stand-in's red
  gate reaching its bar without `reduce.py` (a missing module is not its `raises=`) and citing the step by name, not a
  line; a whole-body `thermo_skin` binding required at M20; de Dear's per-segment values read past the abstract; the `v2/` golden re-recorded on CI's image with warmth registered, so a
  cross-machine comparison reaches the need laws, the couplings and member 8 (Determinism F4); member 8's form
  decided before that re-record, since its record rows cost about 40× one array's bytes (Performance N4; ruled
  `<f8` arrays under raw-3, O275).
- **The irradiance PR, stacked on PR (3b)** (O238; owner, 2026-12-24, relayed: "agreed on splitting irradiance out, at
  the prompt for 3b"): body irradiance leaves 3b, which ships O274's `irradiance` term at zero behind the strict red
  gate `tests/test_warmth.py::test_a_body_beside_a_fire_books_the_radiant_flux_it_absorbs`, and builds no χ_r file.
  This PR builds `radiant_emitters`' first writer (each heat source's χ_r·P), `core/body/irradiance.py`'s per-point
  flux from a point source, its closed-form and cross-tier tests, O274's world-plus-bodies red gate in a named fire
  scene with the overdraw check and question listed under 3b above, and the PHYS-4 per-body Known gap, and it flips
  3b's gate. This PR, or the first to add a second body law or body-field writer, revisits `store.py::BodyField.law`
  (its first writer) and `simulation.py::_body_laws`' hand-built `Tissue` (3b AD-9, deferred by its Architecture
  reader). Open owner questions: χ_r's value and tag (NIST TN 2314's Douglas fir trees, 0.29 ± 0.10, read at
  source, tagged engineering; or 0.3 unsourced; either with a Known gap spanning about 0.15–0.45) and its data file;
  whether occlusion ships in it or as a strict red gate and a Known gap.
- **PR (4):** `held_type` and `held_charged` with their writer, their storage and their first reader (O263 R2); the
  header's 64-law cap refused at registration, not at the first log (Wire N4).
- **The first stimulus row that reads a `body_points` field** (the tissue row, or 3b): store laws declare their store
  reads apart from their cell reads, the producer closure uses both, and the store's read is gated on them while
  narrowed (Architecture A2). The row reads its quantum (O278 amendment 3) from the one place the quanta's derivation
  test in `tests/test_warmth.py` also reads, so editing either turns a test red (3b delta-1 Executor N1). The models allowlist
  (`sem_stimuli.md` §7.3) lands with it and settles `CORE_TEMPERATURE`'s import of warmth's core field, which the
  allowlist would refuse (agents part 1, ARCH-6).
- **The first receipt for `imagine` that depends on its target:** `room_for`'s `space_taken` tells a body or item
  from terrain by its field and text, which names the actor; make the two refusals one (Wire N3).
- **Save v1:** `NeedRegistry`, checkpoint state today, becomes frozen data plus module names, not a shared mutable
  object (Architecture N2).
- **Open for 3b's design, not ruled (owner, 2026-12-23):** whether a body may stand with its head above the
  extent's top. Tile §2.3's predicate tests the extent in x and y only, so a body can stand on the top cell layer and
  rest an item on the top face; `room_for` skips such a point, outside the world (delta Trust TB2-1).

## Step 6, fire (D30, T13; `tile_and_client.md` §5)

**Superseded (owner, 2026-11-20).** Step 6 is the ladder of `fire_model.md` v2, built from `fire_solid.md` (6.0b,
6.1) and the later rung designs. The list below is kept as the record of what the tile spec asked; each item is
answered, replaced or carried by those documents (their §10 and §7 tables).

**6.0a built (`phase1/fire-data`; fire_solid §5.1):** the four files at v0, their loaders, `FuelCatalogue` and its six
refusals, the reserved fuel tables, units and provenance on `Field`. Chemistry v1 built (`phase1/chemistry-v1`,
O179, O190): the chemistry at v1 (transitions, RAMPs, thermal properties, cited compositions, species' c), the
closure checks with Kirchhoff, retention caps, the cutoff bounds and `node_count`; its review is
`docs/design/reviews/chemistry_v1/`. The validity floor built (`phase1/validity-floor`, O197): chemistry v2, each
reaction's `t_valid_k` with its rate exactly 0 below it, the truncation bounds and `Feeds.largest` retired,
`cutoff_truncates` classed `retired`; its review is `docs/design/reviews/validity_floor_build/`.
From step 6c's review: `inputs.build` judges `FuelCatalogue` and then drops it; 6.1, the catalogue's first reader,
takes it from `WorldInputs` rather than judging it again (Architecture A2's residual).
From 6.0b PR (2)'s review (`reviews/fuel_objects/store_*.md`), for the solid's build (6.0b PR (5), 6.1):
- **P3, the last node:** `node_thicknesses_m` keeps the remainder whatever its size: 64 nm behind a 13.6 mm node
  in the board fixture (354 of its 45,001 admitted depths end under 1% of the node before), 0.87 µm behind 5.47 mm
  in the stick fixture (140 of 18,001). Before the
  conduction step, test its stability at the smallest remainder or merge a remainder under a stated fraction into the
  node before it, and compare with FDS's own cell rule for §4.6.
- **P4, a rod's ends:** a rod's two end discs belong to no segment, 40% of the side area at the stick fixture's
  shortest, thickest rod. The skin (PR (5)) says whether they exchange heat, and the area ledger counts them or names
  the omission.
- **Pe1, shell volumes:** `test_a_rods_nodes_as_cylindrical_shells_hold_its_volume` computes the shells itself, so a
  planar node volume in the solid law would pass it. The conduction step takes node volumes from one `fuel_geometry`
  function, and the test reads that function.
For PR (2)'s own remaining commits (the delta round, `store_delta_*.md`, Ad3, Wd6), each a test where it lands:
- **Simulation owns the store:** done. The world holds it (fire_solid §1.1), built from the catalogue
  (`FuelStore.of`, A7); construction commits its draft, and a checkpoint carries its snapshot (Wd6). Readers get a
  snapshot (`World.fuel`, O290), never the store.
- **The digest commit (after O275):** done (`sha256/raw-4`, O219). The registry declares Topology the fuel tables'
  writer, `FuelDraft.append` takes its token and `fuel_pending` retired (A2). Member 10 holds every fuel column, the
  counter, the surface and the version, keyed on `FuelStore.version` in `StateDigest.rest` and `update` (Do3), so a
  restore refuses a forged column, counter, surface or version, with or without its documents (Wo1, Wd1, Ad3); the
  hash-seed test's fuel scenario reads the tick digests (Do1). The fuel catalogue is required (`from_scene`,
  `World`, `Checkpoint`), so every world holds a store and fuel-less worlds of one catalogue digest member 10 alike
  (Ao2, O290); a checkpoint without one is refused, documents or none (Wd2).
- **A loader of stored fuel tables (checkpoint, save):** the nodes' density width and an unknown stored kind
  (`placement_of`) get coded refusals, and their gate rows move from `no input` to `meets` (Td2); a stored
  checkpoint without a fuel store gets one too (Wd2; in memory, restore's type check refuses it since the digest
  commit).
  It builds the stored `FuelSnapshot` and its `WorldLimits` through their constructors (`WorldLimits.from_document`),
  never past them: `Simulation.restore`'s type check refuses a wrong type, but a value forged past its constructor
  (`object.__new__`) still crashes its comparison (a test: a malformed stored limit gets a coded refusal; Te1).
  The raw-4 round's deferrals that fall here (`reviews/fuel_objects/raw4_fold.md`, "Deferred"): the store's limits
  and components outside member 10 (Dr3), `Tables` rebuilt without a stored overlap index (Tr3), and a `Tables`
  with malformed columns refused, coded, before the store is built (Tr4's rest). It builds `Checkpoint` and each
  `Member` itself, so restore never compares through an `__eq__` or a `check` the stored data brings (Tx3).
- **PR (4a), the composed window (O290; Ao1, To1; owner, 2027-01-02, split PR (4) in two):** the store's window,
  `FuelStore.drafting`, replaces its public `draft` and `commit`: it commits its own draft only if its body returns, one
  at a time, so a rolled-back draft never commits later (Tx1). `World.writing` holds it around the grid's window and
  construction around its own; `tests/test_ownership.py` holds its callers to those two, and `constructed`'s and
  `check_documents`' to `Simulation` (Ad1, Ar5, Ax1; a module's own `__all__` is no reach, 4a's delta 1, Architecture
  N-A2). The world's window hands its draft to no one yet: 4b's `imagine` is its first writer. Ar4's rest keeps its
  trigger (the next part's type check, or the size lint).
- **The store's state, beyond its source scan (4a's delta 3; stopped there by the coordinator's stop rule,
  2027-01-02):** `test_the_stores_tables_and_version_change_only_in_its_commit` holds `fuel.py` alone. Open, each with
  no writer today: another module writing the store's fields by reflection (`vars(store).update(...)`,
  `store.__dict__[...]`, `object.__setattr__`), which ruff's SLF001 does not flag (Executor E7, Wire W3-1); a string
  `getattr` written inside `__all__`, which ruff's PLE0604 and B009 refuse in the gate (Executor E8); a store method
  calling its window's hooks directly, past the one-owner check, which still changes tables only through
  `FuelDraft.append` and Topology's token (Wire delta 3, not raised); and a name computed at run time. Trigger: PR (4b),
  when `imagine` becomes the store's first writer beyond construction: scan all of `src/` then, with a per-module
  allowlist.
- **PR (4b), inserts into a restored store (`raw4_fold.md`):** an `imagine` into a store restored without documents
  meets Dr3 and Tr3, and its world may lack the ambient cap (Tr6).
- **PR (4b), the world window's first writer (4a's round 1):** a `Simulation.step` that rolls back and retries while its
  fuel draft holds an insert leaves the store, its version and the digests as an uninterrupted run's (D1; its reader's
  probe, as run on 4a's folded code, is a verified candidate: `reviews/fuel_objects/window_4a_delta1_determinism.md`,
  "The probe, for 4b"). An asynchronous interrupt between the grid's commit and the fuel's would leave a region whose
  rows never landed; the sources share the gap today (D's note): say whether that is accepted or closed. With its first
  writer, `World.writing` yields the fuel draft, and the tests that reach the draft by wrapping `FuelStore.drafting`
  (`_six_sticks_world`) take it from there instead (O301; 4a's delta 1, Architecture N-A4).
- **PR (4b), `imagine` and the variants:** a spec passes the range check before its object is built, or a size past
  the range reaches `node_thicknesses_m`'s invariant (Trust delta); a recipe with a variant whose loading isn't
  written tests `initial_density`'s default (E7).
- **PR (4b), the fuel refusal codes' numbers:** a code's number in member 5 is its place in `RefusalCode`
  (`tick_digest.REFUSAL_NUMBER`). The merge of #198 into #200 put main's `bindings_invalid` (65) before the nine
  fuel codes, which moved to 66–74; none had reached main, and no tick could yet record one. `imagine`d fuel makes
  them tick-recordable. Until #200 is on main, main's codes go before them in any merge; once it is, their numbers
  are frozen like any other (review As2).
From 6.0b PR (3), for 6.1:
- **The ambient guard** (`fire_solid.md` §3.1; the owner, 2027-01-01, moved it here): it lands with the first law that
  moves an object's heat; in 6.0b none does, so it couldn't fail. Read literally ("each law's power") it is red today,
  since heat conducts into air by design. The recommended "each source's power" misses its own failure, an object's loss
  written into air cells through `temperature` (review P1, A1), so §3.1 states it for every law within a step, each
  exemption bounded and contact held to solid cells (delta D-S1, D-N1, N2; delta 2, D2-S1, D2-S2). The owner ruled its
  core, 2027-01-01 (every writer of temperature but conduction and the fallback puts zero power into air); its bounds
  (within a step, conduction's zero sum, an act's source, contact on solid cells), the reviews', the owner confirmed the
  same day (delta 3, SF3). Prove it by sending an object's loss to air cells through a second law (the solid's), a new
  term of heat, conduction and a source's fallback; "a source an act made" needs a scan of `HeatSource`'s producers.
- **No shipped fuel before PR (3)** (the coordinating session, 2027-01-01): the first shipped placement of fuel, a
  scene with `fuel:` entries or PR (4)'s `imagine`, lands after PR (3), which refuses acts and readings on objects
  and keeps them out of `kindle`'s targets (delta NIT-1).
- **Mid-tick fuel** (review D2, E5; 4a's round 1, C1, A2), for PR (4b): `_check_region`, `_on_region`,
  `Frame.object_only` and `_body_act`'s kindle exclusion read the committed store, so a fuel object inserted this tick
  is `region_gone`, owns by its box and can be a kindle's target until the tick ends (delta 3, SF1). Read the draft's
  tables once `imagine` inserts fuel mid-tick (owner, O301: option (b); trigger PR (4b); test it there on the real
  path, an `imagine` that inserts and a read in the same tick, never a planted draft). Then a tick whose publication raises leaves the last frame behind its
  store: restore still accepts it when the object's region was named in that tick too, since the frame doesn't name
  it, and refuses it when the region was named earlier (delta DW-2; delta 2, N-1). An entity or instrument built
  before its region gained an object row keeps reading cells (review W-4): decide both with it.
- **`held.M_PER_MM` reads backwards** (delta 6, N1): it holds millimetres per metre. Rename it when 6.1b rewrites
  `held.kindle`'s sphere deposit, which is its one reader.
- **Kindle's target** (review E1, T3): PR (3) keeps object-only regions out of `kindle.target`'s candidates and refuses
  a point a fuel object's shape holds, `object_only_region`, rather than passing it to the cell region behind (owner,
  2027-01-01; delta 3, NIT 1); 6.1b's `torch_pilot.md` §3 rule replaces both and judges an object's own face.
- **No entity for an object-only region** (review Bio SF1, delta S2): `to_maxim_entity` refuses one
  (`object_only_region`, `fire_solid.md` §2; owner, 2027-01-01, over building an empty entity); the agent line's
  entity builder (`sem_stimuli.md` §6.1) follows the ruling.
- **A blow felt as contact** (review Bio NIT 1): a strike a fuel object stops is refused `not_on_region`, felt as
  `accepted`; once a touch row exists, say whether it is felt as contact.
- **Strike ownership as shapes change** (O299, point 6): whether an object owns by its receding shape or mass, and
  whether a burnt-out object owns anything; until then it owns by its placed shape in every state.

**Added by D-B2 (owner, 2026-11-22):** the fuel geometry's segment rule, slab face and rod origin are answered
(`fire_solid.md` §1.1–§1.2). The torch's Phase 1 pilot is `torch_pilot.md`'s, built as 6.1b after 6.1 and before
step 8's exit script. Its tests to write (mechanisms deferred here by the review, `reviews/torch_pilot/`):
- the target: ties, beyond 50 mm, edge and corner faces, a burnt-out row, an object `imagine`d earlier in the tick
  included (O216), the slab-on-floor contact line, one call site (§3); the catalogue's refusal of slab recipes ≤ 2 mm;
- the overlap: its closed form against fine quadrature at asymmetric offsets, and its conservation (§4.3); its cache
  keyed with the object's geometry, or geometry held immutable while referenced (D2-S4);
- the lifecycle: `end_tick` on and off a physics tick, a `leave` at L ≡ 1 (mod `physics_every`) and one after the
  last covered step was integrated (D2-S1), a `leave` in the `kindle`'s own tick (W2-S5), and a `kindle` at `end_tick`
  (§2);
- the query's layer (`core/fuel_geometry.py` imports nothing above layer 2) and one point ranked alike for both acts,
  refused by `kindle` and broken by `strike` (A2-N2);
- the heat-source tests that drive `ignite` or `sources`, each deleted or rehomed by name; `douse` applied and
  fruitless (§9.4);
- two pilots on one part, applied in both orders; the digest rebuilt from tables and records equals the running one;
  stepped, unpaced and replay runs bit-identical (§9.3);
- the format and load refusals, with gate rows: `actions.yaml`, `torch.yaml`, the record (§2, §10); `actions.yaml`'s
  ceiling equal to §6's formula over the committed sets;
- §9.2's measurements: the flash band in D at three grids and three steps, the margins, e_dt and s_floor, with the
  interpolated beat times (§5); then D and the cap, committed before the graded run;
- the unpiloted-crossing count over holds, measured first. If it is zero for every hold, the pilot condition has no
  shipped-path deletion proof, and the design says so (E2-S3);
- flip `test_no_wall_holds_fires_past_the_measured_500_kw` (Known gap `fires-can-stand-past-the-measured-500-kw`),
  and rule whether a `douse` still ends a pilot, which O224 R3 made it do at 5b and §2 doesn't list;
- §9.4's controls, each proved by deletion: beat 8's by a flame flux on a part that isn't flaming (E2-S2); the face
  control's by projecting the disc, from a side point more than 1 mm below the top edge (E2-N5, D2-S3); the
  strip-halving times interpolated; and §7's strict red gate;
- a cell region destroyed to its last cell stays a candidate at every grid (TP10); U4 (`generation_harness.md`)
  judges ignition with §5's pilot condition, so a hold short of the band or a burnt-out target is no engine defect;
- a cell-target `kindle` deposits nothing and heats no air (§4.1); T11's sweep (`sem_stimuli.md` §6.2) covers it and
  the off-face case;
- the two delays for OD-A16 (§12): `kindle` to `t_flash` at the exit, with its spread, and the receipt to the first
  change in a declared stimulus row ("none" in Phase 1), recorded in the roadmap's OD-A16 row.
The save round trip and golden of the pilot record are step 9's (`torch_pilot.md` §2).

**Added by step 5a PR 4a's review (Exec S2; owner, 2026-11-22, `reviews/sim_tick/fold.md`):** a region destroyed by
strikes or burning is never "gone" today, because "no solid cell left" flips with the grid spacing (strike 29 at
0.2 m, 30 at 0.1 m on a 1.2 m wood cube). With the fuel and structure work: a destruction-based `REGION_GONE`
decided in metres (remaining solid volume against the authored footprint), gated with an outcome margin across
grids, and its refusal held by a cross-grid test.

- A short design note first, reviewed under the Physics lens, answering the final review (`reviews/tile_v1/
  final_physics.md`): FPH-B1 radiative transfer between slats inside the bed, plus the draught's air-supply loss;
  FPH-B2 the char-surface product (CO or CO₂) from a cited source, never chosen to make glow pass; FPH-B3 ignition
  and flame spread from a reconstructed sub-cell surface, not a cell mean, with the convergence test as its proof.
  The honest expectation: glow may fail (570–840 °C against 625 °C); then it goes to the owner, and nothing is tuned.

- 6a open-air loss, 6b a 1 mm surface skin, 6c the porous fuel bed (m'' = q''_net / L_g), 6d char oxidation
  (D30).
- `tile_and_client.md` §5.1's constants, each with a provenance row, and the no-fitting rule (DPH-B1); the
  pre-registered failure path to the owner.
- The ledger with `sources`, Δ(skins), `plume_convective`, `flame_radiative` and the deposit test (DPH-S2); the
  flame-radiation Known gap with numbers (DPH-S1).
- `kindle` (vocabulary v1) and the torch band measured at three grids (PH-S4, PH-S5).
- The 0.05 m reference run; V_floor at a fixed 900 °C contact, non-circular (DPH-S3); the 1,300 °C and `crate_far`
  deletion proofs (DPH-B3); the red gate's flip.

## Step 7, `phase1/protocol`

- The `bodies` message (`client_rendering.md` §4.1, `bodies.md` §7.1; O172 R4, O175 R2; fold3_status Wire S5, N2): the
  push loop sends one per `tick` delivery, right after it; one pending per session under a stall (latest wins); a
  `path_version` never ahead of its `path_mm` (plant: drop the send; the client test sees no table).
  Each session's message is encoded for its own actor (`bodies.md` §7.2; 5b's encoder takes the viewing actor as a
  required parameter): plant, the push loop encodes one view for every session, and a two-session test sees the
  other actor's needs and `charge`. A session that connects after a join gets every appearance row (`bodies.md` §4;
  plant: send only rows that changed since the last tick, and a late session's test sees no figure).
- A stop is never refused (`tile_and_client.md` §3.4): fill the queue while paused, release, resume; the body is still.
- Perceivers read the `Frame` (tile §4): an adapter's pinned actor table at tick T is identical at 1×, at 20× and
  under a wire stall.
- Wire units (`sim_core.md` §6, O176): the registry's columns and `client_objects.md`'s take units only from
  `fields.UNITS` (plant: a column with a unit outside it fails the registry test).

Content identity's wire half, the spec ids in `welcome` and `regions`, is this step's; its tests are in "Content
identity", below, after the content store step.

Landed on `phase1/protocol`: the frame grammar and its extension rule, the six goldens and the decode and stage-1
rejection fixtures (both decoders read one manifest), the JSON pins (below 2⁵³, O59; integers only, O62), the
catalogue and its hash checked on every frame, `welcome`'s `build` and the version `error`, the handshake (Origin
capture, the token, caps, 1009), `HostOnly` with a guest-role view, and `player_text` (O61). Remaining:

- The host logs its session (6c; `sim_core.md` §14): it builds its world with `Simulation.from_documents` from the
  documents its file gates read (`read_yaml`, `read_recipe_documents`; `loaders.load_tissue` and `data.needs`, which
  have no `src/` caller until then, 3b round-1 Executor N3), and steps it only through
  `simcore.host.recorder.Recorder`, which closes the log when the world is stepped around it; a log that reaches its
  budget opens the next segment from a checkpoint (step 9). A test: a session over the socket replays tick for tick
  (`simcore.host.replay`).
  Carried from step 6c's delta round (`../design/reviews/intent_log/`), each with its test:
  - a read budget for a log or save loaded at startup, derived from the numbers in the known gap
    `a-hostile-intent-log-holds-its-reader-for-minutes` (B5; Trust C), re-measured with a committed probe;
  - `imagination.BUDGET`'s `max_primitives` ceiling, derived from the turn-time budget and the per-primitive cost in
    the known gap `an-imagination-budget-s-primitive-cap-can-stall-a-tick` (imagine budget review, Trust T1; DL2), with
    a test that a world's data past it is refused;
  - what a session does at the log's budget until step 9 opens segments, stated and tested (Wire D2);
  - a torn last line, from the first file sink and the first crashed live session (Wire N1), and `-0.0` once client
    positions reach a record (Wire N2);
  - live intents pass both `observed_tick` and `issued_tick`, never the defaults, on the host recorder's paths (BF3;
    the agent line's port is that PR's);
  - stage-1 intent parsing (`intents.py`) moves onto the schema with the wire format: until then it stays its own idiom
    (from step 3b);
  - identity as a typed value, not a dict, and `_laws` taken from `Physics` (A9); `observed_tick`, `issued_tick` and
    `Header(doc)` typed to admit only what happens (A13); `environment._blas` held to the 64-character wire-name bound
    so a long BLAS string can't make `header_of` refuse (Wire, N3's remainder).

- Region ids' exhausted-u16 refusal belongs to step 5a's Topology (owner, 2026-11-22); this step ships the u16
  `region` channel in fixtures and decoders only.
- B25's engine/game check, with the second engine file; `NetClient` (the engine half) names the game's
  `MAXIM_OVERDRIVE_TOKEN` variables, which that check moves to the game (Architecture N1).
- Fixtures for a frame after an `imagine` (a new region), and the head-of-line wait of a `tick` behind a 1.74 MB
  frame on localhost, measured (both cut from `client_rendering.md` §4 as tests to write).
- The strict red gate that refuses guest joins while real-Maxim NPCs are live, as the roadmap's Phase 4 assigns
  this PR (TB-B2).
- `intent_result`, `time_decision`, `seq`, `observed_tick` and events' `cause` (after step 5a's integer clock).
- The `regions` message (DC-B1); the fuel tables and fuel view
  (`client_objects.md` §3, `fire_solid.md` §5.6) with u32 and f32 in v0's dtypes, a cell channel's fixtures at a
  non-default scale (`client_objects.md` §7.1), the join cap counting fuel, the fuel view's leak test (`Observation`'s
  members pinned; `adapters.sem` never imports or reads it), the decoder filling `CellSnapshot` with v0's channels and
  the renderer's provisional `surface_glow` and `burning` reads deleted (B42; glow from `client_objects.md` §5.1's
  input), and `encoding`'s `glow` key retired with `docs/architecture.md`'s and the roadmap's mentions of it;
  `tick` as JSON with integer columns (DC-S9); events accumulated with a resync (DC-S4); `tile_and_client.md`
  §3.3's message table; `welcome`'s maps; a `snapshot` on join (WT-S6).
- The fuel decoder's world-extent check (`client_objects.md` §3.2; owner, 2026-11-22, review TB2-S2): fuel geometry
  outside the cell snapshot's extent is refused, as fire_solid §1.3 refuses it on the server; finite but huge
  geometry passes the client's checks until then.
- The fuel encoder clips `surface_temperature_c` to exactly [−273.0, 6000.0] (`client_objects.md` §3.3; both exact in
  f16, where −273.15 rounds to −273.25, which the client refuses), with a test against `FuelSnapshot`'s constants
  (fuel_leftovers AW-D1, D2-1).
- Deferred from the round-1 review (author-proposed; the delta round sets their status):
  - `dispatch` hands each message to the simulation lane through a bounded per-session queue (realtime_lanes_coop
    §4.1), never touching the world on the network loop (C3); the import contract `network-lane-off-the-world` fences
    only the server's imports, never the injected `dispatch`; trigger: this step's `intent_result`.
  - `simcore.protocol.messages`' typed messages fold into `core.intents`' one stage 1 for NPCs and clients (A8);
    trigger: step 5b's `move` and `move_to` intents.
  - `time.scale` travels as an integer rational, since O62 keeps floats off the server's JSON and `tick` echoes it
    (A6); trigger: this step's `time_decision`.
  - Guest text is judged by the interpreter's Unicode tables for unassigned code points: 5,812 pass on Python 3.14
    (16.0) that 3.12 (15.0) refuses (Determinism delta N3). Decided by agent line part 0 (`npcs_and_sem.md` §6.6).
  - Guest text's residual: a character that draws nothing yet no Unicode property marks passes until it is found and
    listed in `text_tables.NO_INK` (O70, O71, O72; found so far by names and review, never by rendering); trigger: the
    first guest text an NPC reads (`phase1/agents`), when a rendering test can measure ink over every code point.
  - What Godot 4.7.2 does at the 65th queued packet (`max_queued_packets` is 64), measured with a listener that
    sends faster than the client polls; trigger: step 8's live client.
  - `WireFrame.index(z, y, x)` and `CellSnapshot.index(x, y, z)` take their axes in opposite orders; trigger: step
    8's decoder filling `CellSnapshot`, which picks one.
  - Guest text's hidden channels, bounded but not closed (Trust D-N4, T3-N2, T4-S1): two Known gaps own them,
    `guest-text-carries-a-bounded-hidden-channel` and `presentation-selectors-and-joiners-carry-a-bit-or-two-per`
    (`docs/known_gaps.md`, RL6), each citing O73 for its bound. A message ending in spaces is refused, not trimmed; the
    `speak` step decides whether the client trims or says why (Executor E-N3); trigger: the first guest text an NPC
    reads (`phase1/agents`).
  - Open NITs from the review rounds, each a test or a code to tighten: a test that asserts the stage-1 fuzz's reach
    (Trust D-N5); `bad_version` naming its field alike on every path (D-N6); the client's code shape tied to
    `RefusalCode`'s spelling test (N-N3); a float of about a million digits, which the client's saturated exponent
    judges otherwise than Python, past every shipped cap (Wire NT-1); Godot's "Exponent too high" warning (NT-2);
    the client closing its own refusal with 1000 where the host uses 1008 (Client N-N2); trigger: this step's
    `intent_result`, which adds codes and a stage-1 path.
  - A test that a `welcome` and a `tick` at the world limits fit within the 64 KiB text cap (Architecture delta 3
    N-3); trigger: this step's `tick` and `welcome`'s maps.
  - A cap on connections that haven't sent `hello` (Concurrency N2): only local programs reach the port today;
    trigger: the first guest beyond the machine (a ruling under O155 (3), or Phase 9's design).
  - Every converter moves to `simcore.core.converters` and `Converter` is a closed union again (A7); deferred because
    it edits `scene.py` and the loaders, which `phase1/sim-replay` is changing; trigger: that branch's merge.
- The shipped path: the game launches the host as its own process (O155; tokens, the 0600 token file, `start`, the hello deadline and the
  session and guest caps read from `data/server/`, Architecture N5) with a `dispatch` for the
  messages after `welcome`, the live frame encoder reads published frames (their tick and region ids come with
  step 5a), and the client's scene owns a `NetClient`. Until then the server, `encode_cells`, `player_text` and
  `NetClient` run only under tests.

## Step 8, the tile (`tile_and_client.md` §6; `client_rendering.md` §4–§6)

- Line of reach (O237 R3), before the exit script: a held or body act's point needs a clear segment from the shoulder
  through non-solid cells, the target's own surface excepted. Flip
  `test_a_body_cannot_kindle_a_wall_s_far_face_through_the_wall` and close Known gap `a-body-reaches-through-a-wall`.
- The player's cues (`bodies.md` §1, §8.2; review C-S4): the display or slice 3, whichever is first, brings the
  bands' wire column with its first consumer, never a column with no reader.
- Bodies told apart by more than colour (`bodies.md` §4; review C-N4): the figure step gives each body a shape or
  marking cue, held by the never-colour-alone measure.
- The drawn figure follows `character_style_guide.md`, an input that rules nothing; the owner rules its §8 open points
  (the clothing palette, the second cue) before the figure step uses them.
- Direct control (O171 R3), in the client step that first sends a held thing's act, here unless an earlier step
  does: `client_rendering.md` §3 is edited in place, its left-click row (`move_to` leaves M1) and its F row
  (`kindle` is a held thing's act, T4) among them, and the exit script and its playtest use the new bindings. The author read an item type's act order as binding
  M1, M2 and shift+M1 in turn (moved from `bodies.md` §5.1); this step settles it.

- The game package and its `content/` (AR-S6).
- `NetClient.open` takes the host's address with its port and token (O155 (4)), its first caller `main.tscn`, and
  refuses any address but `127.0.0.1` until `boundaries.md` §5.3's bind changes (`client_rendering.md` §7.5), with a
  test for each refusal.
- The fuel-object pass (`client_objects.md` §4–§7). Built on `phase1/client-fuel`: the per-instance row texture
  with fixture rows past 2,048; the per-fragment segment lookup; the 2 px output floor; rod edge coverage in two
  passes (owner ruling 3); Phase 1 flames, gated by burnout and burn-through; §7.2's fuel checks, each proved by
  deletion. Built on `phase1/fuel-leftovers` (rulings in `reviews/client_objects/owner_rulings.md`, 6-9): rod colour
  in two passes, every core before any fade, so a front stick's outer fade lands on a rear rod at any crossing (D1's
  outer half, ruling 7), checked on rig and max by a bar from the coverage model (ruling 8); a splinter resting on a
  plank leaning to face the camera, checked against burial (C-S4: face-on, the slab's edge sine is at its floor and
  the growth largest; a flat plank's rise, 8 mm at 72 px/m, is below any floored rod's half-width); the in-place
  segment upload, checked on a steady second frame (E-N2); temperatures outside §3.3's clip refused by the decoder
  (ruling 9), the shader's clamp kept and unseen in the goldens (ruling 6); coverage measured linear on rig and laptop
  and checked by area (W-S5). Remaining: picking objects with no snap; slab edge coverage
  (`research/fuel_antialiasing.md` item 2); rod ends' edge coverage; D1's inner half (a front rod's inner fade blends
  against what is behind both rods); a laptop measure of the outer fade, freshly derived (the upscale smears the core
  into the band: share 0.258 against 0.233 with one pass); touching rods, whose widened shells interpenetrate: for two
  touching 5 mm sticks on rig, depth hides 39% of the front fade and notches 10% of its core, and the rear fade draws
  over the front core at 16–22% of samples (fuel_leftovers N-1, D2-4, a geometry model, not a render); fade over fade
  in instance order (N-5, at most 0.25 of the colour difference); `golden_stability.area_findings` recomputing the
  ideal coverage (P-N3, 1.7 s a run; when the golden job's time gets a B5 row); the anchored slab growth hiding in
  its support (D2,
  recorded: nothing to fix while it hides); §7.2's Severity, Outlines, charred-face Crack and fuel Speckle checks,
  with the groove view; the fuel B5 rows; the structural-glow Known gap in `docs/known_gaps.md`;
  the fuel fixture's head-on row readout (C S7).
- The stick-stability measure (`client_objects.md` §7.2; S7), fixed 2026-11-22 before any renderer was measured: a
  20 mm rod 1 m long, at 72 and 30 px/m, on the rig (scale 1.0) and laptop (0.5) tiers, drawn in the fuel-coverage
  pass; bins fixed in world space along the axis, each the length that projects to 4 output px, the two at each end
  dropped; 8 camera offsets of k/8 output px along both screen axes (k = 0..7); per bin, the covered area's spread
  (max - min) / mean over the offsets; the statistic, its 95th percentile over bins; the reference, an ideal line of
  the drawn width rasterised in numpy at exact area coverage (16 x 16 per pixel) at the same geometry and offsets;
  the bar, the renderer's statistic at most twice the reference's. Owner, 2026-11-22: a third zoom, 120 px/m, where
  the floored 2 px stick no longer hides a hard edge on the rig tier (a survey of the hard-edged deletion at 30-120
  px/m: 2.01-2.12x at the floor, 2.55x at 120; the shipped edge 1.07x there).
- Deferred from D-B2's delta round (mechanism, `reviews/client_objects/`): partial thinning's mechanism and the
  per-fragment lookup's frame time (N3); timings reported as median beside minimum (P-N3).
- The exit script (Phase 1's exit is `docs/roadmap.md`'s, Phase 1, "Exit"; its beats are `torch_pilot.md` §9's, and
  G1–G5 are mapped onto them here), run stepped and unpaced; the controls,
  each proven by deletion (PH-S3); the stage-2 refusal scripts.
- The shader, the cut-away test at ≥ 95%, five scenario goldens per tier, staleness digests, `update_goldens.sh`
  (EX-S13).
- The golden image from a registry, not rebuilt from `snapshot.ubuntu.com` on every run: the mirror's 503s killed
  the job in "Build the golden image" on #76 (2026-11-25) and twice on #93 (2026-11-30; the job ran 18 and 30
  minutes, failing on different pinned packages), and in three attempts on #120 (2026-12-10). Each apt command now
  runs under a bounded retry (`phase1/golden-apt-retries`): apt 2.8.4 gives up on a file after one 5xx whatever
  `Acquire::Retries` says, and `update` only warns on a refused connection without `--error-on=any` (measured, the first
  behind a proxy). That rides out a passing error, not an outage: with the server failing about half its requests on
  2026-12-10, five attempts still lost a package. The publishing workflow keeps the retry. A design note in `client_rendering.md` §6.5 first, since it
  changes what the gate's result rests on: who builds the image and when, pulling it by digest, keeping T12, and
  the publishing workflow's `packages: write`, which
  `test_client_project.py::test_every_workflow_reads_the_repository_and_nothing_more` refuses today. B7 tracks it.
- CR-B3's open half: a shaded golden that differs at 128 and 256 bits and agrees across Intel and AMD runners (the
  job logs the CPU); a per-object ΔE over the ID mask (S2C-S3); `golden.gd`'s missing-`--out` refusal tested.
- The human playtest.

## Step 9, save v0

Content identity's save half is this step's; its tests are in "Content identity", below.

- The actor and pilots tables and `body_key` (BF-N3); a `body_key` holding a `:` refused as `bad_identity_key`, with
  its rejection test (`npcs_and_sem.md` §3.4, from step 3b).
- `Simulation.restore` checks a loaded state's body content, not only its shape (5b PR (2), Determinism N3).
- The pilot records (`torch_pilot.md` §2): load refusals, a round trip at a mid-pilot tick, at a cut, and between a
  record's end tick and its removal, and a golden (D-N2, D2-N2).
- **Names, not positions:** every index column (`archetype`, the item table's `item`, `material`) carries a name list in the
  header, and loading remaps by name.
- **The fuel store's save** is `fire_solid.md` §5.5's: name maps for `recipe_id` and `region_id`, the offset and
  node-rule checks, conservation (WT-B2, FS-S8, FS-N1); each skin through 6.0b's skin check, with a corrupt-save test
  (Wire W2-3).
- **The load rule** is world_model §8's (F5, F14); loading never replays the log; every grid carries its cell size.
- A "heavy mode" test saves, loads and continues, and must match an uninterrupted run bit for bit (`world_v2.md` §8).
- No zero-valued `energy` or `dose` columns: they arrive in Phase 4 with defaults.
- No agent state. Save v1's agent items (Phase 4, part 11): the host header (O230), each NPC's next intent seq
  (`boundaries.md` §6.2), the machinery clock's value with decay-on-load forced off (O243 keeps no seq in a home); and, deferred here by
  the part 0 review, what a load does with the abandoned timeline's in-flight attempts (C-N2) and sibling restores
  (DR-N2). From agent line part 4's code round: each joined body's binding table goes into the save, and
  `Simulation.restore`'s `tables` parameter and its `TEMPORARY(phase4/agent-save)` marker go (Architecture A-2); a
  segment's replay then binds the row lanes its standing bodies' tables bind (Wire N-4), with a test that a standing
  body's bound key equals its join's across the restore (Bio-faithful BF-1).
- From step 6c's review (`../design/reviews/intent_log/`), the first consumer of each being a checkpoint taken from a
  replay: a raise matched by more than its class name (Determinism N1); a raise between the window's commit and the
  clock's advance logged by what happened, not `rolled_back` (N4); frames after an unpublished tick (N5).
- From the imagine budget's review (`../design/reviews/imagine_budget/`, D2 and N1): a checkpoint restored without
  documents is checked so its action limits, the imagination budget included, agree with the identity it carries.

## Content identity (`../design/ip_and_licensing.md` §6; the content-identity review, O137)

Each item is a test to write in the step named.

- **6c:** an `imagine` record carrying a spec id or a provenance field is refused as an unknown field; replaying a
  segment from a checkpoint with one member changed fails at its first tick digest at the latest.
- **The content store step** (its own core step after 5b's code and before step 7, O137; 5b's `join` records carry
  each body's `body_key`):
  - `SpecId`: two specs that differ only in the spec's or a part's `name` share an id; one object placed at two
    origins, and two identical scene objects at two places, each keep one id; a 1 µm change makes a new id; the
    quantum is `subcell_solids.md` §2.1's one function, shared with the scene and stage 1, with test values away
    from half-micrometre ties; the hashed key set at every level, parts included, is derived from the readers'
    accepted keys, so a key added to a part schema alone fails a test; comparing a `v0:` id with a `v1:` id is
    refused.
  - The store: the reference is set in the naming batch and a rolled-back tick leaves no row or record; a region keeps
    its reference after a strike, a destroy and an admin material edit; two placements of one object are one row and
    two records; the store, references and records are `Checkpoint` members, restored equal; the tick digest's new
    scheme name refuses a log recorded under the old one; a leak scan finds no spec id or provenance field on any
    SEM row, entity, sensor or `Observation` member, and planting one turns it red; the registry flags them not
    perceivable.
  - Provenance: an imagined placement's record is (`imagined`, the `body_key` its actor's `join` record carries, its `apply_tick`, no
    parents, the licence §6 item 2 gives it), an authored one's (`authored`, none, 0, no parents, the licence §6 item 2
    gives it); of two placements in one tick, priority goes to the earlier by the ordering key.
- **Step 7:** `welcome`'s region map and each `regions` entry carry the computed spec id, with goldens.
- **Step 9:** the save holds rows, references and records, never a `SpecId`; its reader checks row, part and parent
  counts before allocating (rows at most the region count), that every reference names an existing row and region
  and no row is orphaned, reads each row through the spec reader, and refuses an unknown origin or licence value and
  `licensed`; a record's `body_key` needs no live body (a guest who left still made the crate).
- **The step that builds spec v1's `Format`** (6.0b, `fire_solid.md` §5.2; `subcell_solids.md` §11.2): what the
  quantum does with a rod's axis is stated and tested; the log header names the spec format's
  version, with an `intent_log` version bump that reads an absent value as v0; a v0 spec's id is its migrated v1
  form's, written `v1:`; an absent `role` and its explicit default give one id.
- **The first shipped offline-generated prop** (`generation_harness.md` H4): §6 item 2 gains its origin value first.
- **The first placed object from `content/poc/`** (O151, O211): its record carries the licence §6 item 2 admits for
  it. Open (CS-S6 review, Wire S3): the record holds no source path, so the content store step settles whether the
  writer alone binds "under `content/poc/`" or the record gains a source a reader can check.

## The agent line's PR (after steps 5 and 7)

**State (agents audit, `e48e5176`, 2026-12-19):** no item below is in the tree. The line is measured and cut into
parts, with what each waits on, in `docs/design/reviews/agents_audit/audit.md` §3, its one owner; each approved part
has a brief (`agents_*.md` in `docs/plans/next_steps/`). BF5's mechanism was probed: OD-I15.

**State (part 2, `phase1/agents-worker`, 2026-12-21):** the worker is built where the contract puts it (O253):
`simcore.host.agent_channel` spawns it and `simcore.host.agent_worker` seals it. Its seals are each tested as its exit
status in `tests/test_agents_worker_seal.py`: the allowlist, the agent home (red-first test 2), stdio, hard limits,
the latch, the pair that survives the latch, the stderr ring and EFBIG. Real Maxim stays off pytest's process
(`tests/conftest.py`, after every test). There is one agent per worker, and `data/agents/` has its tagged files and
gate. The per-NPC Philox streams and the injected host clock are `simcore.adapters.agents`, a second sealed set.
Coverage follows the child. Of the items deferred to part 2 below, D-N2, D-N3 and Executor N5 are done, and so is
A-N1 for §3, §7.1 and §8.1. DD-N4 (the reference child of `hello.hash_probe`) needs `hello` and moves to part 3,
"once per host process" being what can be built. D-N4's value refusals all need the codec, and move to part 3, except
the OS-level one: a write past the file-size limit fails and the worker lives. The `socketpair` residual goes to the
upstream lane (lesson 87). ATR-S10's home and body budgets ship as values only; their check is deferred, with its two
triggers, under Precedence below (owner, 2026-12-22). Left by its review for later triggers
(`reviews/agents_worker/`): the first import of the clock by `agent_channel` must stop any other host module reading
it through the channel (AR-D1, DR-D1); `npc_stream`'s first caller keys percept noise by tick and sensor and pins the
draws of the distribution it uses (DR-S5, DR-D5); part 8, the production caller, ends every worker's group at host
shutdown, since a worker in its own session misses the terminal's Ctrl-C (CL-D3), and handles
`WorkerOutlivedItsKill` (WI-D2). Deferred by the owner (2026-12-22), from the status pass: part 8 bounds `close`'s
stderr drain apart from its kill, since today a drain slower than `timeout_s` on a loaded host kills a worker that
exited 0 and raises `WorkerOutlivedItsKill` (CL-D2's open half); and part 8 makes `_kill_group` tell macOS's `EPERM` for
a zombie-only group from Linux's for a live member it may not signal, since today a setuid program the worker ran
survives the kill unreported (Linux `EPERM`). Part 4 decides `hash_seed`'s `TypeError` for an out-of-range run seed with
DD-N3, where the run seed first comes from a log (DR-D4, TB-D2). Part 3's pump budgets `close` at four `timeout_s`
(join, join, wait, wait), not the three in `delta1_concurrency.md`'s CL-N2 note. Part 3's codec leaf module (AR-N1)
imports no numpy through `agent_data`'s `Citation` (AR-N5, AR-D2), since the worker loads numpy before its seals today.
The next edit of `tests/test_agents_worker_seal.py::_closed_within` reports any exception `close` raises, since one
outside the three it catches reads as a hang today.

**State (part 1, `phase1/agents-stimuli`, 2026-12-29):** the stimulus contract's core half is in the tree
(`core/stimuli/`), with A2's store reads (O269). Its reviews (`reviews/agents_stimuli/`) left these to later parts,
each deferred by its reviewer with the trigger named. Part 3, the codec: a frame's receipts are bounded where the codec
bounds a message's size (TB-6), and a repeated key in a frame's or a binding table's document is refused by the codec
that parses it, with its test (delta Trust N4). Part 4, the log: `RECEIPT_VERSION` and `STIMULUS_SCHEMA_VERSION` get
their reader with the header's fields, and an unknown one is refused (EX-5); an agent intent's `L_us` gets a contract
ceiling where a model first sets it (TB-9); and once `join` carries a binding table, the largest table the format
accepts takes §3.2's logged `bindings_invalid` → `agent_failed(build)` path, never the recorder's `over_budget`, with
its test (O268; delta Wire N-WI-1). Deferred by the author: 2**53 named once, in `checks`, when part 4 next touches a
tick bound (delta Architecture NEW-1); and `_deep_frozen` moves beside `readonly.frozen` at that module's next change
(NEW-2).

**State (part 4, `phase1/agents-log`, 2026-12-30):** the log's SEM side is in the tree: log v3 with its v2
migration (O272: `run_seed`, `producer`, `unidata_version` for the host's `hash_seed`, `sem.standing`, record v2's
pid), per-NPC lanes (`npc_lanes.md`, O271) with stub producers behind the seam, the bound-lane refusals of the
O191 item above with their plants, W1's `bindings_invalid` (with no producer, or a table the body can't hold), and the
tick line's reserve counting the per-NPC lanes a line can carry; O268's largest table is held to a byte cap (O295)
and a join's `body_key` to a wire name at stage 1 (O297). Open: the two rank-35 order tests wait for part 8 (O273);
`check_pid` never compares a pid's agent id with its actor's `body_key`, trigger OD-A18 or G17 (code round BF-4);
`run_seed` sits in the header's session part, and moves to the world part when the World first draws from it
(`npcs_and_sem.md` §3.4; BF-5).

**State (part 0, `phase1/agents-design`, 2026-12-19):** the agent half is folded against `reviews/npcs_v3_1/` and
every format's fields settled, each at its one owner (`reviews/agents_design/README.md` lists them). Its rulings close
items other sections track: guest text's Unicode pin (step 7; `npcs_and_sem.md` §6.6); a refused agent build's line form (5b: the
`join` line, refused at stage 2, then `agent_failed(build)`; `sem_stimuli.md` §3.2); D-BF5 (5b: the douse Known gap
names NPCs); lock-135 A3 (`sem_stimuli.md` §7.3 at import-linter 2.17). The agent briefs' `welcome` is the codec's
`load`. Mechanism findings from the npcs_v3_1 reviews it leaves to the parts are tests below (Precedence).
- From the inspector (O84): `npc_inspector.md` §1–§4 and §9's tests, with D2-S6 (a reproducibility test under the
  overlap gate's two release orders, planted with an arrival stamp), D2-N1 (the stalled writer as a structural test,
  not a wall-time one) and D2-N2 (an echo plant that injects a differing value; gated writes folded into the echo
  home) (`reviews/npc_inspector/delta_determinism.md`, each deferred by its reviewer to this line).

- From step 3b (`npcs_and_sem.md` §3.4): NPC keys and stream names refused as `bad_identity_key` when they hold a
  `:`, a rejection test per key in their loaders, as the scene's spawns have.
- From step 5a (BF3): the agent line's port passes both `observed_tick` and `issued_tick` on live intents, never the
  defaults (the SEM 5a half's port, #165, records none; step 7 holds the host recorder's paths).
- From the SEM 5a half (O191): the bound lane's key, logged with the bindings; replay refusing a bound lane whose key
  changed, that is missing on one side, or whose chains differ under an equal key (`sem_stimuli.md` §5; BIO-1), each
  with its plant; a difference no `lane_chains` names, refused when any lane in the log is bound (O191; plant: a
  bound lane diverging in a log's last 99 ticks); an unchecked tick, likewise (O195 item 1; plant: a bound lane
  moving after the last `lane_chains` line while another lane is re-keyed, delta D2-BF-1); per-NPC lanes listed
  after the header, the format bump they need (DE N2); the header slots it fills (`boundaries.md` §6.3), each null's
  meaning tested until then; and the tick line's bytes with per-NPC lanes, measured against the writer's reserve
  before the budget is set.
- From 5b (O184): a `join` with an invalid binding table is refused as a logged `agent_failed(build)`, consuming its
  `actor_id` (`sem_stimuli.md` §3.2), every rejection path tested; 5b's joins carry a null table. Its stage-2 code
  `bindings_invalid` joins `refusals.py` in agents part 4, not `bodies.md` (routed by part 0, 2026-12-20). Per-actor imagination
  budgets (O23, `boundaries.md` §12 item 4): each archetype's values as game data through the budget step's gate,
  passed by this host; until then every actor is judged against the single entry.
- From fire_solid's amendment (O215; Bio fire_solid D4): the entity rule for an object-only region, so no empty
  `structure` entity tells fuel from non-fuel.
- Frame retention per agent: decided by part 0, no agent pins a published `Frame` (`sem_stimuli.md` §4.2).
- Two workers of one lineage under two `PYTHONHASHSEED`s diverge on a set-ordered path and agree under one; a restore
  and a rerun spawn under the lineage's seed (`boundaries.md` §6.3; DB-S4, DR-B2).
- The overlap gate's legs (`sem_stimuli.md` §4.1): stub replies, a cell-writing intent among them, released at host
  hooks in two fixed orders, overlap on and off, then a replay with `maxim` blocked; every leg's lanes and record
  stream equal, and the replay leg red on a planted early merge (toy, **D**).
- Before an NPC imagines (content-identity review BF5): Maxim's session teardown tags causal links whose name contains
  an imagined entity's name as a substring and halves them (read at Maxim origin/main 2fa8a2f61, not run). Run it,
  search Maxim's plans and `DECISIONS.md`, and only then file a Phase 3 item; and memory purge (O14 gate 5) gets from
  a provenance record's `body_key` to the session that named the object (BF4).

It needs step 7: the host's stage 1 for worker speech calls `simcore.core.text.player_text` (TB-S9; the checklist
named it `engine.text`).

**Red-first tests** (moved from `foundations_plan.md`'s agent line, word budget):
1. a hash probe in the worker's first frame (`-I` ignores `PYTHONHASHSEED`);
2. the worker's environment (`agent_channel.md` §3), probed, with a planted real-home read;
3. the codec refuses a pickle;
4. resume at the modelled landing tick, with a state digest that can go red;
5. credit shares at two step rates, a strict red gate against pymaxim;
6. a tool's duration comes from the host in world time, never `tool_dispatch.py:1419`'s wall clock
   (`_observe_energy_cost`, `tool_dispatch.py:729` at Maxim `2f6aeb16d`).

**The SEM stimulus contract's agent half** (`sem_stimuli.md` v5 §3.2, §4, §6.2, §7.3):
- The held-thing rows' delivery (`sem_stimuli.md` §2.2; O174, O175 R4): the stimulus model and `held_type` and
  `held_charged` reach an NPC in this PR at the latest, before any self-state receipt kind does (plant: emit
  `empty_handed` for an actor whose binding lacks the rows; a test refuses it).
- `stimuli/wire.py` (importing only `checks`, `digest`, `readonly`, `refusals` and numpy, O270), and `schema.py`'s rows,
  site sets and binding validation, land here, before the codec (Y3, S-F2); `CORE_PUBLIC_SURFACE` gains both and
  `MEMBRANE_SURFACE` subtracts them (N-N1); `agents-reads-body-frames` with `allow_indirect_imports = false` and a grimp
  closure test over `AGENTS_SURFACE` (`stimuli.wire`, `checks`, `digest`, `readonly`, `refusals`) and each member's
  parent packages, planted with a surface module importing `body.spec` and with a re-export in
  `core/stimuli/__init__.py` (W9, Y4, A3-S1, N-N2, W-N5). The worker sends intents as wire data; stage 1 parses them
  host-side (N-S2).
- Versions and gate rows: binding table, `BoundFrame` (a receipt's format rides it), the channel codec (W13; its kinds
  are `agent_channel.md` §6's, `welcome` there being the codec's `load`);
  replay refuses an unknown format version by name, planted by bumping the `BoundFrame` version (W11, D-BIO-4).
- A `BoundFrame` push is never logged (`sem_stimuli.md` §4.2): a rerun that re-derives every frame from the world and
  the `join` bindings reproduces each per-tick digest, and a frame built from one perturbed input turns a digest red.
- Delivery against the bound lane (`npc_lanes.md` §6; S5 delta D-1, D-6): a test that a delivered `BoundFrame`'s values
  count to the lane's and its receipts are the lane's less a logged `agent_down`, plus the stage-1 ones, planted with a
  frame built from a second producer call; and, in part 4, a test that every shipped world builds with no producer.
- A stale intent gets no credit (`sem_stimuli.md` §6.2): its settle books nothing, while its receipt still reads
  `accepted`.
- Receipts: `pid` per NPC (W14); kinds per D15, decided by stage 1, every stage-2 result `accepted`; one `Receipt` in
  `stimuli.wire`, mapped from `intents`' refusal codes by layer 6 (N-S1); delivery concatenates undelivered ticks,
  planted at divisor 10 by delivering only the current tick's (W10, C1); T11 sweeps every target-dependent refusal the
  applier returns (no such region, air, gone, off the footprint, nothing burning), once per affordance, each planted by
  mapping that path's `Outcome.applied` to the kind (W2, W-N2).
- Receipt gates (moved from `sem_stimuli.md` §6.2 by the SEM 5a half): T4, T5 and T11 over receipt bytes and the
  `execute` return, T11 also after a `grab` at each target variant; T12's sentinel in `absorbed_j`.
- Coalescing per tick (§4.3; R2, W-N1, DP-F-S2, S-F6, verified on a toy): a burst at divisors 1 and 10 with T9 comparing
  event content, red on per-delivery coalescing; receipts never coalesced, bounded by `ActionLimits`' per-step cap; the
  delivery bound refused at start against the socket buffer. `offset_us` is named as a strip exemption beside
  `SensorReading.timestamp` (`boundaries.md:572`) in the strip-list schema test (S3, W-N6).
- `L_us ≥ 1` refused at 0, planted (X5, C3).
- The overlap gate (§4.1; F1, Y6, DP3-N1): stub replies held and released at host hooks (before step 6, a test-only
  hook inside it, after the join) in two fixed orders; a cell-writing stub intent; every leg's lanes and record stream
  equal (DP-F-N4); the plant applies a `step_output` on arrival and the replay leg must go red (toy-verified: an `ignite`
  plant goes red on both legs, a posture plant only on replay).
- The worker's checks (§4.4): the value check before each push against the recorded clamped value, a bite counted,
  planted with a stub modulator writing during cognition (X1, Y2); `world_owned_sensors` equals the bound set, and an
  anonymous `world_set_axis` on a bound sensor returns `False`, planted with an empty tuple (Y8); the thread baseline
  at `agent_ready` by name multiset, planted with a new thread at the third park (C2); each re-baseline logs its
  delta, planted with a session open that leaks one thread (R4); a real-pymaxim test that makes one LLM step and parks,
  `xfail(strict=True, raises=AssertionError)` on OD-EA7 (`LLMCall_0`, `llm_worker.py:665`; R1); one
  `evaluate_failures` per agent step on a cognition tick, planted with a host step on a cognition tick so the count
  reads 2 (D2-S2, B-F-N4); the worker refuses `MAXIM_ENABLE_BODY_STATE_PROMPT` (D2-S3); the bindings-digest refusal
  planted by editing only the worker's copy (W4).
- Bounds (§4.3): a burst keeps the agent alive; a failed NPC's buffer stays empty for 10,000 ticks; a worker reading
  one byte at a time lives; one that never reads lets the world advance; one sending half a `step_output` is `hung`,
  nothing merged, matching replay (C4); NaN, ±Infinity, `1e400` and `bool` refused, each planted; each lifecycle row
  gets a crash-injection test.
- D14's Known gap (§4.6), entered with this line's code; the barrier's B5 row at 1× and the dial's maximum, counted
  per tick, with the pump's cost and GIL share, which T16a's flip waits on (F2, S9, C5, C6).
- Every strict red gate this line adds states `raises=` with the narrowest expected type (S-F5); a tooling test that
  fails on an `xfail` without `raises=` is a standards-backlog proposal for `phase1/standards-bars`.

**Precedence.** For the agent half, a finding in `docs/design/reviews/npcs_v3_1/` overrides the frozen §6.6 text it
contradicts (TB-S5). Before the codec's fixtures freeze, each of these is a test or a fixed codec kind:
- ATR-S1 (worker stdio not inherited);
- ATR-S3 (a refused frame drops the frame, not the NPC);
- ATR-S6 (the `purge(actor, session)` kind, and a host-computed lower bound on provenance; TB-B3);
- ATR-S8 (snapshot save; cancel pending intents);
- ATR-S9 (a frame per perceiver, not the whole world);
- ATR-S10 (budgets for body, home and rlimits): part 2 ships the rlimits and the budgets' values
  (`data/agents/thought_budget.yaml`), not their check (owner, 2026-12-22). Deferred with two triggers: the store-side
  check (a continuation body's and the home's bytes, refused before the host stores them) lands with the first code
  that stores either; the save-side check lands with the save step (part 11, step 9). `npcs_and_sem.md` §4.7 owns the
  rule;
- ATR-N1;
- ATR-N2 (a `hello` kind).

**Real Maxim stays off the test process (TB-S4).**
- Every real-Maxim red gate builds its agent only inside a spawned worker, with the allowlist and Maxim's offline latch
  (`MAXIM_OFFLINE` is outside the allowlist, `agent_channel.md` §3).
- Tests 1–3 are green before the first such gate is written.
- A test asserts that `maxim.runtime` and `maxim.agents` are absent from pytest's `sys.modules` after the agent
  suite.

**Platform and latch (MS-S7, SEQ-S7).**
- Off POSIX, the host refuses to spawn a worker with a typed error, and a test covers it.
- A test pins that the pre-opened `socketpair` survives `engage()`. Tell Maxim that this residual is load-bearing.
- Tests that need `maxim._offline` are a strict red gate naming the pymaxim release that ships it. Raise
  `pymaxim>=` when it ships. A pymaxim release that turns `tests/test_sem_compat.py` red gets its own mirror-update
  PR from this line, never a fix inside a feature branch.
- Windows NPCs: a Known gap, `real-npcs-run-on-macos-and-linux-only`; a Phase 3 item only if the owner wants them
  before Phase 8.

**The lane's model (MS-S8, O18; `docs/design/inference_placement.md` and `inference_gateway.md`, O46–O54).**
- The lane dispatches through one inference gateway per placement on a scripted transport; Maxim's router is never built
  on this path. A missing local model with guests present refuses the session at start (typed, shown in the client); it
  never falls through to a remote placement. IG doesn't define that start check yet: the agent line's part 6 adds the
  check and its error code to IG as its first commit (O239).
- **Gaps in accepted IG, from the IG errata review (O259, `../design/reviews/ig_worker_errata/fold.md`; trigger:
  part 6's first commit states each contract item in IG §3 or §4, for review, before code relies on it):**
  - *Contract.* C-5: how the gateway runs concurrent attempts (whether `open` carries `max_in_flight`, no queue inside
    the gateway, when an attempt's cancel state exists); else a gateway-side queue turns its own wait into
    `call_timeout` kills, and a `cancel` read before its call starts is a no-op, so the call runs whole and ends `ok`.
    W-6: each kind's ceiling and the frame budget defined, the reply's other fields within it; else a guest who
    steers a reply's length makes it over budget, a protocol error that kills a placement every NPC on it shares.
    Start counting (owner, 2026-12-22): which failed starts count toward `max_failed_starts`, namely an `error` other
    than the two session-down codes (A-9); a failed lookup's `error(transport_unavailable)`, which a short network
    drop can repeat until a cloud placement is down for the session while a slow start never counts (C-10); an
    `error` and its process's exit as one start or two (W-10); a gateway exiting after `ready` (W-3). W-3: what
    `shutdown` waits for; C-8: `shutdown` with attempts in flight, and a `dispatch` after it. W-8: the kinds and codes registered as
    vocabularies, `attempt_id`'s JSON form, and a pymaxim version in `ready` that differs from the host's. W-1:
    when the gateway codec's `codec_version` bumps, and its committed golden frames.
  - *Tests.* C-4: an attempt finishes once when a decoded `reply` races its gateway's kill (else its slot frees twice
    and the host dispatches past `max_in_flight`). C-2: the log pipe drained without blocking the child, under a
    burst. C-6: the outbox sized for 2 × `max_in_flight` frames plus pings.
- Tests (IP §2–§6, IG §1–§9): every rejection of the three files (an uncovered function, an unfitting envelope, a tier a
  no-degrade function forbids, an uncovered tokenizer family, `call_ceiling_s` not below the liveness ceiling, a
  `server` member declaring `max_in_flight`, mismatched endpoint ids); per-placement and per-group queues; `single`,
  `pinned` and `spill`; a load delay never moving a pinned function; cooldown, probe re-issue and down-for-session on
  failed starts only; the ceiling kill's trigger and collateral; each classification row (IG §5) and each outcome row
  (IP §2.6), with no reason or outcome crossing `AgentPort`; one `reply` per attempt and late replies after a cancel;
  one cache entry per occurrence; a poisoned entry ignored live; a rerun that, per request, skips only the request in
  flight when the terminal record is logged and reads the requests live play landed, cancels and `thought_failed` both
  (NW1, O229); a branch cache cut at the save point; a held reply across save and load; taint from every guest-string
  channel and its clearing by `purge`; `NO_PROXY=*` in the gateway's environment; provenance bounds; the transitive
  import set and the no-effect allowed set; the gateway log as the only place an endpoint may appear, and no credential
  anywhere; the dial-invisibility test of IP §6.4.
- **Deferred from the delta round (mechanism; trigger: writing that test in this step, unless Phase 4 is named):**
  probe outcomes that are neither success nor fault (delta concurrency D8); a start ceiling (D9); outbox overflow per
  kind (D11); the gateway's own sleeps on the injected clock (D12, Phase 4); disconnect behaviour of a non-streamed
  call (D6, Phase 4); collateral cost per kill and a ceiling rule from the reply tail (performance D-5); the instance
  model under concurrency (C7, Phase 4); per-transport stop reasons, refusal values and `allow_local_endpoints`
  (wire S-4, executor E-N6, Phase 4); the HTTPS `owner_lan` address check (executor D-S6b, Phase 4); the proxy re-read
  at each client build (trust D-S3); the no-effect allowed set (trust D-S5); call-time import capture (E-S9); slot
  reservation per function (C12, on the slot-wait meter); a dial-test failure schedule that stays recoverable and
  waits per reply (determinism N1); a probe of each server's real parallelism against its declared `max_in_flight`
  (performance S-3, Phase 4).

**Coverage of the worker (ST-S2).** Coverage follows the child: `patch = ["subprocess"]`, or
`COVERAGE_PROCESS_START` with `parallel` and `combine`. Admit coverage's variables through test 2's allowlist, by
name, and test that the worker's main loop is measured.

**Determinism (ST-S3).**
- The hash probe calls the builtin `hash()`, so give its module a package-qualified exemption in
  `tests/test_determinism.py`, with a reason.
- Rewrite AGENTS.md's rule of one `Generator` owned by `World`: per-NPC streams break it under either derivation.
  If MS-S6 keeps ours, admit Philox in `NUMPY_RANDOM_ALLOWED` in the same commit, for Overdrive's streams only.

**Formats and data (ST-S5).**
- The channel codec: a version that readers refuse when unknown, a round trip, committed golden fixtures, and a
  Hypothesis round-trip property.
- `data/agents/`: a `version`, closed schemas, and tunables in YAML. The continuation blob is versioned.

**Provenance of *to verify* values (TB-S6, option (b)).** Each value in `data/agents/` carries a tag: `verified`,
`to_verify` or `engineering`. A loader test fails on `to_verify` outside a fixture. The calibration ledger the source would have this block on
is out of the plan (S-S8), so this test is the whole mechanism.

**Replies and reloads.** The logged reply record is a versioned host type the adapter maps Maxim's values into
(Maxim's B1 shape isn't settled; O26 makes replies part of the log). A save whose in-flight thought has an
unknown continuation version loads it as a logged `thought_failed(reloaded)`, not a refusal.

**The embedded efference copy (`agent_channel.md` §9; Maxim `thalamic_relay.md` §5.2, GL3.B2).** The codec
carries each intent's invocation pid in `step_output`, its pid on every receipt and `caused_by` on every frame event it caused.
Test with the double: an NPC's own `kindle` gives a frame event carrying its pid, a planted second actor's event at
the same locus carries none, and an in-flight thought stays fresh across the first and goes stale on the second.
- **The pid's owners (Maxim's Q1 answer).** The double mints its pid inside the worker, at dispatch, from its own
  sequencer, standing in for B2 and Maxim's `EventSequencer`; the host copies it. A test plants a host-side mint
  (the host fills a missing pid) and goes red. Until G17 the real-Maxim path sends null; a non-null pid is held to `agent_channel.md` §9's check.
- **The settle invariant (OD-EA16, Maxim's SHOULD-FIX 2).** A test that every minted pid resolves exactly once: the
  double mints pids for intents the host then applies, refuses at stage 1 or 2, defers past the budget and drops
  (a superseded move, `coalesced`); each pid comes back in exactly one terminal receipt, the last three as a
  typed refusal receipt carrying it; no receipt names an unminted pid; refusal receipts book no physical event, and
  no refusal's pid appears in a GL3.B2 row (Maxim's review of v6).
  Proven by deletion: a planted drop path that sends no receipt turns it red.
- **Crash recovery (O44, O45).** Each restore opens a new log segment, and its number is part of `session_id`; a dead worker's in-flight pids each get a typed `agent_down` refusal receipt. A test: save, let the double mint
  several pids past the save (some settled, some in flight), kill the worker, restore from the older save (opening
  segment k+1), keep stepping; assert no new pid equals any logged pid (O44's floor, now this collision check) and
  every pid settles exactly once, the in-flight ones as `agent_down`; and a restart leg (kill the worker mid-segment,
  restart, the new life's pids differ from the old life's). Proven by deletion: keep the old segment
  number on restore and a duplicate pid turns it red; drop the receipts and an unsettled pid does.
- **Replay ids (O43, O45).** `session_id` is derived from the log header (`boundaries.md` §6.3: the root id, the segment, the NPC key and its life): a test that two runs of one log, restores included, give equal ids, and that no wall-clock or uuid source feeds it (the determinism scan). The host's per-actor seq counter round-trips through the host header: save mid-run, load, and the next seq continues. Maxim's determinism claim covers single-threaded loop paths only, so a worker
  steps one agent on one thread, never a pool: a test that a worker refuses to build a second agent.

**OD-A20's divergence: three strict red gates (`npcs_and_sem.md` §12.2), redesigned by part 0 (O204).** The earlier
spec read the wall clock in the test and raced the worker's spawn delay inside a 20 s window, so whether it went red
depended on machine load. Each gate now drives a real `maxim.decisions.nac.NAc` in a spawned worker with Maxim's clock
frozen at a chosen instant (`time.time` replaced before `maxim` is imported, by a test-only entry under `tests/`,
never `simcore.host.agent_worker`), so no wall
read and no spawn delay decides it; anchors are `TemporalSignature.from_timestamp(T0 − Δ)`, traces decayed to expiry
with `decay_eligibility(0.9)`, then `distribute_reward(1.0)`. Run at 1.3.5, red on the real code and green with the
similarity planted at 1.0 (`reviews/agents_design/od_a20_probe.md`); each reason names OD-A20 (declined 2026-11-19),
`raises=AssertionError`.
- **Gate 1, the timezone (c):** one anchor-only node at activation 0.0336, Δ = 20 s, one frozen instant (2027-01-15
  12:00:05 UTC) under `TZ=UTC0` against `TZ=XXX+12`: equal credit expected (1.3.5: 1.0 against nothing; the plant and
  a simulated UTC fix: equal, run by round 1's Executor). A DST change is the same mechanism. **Gate 1b, the date step
  (b):** `TZ=UTC0`, T0 at 00:00:05 against 12:00:05 (1.3.5: nothing against 1.0); a UTC fix leaves it red.
- **Gate 2, host pacing (a) and (b),** T0 at local noon: (2a) a lone anchor-only node at 0.03336, Δ = 1 s against 290 s
  (inside the 300 s prune), equal credit expected (1.3.5: 1.0 against nothing); (2b) an anchor-only node beside a
  live-trace node, activation 1 each, equal shares expected (1.3.5: 0.2307681 against 0.2304286). 2b stays red if
  Maxim drops the 0.01 floor, which would flip 2a. Gate 2 builds Δ in the test, so a machinery-clock fix in Maxim
  wouldn't flip it: the part that writes the gates drives Δ through Maxim's own stamps (BIO-S3; trigger: that part).
- No "anchor survives a 12 h pause" assertion: that is #1361 S3b's, with its own gates.
- Each gate's control plants the similarity at 1.0 in the worker and passes every assertion.

**Wall-clock forgetting, a strict red gate (`npcs_and_sem.md` §12.2; stays with Maxim's #1361 Q5).** Not yet
written, like the two above. Two identical
stores in a spawned worker (default access-based strategy, no SCN wrapper), each with one memory accessed once,
unlinked, not long-term, with low salience and novelty and no user input, so no promotion or keep rule applies; the
second is loaded from a save with every wall stamp shifted back 4 days, which equals sleeping the same store 4 host days later (the score reads only `now −
accessed_at`). One `Hippocampus.sleep` each; expect identical retention. It cannot pass today: the score is 0.5 ×
(1 − 4/7) + 0.04 = 0.254 < 0.3, so the second removes the memory, against 0.54 kept. Its reason names #1361 Q5. No
workaround. Control: with the stamps unshifted both keep it.

**Deferred to the parts by part 0's status check (`reviews/agents_design/delta1_*.md`, 2026-12-20).** Mechanisms,
each a test its part writes:
- Part 2: a planted oversized write from the worker stops at its file-size limit with `SIGXFSZ` ignored (Trust D-N2);
  stderr is drained concurrently, a 1 MiB burst never stalls the channel (D-N3); `hello.hash_probe`'s reference child
  runs in the worker's own scope (Determinism DD-N4); `boundaries.md` §8.1's agent-state save row names the importer
  `agent_channel.md` §1 names (Executor N5).
- Parts 2 and 3: each of `agent_channel.md` §10's value refusals (a write over budget, a full home, a model door's
  refusal value, a refused speech chunk ending `truncated`) leaves the agent alive, red on a planted reclassification
  as a protocol violation (D-N4).
- Part 3: `agent_channel.md` §8's frame check, both legs: a planted host frame whose tick doesn't rise stops the host
  before any send; a worker sending `frame_order` for a good frame ends that agent as `protocol` and the world steps on
  (Trust D-N5).
- Part 4: the ordering key (`boundaries.md` §6.2): no two lines of a log share it, with a planted rank-35 record at an
  intent's seq for the same actor and tick, red if any intent kind is given rank 35; and receipts and `caused_by` never
  resolve to a host record at an intent's `(actor_id, seq)` (fold 2's seq rule).
- Part 4: whether `intent_log.py::ENVIRONMENT` keeps or drops `hash_seed`, with a test either way (DD-N3).
- Part 11: `save` with a parked NPC (no live worker): what it writes, decided and tested (Executor N6).
- Part 11: a save cadence bounds what a worker restart loses, and its exit test asserts the bound (`npcs_and_sem.md`
  §12.2; Bio BIO-D4; O245).
- Part 4: the order in which the host produces one actor's rank-35 records within a tick, which their `seq` index
  follows (`boundaries.md` §6.2; deferred by O245).

**Reopening the frozen agent half (S-S2).** Edits are errata only until one of these fires:
- Maxim's stepped-`think` API lands (cand. B1);
- the LLM spike measures latency;
- Maxim answers a second candidates round (the first, #1688, is answered by errata);
- Maxim's review of `embeddable_agent_DRAFT.md` (O36; fired 2026-11-19, folded in npcs v3.2; its delta review in v3.3,
  its review of v5 in v3.4).

## The viability law (`../design/bodies.md` §8.1's later law; O289, O291)

A design step first, reviewed with Physics and Bio-faithful among its lenses. Agents part 8, `agents-host`, waits for
it (its row in `../design/reviews/agents_audit/audit.md` §3 holds the wait; O289 the scope). Part 1's thermal row
goldens are re-quantized here, as O288's bump does. It follows the evaporative cap (O288; owner, 2026-12-27), so its
re-derivation of the quanta runs once, on the capped law.
- **Lethal limits from physiological sources:** the core's and the skin's survivable ranges, each cited, never a round
  number; viability (hypothermia, death) is this law's outcome, never a store's bound (§8.1). Two questions from the
  readers' memory, to cite or drop (3b delta 7 BF7-4, BF7-5): a capacity has a floor as well as a ceiling (the
  shipped metabolic floor, 0 W, is below basal; the flow floor, 0, is unsourced, O287); and harm is a dose over time,
  so a fixed range on the mean core would kill a marathoner whose core finishes at 40–41 °C.
- **The outcome** (3b delta 6 BF6-1): a registration refusal can't stop a body pushed past its limits by the world (a
  fire, cold rain) or by commands an agent holds at their extremes inside accepted ranges (the quanta gap's 83 °C core).
  The law's outcome ends such a body, and the step says what a bound NPC's rows carry after it.
- **Refusal at registration:** an effector range beyond cited physiological capacity, never one whose held command no
  body survives (owner, 2026-12-27, O289; 3b delta 6 BF6-2), and a coupling below cited physiological capacity: each
  factor of the core's exchange with the skin, wherever its file authors it (the passive and blood conductances, the
  skin areas in the archetype, the stand-in's basal flow and dilation, the flow range's floor), each against a cited
  value (owner, 2026-12-27, O289; 3b delta 7 BF7-1, delta 8 P8-1, P8-4). Survival stays the law's outcome. A cited floor
  on the convection coefficient joins the list, in addition to tissue's own fix below (owner, 2026-12-27;
  `an-accepted-convection-coefficient-crashes-the-join`), cited from heat-transfer sources, since it is the air's
  property, not the body's (the coordinating session, 2026-12-27, after 3b delta 9 Bio-faithful). It lands after that
  fix, or the convection gate fails on its precondition instead of flipping (3b delta 9 BF9-2). So do the skin's
  emissivity and radiating fraction, cited from skin optics (owner, 2026-12-28, O291; the room gap,
  `an-accepted-room-exchange-can-heat-the-core`). The room gate's posture cases must stay at or above the cited optics
  floors, and since its bar sees only the heat the join injects, the margin file holds the room factors whatever the
  join does (3b delta 10 Executor SF1). The coupling list gains the stand-in's constriction and the flow range's
  ceiling, and warmth's skin exchange initial is refused where its join skin at the reference air (293.15 K) is one no
  living body has, against a cited range (§8.1), never a narrower one (O291;
  `an-accepted-skin-initial-can-heat-or-cool-the-core`). The stand-in's basal flow alone is a gate case (3b delta 11
  Trust SF1). The archetype's `basal_metabolic_w` is refused beyond cited human capacity, like the effector ranges, with
  a gate case at the format's maximum, 1,000 W (43.6 quanta); the source the step cites from is Schofield 1985 (Hum Nutr
  Clin Nutr, the basis of the FAO/WHO/UNU basal equations; secondhand, a search summary), and no wattage range is stated
  before the step reads it (owner, 2026-12-28, O291; delta 11 Trust SF2). Schofield predicts healthy people's basal
  rate, and fever, burns and sepsis raise it, so the cited ceiling covers those living states too, from a source the
  step reads (3b delta 12 Bio-faithful NIT12-1). Every cited bound covers every living human, the elderly and children
  included (3b delta 11 BF11-5). No case at this bar can demand dilation's refusal: dilation is inert at the join, whose
  core starts below its set point (0.000 quanta alone), so its margin file holds it (owner, 2026-12-28). The four strict
  red gates flip and are removed:
  `tests/test_warmth.py::test_a_core_under_an_accepted_metabolic_range_stays_inside_its_bounds`,
  `tests/test_warmth.py::test_a_core_under_an_accepted_coupling_sheds_heat_to_the_skin`,
  `tests/test_warmth.py::test_a_core_under_an_accepted_room_exchange_rises_under_a_quantum` and
  `tests/test_warmth.py::test_a_core_under_an_accepted_skin_initial_moves_under_a_quantum`.
- **The body rows' quanta:** both bounds are re-derived over every state a row can report once the outcome is
  settled, a living body past its limits included (heat stroke, hypothermia; 3b delta 7 BF7-3)
  (`body-rows-quanta-are-set-by-unsurvivable-states`).
- **Closing the gates:** a strict pass is necessary, not sufficient: a refusal at any threshold flips a gate. The
  closer checks the cited capacities against the files each gap measures breaking (a metabolic floor of [9e6, 1e7] W
  breaks the core 2,596 ticks after the join; a passive conductance of 1e-3 W/(m² K) keeps 6.4 quanta with the basal
  flow and dilation cut too, 4.72 with the shipped blood side), and adds a margin file per gate that only a refusal
  at the cited capacity satisfies (3b delta 7 Executor SF1, Trust D7-N3; delta 8 P8-3). The metabolic gate's 40-tick
  run can't host a margin file near capacity (2 kW raises the core about 0.044 K in 40 ticks, a reader's arithmetic),
  and no run length helps: under the shipped coupling a core near capacity never reaches the 10,000 K bar (at 2 kW
  it reaches 59.01 °C in 300,000 ticks, each 25,000 adding about 0.84 of the last, so it settles near 62 °C), so its
  margin is a direct registration test at the cited capacity (3b delta 8 BF8-4b, delta 9 Bio-faithful, delta 10
  BF10-3).

## Tissue's steady solve for every accepted convection coefficient (a step after 5b PR (3b) merges)

The join's steady skin solve runs out of its 64 steps for an accepted `h_c_w_m2_k` at or below about 9e-9 (65 steps
there): Newton starts at the air temperature plus `q / h_c`, far above the answer, and while radiation dominates each
step removes only about a quarter of the excess; below about 1e-76, t⁴ overflows inside the loop (owner, 2026-12-27;
Known gap `an-accepted-convection-coefficient-crashes-the-join`; 3b delta 9 Physics P9-1, Bio-faithful SF9-1, Executor
SF2).
- **The root fix:** a start that keeps Newton inside its step budget for every accepted coefficient, with a test at
  the small-coefficient limit. A sketch, not the design: delta 9 Physics' plant started at the lower of the
  convective and radiative roots and converged for every h_c tried from 1e-300 to 200; a start that only fixes the
  overflow leaves the gate red, whose cases span the band (9e-9, 1e-12, 1e-50, 1e-300).
- It flips `tests/test_warmth.py::test_a_join_under_any_accepted_convection_coefficient_reaches_a_steady_skin`, which
  is removed. The viability step's cited floor is added on top, never instead.

## The join's skin start (a design step after 5b PR (3b) merges; O291)

A design step with its own design review, Physics and Bio-faithful among its lenses (owner, 2026-12-28). The join
solves the skin's steady temperature for warmth's authored flux in whatever room the body joins, so one file starts a
skin at −10.05 °C in −20 °C air and at 47.20 °C in 40 °C air, and the core then moves −6.67 and +17.78 quanta in 1,000
ticks (Known gap `the-join-starts-the-skin-from-a-flux-solved-for-one-room`; 3b delta 11 Physics P11-1, Bio-faithful
SF11-1).
- **The choice:** an authored skin temperature, or the body's own state in its room; the step picks one against cited
  data and says why.
- **What it closes:** that gap, a validation miss with no red gate. The skin-initial gate's reference air (293.15 K)
  is restated against the new start.
- **Two edges, not one:** the gap gives 15 to 25 °C air for both a living join skin and a core moving under a quantum,
  but living join skins run to about 28 °C air (35.69 °C) while the core stays under a quantum only to about 26 °C
  (+1.719 quanta at 27 °C); the step reads the defect as the skin being the room's, not the body's, at any air
  (3b delta 13 Bio-faithful NIT13-1, deferred here by its reviewer; owner, 2026-12-28).

## Warmth's evaporative cap (O288; `../design/bodies.md` §8.2)

A design note first, reviewed by Architecture, Physics and Bio-faithful; O288 holds its scope and its row-version
bump. It flips
`tests/test_warmth.py::test_a_skin_under_any_accepted_file_stays_physical_without_raising` and closes
`sweat-evaporates-whatever-the-air-holds` and `warmth-s-core-loses-no-heat-through-breath`. It lands before the
viability law (owner, 2026-12-27, O289; 3b delta 6 D6-3), whose re-derivation of the quanta then runs once, on the
capped law. That re-derivation compares the `core_temperature` quantum with a cited central thermosensitivity value,
and records a Known gap if the quantum is finer or coarser (agents part 1, BF-3).

## The SEM stimulus laws (with `tissue_temperature`, before Phase 4; `sem_stimuli.md` v5 §2.3, §3.1, §8)

Moved out of the design by the owner's split (2026-11-21). Each item is a test to write; numbers marked **D** were
measured in the research (L3) or the reviews, **M** are from memory and must be cited before `data/`.
- **Warmth's stand-in reads through the rows** (from 5b PR (3b), O277 amendment 6, Q-B): when
  `core/stimuli/reduce.py` pools `thermo_skin` and `core_temperature` has its rounding, the stand-in reads both
  through the rows' pooling, units (celsius) and rounding, one tick late, and 3b's strict red gate on that read
  (`tests/test_warmth.py::test_the_stand_in_reads_the_core_and_the_skin_through_their_rows_one_tick_late`) flips
  and is removed; until then `bodies.md` §8.2's M20 promise ("moves into Maxim unchanged") is pending, not met.
- **The per-NPC lanes' real producer** (from agent line part 4, O271; `npc_lanes.md` §4's producer seam):
  `frame.py`, `reduce.py` and `events.py` become the producer the `Simulation` is built with, stating their reduce and
  events versions. Part 4's lane tests, written against stub producers, rerun on it, with a test that a reduced value
  one quantum off moves that NPC's bound lane and no other lane, one that each bound value is its binding's pooling of
  that tick's digested per-site values (S5 delta D-3), and one that a shipped world builds with this producer, never a
  test's. It builds what digests those values, row lanes over each joined NPC's site sets (`sem_stimuli.md` §5,
  S5 delta D-2), and checks each row's tuple is its site set's length; then the known gap
  `per-npc-site-values-are-not-digested` closes (code review, Bio-faithful BF-2, Architecture A-4).
- **`radiant_emitters`** (`sem_stimuli.md` §7.1; from step 5a, whose keying #165 reserved): the first emitter's rows,
  keyed `(writer, …)`, are summed in sorted key order, with a test that appending them in another order gives the same
  bits.
- **The header's `constants` slot** (`boundaries.md` §6.3; from the SEM 5a half, DP3-N3) stays null as a whole until
  every member has a derived source: `k_tolerance` and `k_omega_error` from the tissue law (§2),
  `refresh_and_clustering`, `cutoff_floors` and `max_emitters` from the irradiance law (D12's re-ruling),
  `event_byte_budget` from `events.py` (§4.3), and `max_cognition_divisor` from `phase1/agents`' delivery bound
  (§4.3). No value is invented to fill it.
- **An entity name known without being perceived** (content identity BD3, `boundaries.md` §4.4, ANALOG): today a
  region's name reaches Maxim through tool registration keyed on `Entity.name`, whether or not it is perceived
  (known gap `a-region-s-authored-name-reaches-maxim-as-its-entity-s-name`). With the first body, the perceiver half
  extends to names: a name reaches an agent only while legible (a vision row with line of sight, or spoken within
  earshot; OD-C18, Maxim #1967). The first NPC body's step writes its strict red gate, with a passing test of what
  the membrane withholds, and a Phase 3 row names what flips it (D-BIO-2). Depends on Maxim: OD-C16 Q6 (#1810),
  OD-C17 (#1971), OD-C19 L1 (#1970).
- **Tissue:** a 3-layer Pennes column per point (0.1 / 2 / 10 mm, a node at each declared depth; Torvi & Dale, S),
  splitting 5b's one node's volume exactly (O201); its body state's version bump and lossy migration from one node,
  a recorded break (owner-sections delta BF-4); the copies of 5b's tests below close with Step 5b's (delta N-3, N5);
  partial contact and clothing as sub-columns and layers. Closed form: the steady profile. The join and restart
  solve it directly (started uniform at the core it needs 1,060 s to settle within 0.1 K, **D**), with a test that a
  joined NPC's tissue doesn't move in its first second at ambient (PH2-N3).
- **The core and thermoregulation** (PH2-S2 re-ruled (c), owner, 2026-11-21; Physics S1, B-F-S3; its tests are Step 5b's
  "Warmth's plant", O201; the ranges below stay its source): a free core node,
  every watt booked signed in `bodies`. The plant (**M**, cite before `data/`): basal metabolism about 80 W (unsourced; 45 W/m²
  over tile §2.1's 2.0 m² would be 90 W, BF-14); skin blood flow from strong vasoconstriction (tens of mL/min) to full vasodilation (about
  6–8 L/min, Rowell); sweat up to about 1–2 L/h, 1 L/h evaporated being about 680 W at 2.448 MJ/kg (`data/`); shivering up to
  about 3–5× basal. The **ANALOG stand-in controller** follows Gagge's two-node model (Gagge, Fobelets & Berglund 1986,
  O277 amendment 8): set points, two-node effector commands (O277 C7) within those ranges, marked to move into Maxim (M20).
  Verification: with effectors fixed, the two-node steady state in closed form; with the stand-in on, the idle
  steady state where production plus regulation balances losses, and the `bodies` ledger closing to its tolerance
  over one world hour; plant: drop the metabolic source and both go red. A cross-tier test of the plant at three
  grids. Validation against published two-node data is a Known gap if it misses. The unregulated drift was
  3.5–4.7 K/h (**D**, delta 2).
- **Sinks** (PH2-S1; tile §2.1's exchange-volume convection superseded by `sem_stimuli.md` §3.1; the fixed reservoir and
  the secant test are Step 5b's, O201): each point's
  convective sink read through `gas.at`/`gas.over` over a volume in metres (a fixed reservoir in Phase 1's still air,
  booked in `bodies`; rest 32.4 °C; with the tile's exchange volume as sink it rests at 34.7, **D**, reviewers'
  figures); the radiative sink named (v1: the fixed ambient) with the exact secant coefficient (a coefficient fixed at
  rest is low by 28% at 100 °C, 2.2× at 200 °C, **D**). Test: a two-region body, one region in a hot gas region of a
  fixture gas field, burns only that region; on the shipped path it waits for zones (P-N3).
- **Immersion and plume** (PH2-S3): a continuous gas-temperature field per flame (flame, intermittent and plume
  regions from a cited correlation), h(d)·(T_gas − T_s) per point; a cross-tier test with an outcome margin
  (`world_model.md` §3) for a hand at the flame edge; until then "plume gas doesn't heat" is a Known gap with a number.
- **Contact** (PH2-B1): the object-side sub-mesh, refined to the substep's penetration depth, persists for the whole
  contact, read by the solid law through a conservative remap and remapped once at release. Outcome gate, with a
  horizon and a margin (P-S2): wood at 90 °C stays painless for 10 s with at least 1.9 K to threshold at the basal
  layer (the persistent reference hurts at 54.2 s, 100 °C at 12.5 s, 80 °C not in 60 s, **D**, `wood_horizon.py`);
  wood at 120 °C hurts at 0.76 s within the reference's own mesh-convergence spread; the per-tick rebuild is the
  planted red case (painless 90 °C wood hurts at 2.35 s rebuilt, 0.40 s from stale state, **D**). Two components on
  one solid cell solve in canonical order, held by a save–load test that reloads bit-identical (DP-F-S1).
  Convergence: rebuild interval × object nodes; the two-way coupling with a solid stepping at 0.5 s is unmeasured.
  Contact onset and release interpolate between poses (holding a pose quantises onset to ±0.1 s, 40–50% of steel's
  time to pain, **D**). Components share sub-mesh nodes, never just an object (DP3-S3); `contact.py` composes
  tissue's operator on one grid per component (A3-S3).
- **Accuracy:** error-controlled substeps per point, memoryless, against the header's kelvin tolerance; a fixed
  0.1 s step makes 70 °C steel pain 20% late and radiant error 1.25 K at 80 kW/m² (**D**). Ω's sensitivity is 5.1–5.5%
  per 0.1 K under L3's ΔE/R = 55,000 K, and 7.0–7.8% per 0.1 K if Henriques is P ≈ 3.1×10⁹⁸, ΔE/R ≈ 75,500 K (**M**):
  fix it after the constant trace (Y9, PH2-N1, P-N2). Convergence to 80 kW/m², for immersion and for contact.
- **Flux and occlusion:** quadrature view factors; intact authored geometry occludes as primitives in metres, altered
  cells by transmittance defined per path length (fraction/λ along the chord) or sub-cell reconstruction, with a
  grazing ray in the wall-edge test (PH2-N2); B28 first; a grid-only march is the planted red case. Cross-tier tests
  per coupling (occlusion, face emission, face contact, zone gas, immersion) at offsets 0, dx/3, 2dx/3, band gates
  and a wall edge; a half-shaded body's burned area matches per-point rays. Face couplings strict red in v1 (S4).
- **Damage:** Ω ≥ 1 at the basal layer is a burned point. A region half at 15 kW/m² and half at 5 burns first at
  6.2 s; one column at the mean, at 11.8 s (**D**).
- **Refresh schedule** (§8; DP3-B1, DP3-S1, DP3-S2): a cap of k pairs per body per emitter per tick, ranked within a
  body and an emitter by (last refresh tick, point id) (DP-F-N2), the literal "moved first" rule having starved
  stationary pairs for 100 of 100 ticks (**D**). At k = 12, ten running NPCs see at most 5 ticks of staleness, as a
  shared K = 116 did, and a shared cap changed A's refresh ticks when others ran (**D**, rerun 2026-11-21). k = 12 is
  the stationary floor (58 / 5 = 11.6), so a runner gains over v2's once-per-physics-step only at k > 12 (DP-F-N3). The header records the maximum emitter count; D12's measurement runs on one body at that
  count: time to pain and burned area against every-tick refresh, stepping from behind a wall into 20 kW/m² (pain at
  1.1 s). Emitters are summed in stable-key order (DP3-N5). Clustering's bound: the angular spread's maximum over the
  emitter's quadrature points (a 0.68 m flame at 1 m subtends about 38°, **D**).
- **Cost table** (basis: 58 points, the 0.1 m tier, light heat load ~1.4 s per world second, one emitter; 10 NPCs, per
  world second, **D**): skin at one substep per tick plus quadrature flux ~21–32 ms; visibility once per physics step
  ~73–90 ms (c ≈ 63–78 µs per pair); delivery ~15–30 ms; stationary ~110–150 ms against ~140; visibility every tick
  for ten runners ~365–450 ms; substeps near a fire ~11–14 ms on this basis (DP3-N4); contact and the Maxim body step
  unmeasured. 100 NPCs stationary: ~2.5–2.9 wall seconds per world second. Under D14 the barrier's parks divide by the
  cognition divisor (C6).
- **The first body** (§3.3): the region-to-modulator map, tagged ANALOG, with the planted-burn test (SF-2, trigger
  this PR); the A4 gain weighs `(|v−0.5|·2)³` (`encoder.py:596`), so centred at 33 °C over [−4, 70] °C, 45 °C weighs
  0.034 and 60 °C 0.39 (**D**); an apparatus check of the measured rest per depth and ambient in the shipped scenes
  against the declared rest (28.5–35.1 °C from 5 to 30 °C ambient, **D**; D2-N1).
- **Before `data/`:** trace Henriques' constants; grade Ω = 1 against two published second-degree times; record
  Jasiński's miss; cite the contact conductance (it moves steel pain 4.5×) and ambient h; anchor on ISO 13732-1
  Table A.1 (S); verify receptor depths, anthropometry, ear spacing and tidal volume; reconcile L3's buttocks share
  with `geom.py` (Q1).
- **T16a–c** (§4.6; B-F-B1): T16a strict red under D14; T16b green (the world half, per-tick bound value across the
  fixture drive's band edge between cognition steps); T16c strict red naming M4 and OD-A22, under D5 (c), asserting
  the between-pass publish joins its crossing tick. **The pain-path test** (§4.6; B-F-S2, B-F-N1): fingertip on 70 °C
  steel at the dial's maximum divisor over every cognition phase, a PainBus publish seen by a subscriber, a lead over
  Ω = 1 of at least a cited withdrawal latency (**M**) plus one cognition interval, the lead recorded in ticks.
- **T17** (§6.3), the thermoregulation future bar, strict red naming M20 and OD-C12; its world half is the core
  item's closed forms.
- **Plants for §6.3's gates** (S-F1): T1 a world module writing a drive or a PainBus publish; T4 a march that ignores
  the wall; T5 a model reading the combustion constant; T6 a model leaking a constant into a pre-event frame, which
  the probe must decode; T7 fire text in a receipt; T8 a sensor range computed from the scene; T10 a row added
  without its pin; T14 a row in `QUANTITIES` and a row with no receptors; T15 a model that delays the cue past the
  damage onset. T11's plants (moved from the design): batched `@`, a global sparse solve, batch-minimum dt, a
  cross-body cluster; a shared refresh budget, red only with a crowd or a cap below demand (one B at the floor stays
  green, **D**); emitters summed in append order, with at least three emitters of nonzero flux at A (two can't go
  red, **D**); B on the same floor object, with B's patch raising the merged component's substep count. Each first
  asserts that its permutation changes the planted computation's output (DP-F-S4).
- **The tissue row's digest plants** (moved from 5a, S-F4): a surface-conductance change moving a digested value by
  one rounding quantum; an order reversal in `reduce.py`, `join` unchanged, on one-sided exposure, asserting first
  that the permuted values differ; a bound home refused when a producer two hops upstream changes (A3-S5); events get
  a plant with their first producer.

## Generation harness (`../design/generation_harness.md`; after the spike's results)

Tests to write first, by step. Each cites the design section it serves and the round-1 finding behind it
(`../design/reviews/generation_harness/`).

**H0, preconditions (§10):**
- PRs #50 (cited at a commit, Executor N2), #51 and #52, `phase1/torch-pilot` and `phase1/protocol` merged (NN1, F11);
- each check's cost per spec measured at the spike's scene (Physics S3, Executor S9), under the owner's ruling (§11.1,
  the 0.05 m reference on every spec), every check included: U3s's band sweep, U10, U8 and the 0.1 m runs (delta Physics
  F5);
- the tick digest (`sim_core.md` §9) built, for U8 (delta Wire F6).

**H1, the package, the gates, the client and the runner (§4, §5):**
- the `generation-surface` contract refuses a planted `simcore.core.grid` import, and `overdrive_tools` is absent from
  the built wheel (Architecture B1, S7);
- each gate exemption has its own test row: `NOT_SIMULATION`, `ALLOWED`, `INPUT_GATES` and the gate registry (Executor
  B1, Wire S8);
- the client:
  - refuses a planted system proxy;
  - refuses an address outside the placement's;
  - refuses when its effective base URL differs, with no socket opened;
  - never prints the endpoint in an error (Trust T1, T4, N2);
- the mask leaves no address or `$HOME` in any file under a run directory, and a committed run directory holding an
  undeclared file is refused (Trust T2);
- strict decoding refuses a repeated key, `NaN`, `1e999` and over-deep or over-long input, and a too-deep reply is
  `parse_failure` (Wire S5, Trust T7, N1);
- resume after a kill at every byte offset of the last record (a property test); a run file of another job, version
  or `must_match` key is refused; a header key in neither class fails a test (Determinism D4, Wire S2);
- the outcome-to-record mapping is total over IG's outcomes and the client's (Wire S3, Architecture S4);
- the fake server binds port 0, at an `ALLOWED_SPAWNS` site with an explicit environment (Executor S5);
- a fixture cell run twice on the mini, with and without a mid-run resume, gives byte-identical records, which proves
  `cache_prompt: false` (Determinism D6);
- golden fixtures for the v1 job, header and record formats, and the v0 header and records read by the v0 reader
  (Executor S6, Wire S2);
- the job file refuses a feedback rule naming anything but spec-fault `agent_text` (Trust T6).

**H2, the scoring kit (§9):**
- the digest of the integer statistics is pinned, and the `pow` and BLAS statistics are compared by outcome class,
  with the band written first (Determinism D2);
- each statistic's interval is unchanged when other statistics are scored (Executor N1);
- a regression comparison refuses headers that differ in more than the declared variable (Determinism D8);
- contact metrics call the engine's rule, so a planted edge-only contact and a 0.5 mm gap agree with `judge`
  (Coverage S5);
- records are shuffled and the output is unchanged.

**H3, the battery and the engine-property suite (§6, §7):**
- each judged check goes red once:
  - by a planted spec for U1, U1c, U2, U3, U3s, T7 and C;
  - by a mechanism mutation for U8 (a perturbed voxelizer) and for the engine-property suite's no-pain assertion (a
    planted failure mode) (Executor S2, delta Wire F1);
- U3s's strike energy derives from the spec's material and mass (Executor S2);
- the 0.38, 0.40 and 0.42 m planted triple for U2 and U3s (Bio B3);
- a planted engine NaN stops the batch and names the spec, and never marks it (Physics B3);
- a planted Known-gap failure records `engine_gap` with its gate id, and the spec stays eligible (Coverage B2, Trust
  T5);
- a spec's verdict alone equals its verdict in a shuffled batch, under 1 and N BLAS threads, in two processes with
  different hash seeds (Determinism D7);
- each `not_run` check has its strict red gate with `raises=CheckUnavailable` (Executor S1, Physics B4);
- a maximum-budget spec stays within the battery file's cost bound (Trust T9);
- the battery uses the locked pymaxim, which is recorded in the verdict key (Bio N1, Determinism D3).

**H4, the first consumer (§10):**
- stage 2's data job refuses a spec with `spec_fault`, `not_run` or `within_margin` on a needed check, and a verdict
  file from another engine or battery (Executor S7, Determinism D3).

**Deferred from delta 1 to their steps** (B33's stop, the owner's acceptance pending a reviewer's record;
`../design/reviews/generation_harness/delta1_*.md`):
- **H1:**
  - `NOT_SIMULATION` exempts only the client and runner module, never the battery or scorer (§4; NS1);
  - the temporary client's engine proof reads `/props` (build, `n_ctx`, slots), and the weights digest is recorded
    as declared for `owner_lan` (§5.2; NS4, Wire F12);
  - the mask replaces the API key, and a planted key in a reply, header or error never reaches a run directory (§4;
    NS5);
  - the depth bound is proposed to `boundaries.md` §9.1's owner, and the decoder's build is a precondition (§5; NS6,
    Wire F11);
  - `ALLOWED` names only the externals with a consumer, and any spawn site outside `tests/` and `scripts/` is decided
    first (§4; NN3);
  - the package's source path is named, for the import-graph test and coverage (§4; NN2);
  - a run with `cache_prompt: true` beside the pinned run records whether the pin changes outputs on Metal (§3;
    delta Physics F4), and the server's launch flags are pinned and recorded (F4);
  - the IP §4.2 note: seed, top-p and top-k are already in the canonical request, and the gap is F6 in the backends
    (Wire NIT).
- **H2:**
  - the H2 digest and an H3 verdict fixture also run on Linux CI, digesting counts and indices only (§3; delta
    Physics F6);
  - §5.3's `failed(refused)`, `failed(empty)` and `failed(oversized)` land in named classes, and whether excluded
    classes leave the rate denominators is stated (Wire NIT).
- **H3:**
  - each consumer's `within_margin` choice, as §5.5 decides it (a data job keeps, a shipped prop refuses), tested per consumer (NS7);
  - U3s's and U10's band sources and margins are derived before the first battery run (§7; NN4, delta Physics N3);
  - U3's observable is a reduction in metres over the object, never a cell maximum (§7; delta Physics F8);
  - the 0.2 m convergence half is waived per spec with its reason, or judged where 0.2 m places the spec (§7; delta
    Physics F10);
  - the ledger each check reads is named (cells, `world_model.md` §4; fuel, `fire_solid.md` §5.4), and the
    temperature bound is sourced, air included (§6; delta Physics N2);
  - T7 checks the name on the shipping surface (`sem_stimuli.md` T13, the golden LLM surface) (§7; Wire F5);
  - C's bars are set from H0's measurement, per spec, not B5's scene rule (§7; Wire F7);
  - `douse` over objects gets a check once `fire_model`'s next revision routes it (`subcell_solids.md` §7.1; Wire F9);
  - N6's per-object failure is only its stimuli half, since `accepted` is target-independent (Wire NIT).
- **Records:**
  - the lab builder's home is not this harness's concern after L5's removal (NS2, moot);
  - the Bio pushback candidate (the tool bridge's `entity_state` readback) gets a Phase 3 trigger row if Maxim's
    proximity-sensing plan revives (Wire NIT);
  - U11's "Until" names the IP gate's build step (NN5).

## Sub-cell solids, S0 to S6 (`subcell_solids.md` §13)

Items name the design section they serve and the review finding they come from (`reviews/subcell_solids/`). Items
marked (delta 1) are mechanism findings delta 1 moved here under B33, each to be recorded as deferred by a reviewer
with its step as the trigger.

**S0, before 6.0a** (lands §12's S0 rows):
- the contracts lint; `fire_solid.md`'s tests unchanged

**S1. Representation, store, ownership** (lands §2, §3.1–§3.2, §4, §7.4, §11):
- **red first:** the footstool, aquarium and locker specs at N sub-cell offsets and N origins × 0.2, 0.1 and 0.05 m: the
  same representation, codes and mass everywhere.
- Hypothesis: representation is a function of primitives and data, with parts exactly at each threshold and at half-µm
  origins; any spec and origin places or raises `SpecRejected` with an enum code, leaving the tables, the counter and
  cells unchanged; a coordinate beyond the limit is `out_of_range`.
- The codes S1 produces, each at its gate; the loader's cross-checks; the alley's walls stay cells.
- **The module plan:** which layer each new module lives in, with one shared home for §2.1's rule (Architecture A-S7).
- **(delta 1)** box-as-slab axes when edges tie, and the tiles' handedness (Wire N2);
- **(delta 1)** §2.4's tie between two primitives each covering ½, by primitive order (N-b); the double-counted volume
  bound at a touching face (N-c); `recipe_id`'s sentinel for structure and inert rows (Wire N7); the digest's member
  order is the registry's (Wire N6).
- **(fire_solid delta 2)** islands against contact clusters (Determinism ND2-2): one connected set through `contact`
  and `object_contact` rows, solved once in key order; a test that a crate on a plank on the floor gives the joint
  solve's bits whichever law runs first (`_durable/fire_solid_delta2/delta2_determinism/split.py`: 436.76 K joint
  against 470.76 and 433.32 K split).
- **(delta 1)** structure's wire tables land with S1, or structure stays out of shipped scenes and the shipped `imagine`
  path until S6, as a Known gap (Wire NS4)

**S2. Thermal** (lands §3.3, §5.1, §5.3):
- **closed forms with their boundary conditions stated:** a lumped sheet exchanging on all faces (τ ≈ 770 s at h = 25
  with radiation off; about 630 s with it linearized, N-d) and under constant flux; a rail heated at one end against 1-D
  lateral conduction; an island's coupled solve conserving energy at a 120× capacity ratio.
- The Biot choice on survey §1's cases.
- §2.3's heat row across the threshold.
- **Deferred:** Physics S4's square section against a two-sided char closed form; a miss is a Known gap with its
  numbers, and its fix (orthogonal profiles) changes the node limit, reported back here.
- **(delta 1)** the thermal island's scheme and solver: in-plane conduction implicit, a direct solver, a fixed DOF
  order, and an island solved alone bit-identical (S-g)

**S3. Acts, laws, readings** (lands §7):
- **before S3 starts** (and before any MP-* draft enters `docs/maxim_upstream/`): the NPC fire note ruled
  (`fire_solid.md` §7; BF-S3); S3's never-perceivable check covers `object_only_region` as agent text, which tells fuel
  from non-fuel (Bio D5);
- strike's sphere share against cells' at the threshold; the strike target by footprint plus σ; breach by ligament;
  glass cracking's band gate on the in-plane closed form; the `QUANTITIES` pin (the object-only refusals land in 6.0b,
  O215); the never-perceivable list; a crater under a bearing removing the contact.
- **(delta 1)** the glass edge band as a ring of tiles exactly `edge_band_um` wide, its frame-covered faces shaded from
  flame and gas, against the in-plane closed form, so a pane can crack (S-c, Physics B4); a region that becomes
  object-only mid-life: its reading reports unavailable and never raises, and `_check_region` follows §4.3 (Wire NS5);
  naming the first act that reaches an object-only region (Wire N3)

**S4. Statics** (lands §8):
- crushing;
- Euler buckling of a 1 m × 1 cm steel rod with `buckling_k`; a simply supported beam; the eccentric table's lift-off; a
  pine leg charred at β under load (D31); a cascade of failing legs within one step; a side-attached shelf leaving its
  cabinet's island solvable; bit-identity per island against the island alone; `unstable` on a singular island, never an
  exception;
- §8.4's codes;
- §8.3's red gate; a B5 budget for re-solves during a fire; statics' registry row (name, version, reads, writes;
  Architecture A-S3).
- **(delta 1)** anchor connectivity by §4.1's µm contact on present geometry: a block 3 mm above a cell floor reads the
  same at every grid (S-e); one singular sub-part or the iteration cap, and how much of an island goes `unstable`
  (N-N3); bearing points within the tolerance start at zero gap, against a leg 0.5 mm short (N-e)

**S5. Zones, with Phase 2's zones** (lands §5.2, §6):
- zone coupling's closed form; a pane at an authored interface blocking at every grid and offset, and its breach joining
  the zones in that step; the union in exact rationals against a full recompute; a double-glazed unit's blocked area ≤
  the opening

**S6. Snapshot** (lands §10):
- `client_objects.md` §7's goldens and measured checks for the new tables.
- **(delta 1)** the tile mapping on the wire: a per-face tile count, or explicit tile geometry, with §3.1's remainder
  rule, so the client never recounts from f32 geometry (Wire NS2); `support_lost` stays off the wire (Wire N4)

## Kinematics, K1 and K2 (`../design/kinematics.md` §7)

Items name the design section they serve and the finding they come from (`reviews/kinematics/delta1_*.md`). They
are mechanism findings the closed paper rounds moved here under B33 (KR5), each to be recorded as deferred by a
reviewer with its step as the trigger (`reviews/kinematics/fold2_check.md`).

**K1, after 5b:**
- §2.2: the scene's caps (16 movable regions, 8 m³) measured against B5 before they are frozen (Wire/Bio S-K2's
  fold moved them into the scene format)
- §2.4: the authored footprint in µm, so the present one is recomputed from integers (Executor N9); which name means
  authored and which present, and the slice's readers (Wire/Bio S-K3)
- §2.4, §6: the movable block has one digest owner, the scene's (Executor N8)
- §3.2: reach is checked before identity, so a refusal leaks nothing §8 lists as never perceivable (Arch/Trust N5)
- §4.1: a test that Topology writes `temperature` and existing cells' `integrity` only by permutation (Arch/Trust N6,
  Executor N10)
- §4.1, §8: air labels move in place, so an air region's cells and its footprint part over moves; a named doorway's
  reading after a door opens (Wire/Bio S-K1, Physics N4); measure and record it as a known gap or fix it
- §4.2: the known gap's numbers for a move along the door's face, and the jump distance (Executor N6, Physics S4)
- §4.3: region-membership cost over the whole grid in today's masks (Executor N7); a move changes `material`'s
  version only where cells differ (Physics N5)
- §5: bar 1 compares the whole grid, not the swept box (Physics N1); bars 3–4 see masks left behind (Executor N11);
  the save's "disagrees with the saved cells" named as a check (Physics N3)
- §3.3: "standing on the top face" stated as a µm contact rule (Physics N2)
- §3.4, §6: a log recorded before K1 is refused by a K1 build, by its action-limits digest (Physics S3, F3-S1)
- §2.3: two tracks that overlap are refused at build, and the admin `set_material` is refused inside a track (F3-S3)
- §3.1: a `to` act never moves more than `shift_max_m`, and is a whole number of steps at every grid; `shift_max_m` off the 0.2 m lattice is refused at load (F3-B1, F4-B1)
- §3.2: `no_body` beats an absent target: a bodiless actor naming no region gets `no_body`, not `out_of_reach` (fold4_check)
- §2.2: the scene build refuses a `max_step_m` off the 0.2 m lattice or below 0.2 m with `out_of_range`, and the refusal has a gate-registry row (fold5_check)
- §10: the owners Arch/Trust N8 lists, added before K1's code
- the round 1 findings the delta readers left open: A1, A6, D6, D8, W4, W16, X19, X21, X22, N3 (A15, P8, T8, W6 and
  W11's migration part fixed, `fold3_check.md`)

**K2, after S1:** A9 and T15 (deferred by the delta readers to K2's review), and KR6's tracks, revisited with the
0.2 m step (§7.2).

## Spec generator stage 1b (`../design/research/specgen_spike/stage1b_brief.md`; at its build)

Mechanism findings from the brief's paper rounds (`../design/reviews/specgen_stage1b/`), moved here when the rounds
closed under the stop rule (owner, 2026-11-29).

- done: the labelling page's output: a versioned labels format with the optional `failures` list, and a reader that
  refuses an unknown `failures` value or version (delta 1, W11; `spikes/specgen1b/labels.py`, `labelpage.py`).
- done: stage 1b's own entry points: stage 1's `generate.py` and `score.py` hard-code arm names; B0 to B3 and C2 must
  not reach a branch by accident (round 1, W16; `spikes/specgen1b/arms.py`, `run.py`).
- done: a test that the grammar emits r1's keys in the brief's §3 order on the frozen llama.cpp build, and that it
  honours every integer range r1 relies on (round 1, W14; `spikes/specgen1b/probe_grammar.py`; r1 uses no
  `uniqueItems`): 60 replies on pack 1, 60 checked, 0 truncated, 0 violations, its arguments in the report
  (`evidence/probe_grammar_S.json`; build delta 1, WD6). Rerun if a pack's schemas change before the freeze.
- done: step 5's module: exact box-cylinder and cylinder-cylinder overlap per `subcell_solids.md` §4.2 (D6 recounted,
  `spikes/specgen1b/recount_d6.py`), each code's test proven by deleting its check. Open: a cross-check against
  `src/`'s `judge` when the S steps land (delta 1, Architecture D4; O104's readings).
- done: the feedback sentences: one per code, tested for the indices they name and for carrying no model text (round
  1, E14, W15; `spikes/specgen1b/feedback.yaml`).
- done: O100: stage 1b's labelling sets write no SVG renders; the 3D page is the only instrument. A test that the sets'
  output holds no `.svg` and that nothing in `spikes/specgen1b/` reaches `labelling.py::svg`, proven by adding a call
  (`test_specgen1b_scorer.py::test_no_set_writes_an_svg_and_no_module_reaches_stage_1s_svg_renderer`).
