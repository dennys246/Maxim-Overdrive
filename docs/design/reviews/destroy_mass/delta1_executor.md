# Delta round 1, Executor lens: 510c65b9..778fa66a (phase1/destroy-mass)

Tree: `<scratchpad>/del-executor` (git archive of 778fa66a); `simcore` imports from the export (checked). Destroy-mass
venv, read-only, `PYTHONDONTWRITEBYTECODE=1`. Every plant was made in the export and restored (diffed against a saved
copy: identical).

## Status of my round-1 findings (reviewer-set, read from the tree)

| Finding | Status | Evidence |
|---|---|---|
| E1 (= Wire B1) BLOCKER | fixed | Both reasons are now plain string literals (implicit concatenation of constants, no `f`), and `STEP` is gone. `tests/test_records.py -k red_gate`: 2 passed. All of `test_records.py`: 1 failure, `test_lint_records_runs_alone_on_this_repository`, which is `git ls-files` exit 128 because the export has no `.git`. Not counted |
| E2 NIT | fixed | The Hypothesis property is removed, so no message or test claims it runs. Roadmap row 132 now says the mass ledger step "adds a Hypothesis property over strikes", and the mass gap says the same |
| E3 NIT | fixed | `SPACINGS` (0.2, 0.1) parametrizes the mass gate. Raw failures at both spacings |
| E4 NIT | fixed | The ignition goes through `_act`, which raises RuntimeError on a refused outcome |
| E5 NIT | fixed | `_require_destroyed` raises RuntimeError when `destroyed_kg <= 0`. No precondition asserts any more |
| E6 NIT | fixed | The module docstring and both `_booked_*` docstrings say the mass ledger step adds its totals there. The step's brief does not exist yet ("brief to write"), so that brief still has to carry the edit. Not a defect today |

## New findings

### D1. NIT: `tests/test_destroyed_mass.py::test_a_strike_keeps_the_heat_it_destroys_on_the_books` does not cover thermal destruction

The mass gate has a `fire` cause. The heat gate covers strikes only. Yet the gap's own first measurement (42.2 of
84.0 MJ) came from a burn, that is, from `damage/thermal.py` destruction.

*Failure scenario:* the mass ledger step books the heat on the `damage.loads` path, or only for destroy requests
that come from a strike. All four heat cases then XPASS and the heat gap is closed, while thermal destruction keeps
deleting heat. The mass gate's `fire` cases don't catch this, because they read `_booked_kg` only.

There is a real obstacle to gating fire heat the same way. A fire tick adds heat, so the before and after totals can't
be compared without booking the fire's own input as well. That is why I rate this a NIT and not a SHOULD-FIX.

*Fix (unverified):* a defer is acceptable. The trigger is the mass ledger step's brief: it should name a heat case for
thermal destruction, for example comparing booked heat against the fire's cumulative deposit. The gap file should say
that the gate covers strikes only.

No other new defects were found in the diff's hunks. The only code change is the test file; the rest are documents.

## Checked and true

- **Shipped path.** Every case goes through `Simulation.step`. The strikes and the ignition are records through `_act`,
  and the fire's destruction happens inside `physics_steps`. Ten cases: mass is whole, partial and fire at 0.2 and
  0.1 m; heat is whole and partial at 0.2 and 0.1 m.
- **Raw failures (`--runxfail`).** All ten fail on their assertion line, none on a precondition. Mass lost: whole
  129.600 / 129.600 kg, partial 33.600 / 33.600, fire 33.600 / 81.600 (0.2 / 0.1 m). Heat lost: whole 34.36 / 34.36 MJ,
  partial 15.86 / 16.04 MJ. Every number matches the reasons and both gap files.
- **Heat split (re-measured).** The crate held 4.4012 MJ above 0 °C at the start. After 60 s of fire it holds
  34.3645 MJ, so 29.963 MJ was added in the crate. The fire added 30.00 MJ to the whole world, at both spacings.
- **Fire spread (re-measured).** At 120 s nothing is lost at either spacing. At 150 s, 33.6 kg against 52.8 kg (1.57×).
  At 180 s, 33.6 kg against 81.6 kg (2.43×). The gap's "1.6×" and "2.4×" are true.
- **`REL`'s comment.** With an exact per-cell booking, the residual is -1.6e-16 or 0.0 for both strikes at 0.2, 0.1
  and 0.05 m, and the mass residual is 0.0. One cell is 4.8 kg of 8,769.6 kg. True.
- **Preconditions.** Every precondition raises RuntimeError: `_act` on a refusal, `_require_destroyed` on no loss or a
  gain, and the heat gate's whole-array temperature comparison across the strike's tick. None raises the gates'
  `raises=AssertionError`.
- **Guard proofs.** I wrapped `MaterialGrid.destroy` to book each destroyed cell's density times V, and
  (rho_cp[mat] - rho_cp[air]) * T * V, and added those totals in `_booked_kg` / `_booked_j`. All 10 cases gave
  `XPASS(strict)`. Then I booked the heat at the region's mean temperature instead: whole 0.2 and whole 0.1 XPASS,
  partial 0.2 and partial 0.1 XFAIL, so the partial case does reject a mean booking. After the restore: 10 xfailed.
- **Hygiene and records.** `ruff check` and `ruff format --check` are clean. Both gap files name the gate ids that
  exist. `test_records.py` gives 110 passed, with only the git-dependent test failing.

## What I ran

- `pytest tests/test_destroyed_mass.py tests/test_records.py`
- `pytest --runxfail -rf tests/test_destroyed_mass.py`
- The exact-booking plant and the region-mean plant (`PLANT=mean`) on the heat gate
- Three measurement scripts in `<scratchpad>`: fire loss at 120, 150 and 180 s; the crate's heat split; the residual at
  three spacings
- `ruff check` and `ruff format --check` on the test file
