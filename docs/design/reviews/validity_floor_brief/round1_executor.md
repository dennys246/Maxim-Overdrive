# Round 1, Executor (E): `docs/plans/next_steps/validity_floor_build.md` at 859ef99

## Summary

1 BLOCKER, 3 SHOULD-FIX, 4 NIT. Almost everything the brief says about today's code checks out against the tree: every
symbol, file, fixture path, gate row and refusal code it names exists where it says; the chemistry v1 to v2 path matches
`schema.Format`'s repo-only rule; and its account of the live and frozen goldens is right. I measured the golden claims
(below). The BLOCKER is in the exit test. Its negative grep is a `!` line under `set -e`, which bash never treats as a
failure, so a build that only bumps the version passes the whole exit test.

## Findings

### E1 BLOCKER. validity_floor_build.md::Exit test: the negative grep can never fail

Failure scenario: `set -e` does not apply to a pipeline inverted with `!` (bash manual, `set -e`), so
`! grep -rn "t_cut_k\|..." src scripts` returning 1 does not stop the script. I ran
`bash -c 'set -e; ! echo found | grep -q found; echo reached'` and it printed `reached`, exit 0. Suppose a builder bumps
`CHEMISTRY` to 2, adds `refused={0: …, 1: …}`, moves the shipped file and fixtures to `version: 2`, copies the v1 golden
to `v2/`, re-records the header, and does nothing else. Then `t_cut_k`, `lowest_cut_k`, `_cuts_negligible`,
`TRUNCATION_WINDOW_S` and `CUTOFF_TRUNCATES` as built all stay in the tree, and every other line of the exit test is
green: the version greps, the `test -f`s, the v0 diff, the named pytest modules (their existing tests still hold the
untouched code) and the standards lint. The exit test passes on a build that hasn't done items 1 to 4. The repository
already uses the working form: `2r_lock_135.md` writes `! grep -rq … || exit 1`.
Fix (verified that the idiom fails under `set -e`): `! grep -rn "…" src scripts || exit 1`.

### E2 SHOULD-FIX. validity_floor_build.md::Scope 6: the known gap keeps a body that describes the retired bound and cites a test this step deletes

