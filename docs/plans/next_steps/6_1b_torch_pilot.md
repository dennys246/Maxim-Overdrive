# Step 6.1b: the torch's pilot (`phase1/torch-pilot`)

`torch_pilot.md` (#67) is the torch's Phase 1 pilot: `kindle` lights a fuel part through a pilot record, not a heat
source in the air. It is built after 6.1 and before step 8's exit script (`checklists.md` "Step 6", D-B2's
paragraph). **Start when 6.1 has merged;** if it hasn't, stop and tell the owner. Step 7 may run beside you. Follow
[`rules.md`](rules.md).

**Your one job:** the exit's torch lights a slab the same way at every rig, the `ignite` red gates close by deletion,
and the band-aids that held fires to measured powers are gone.

## Scope

1. **The pilot record** (§2), **the target** (§3), **the deposit** with its overlap in metres (§4), **the clock and the
   pilot condition** (§5), **the torch's numbers** (§6): each as written, with checklist "Step 6"'s torch tests (the
   target's ties and faces, the overlap's closed form and conservation, the lifecycle at and off physics ticks, the
   query's layer, the format and load refusals with gate rows, `actions.yaml`'s ceiling equal to §6's formula).
2. **§9.2's measurements,** in order: the flash band in D at three grids and three steps, the margins, e_dt and s_floor
   with interpolated beat times; then D and the cap committed before the graded run. s_floor's input is the contact
   bound 6.0b derived and committed, not `fire_solid.md` §6's round 3%; a bar still underived goes on B30 in your
   commit (CLAUDE.md, three kinds of bar).
3. **The heat-source path retired** (§9.4, TP6; §10's rows not marked †, all of them yours): 5b's sphere `kindle`,
   its last producer, goes, and with it `HeatSource`, `sources`, `source_exposure` and `Deposit`, as one recorded
   digest break with the pilots member (`sim_core.md` §12's rule); `ignite`'s and `douse`'s writer rows leave
   `boundaries.md` §5; `content/items/torch.yaml` takes the version after 5b's sphere-era file, checked against the
   ceiling at load with a gate row; the heat-source tests in `tests/test_cross_tier.py`, `test_determinism.py`,
   `test_exposure.py` and `test_deposit.py` are deleted or rehomed on the pilot, each named in the commit. The header's
   document digests move, so the replay golden (`tests/fixtures/replay/`'s live golden: its newest directory, `v1/` once 5a merges (O191), never an older one) is re-recorded on CI's Linux image (O152
   (4), O153 (2)) and the break named, never on a Mac.
4. **§9.4's controls,** each proved by deletion, and **the four `ignite` red gates** §9.4 names, closed by the
   deletion in item 3, never loosened: their subject is gone, so a gate deleted before item 3 lands is a gate closed
   without its fix.
5. **The band-aids out:** the `TEMPORARY(phase1)` ceilings in `data/world/actions.yaml` (their reason's stale
   `docs/architecture.md` pointer, W-N1, goes with them), with each file's bullet under Phase 1 in `docs/roadmap.md`;
   the markers §10 places in `core/solid.py`, listed under Phase 2, spelled `TEMPORARY(phase2/6-2)`: §10 and TP2 write
   `phase2/6.2`, which `scripts/lint_markers.py::TEMP_TARGET` refuses (no `.` in a step); the spelling is recorded
   against TP2 for the owner to confirm (planning_3 question 13), and `torch_pilot.md` §10's row is corrected with it.
6. **§7's Known gaps** into `docs/known_gaps/`, one file each, with numbers, in this step's commit, and §9.4's
   `douse`: applied and fruitless until 6.2's water sink, a Known gap (the 5b design's `bodies.md` §14 Q5, if ruled
   otherwise, governs).
7. **OD-A16's two delays** (§12): `kindle` to `t_flash` at the exit with its spread, and the receipt to the first
   change in a declared stimulus row ("none" in Phase 1), recorded in the roadmap's OD-A16 row.
8. **The unpiloted-crossing count** over holds, measured first; if it is zero for every hold, say in `torch_pilot.md`
   that the pilot condition has no shipped-path deletion proof (E2-S3).

**Not yours:** the exit script and its goldens (step 8); the pilot record's save round trip and golden (step 9,
`torch_pilot.md` §2).

## Files you may touch

Every file and section in `torch_pilot.md` §10's rows not marked †, and its placement list (`core/fuel_geometry.py`,
`applier.py`, `solid.py`, the removal in `simulation.py`); with them `src/simcore/core/` (a new pilot module,
`deposit.py`, `exposure.py`, `heat.py`, `world.py`, `checkpoint.py`, `physics.py`, `intents.py`, `fields.py`,
`tick_digest.py`, `refusals.py`, `limits.py`), `src/simcore/adapters/loaders.py`, `data/world/actions.yaml`,
`content/items/torch.yaml`, `scripts/lint_gates.py`, `scripts/gate_rows.py`, `tests/`, `tests/fixtures/` (with
`tests/fixtures/replay/`), `CLAUDE.md`'s Layout lines for `exposure.py`, `deposit.py` and `world.py`, `docs/generated/`,
`docs/known_gaps/`, `docs/standards_backlog/` (B30's row), `docs/design/torch_pilot.md` (measured values where it says
"values at 6.1b", and §10's marker spelling), `sim_core.md` §1, §3, §6, §9 and `boundaries.md` §5's writer table (in
place), `docs/plans/checklists.md` ("Step 6", as state), `docs/roadmap.md` (the Phase 1 bullets, Phase 2's list, the
step 6 row, OD-A16's row, this step's row), and `docs/design/reviews/torch_pilot_build/`.

## Review

Executor, Architecture, Physics and resolution, Determinism and replay, Wire integrity, Trust boundary (new formats).
One round, one delta, then stop ([`rules.md`](rules.md)).

## Ids

For each id you need, ask the owner for it, as `rules.md` ("Records") says, until planning_3 question 9 is ruled; if it
is ruled as recommended, take the next free id at writing time, checked against `main` and every open branch.

## Exit test

```bash
set -e
! grep -rn 'TEMPORARY' data/world/actions.yaml || exit 1
for t in test_a_fire_that_has_burned_its_fuel_stops_heating test_the_fiercest_allowed_fire_has_the_same_outcome_at_every_rig_on_every_turn \
         test_a_fire_on_a_region_carved_hollow_heats_the_region_not_air test_the_crate_is_badly_burned_at_the_same_time_at_every_rig; do
  ! grep -rqn "def $t" tests/ || exit 1                                  # §9.4's four gates, closed by deletion
done
! grep -rnE 'HeatSource|source_exposure|\bDeposit\b' src/ || exit 1     # their subject is gone (item 3)
.venv/bin/pytest -q tests/test_act_validation.py tests/test_cross_tier.py tests/test_replay.py
test -f tests/test_pilot.py; git cat-file -e origin/main:tests/test_pilot.py 2>/dev/null && exit 1   # new with this step
MAXIM_OVERDRIVE_ALL_TIERS=1 .venv/bin/pytest -q tests/test_pilot.py
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Then `prepush: PASS <sha>` and every CI job read as `rules.md` says (six jobs since O169).
