# Wire integrity review, round 1 (validity floor build, 4b4880b)

Reader: Wire integrity lens, independent. Export of `4b4880b` at `<export>`; `origin/main` (`dc460e1`, the merge base)
archived to a scratch directory as `<main>`, both without the sealed spec-gen sets. Python: `<venv>`, run as
`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:. <venv>/bin/python -m pytest -q -p no:cacheprovider ...` from `<export>`.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 3 NIT.

## Findings

### W1 SHOULD-FIX `docs/known_gaps/hess-admission-near-its-bounds-depends-on-the-machine.md` (and its generated entry in `docs/known_gaps.md`)

**Defect.** This gap still describes the truncation bounds the build removed. Its body says "the Hess solve's rank
cut, its conditioning check and its residual test read LAPACK's SVD, **and the truncation bounds read `math.exp`**",
and it gives the margins the fixtures sat at as "truncated mass at most 0.0135 of its cap and heat 0.0031 of 0.05 K".
After this branch, nothing on the load path calls `math.exp`. `Reaction.rate_per_s` is its only use in
`chemistry.py` and the `fuel_*` modules, and nothing calls `rate_per_s` (see W4). `_floors_clear` compares
`t_valid_k` with a sum of three floats, which is exact IEEE arithmetic on every platform. So the gap names an
admission path that no longer exists and gives margins to bounds that no longer exist. The brief's §6 ("the records
it leaves true") named only two stale gaps, so this third one fell outside the brief's file list. The author followed
the brief, and the brief missed this gap.

**Failure scenario.** 6.1's author or a Determinism reviewer reads this gap as the owner of cross-machine admission.
They then budget for, or write a test around, `math.exp` rounding that can flip whether a chemistry loads. The gap's
`closes_at` trigger ("within 10⁻⁹ relative of a bound") is also read against bounds that are gone. The record is the
one owner of this fact (CLAUDE.md: "Record known gaps … with numbers"), and its numbers are now false.

**What I ran.**
- `grep -rnE "rate_per_s|math.exp|np.exp" src/simcore/core/chemistry.py src/simcore/core/fuel_*.py` in `<export>`
  finds only the definition at `chemistry.py:226/231`.
- `grep -rn "rate_per_s" src` finds no caller.
- A repository-wide grep for "truncation" outside reviews and decisions finds this gap as the only live record
  outside the two the brief named.

**Fix (unverified).**
- Drop "and the truncation bounds read `math.exp`" and the truncated-mass and heat margins from the body.
- Regenerate `docs/known_gaps.md` with `scripts/records.py index`.
- The file is outside the brief's list, so the coordinating session should approve widening the list first.

### W2 NIT `tests/test_validation.py::_fire_v2_chemistry`

**Defect.** The helper was renamed, but its docstring still reads "Every value of the **v1** chemistry golden,
written out". It now holds the v2 golden (`test_the_committed_v2_chemistry_still_loads`), not the v1 file, which
is refused. Its builder `_fire_v1_component` also keeps the v1 name, though v2's components are the same.

**Failure scenario.** At the next chemistry bump, the author reads the docstring and edits the v1 frozen fixture, or
keeps this helper aimed at the wrong golden.

**What I ran.** `grep -n "v1 chemistry golden\|_fire_v1_component" tests/test_validation.py` (lines 969 and 978).

**Fix (unverified).** Change the docstring to say "v2". Renaming the component helper is optional.

### W3 NIT `src/simcore/core/refusals.py::RefusalCode.CUTOFF_TRUNCATES` (enum comment), `refusals.render`

**Defect.**
- The comment above the enum value still reads as a live check: "chemistry v1: a recipe whose cutoffs drop more than
  fire_solid §4.2's bound (O179)". `fire_solid.md` §4.2 no longer states any such bound; it is now "Kinetics:
  published Arrhenius with a cited floor". The class entry's own comment says "retired" correctly, and so does the
  module docstring.
