# Round 1, Executor lens: 510c65b9 (phase1/destroy-mass)

Tree: `<scratchpad>/rev-executor` (git archive of 510c65b9); `simcore` imports from the export (checked). Runs used the
destroy-mass venv, read-only, `PYTHONDONTWRITEBYTECODE=1`. Every mutation was in the export and restored (diffed
against a saved copy).

## Findings

### E1. BLOCKER: `tests/test_destroyed_mass.py::test_a_strike_keeps_the_mass_it_destroys_on_the_books` and `::test_a_strike_keeps_the_heat_it_destroys_on_the_books` (their `reason=`) break `tests/test_records.py::test_every_gaps_red_gate_names_its_gap_and_every_named_gap_exists`

`_red_gate_reasons` in `tests/test_records.py` collects a red gate's reason only when it is an `ast.Constant` string.
Both new reasons concatenate a plain string with an f-string (`f"... Fixed in {STEP}."`, and `f"heated by ..."`),
which parses to `ast.JoinedStr`. So neither gate is found, and the records test fails on the first new gap:

```
AssertionError: destroyed-solid-mass-leaves-the-books's gate tests/test_destroyed_mass.py::test_a_strike_keeps_the_mass_it_destroys_on_the_books is no strict red gate
FAILED tests/test_records.py::test_every_gaps_red_gate_names_its_gap_and_every_named_gap_exists
```

The failure scenario is this commit: the gate goes red, and if the test were changed to tolerate it, the gap-to-gate
link (records_layout §5, A-S7) would stop being checked for both gaps. The commit message reports no full-suite or
prepush run. The other `test_records`/`test_tooling_config` failures I saw come from the export having no `.git`
(`git ls-files` exit 128), not from this diff.

*Fix (verified):* make both reasons plain string literals by writing the text of `STEP` inline ("Fixed in the mass
ledger step (phase1/mass-ledger, O226).") and dropping the `f` prefix on the two f-string fragments, neither of which
has a placeholder after that. Then `pytest tests/test_records.py tests/test_destroyed_mass.py -k "red_gate or destroy"`
gives 2 passed, 3 xfailed. `STEP` is then unused, so delete it. The other choice is to have `_red_gate_reasons`
evaluate JoinedStr, but that changes a guard and belongs in a separate fix.

### E2. NIT: `tests/test_destroyed_mass.py::test_a_strike_keeps_the_mass_it_destroys_on_the_books`: the property runs one input while red

With the explicit `@example` failing, Hypothesis raises at once and never reaches the generated phase. I logged each
call: under the red gate exactly one input runs (`1e9, 0.2`). The commit message ("a Hypothesis property over strike
energy and sigma") is true only after the flip. Under the planted ledger (E-proof below), 101 inputs ran. 46 of them
destroyed mass (39 took the whole crate, 129.6 kg, and 7 took between 4.8 and 1,358.4 kg, beyond the crate). The
other 55 destroyed nothing. None were refused (no RuntimeError). So the property reaches far enough once it can run.
The problem is only how the message words it. *Fix (unverified):* say "explicit example while red; the property runs
at the flip".

### E3. NIT: `tests/test_destroyed_mass.py::test_a_strike_keeps_the_mass_it_destroys_on_the_books` (reason): "at 0.2 and 0.1 m" isn't held by the gate

The gate runs only at `dx_m=0.2`. I measured 0.1 m separately and the claim is true (129.6 kg, 216 cells), but a
regression at 0.1 m would not show in this gate. *Fix (unverified):* parametrize `dx_m` like the heat gate. It costs
little: the whole file runs in about 4 s.

### E4. NIT: `tests/test_destroyed_mass.py::test_a_strike_keeps_the_heat_it_destroys_on_the_books`: the ignition's outcome is not a precondition

`sim.step([record(IGNITE, ...)])` discards the outcome. If the ignition were refused, the crate would sit at 20 °C. The
gate would stay red (a destroyed cell at 20 °C still loses heat above 0 °C), but the "500 kW for 60 s" scenario, and
the 34.36 MJ in the reason, would be silently untrue. Today the ignition succeeds (checked). *Fix (unverified):* raise
RuntimeError on `not outcome.success`, the same way `_strike_the_crate` does.

### E5. NIT: `tests/test_destroyed_mass.py::test_a_strike_keeps_the_mass_it_destroys_on_the_books`: `assert destroyed_kg >= 0.0` is a precondition that raises the gate's own `raises=` type

If that line ever failed, the gate would count it as the expected failure. CLAUDE.md says a precondition raises
something other than the `raises=` type. *Fix (unverified):* `if destroyed_kg < 0: raise RuntimeError(...)`.

### E6. NIT (documented, flagged so it isn't lost): the gates flip only when `_booked_kg` and `_booked_j` are edited

Both helpers read only the cells. A real ledger that lands without editing them leaves both gates xfailing forever,
with nothing to show that the gap closed. The known gap's fix paragraph and the helpers' docstrings do say the step
edits them, and I see no cleaner mechanism: calling the future API would need a broader `raises=`. The mass ledger
step's brief should name this edit as part of the flip.

## Checked and true

- **The raw failures** (`--runxfail`). Mass: `AssertionError: 129.600 kg left the books`, `8640.000000000002 ==
  8769.600000000002 ± 8.8e-09`. Heat at 0.2 m: `34.36 of 186.81 MJ lost` (152,448,008.59 against 186,812,518.08). At
  0.1 m the result is the same (152,448,113.29). Both fail on the assertion line, not in a precondition.
- **The shipped path.** Everything goes through `Simulation.step`: the strike is a record, and destruction goes
  through `damage.loads` to Topology to `MaterialGrid.destroy` (grid.py:444, which sets material to AIR and integrity
  to 0 and touches no ledger). `damage/thermal.py` reaches the same destroy through Topology.
- **The heat preconditions are real.** On the strike's tick `report.physics` is False. `physics_steps` stops on a
  physics tick; physics runs every 0.5 s and a tick is 0.1 s. No temperature changes anywhere on the strike's tick (I
  checked the whole array), so the strike adds no heat that could hide the loss. The crate region keeps its cells
  after destruction (`destroy` doesn't touch `region_id`): 27 cells at 0.2 m and 216 at 0.1 m, so `.any()` is
  evaluated over a non-empty mask and can't pass vacuously. The strike destroys 27 and 216 cells, all inside the crate.
- **The guard proofs, repeated.** For mass, I wrapped `MaterialGrid.destroy` to add each destroyed cell's density times
  volume to a ledger and `_booked_kg` added it: `[XPASS(strict)]`. Restored, the gate xfails. For heat, I booked
  `(rho_cp[orig] - rho_cp[air]) * T * V` over the destroyed cells. The residual relative to the total was -1.6e-16 at
  0.2 m and 0.0 at 0.1 m, against a bar of 1e-12, so an exact booking reaches the bar at both spacings. The bar also
  rules out a ledger that books the solid's full heat while air appears at T. That is correct: such a ledger would
  create energy.
- **`raises=AssertionError`** is the narrowest type, and the other preconditions raise RuntimeError.
- **The known gap's numbers.** A 500 kW fire for 180 s takes 33.6 kg at 0.2 m and 81.6 kg at 0.1 m (ran). The crate
  is 129.6 kg = 0.216 m³ × 600 kg/m³.
- **Hygiene.** `ruff check` and `ruff format --check` are clean on the new test.
- **Records.** O226 and the roadmap rows (132 for the mass ledger, and 6.0b citing O226) are present and match the
  gaps' `closes_at`.
