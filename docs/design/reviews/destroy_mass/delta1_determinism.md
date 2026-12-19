# Delta round 1, Determinism and replay lens: 778fa66a (fold of 510c65b9)

Reader: Determinism and replay. Tree: `<scratchpad>/del-determinism` (git archive of 778fa66a); `simcore` imported
from the export's `src/`. All runs `PYTHONDONTWRITEBYTECODE=1 -p no:cacheprovider`. Mutations in the export only,
restored (`diff` clean) and the probe directory deleted.

## Status of my round-1 findings

| Finding | Severity | Status | Read from the tree |
|---|---|---|---|
| Determinism 1: drawn strikes never reach a partial crater | SHOULD-FIX | `fixed` | The property is gone from this branch; `PARTIAL = Strike(1e6 J, 0.2 m)` is now a fixed case of both gates at 0.2 and 0.1 m. Measured: it destroys 33.6 of 129.6 kg at both spacings, so a whole-region or region-mean ledger can no longer pass every case (the fold's own plant agrees for heat). The failure scenario I named is closed deterministically, which is stronger than an `@example`. The property itself is deferred to the mass ledger step, and that trigger is recorded (roadmap "Mass ledger" row, mass gap's last paragraph). Not recorded: that the property must reach partial craters (log-uniform energy, or a count of its reach). With the fixed partial case permanent in the gate, that is now a NIT for the step's brief, not a blocker here. |
| Determinism 2: O226 leaves out the digest contract's cost | NIT | `fixed` | O226 (author's reading) now names the `sim_core.md` §9 amendment (a member and the checkpoint, handed to save v0), the scheme version beside `raw-2` and the `raw-1` replay fixtures. Accuracy checked against §9 below; one wording residue as new NIT 2. |

## New findings

### NIT 1: `tests/test_destroyed_mass.py::test_destroying_keeps_the_mass_on_the_books` (and the heat gate's `partial` case): nothing holds the partial strike partial
The `partial` case exists only to leave a rim, but its one precondition is `_require_destroyed` (destroyed > 0). 1 MJ
sits inside the narrow 0.6 to 1.6 MJ band where craters are partial (my round-1 sweep). A later damage-law change
(6.1b's §3 reconstruction of thresholds is the named one) can move it to take the whole crate, and the case silently
becomes a second `whole`.
Failure scenario, *planted*: PARTIAL's energy raised to 1e9 (standing in for a law shift) plus a ledger that books
129.6 kg only when the whole crate goes: all four non-fire mass cases XPASS strict, so the step would flip the gate
green on a ledger that is wrong for every partial crater, the exact hole round 1 named.
Fix, *verified*: after `_require_destroyed`, `if cause == "partial" and not destroyed_kg < crate_kg: raise
RuntimeError(...)` (same in the heat gate). On the shipped tree the six mass cases stay xfailed (4.2 s); with the
planted drift both partial cases fail with RuntimeError, not xfail. A symmetric check that `whole` takes all
129.6 kg costs one line too.

### NIT 2: O226 record: "migrate or re-record the `raw-1` replay fixtures"
§12 ("a later step re-records the newest directory") and `5b_code.md` ("re-records the newest directory, never an
older one"; older goldens stay as refusal fixtures) fix the rule. "The `raw-1` replay fixtures" reads as both `v0/`
and `v1/`, and if 5b's code merges first (the roadmap orders the mass ledger only before 6.0b, not relative to 5b)
the newest golden will be 5b's `raw-2` `v2/`, not a `raw-1` one. Fix (*unverified*, docs): "re-records the newest
replay golden (§12) and takes the scheme after whatever merged last". Not blocking.

No BLOCKER or SHOULD-FIX.

## O226 against `sim_core.md` §9

Accurate in substance: the member list is exhaustive ("Members, in order", 1–9) and a world-level total is none of
them (member 5 digests each effect's destroyed cells and volume per tick, but no running total), so a new member or
column is needed; the checkpoint list ("members 1–4's and 6–9's state") must name it; the scheme is versioned in the
header and `host/intent_log.py::Header.read` refuses an unknown `tick_digest` (`bad_version`). The code is still
`raw-1` (`core/tick_digest.py::SCHEME`) while §9 already describes `raw-2` (5b), so "beside `raw-2`" is the right
caution. O226 states no per-tick cost; §9's 30–40% figure is for rehashing written cells, and a scalar member adds
nothing measurable, so the omission is harmless.

## What I ran and measured

- **Fold touches nothing replay-relevant.** `FOLD.diff` changes only `docs/` and `tests/test_destroyed_mass.py`: no
  `src/`, data file, digest or fixture (`tests/fixtures/replay/v{0,1}`, `formats/v{0,1}` untouched).
- **Fast.** `tests/test_destroyed_mass.py`: 10 xfailed. The machine was at load average 43 (other sessions), so wall
  times are inflated: first run 15 s pytest, fire cases 4.7 and 4.5 s; two reruns of the fire cases alone, 0.9 to
  1.6 s each, 2.9 to 3.2 s user CPU for the whole process. Strike cases 0.01 to 0.7 s. Nothing needs `slow`.
- **Deterministic.** A probe ran all ten cases (mass lost, heat lost, final tick, SHA-256 of the material and
  temperature arrays) in two processes with `PYTHONHASHSEED` 1 and 999: byte-identical output. It also confirms the
  reasons' numbers: 129.6 / 33.6 kg at both spacings, fire 33.6 kg (0.2 m) and 81.6 kg (0.1 m) at tick 1801,
  heat 34.3645 / 34.3644 MJ whole, 15.857 / 16.037 MJ partial.
- **No clock, RNG, sleep, file or port; no Hypothesis any more** (no `@given`, so the profile question is moot).
  The heat gate's precondition now compares the temperature array across the strike's tick: deterministic.
- **Scans.** `test_determinism.py::test_the_simulation_and_tests_have_no_hidden_sources_of_nondeterminism`,
  `tests/test_isolation.py`, `tests/test_hypothesis_profile.py`, `tests/test_tooling_config.py`: 134 passed, 3
  failed, all three in `test_tooling_config.py` and all on `git ls-files` (no `.git` in an export), so not counted.
  `test_tooling_config.py::test_red_gates_are_strict_and_warnings_are_errors` passes. `tests/test_records.py`: one
  failure, also `git ls-files`, not counted; the rest pass (the reason-literal fix reads).
