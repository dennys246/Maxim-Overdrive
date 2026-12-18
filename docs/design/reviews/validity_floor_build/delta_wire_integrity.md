# Wire integrity review, delta round (validity floor build, fold fd17532..7e96e90)

Reader: Wire integrity lens. I read only the fold's diff (`git diff fd17532 7e96e90`, 12 files). My export of
`7e96e90` is `<export>`, without the sealed sets. Commands ran from `<export>` as `PYTHONDONTWRITEBYTECODE=1
PYTHONPATH=src:. <venv>/bin/python ...`. To give `tracked_text_files` and the shipped-data test a file list, I ran
`git init` and `git add` inside `<export>`; the export is not a repository.

Counts: 0 BLOCKER, 0 SHOULD-FIX, 1 NIT (new). Round 1: W2 and W3 are fixed, W1 is open, and W4 is deferred.

## Round 1 statuses (set from the tree)

| Id | Status | Evidence |
|---|---|---|
| W1 | **open** (the owner rules) | `docs/known_gaps/hess-admission-near-its-bounds-depends-on-the-machine.md` is unchanged by the fold and still says "the truncation bounds read `math.exp`" (`grep -c` gives 1). The README's fold account and the commit message both leave it for the owner, because the file is outside the brief's list. Until the owner rules, the gap still states margins to bounds that no longer exist. |
| W2 | **fixed** | `_fire_v2_chemistry`'s docstring now reads "v2 chemistry golden", and `_fire_v1_component` is now `_fire_v2_component` at every call site. `grep "v1 chemistry golden\|_fire_v1" tests/test_validation.py` finds nothing. |
| W3 | **fixed** | The enum comment now reads "chemistry v1's truncation bounds (O179); retired with them by the validity floor (O197 R6), produced by nothing". `render()` now defines `built`, `retired` and a step name. The regenerated `docs/generated/refusals.md` equals `render()` (True). |
| W4 | **deferred** (author's commitment; trigger: the PR's opening) | The fix belongs in the PR body, which isn't in the tree. No PR exists for `phase1/validity-floor` yet (`gh pr list --head phase1/validity-floor --state all` returns `[]`). The README records "W4: the PR says `rate_per_s` has no caller until 6.1". Check it when the PR opens. |

## New findings in the fold

### DW1 NIT `docs/design/reviews/validity_floor_build/README.md` (the retention-cap probe, `melts.py`)

**Defect.** The second probe, which the load gap cites as its evidence, has dead lines:
- It imports two private names it never uses: `from simcore.core.fuel_catalogue import FuelCatalogue,
  _melts_retained, _loadings_fit`.
- It builds a `c9 = FuelCatalogue.__new__(FuelCatalogue)` that nothing reads.
- `import yaml` sits mid-script.

**Failure scenario.** A later step renames or folds `_loadings_fit` or `_melts_retained`. The probe then fails at
import, even though its measurement never touched either name. Whoever re-runs it to re-measure the gap (the Load
row's trigger) sees an ImportError instead of the measurement.

**What I ran.** I extracted the block to a scratch directory and ran it as the README says, `PYTHONPATH=src:.:<probe
dir> <venv>/bin/python <probe dir>/melts.py 96`. It completes and prints:
- 229 components;
- 96 liquids reached by `l000`;
- 1,470 bytes per recipe and 11,413 recipes in 16 MiB;
- a marginal cost of 0.0056 s per recipe at load average about 30 to 50.

This matches the gap's shape figures. The gap measured 0.018 to 0.019 s under load average about 130; mine was lower,
in the same direction.

**Fix (unverified).** Drop the two private imports and the `c9` line. Moving the `yaml` import to the top is optional.

## Checked and sound

- **`docs/generated/refusals.md`.**
  - It equals `refusals.render()`, and `tests/test_refusals.py` passes.
  - The fold changes only the two header prose lines. The `<!-- contract: refusal.codes: … -->` marker line is
    unchanged in the diff, so the contract is unaffected.
  - `tests/test_lint_contracts.py` passes.
- **`docs/known_gaps.md`.**
  - `lint_records.check_records(files, base=None)` returns `[]`: the index equals its regeneration from the edited
    record, and the header hash moved with it.
  - The arithmetic holds. 16 MiB / 1,470 B = 11,413 recipes ("about 11,400"). At 0.018 to 0.019 s each that is 205 to
    217 s, which is "about 3.5 minutes".
  - The title change ("can take" to "takes") is consistent with the body.
- **The gate rows for the reduced `Feeds`.**
  - `lint_gates.check_gates` over `src`, `scripts` and `tests` returns `[]`, and `tests/test_lint_gates.py` passes.
  - The three rows (`Feeds`, `Feeds.of`, `Feeds.liquids_reached`) still name public callables that exist.
  - `pool` and `sources` were dataclass fields, not gate rows, so no row went stale.
  - Nothing in `src`, `tests`, `scripts` or the live docs reads `Feeds.pool` or `Feeds.sources`. Every `.sources` hit
    is `World.sources`.
- **`_melts_retained`.**
  - The density per component is now computed once for every chemistry component (`held`), in sorted order, by the
    same `_liquid_density` call it made before. Each corner's sum reads `held[n]` for the corner's own keys, which are
    loadings, and loadings are components because `_references_resolve` checks that first. So the floats are
    identical to before.
  - `tests/test_fuel_catalogue.py` passes, including the new two-hop reach test.
- **The golden's recording (D2).** The author's scratch directory for that recording holds the `record.sh`, the two
  outputs and the log.
  - Its `record.sh` is byte-identical to the README's block (`diff` empty).
  - Its `out/alley.1.log` is byte-identical to the committed `tests/fixtures/replay/v1/alley.log`, and `alley.1.log`
    is byte-identical to `alley.2.log` (`cmp`).
  - Its log prints `3.14.4 … 2.5.5 1.18.1 ('glibc', '2.43')`, "two recordings byte-identical", "32 passed" and
    "exit 0", which matches what the README records.
  - Its source tree equals `git show 1c1a8d1:` for every file I compared: `src/simcore/core/chemistry.py`,
    `src/simcore/core/fuel_catalogue.py`, `tests/test_replay.py`, `data/materials/chemistry.yaml` and
    `constraints/py3.14.txt`.
  - `tests/test_replay.py`'s `__main__` block writes `GOLDEN` (`v{INTENT_LOG.version}`, that is `v1`), and `tests/`
    is a package, so `-m tests.test_replay` re-records the file the script copies out.
  - The README's statement that `check_lock.py` was not run is honest. The header's environment entries equal main's
    golden's, as round 1 checked.
- **Tests.** `test_refusals`, `test_fuel_catalogue`, `test_validation`, `test_replay`, `test_lint_gates` and
  `test_lint_contracts` on `<export>`: 565 passed.