Failure scenario: item 6 asks only for `cutoff-heat-bound-is-per-kilogram-of-the-object`'s `gate:` to be rewritten.
The gap's body still says "fire_solid §4.2 holds the heat the cutoffs leave unreleased over 1,500 s to 0.05 K … (its
bound … is stated there)". That is already untrue on this branch: `fire_solid.md` has no "truncat" left. The body also
cites `tests/test_fuel_catalogue.py::test_the_temperature_bound_is_per_kilogram_of_the_object`, which item 3 deletes
along with "the tests that held" the bounds. No lint checks known-gap test citations (`lint_guards.py` reads only
CLAUDE.md's `Guard:` lines), so after the build `docs/known_gaps.md` cites a test that doesn't exist and describes a
bound the code no longer has. That leaves 6.1 reading a false description of the gap it has to close.
Fix (unverified): rewrite the body as well as the gate. It should say what is open now (`validity_floor.md` §3: FDS
keeps reacting below the floor in a burnt-out node, and 6.1's runs measure that), keep the PMMA1 numbers as history,
and drop the deleted test's citation. Name the regenerated `docs/known_gaps.md`, which `rules.md` allows as an index
`records.py index` writes, in "Files you may touch" so the builder knows it changes.

### E3 SHOULD-FIX. validity_floor_build.md::Scope 2 and "Not yours": the design's bit-for-bit test is handed to 6.1, but 6.1's brief doesn't receive it

Failure scenario: `validity_floor.md` §5, "Tests the build owes", lists "a node with every rate zero keeps its
densities bit for bit for n = 0.5 and 1.5, each proved by deleting its guard" as this build's. Only its last bullet is
prefixed "6.1:". The brief moves the test to 6.1 ("say so in your PR, don't build a solid here"). Moving it is
reasonable, because there is no solid to test yet. But `docs/plans/next_steps/6_1_solid.md` never names the test: its
item 2 says "Kinetics … below and above each reaction's cited floor" and item 7 says "the floor and positivity". A
remark in a PR body is not a tracked item, so the n = 0.5 and 1.5 bit-for-bit case, which is the reason for §1's
"the frozen-T update is not applied" rule, can be lost between the two steps. Meanwhile the design still says this
build owes it.
Fix (unverified): have this step add the test, named with its n values and its guard-deletion proof, to
`6_1_solid.md` item 7 (and list that file under "Files you may touch"), or record the move in the roadmap's 6.1 row.
Either way, say which in the brief rather than leaving it to the PR text.

### E4 SHOULD-FIX. validity_floor_build.md::Scope 3: retiring `Feeds.largest` strands code and tests the brief doesn't name

Failure scenario: `Feeds.largest` is the only reader of `Feeds.order` (`fuel_feeds.py:65`), which `_fed_first`
computes (`fuel_feeds.py:51, 109`). Remove `largest` as told and you are left with a public dataclass field and a
Kahn's sort that nothing reads. Coverage stays green because `Feeds.of` still runs them, so nothing flags the dead
code. The module docstring (lines 6 to 8) and `_fed_first`'s docstring ("which `Feeds.largest` sets to 1") also go
stale. On the tests side, "with its tests" is ambiguous:
`test_fuel_catalogue.py::test_a_melts_solid_can_hold_what_its_liquid_is_fed` checks `largest` and
`liquids_reached` together. `liquids_reached` stays and feeds the retention cap, so deleting that whole test loses its
pool-reach coverage. `test_chemistry.py::test_a_melts_liquid_can_hold_all_its_solids_share` holds `largest` alone.
Fix (unverified): name `Feeds.order` and `_fed_first` as going with `largest` (checked: no other reader in `src/`,
`tests/` or `scripts/`), along with both docstrings. Say that a test mixing the two keeps its `liquids_reached`
assertions.

### E5 NIT. validity_floor_build.md::Exit test: the retired class and half the retired names are unchecked

Even with E1 fixed, the grep leaves out `_cuts_negligible`, `_truncated`, `_Cut`, `MASS_LOST_AT_300_S` and
`def largest`. The test `test_a_built_code_has_a_producer_in_src_and_a_planned_one_has_none` treats every producer
that isn't `BUILT` as planned, so `cutoff_truncates` still passes if it is reclassed as a planned step rather than
`retired`. Fix (unverified): add those names to the grep, plus
`python -c 'from simcore.core.refusals import CLASSES, RefusalCode as R; assert CLASSES[R.CUTOFF_TRUNCATES].producer == "retired"'`,
or whatever sentinel the build adds.

### E6 NIT. validity_floor_build.md::Scope 1: the grep forces an edit to v0's refusal reason, and comments outside `src`/`scripts` keep the old name

`chemistry._V0_REFUSED` contains "holds each t_cut_k at or above their sum", so the (fixed) grep fails until the
builder rewrites a historical refusal reason. `test_validation.py`'s regex matches only its first words, so the edit is
safe, but the brief should say it's expected. The comment on line 7 of `data/materials/chemistry.yaml` ("every
reaction's t_cut_k is at least …") and the same comment in `tests/fixtures/fire/chemistry.yaml` fall outside the grep's
scope and would stay stale. Fix: name all three.

### E7 NIT. validity_floor_build.md::Scope 5: the open question about the v0 log can be answered now

I measured this on an archive of 859ef99 in my scratch directory, with `CHEMISTRY` at 2 (`refused` {0, 1}) and the
shipped file and fire fixture at `version: 2`:
- `test_replay.py` plus `test_intent_log.py`: exactly two tests fail, the live header golden and the v1 alley replay
  (`content_mismatch: content`).
- `test_the_v0_golden_reads_and_migrates_but_its_world_is_refused` still passes. The refusal now names
  "content, registry", and `match="registry"` is a search.
- The 14 recorded tick lines are byte-identical before and after on this Mac.

The brief can state this outcome rather than ask the builder to discover it. One caution to add: the v0 test now passes
for two reasons, so it no longer isolates the registry move it was written for.

### E8 NIT. validity_floor_build.md::Scope 3: `fuel_fields`' module docstring

Line 6 lists `SURFACE_T_HALF_DIGIT_K` among the "tolerances more than one fuel module reads". Once the bounds retire,
only `chemistry.py` reads it. The brief limits the change to the line-34 comment. Fix: include the docstring.

## What I checked

- Every name in the brief, and every one in the round's list, with `git grep` over the tree, review files excluded:
  `chemistry.py` (field, `Cutoff.lowest_cut_k`, `_cuts_clear`, `_balances_close`, `_V0_REFUSED`, `rate_per_s`
  already returns 0 below the cut), `fuel_catalogue.py` (all seven retired names plus `first_node_m`'s
  `lowest_cut_k`), `fuel_feeds.py`, `fuel_fields.py:34–36`, `gate_rows.py:276` and `:287`, `refusals.py` (enum,
  `CLASSES`, `BUILT`, `render`), `docs/generated/refusals.md`, the `refusal.codes` row in `contracts.md`, and the tests
  in test_chemistry, test_fuel_catalogue, test_validation and test_refusals that use the names. None of the names
  appear in design docs other than `validity_floor.md`, and nowhere in `docs/generated` except the refusal table.
- `schema.Format`: repo-only formats are refused, never migrated, and refusal keys must be below the current version.
  So `refused={0:…, 1:…}` at version 2 is legal. `CHEMISTRY.version` exists, so the exit test's import line runs.
  The `schemas.txt` regeneration hint is in `test_formats.py:506`. The chemistry sample there is the fire fixture.
- The goldens: `test_replay.py` (`GOLDEN = v{INTENT_LOG.version}`, so v1 is live and v0 is the migration fixture
  since #165, merge 7818bfa), `test_intent_log.py`'s `encode_line(GOLDEN[name]())`, `intent_log_v0.py`, and
  `replay._check_world`. The chemistry `version: 1` entry is pinned in v0 and v1, in both the header and the
  alley.log. Measured as in E7.
- The O152 (4) and O153 (2) citations exist. The roadmap Floor row and the checklists "Step 6" heading exist.
  `fire_solid.md` §5.1 already says v2. The brief is 844 words.
