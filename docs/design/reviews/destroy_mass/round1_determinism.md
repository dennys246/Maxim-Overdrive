# Round 1, Determinism and replay lens: 510c65b9 (phase1/destroy-mass) vs e48e5176

Reader: Determinism and replay. Tree: `<scratchpad>/rev-determinism` (git archive of 510c65b9). `simcore` confirmed
imported from the export (`src/simcore/__init__.py` there); Hypothesis 6.170.15. All runs used
`PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`. Mutations were made in the export only and restored.

## Findings

### SHOULD-FIX 1: `tests/test_destroyed_mass.py::test_a_strike_keeps_the_mass_it_destroys_on_the_books`: the drawn examples never reach a partial crater
Measured with the xfail removed and the final assertion swapped for a log line (flipped-gate simulation), 101 bodies
ran (100 drawn plus the `@example`; the `@example` point was also drawn once). 68 destroyed at least one cell, 33
destroyed none (energies up to ~1.0e8 J at large sigma). Of the 68: 52 destroyed exactly the whole crate (129.6 kg),
16 destroyed more than the crate (148.8 to 1,704 kg: the strike reaches neighbouring solids), and **0 destroyed part of
the crate**. A sweep at sigma 0.2 m shows partial craters exist only at about 0.6 to 1.6 MJ (4.8 kg at 0.63 MJ,
33.6 kg at 1.0 MJ, 91.2 kg at 1.58 MJ), about 0.2% of the uniform 0 to 1 GJ energy range, and Hypothesis's float
draws never land there.
Failure scenario: the mass ledger step books destroyed cells correctly only when a whole region goes (say it books by
region, or skips cells whose neighbours survive, which is the crater-rim case where world_model §3's near-threshold
band lives). Every one of the 101 examples still passes, and the gate flips green on a ledger that is wrong for
partial craters.
Proposed fix, *verified* for the red state: add `@example(energy_j=1e6, sigma_m=0.2)` (33.6 kg of the 129.6 kg crate).
I added it in the export. The test stays `xfailed` (1 xfailed, 2.6 s). Both explicit examples fail with
AssertionError while the gate is red, and the strict `raises=AssertionError` still matches: no exception group escaped.
Alternatively, draw energy log-uniformly (*unverified*). Whichever is used, count the partial-crater reach after the
change.

### NIT 2: O226 record, `destroyed-solid-mass-leaves-the-books`, `docs/roadmap.md` "Mass ledger" row: "saved and in the tick digest" leaves out the costs of the digest contract
sim_core.md §9 (the digest's one owner) lists the members exhaustively and versions the scheme. A world-level ledger
total is a new member, or a new column of one, so the step has to amend §9's member list and checkpoint list and bump
the scheme. The intent-log reader refuses an unknown `tick_digest` scheme (`host/intent_log.py`, the check at the
`tick_digest`/`TICK_SCHEME` comparison; `tests/test_intent_log.py` exercises the refusal). Committed fixtures carry
`sha256/raw-1`: `tests/fixtures/replay/v0/alley.log`, `tests/fixtures/replay/v1/alley.log` and
`tests/fixtures/formats/v{0,1}/intent_log_header.json`. §9 already names `raw-2` as 5b's, so the step must also say
whether it lands inside 5b's bump or takes its own. The statements are consistent with the contracts: inside the
window, as a declared writer, checkpointed and digested is the right shape, and a running total that lives outside
the cells must be checkpointed and digested, or restore and replay can't reproduce it. They just don't name the price
(a §9 edit, a scheme bump and a migration or re-record of the replay goldens, per "old fixtures stay committed").
Failure scenario: the step's brief is written from O226 alone, the digest change lands as an unannounced member, and
the replay goldens either break or get re-recorded with no migration.
Fix (*unverified*, a docs edit): one clause in the roadmap row or the known gap: "amends sim_core §9 (member, scheme
version) and migrates the replay fixtures".

No BLOCKER found.

## What I checked and measured

- **Runs deterministically and fast, red.** `pytest tests/test_destroyed_mass.py`: 3 xfailed in 4.5 s (13.8 s wall
  with interpreter start). Per-test call times: 0.32 s mass, 0.36 s heat at 0.2 m, 0.46 s heat at 0.1 m. Nothing needs
  `slow`. The tree's own scans pass with the new file in it:
  `test_determinism.py::test_the_simulation_and_tests_have_no_hidden_sources_of_nondeterminism`, `tests/test_isolation.py`,
  `test_tooling_config.py::test_red_gates_are_strict_and_warnings_are_errors` and `tests/test_hypothesis_profile.py`
  (97 passed). No clock, sleep, RNG, file or port is used. `@given` takes the profile (derandomize, deadline None,
  too_slow suppressed) and sets no `@settings` or `@seed`, so `refuse_unfixed` lets it through.
- **The generated examples don't run while red.** I instrumented the body to log each call: on the red run, exactly one
  call, the `@example` (1e9 J, 0.2 m). Hypothesis stops at the failing explicit example and never generates or shrinks,
  so the red cost is one body. The flip side: until the gate flips, nothing has run the 100 drawn examples on the
  shipped tree. I ran them by simulation: no drawn example is refused (no RuntimeError from `_strike_the_crate`, energy
  0.0 included, which destroys nothing), and none fails `destroyed_kg >= 0`.
- **Drawn examples after the flip.** They are deterministic: two runs of the file alone produced byte-identical
  example logs (`cmp`), and so did a run inside a selection with `tests/test_imagination.py` and
  `tests/test_hypothesis_profile.py` first. The 100 examples take about 1.6 to 2.6 s, still under "a few seconds". Reach
  is as counted in finding 1.
- **Importing from `tests/test_determinism.py`.** Derandomize seeds from the test function's own source, not from the
  module's imports. The local-constants pool that made examples import-dependent (O193) is emptied by `load()`, and the
  selection run above shows identical examples. It is an established pattern: six other test modules import from
  `tests.test_determinism`, and `tests/__init__.py` makes the module identity stable. One residue, already documented in
  `_hypothesis_profile.py`: the strategy's bounds come from `data/world/actions.yaml` through `LIMITS`, so a limits
  edit moves the drawn examples.
- **Heat test.** It is a plain parametrized test. Its preconditions raise RuntimeError, which is not the gate's
  `raises=`, so a precondition miss fails the gate instead of passing as xfail. That is correct. The "next tick runs no
  physics step" precondition depends on the integer tick cadence alone, so it is deterministic.
- **No effect on replay or digests now.** `git diff --stat e48e5176 510c65b9`, run read-only in the worktree, touches
  only `docs/` and `tests/test_destroyed_mass.py`: no `src/`, no fixtures, no data file. Tick digests, the replay
  goldens (`tests/fixtures/replay/`) and the format fixtures are unchanged.
