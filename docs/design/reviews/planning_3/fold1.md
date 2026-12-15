# Planning 3, fold 1

The author's fold of round 1 (tree `65502c6811b37c3f0844f3c8daa49abcef87c280`), one line per finding: what changed and
where, the owner question it went to, or why a NIT was left. Findings several lenses saw are folded once and listed
under each id. Every fix was checked against the tree at `91120b1` before it went in (the greps, files and sections
named). No status is set here: the delta round's reviewers set each one (O25). Briefs are under
`docs/plans/next_steps/`; "README" is this folder's.

## Executor

- **E-B1** (with A-B1): `6_1b_torch_pilot.md` item 3 retires `HeatSource`, `sources`, `source_exposure` and `Deposit`
  as one recorded digest break, with `ignite`'s and `douse`'s writer rows, `content/items/torch.yaml`'s next version
  and the heat-source tests; item 5 adds the `TEMPORARY(phase2/6.2)` markers under Phase 2. Its files take every
  `torch_pilot.md` §10 row not marked † by link, plus the placement list, `deposit.py`, `exposure.py`, `heat.py`,
  `world.py`, `checkpoint.py`, `physics.py`, `sim_core.md` §1, §3, §6, §9, `boundaries.md` §5 and the roadmap's Phase
  2 list; `data/world/torch.yaml` is gone. The exit test refuses any of the four names left in `src/`.