- The generated artifact `docs/generated/refusals.md` is the document other modules read: fire_solid §5.1 and §5.3
  and the tile design name gate codes through it. It now shows `retired` in its Producer column, but its prose never
  says what `built`, `retired` or a step name mean there. Only the module docstring says it.

**Failure scenario.** A reader of the artifact or the enum takes `cutoff_truncates` for a live load refusal and
expects to see it from `FuelCatalogue`.

**What I ran.**
- `grep -n "cutoff_truncates\|truncat" docs/design/fire_solid.md`: no hits.
- `sed -n 1,20p docs/generated/refusals.md`.
- `refusals.render() == docs/generated/refusals.md`: True, so the artifact is current, but its prose is silent on
  the column.

**Fix (unverified).** Mark the enum comment "(retired, O197 R6)". Optionally give `render`'s header one sentence on
the Producer column's values, then regenerate.

### W4 NIT `src/simcore/core/chemistry.py::Reaction.rate_per_s` ("A fix ships with a caller")

**Defect.** Removing `_cuts_negligible` took away `rate_per_s`'s only caller, so after this branch nothing on the
shipped path calls it. The commit's claim "The floor in the rate (§1): `Reaction.rate_per_s` … now reads
`t_valid_k`" holds only in unit tests (`test_the_rate_is_exactly_zero_below_the_floor_and_the_fitted_law_at_it`) until
6.1 builds the solid. The brief scopes this on purpose ("build no solid here"), so the code is correct. The problem
is that the hand-off doesn't say where the claim was measured.

**Failure scenario.** The PR reads as "every reaction's kinetics stop at its cited floor" in the running game. In fact
no shipped code evaluates a rate until 6.1, so 6.1's review may assume the solid inherits a floor that was proven on
its own path when it was only proven in unit tests.

**What I ran.** `grep -rn "rate_per_s" src` in `<export>`: only the definition.

**Fix (unverified).** One sentence in the PR body: `rate_per_s` has no shipped caller until 6.1's solid, and the
floor is held by its unit test until then.

## Checked and sound

- **Chemistry v2 end to end.**
  - `CHEMISTRY.version == 2`, with `refused={0: …, 1: …}`.
  - The shipped `data/materials/chemistry.yaml`, `tests/fixtures/fire/chemistry.yaml` and the new
    `tests/fixtures/formats/v2/chemistry.yaml` all say `version: 2`.
  - The v2 golden is exactly the frozen v1 golden with `version: 1 → 2` and `t_cut_k → t_valid_k`, its header comment
    aside. I checked this by diffing after a `sed` of those two substitutions: no difference.
  - The v1 refusal reason doesn't contain `t_cut_k`. The exit test's grep over `src` and `scripts` finds nothing
    (rc 1).
  - `_V0_REFUSED` names `t_valid_k`, as the brief asks.
  - The v0 and v1 refusal tests match "must be 2, got 0" and "must be 2, got 1: v1 cut each reaction at a".
  - `_newer`'s loop `(2, 1, 0)` hits the right line in each of the five shipped files. I checked each file's only
    `version:` line; no file holds a higher version string in a comment. The newer-format row expects "must be 2,
    got 3".
  - `schemas.txt` is current: `tests/test_formats.py` passes, and it compares the snapshot byte for byte.
- **The shipped read path.**
  - `loaders.load_chemistry`, `inputs.build` (`CHEMISTRY.read`, then `Chemistry.from_document`, then
    `_entry(CHEMISTRY, …)`) and `maxim_overdrive.data.chemistry` all go through the one `CHEMISTRY` format.
  - No file in `src`, `scripts`, `tests/*.py` or `data` names `t_cut_k`, `lowest_cut_k`, `Feeds.largest`, `largest(`,
    `_fed_first`, `Feeds.order` or the truncation constants. The one exception is
    `tests/test_validation.py:1087`, a historical comment.
  - `test_every_shipped_data_file_is_at_its_formats_current_version` passes. My export needed a `git init` and
    `git add` for its `git ls-files`; without that it fails with `CalledProcessError`, which is an artifact of my
    export, not a defect.