- **E-S1:** `planning_sweep.md` item 1: a `place` that stays (history, `fire_model.md`'s NPC act) is listed as a
  fixed string in `reviews/planning_sweep/place_allowed.txt`, which the reviewers read; the exit test filters with
  `grep -vFf` on that file instead of `6b|history`.
- **E-S2:** the sweep's two `place` greps read `docs/roadmap.md`, `docs/plans/long_term_features.md` and
  `checklists.md` too; `long_term_features.md` joins its files.
- **E-S3** (with P-N3's loop half): `k2_poses.md` tests `git cat-file -e origin/main:<f>` first and holds a new note
  to 6,000 words; the sweep's loop refuses any new design file, since the sweep adds none.
- **E-S4** (with W-S7's 6.1b line): the 6.1b exit test loops over §9.4's four gate names across `tests/`.
- **E-S5** (with A-S10): `9_save_v0.md` item 1 serializes every member `sim_core.md` §9 lists at the step's base,
  noting 6.1b's retirements and the pilots member.
- **E-S6:** `sem_5a_half.md` files add `sem_stimuli.md` §4.5 and §6.2, `scripts/gate_rows.py` and
  `scripts/lint_gates.py`; `npcs_and_sem.md` isn't added, because BF-S3's fold names `boundaries.md` §4.4 as BD3's one
  owner.
- **E-S7** (with W-S9, A-S4): `imagination_budget.md` item 3: `imagination.validate` takes the budget from its caller
  with no default; the exit test refuses any `src/` reader of `DEFAULT_BUDGET` outside its definition. The two
  `spikes/specgen1c/tests/` files E-S7 names are named, but as stage 1c's open item (A-S4's fix), not as this step's.
- **E-S8** (with A-S2): every brief's Ids section now follows `rules.md`: ask the owner until question 9 is ruled,
  and mint at writing time only once it is ruled as recommended. Every brief reads "every CI job read as `rules.md`
  says (six jobs since O169)"; `rules.md` is unchanged. README corrections 2 and 5 say so.
- **E-S9:** the roadmap's 5b row and README questions 2 and 4 cite the 5b design's round 1 as the bodies-design
  session's draft; the "14 BLOCKERs" count is dropped. (Fold 2 replaced the tree id first cited here with
  `phase1/bodies-design`, `docs/design/reviews/bodies/README.md`, questions 1–4, pinning no tree id.)
- **E-S10:** `6_1_solid.md` files add `adapters/loaders.py`, `fuel_catalogue.py`, `chemistry.py`, `refusals.py`,
  `docs/generated/refusals.md`, `scripts/gate_rows.py`, `scripts/lint_gates.py` and `data/materials/`.
- **E-S11** (with W-S4): `7_protocol.md` item 2 reads `data/server/` through a file gate in `adapters/loaders.py`, a
  versioned `Format` with a gate row, a refusal test and format goldens; files add `loaders.py`,
  `scripts/lint_inputs.py` and `tests/fixtures/formats/`.
- **E-N1** (with W-S7's step 7 line): fixed: the exit test greps `docs/generated/protocol.md`, which has no
  `intent_result` today (checked).
- **E-N2** (with W-S7's store line): fixed: `content_store.md`'s exit test compares `SCHEME` with `origin/main`'s.
- **E-N3** (with W-S7's `-k` lines): fixed: chemistry v1, 6.0b, 6.1, 6.1b, K1, the SEM half, the store and step 8 run
  a named new test module (`tests/test_chemistry.py`, `test_fuel_objects.py`, `test_solid.py`, `test_pilot.py`,
  `test_kinematics.py`, `test_sem_lanes.py`, `test_content_store.py`, `test_exit_script.py`; none exists today) and
  fail if it is already on `origin/main`.
- **E-N4:** fixed: the 6.0b exit test first asserts the bounds test exists.
- **E-N5:** fixed: 6.0b's trigger adds the budget step (brief, the roadmap's next-steps row, README's order).
- **E-N6:** fixed: D2's record goes in `docs/design/decisions/boundaries/`, where O125 is.
- **E-N7:** fixed with W-S2: K1's files add `adapters/sem/` and, if the pose goes on the wire, the client's net files,
  wire fixtures and `scripts/wire_fixtures.py`.
- **E-N8:** fixed: README's "Merged since" names #131 (`bc66df0`) and says it changes no Phase 1 step.

## Architecture

- **A-B1:** with E-B1.
- **A-S1:** the roadmap's next-steps table owns order and triggers (its prose says so; each row gained its trigger, and
  "beside" where it applies); the Phase 1 table's third column reads "trigger: the next-steps table"; README's order
  table is replaced by a reasoning paragraph that links it. Each brief's "Start when" stays, as its session's copy: a
  reader may judge that a remaining restatement.
- **A-S2:** with E-S8. A-S2's fix ("every CI job" only) is taken in part: the count stays as a dated fact, as the
  author was told to keep it.
- **A-S3:** `imagination_budget.md` item 2 names `boundaries.md` §12 item 4 (O23) as the owner and corrects §10's
  "engine defaults" line and §6.3's header list to link it; both are in its files.
- **A-S4:** with E-S7: `spikes/specgen1c/` is out of the budget step's files; its three files are stage 1c's open
  item; the exit grep reads `spikes/specgen/` only.
- **A-S5:** owner question 3 states the clash under (b) with the 5b design's Q1 widened and asks who adapts; the
  recommendation puts the half's §6.3 and §11.1 text after the design merges. The SEM brief carries that rule.
- **A-S6:** the SEM brief opens with "First: the contract, then measure": the contract edit, with the owner's
  rulings on items 2 and 3, is the first commit and is read before code; then the same measure-and-cut.
- **A-S7:** `content_store.md` item 1 owns W2, T9 and the rod axis whichever merges first; 6.0b keeps only the
  header's spec version; README's reconciliation table follows.
- **A-S8:** `k1_shift.md` gains "What depends on the 5b design's open questions", its collision list adds the
  protocol, the log and the SEM half; README question 2 names K1 and the store.
- **A-S9** (with A-N5): K1's files name every repository scene, `spikes/slice2/` included, keep the old-version
  format goldens committed, and K1 tells the slice 2 session before it pushes.
- **A-S10:** with E-S5.
- **A-S11:** README question 2 adds `bodies.md` §14 Q5; 6.1b item 6 records `douse`'s Known gap; step 8's
  measure-and-cut asks whether the exit needs a working `douse`, leaving the pull-forward to the owner.
- **A-N1:** fixed in part: the line's comment says which check replaces it under answers (b) and (c).
- **A-N2:** fixed for 6.0b (a "First, measure" step) and the SEM half; the ~1,500-line threshold now cites 5a's PR
  4b (2,000 to 2,500 lines, cut in three, O113). Steps 7 and 8 keep their wording: NIT left, the source is the same.
- **A-N3:** fixed: README's order paragraph puts the SEM half on the critical path only under question 3 (a).
- **A-N4:** fixed: question 2 reads "Its Q1 (scope: which owner sections 5b edits)".
- **A-N5:** fixed with A-S9.
- **A-N6:** NIT left: README's rule that whichever merges second adapts covers the 5b row; trigger as the reviewer
  gave it.
- **A-N7:** fixed with BF-S2.
- **A-N8:** fixed: K2's exit test asserts no "until K2" is left in `subcell_solids.md`.

## Wire integrity

- **W-S1:** step 7's trigger adds 6.0b (brief, the roadmap's next-steps row, README's order).
- **W-S2:** K1 item 4: a `pose_um` on the wire is a protocol bump end to end (both decoders, new wire fixtures with
  the old version kept and refused), or no wire change, stated at §4.1; step 7's text now takes the next protocol
  version after whatever merged (5b's or K1's).
- **W-S3:** step 7 item 3: the replay golden re-recorded on CI's Linux image with the break named, and the
  protocol-0 wire fixtures kept and refused by version in a test; `tests/fixtures/replay/` joins its files.
- **W-S4:** with E-S11.
- **W-S5:** the SEM half's item 2 tells the 5b design session its "intent log v1" becomes the next after the half's;
  item 6 (under (a) only) names its vocabulary bump; K1 reads "the next vocabulary version"; 6.0b's bump takes the
  next after whatever merged.
- **W-S6:** 6.0b item 7: a fuel-free run's per-tick digests are unchanged, and the golden's header changes and is
  re-recorded on Linux with the break named.
- **W-S7:** folded under E-S4, E-N1, E-N2 and E-N3. Step 9's `-k 'save and (…)'` line is unchanged: it selects
  nothing at base (checked).
- **W-S8:** step 8 item 4: the exit script drives a launched host through `main.tscn`'s `NetClient.open`, tested in a
  new `tests/test_exit_script.py` that the exit test runs; the suggested `.open(` grep isn't added, since it can't
  tell the host's address from any other call.
- **W-S9:** with E-S7.
- **W-N1:** fixed: step 7's "Either way" bullet leaves TP11's tick refusal as the 5b design does.
- **W-N2:** fixed: step 9 item 7 states at `sim_core.md` §14 whether a segment's header names its save (a log bump
  if so); `intent_log.py` joins its files.
- **W-N3:** fixed: SEM item 5 has `Recorder` write the world's slots, with a test; the exit grep reads `recorder.py`.

## Physics and resolution

- **P-B1:** owner question 1 restated: a cutoff at or below the ambient never fires; (c) is T_cut ≥ T∞,max + δ with a
  declared ambient cap and a scene refusal (6.0b's scene bump carries it); `PMMA1`'s bounds at four caps, per day, as
  fractions of its own mass; the earlier 4e-4 per hour withdrawn. The ruling stays the owner's.
- **P-B2:** 6.1 item 8: the convergence study through `simcore.verify`, nodes and dt refined apart, observed orders
  and errors gated; 6.0b item 2: the contact closed form as a convergence study over skin spacing and step.
- **P-S1:** question 1 says (b) and (c) share one closed form and differ only if ε is weighted per reaction.
- **P-S2:** question 1 names the window (§4.6's graded windows; 6.2's sleep cap, unset) and the extrapolation caveat;
  chemistry v1 item 1 writes t and ε explicitly.
- **P-S3:** 6.0b item 2, 6.1 item 7 and 6.1b item 2 derive §6's older bars before measuring, never wider without a
  ruling, or list them on B30; 6.0b's contact bar is 6.1b's s_floor input; B30's row joins those files.
- **P-S4:** 6.1 item 9: the cross-grid test at 0.2, 0.1 and 0.05 m with the heater held off the critical flux. The
  finding's alternative (an owner question accepting 6.1b's §9.2 instead) isn't taken: CLAUDE.md requires it of
  new physics.
- **P-S5:** chemistry v1 item 1 restates `fire_solid.md` §6's cutoff and equilibrium rows for the ruling; those rows
  join its files.
- **P-N1:** fixed in question 1 ("of its own initial mass").
- **P-N2:** fixed: K2 item 1 carries the straddle bar at off-lattice and rotated poses and the thin-feature rule.
- **P-N3:** fixed with E-S3 and A-N8.

## Bio-faithful integration

- **BF-B1:** the SEM brief reserves the slots, as §11.1 says: it fills the lanes and each law's version, leaves
  `stimulus_schema_version`, `bound_frame_version`, `receipt_version` and `constants` null with their filling steps
  named, and corrects the checklist's and `intent_log.py`'s "fills". O123 (1) says "null until the SEM 5a half fills
  them": question 3 asks the owner to confirm reading it as §11.1's "reserves".
- **BF-S1:** SEM item 1 reserves the bound lane by name only; item 3 builds the reported side and hands the
  refuse-on-bound branch and its plant to "The agent line's PR"; item 6 runs under (a) only, keyed on 5b's `body_key`,
  and goes with `join` under (b). Question 3 and `agent_line.md` item 2 say so.
- **BF-S2:** SEM item 10 (BF3) is dropped; step 7 closes the player's half on the host recorder's paths;
  `agent_line.md` item 2 carries the agent port's half.
- **BF-S3:** SEM item 9 names `boundaries.md` §4.4 alone, tags the ANALOG with its earning step (§4.4's perceiver
  half, the first NPC body), and adds that item to `checklists.md`'s "The SEM stimulus laws"; the exit grep reads
  `boundaries.md` only.
- **BF-N1:** fixed: "6c's BF4", "content identity's BF4" and "6c's BF3" are qualified in the SEM half, the agent line
  and the roadmap's 5a row.
- **BF-N2:** fixed: the agent line's BF5 is a probe (run, search, file), with the premise's Maxim lines.
- **BF-N3:** fixed: question 2 says the 5b design's Q3 no longer moves the half, which leaves `receipt_version` null.