- **The chemistry digest claim.** I read the shipped file with each tree's `CHEMISTRY.read` and digested it:
  `sha256/c14n-1:7559a8cc…8f64` on both main and the branch. `version` is not in the document as read, so only the
  header entry's `version` field moves. The claim holds.
- **The goldens.**
  - In both `tests/fixtures/formats/v1/intent_log_header.json` and line 1 of `tests/fixtures/replay/v1/alley.log`,
    the only JSON difference from main is `content[1].version 1 → 2`. Each line is byte-equal to main's with that one
    substring replaced (Python check).
  - Lines 2 to 21 of `alley.log` are byte-identical to main's: `diff` empty, 21 lines each.
  - `diff -r` is empty against main for `tests/fixtures/replay/v0/`, `tests/fixtures/formats/v0/` and
    `tests/fixtures/formats/v1/chemistry.yaml`.
  - `INTENT_LOG.version == 1`, so v1 is the live directory, and `test_replay.py`'s `GOLDEN` reads `v1`.
  - No other committed file pins a chemistry header entry. I grepped the export for `"name":"chemistry","version":`
    and found only the four fixtures and two review reports.
- **The v0 replay test.** It now matches `not the log's: content, registry$`, so the registry reason is required, not
  merely satisfied by the new content mismatch.
- **Tests.** I ran `test_chemistry`, `test_fuel_catalogue`, `test_refusals`, `test_validation`, `test_formats`,
  `test_replay`, `test_intent_log` and `test_lint_gates`: 3225 passed, and 1 failed only for the export artifact
  above. The failing test and the `_newer` and committed-golden tests rerun after `git init`: 17 passed.
- **The gate registry.**
  - `lint_gates.check_gates` over `src`, `scripts` and `tests` returns `[]` on both trees.
  - Mutations: removing the `Cutoff.lowest_floor_k` row gives "is an entry point with no row". Restoring the row
    under `lowest_cut_k` adds "names no public callable" and "tests/test_fuel_catalogue.py never names lowest_cut_k".
    Re-adding `Feeds.largest` gives "names no public callable". So the lint sees each public gate function, and the
    two row edits are needed and correct.
- **The refusal registry.**
  - `refusals.render()` equals the committed `docs/generated/refusals.md`.
  - The `refusal.codes` contract line is unchanged.
  - `CUTOFF_TRUNCATES` keeps a non-empty stage list (`load`).
  - The existing built-versus-planned test treats `retired` as no-producer.
  - The new test pins the retired set to `{cutoff_truncates}`.
- **Records.** `lint_records.check_records(files, base=None)` over the export returns `[]`, so `docs/known_gaps.md`
  equals its regeneration.
  - The two rewritten gaps cite `validity_floor.md` §2 correctly: its line 37 holds 4.6×10⁻⁵ and 0.03 s.
  - The load gap's arithmetic holds: 16 MiB / 1,225 B is about 13,700 recipes, and at 0.010 to 0.051 s each that is
    2.3 to 11.6 min.
  - The README's probe runs as written. I extracted it to a scratch directory and ran `probe.marginal(1)` at load
    average about 30 to 50. The branch's marginal cost was within noise of 0 (−0.006 s per recipe); main's was
    0.78 s per recipe, which is in line with the 1.03 to 1.29 s claimed under heavier load.
- **Deleted tests.** No live document cites any of the 14 deleted test names. The one exception is the frozen v1
  fixture's own header comment, which the brief keeps on purpose; the new refusal test's comment names that fixture's
  path, so a search for the path finds its holder.
- **Open by the author's own statement, not a finding.**
  - The roadmap's Floor row is not yet marked done; the commit says it waits for a PR number.
  - Commit `1c1a8d1` alone fails the replay golden test until `85cad1e`, as its message says. Only the head counts
    for the gate.
