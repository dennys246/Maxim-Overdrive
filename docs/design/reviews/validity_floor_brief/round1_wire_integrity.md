# Round 1, Wire integrity (W): `docs/plans/next_steps/validity_floor_build.md` at 859ef99

## Summary

1 BLOCKER, 4 SHOULD-FIX, 4 NIT. Every symbol, file, fixture path, format version, gate row and refusal code the brief
names exists at 859ef99 or is correctly described as new. Every src/scripts use of the renamed and retired names is
inside the touch list (chemistry.py, fuel_catalogue.py, fuel_feeds.py, gate_rows.py). The chemistry v1 → v2 path
matches `schema.py`'s repo-only rule. What's wrong: one exit-test line can't fail. Three downstream consumers are left
stale or dropped: two known-gap bodies, and the zero-rate test that the design assigns to this build while the brief
hands it to 6.1. The live golden paths are also hard-coded to a merge order the brief itself leaves open.

### W1 BLOCKER. validity_floor_build.md::Exit test: the `! grep` line can never fail under `set -e`

Bash's `set -e` ignores a pipeline negated with `!`. If `t_cut_k`, `lowest_cut_k`, `TRUNCATION_WINDOW_S` or
`MAX_TRUNCATED*` is left in `src/` or `scripts/` (for example `TRUNCATION_WINDOW_S` kept while its tests are deleted,
or `lowest_cut_k` left in a docstring or the gate row), grep finds it, `!` makes the status 1, and the script carries on
anyway. I measured it: `bash -c 'set -e; ! true; echo reached'` prints `reached`. That makes it the only line that
checks the retirement in src/scripts, and it is inert. A check that can't fail is a BLOCKER under the charter.
**Fix (verified):** `! grep -rn "t_cut_k\|lowest_cut_k\|TRUNCATION_WINDOW_S\|MAX_TRUNCATED" src scripts || exit 1`.
Under `set -e`, with a match, it exits 1 (measured in a scratch script). You could also widen the pattern to the other
retired names: `_cuts_negligible\|_truncated\b\|_Cut\b\|MASS_LOST_AT_300_S\|def largest`.

### W2 SHOULD-FIX. validity_floor_build.md::Scope 5 / Files you may touch: the live goldens are named for one merge order

The brief says you "may run beside 6.0b and the Store". Both of those re-record the same goldens. 6.0b item 4 bumps
`intent_log`, and its item 7 re-records the replay golden. The Store re-records `tests/fixtures/replay/`
(content_store.md, scope and touch list). Two things can go wrong:

- **6.0b merges first.** It moves the intent log to its next version. Following #165's pattern, the live goldens
  become `tests/fixtures/replay/v2/alley.log` and `tests/fixtures/formats/v2/intent_log_header.json`, and v1 is frozen.
  This brief's touch list then sends the builder to edit the frozen v1 fixtures. Its "Never" line and the exit test's
  `git diff --quiet` protect only v0, so nothing catches that.
- **Either one merges first.** `alley.log` and the header golden conflict on merge. A hand-resolved golden is not a
  recording. "Every tick line must equal the old golden's" is right only against the golden on merged main.

**Fix (unverified):** name the live goldens as "the current `INTENT_LOG.version`'s directory". Every older version's
directory goes under "Never" and under the exit test's `git diff --quiet origin/main`. Say that after any merge of
`origin/main` that moved either golden, the builder re-records both in the image (never resolves them by hand) and
compares tick lines against merged main's golden.

### W3 SHOULD-FIX. validity_floor_build.md::Scope 6: the per-object heat-bound gap's body is left describing a bound the build deletes

Scope 6 rewrites only the `gate:` of `docs/known_gaps/cutoff-heat-bound-is-per-kilogram-of-the-object.md`. The
gap's title and body still say, in the present tense, that "fire_solid §4.2 holds the heat the cutoffs leave
unreleased over 1,500 s to 0.05 K per kilogram". They also cite
`tests/test_fuel_catalogue.py::test_the_temperature_bound_is_per_kilogram_of_the_object`, a test this build deletes
along with the bound (scope 3). After the merge, `docs/known_gaps.md` (regenerated) states a bound and a test that
don't exist. No lint catches it: `lint_guards` checks `path::symbol` only in CLAUDE.md's Guard lines. Its
`closes_at:` is already in the floor's terms (validity_floor.md §3).
**Fix (unverified):** scope 6 and the touch list say to rewrite the gap's title and body too. They should give the
burnt-out-node verification distance that 6.1 measures, keep the PMMA1 numbers as history, and drop the deleted test's
citation, then regenerate with `scripts/records.py index`.

### W4 SHOULD-FIX. validity_floor_build.md::Scope 3 / Files you may touch: the load-time gap's measurement is about the code this build removes

`docs/known_gaps/fuel-catalogue-load-time-inside-the-file-budgets.md` says "the truncation bound and retention cap
read the chemistry's feed graph at each [corner]". It also says the dense-graph cost is "most of it in
`Feeds.largest`". Scope 3 deletes the truncation bound and `Feeds.largest`, so that gap's cause and its 89-minute
figure no longer describe the tree. The roadmap's Load row cites the gap too. The file isn't in the touch list, and
rules.md makes anything unlisted an open item, so the builder will leave it stale.
**Fix (unverified):** add the gap to scope 6 and the touch list. Have the builder either re-measure the
retention-cap-only path or mark the numbers as measured before the floor with a trigger to re-measure. That decides
whether the Load row's "per-corner work" item still stands.

### W5 SHOULD-FIX. validity_floor_build.md::Scope 2: a test the design assigns to this build goes to 6.1, and 6.1's brief doesn't carry it

`validity_floor.md` §5, "Tests the build owes", lists for this build: "a node with every rate zero keeps its densities
bit for bit for n = 0.5 and 1.5, each proved by deleting its guard". 6.1 gets only "§4.6's cases". Scope 2 says that
test is "the solid's and 6.1's … say so in your PR". `docs/plans/next_steps/6_1_solid.md` item 2 says only "Kinetics
… below and above each reaction's cited floor … with the frozen-T update exact for any n". It doesn't name the
bit-for-bit densities test, n = 0.5 and 1.5, or the deletion proof. A PR note isn't a consumer 6.1 reads, so the bar
can be dropped between the two steps. Moving it to 6.1 is reasonable, since there is no node until 6.1. But the
contract owner and the 6.1 brief disagree with this brief.
**Fix (unverified):** in this branch (exact-catchup), edit validity_floor.md §5 to move the bullet's node half under
"6.1", and add it to 6_1_solid.md item 2 in its own words. Or record the owner's ruling.

### W6 NIT. validity_floor_build.md::Scope 5: the v0 hedge can be answered now

"If the migrated v0 log's chemistry entry no longer matches a world built from v2, say how the migration test handles
it" can be answered today. The v0 header's content entries are read as plain `ENTRY`s (name, a whole-number version,
digest), with no check against the current format. `test_the_v0_golden_reads_and_migrates_but_its_world_is_refused`
uses `pytest.raises(Refused, match="registry")`, and `_check_world` lists every world key that differs, sorted. I
replayed the v0 log against a world whose chemistry was swapped for `tests/fixtures/fire/chemistry.yaml`. It was
refused with "the replay's world is not the log's: content, registry", `content_mismatch`. So the test still passes
once chemistry is v2, and no v0 byte moves.
**Fix (verified by that run):** state this in place of the conditional.

### W7 NIT. validity_floor_build.md::Scope 1: the test_validation edits the bump forces aren't named

The exit test catches these, so this is a NIT, but the brief could save a round:

- `test_the_committed_v0_chemistry_is_refused_by_version_not_migrated` matches `version must be 1, got 0`, which
  becomes 2.
- `_newer` loops over `(1, 0)`. On a v2 shipped file, it finds no `version: 1` or `version: 0` line and raises
  `AssertionError("no version line")`. The shipped file's only version line is `version: 1  # …`.
- The newer-format row matches `chemistry .* version must be 1, got 2`.
- The v1 golden's header comment, which must never be edited, names
  `tests/test_validation.py::test_the_committed_v1_chemistry_still_loads` as its holder. The refusal test that
  replaces it should say it is that golden's holder now, as the v0 test does.

### W8 NIT. validity_floor_build.md::Exit test: the frozen v1 chemistry golden isn't held unedited

The touch list correctly omits `tests/fixtures/formats/v1/chemistry.yaml`, but the exit test only diffs v0. **Fix
(unverified):** add `tests/fixtures/formats/v1/chemistry.yaml` to the `git diff --quiet origin/main` line.

### W9 NIT. validity_floor_build.md::Scope 4: "a new `retired` class" is a producer value, and the existing test already passes it

In `refusals.py`, a code's "class" is `RefusalClass(stages, producer)`. `test_a_built_code_has_a_producer_in_src_and_a_planned_one_has_none`
already requires every non-`BUILT` producer to have no producer in src. So setting
`producer="retired (O197)"` passes without the new test the brief asks for, and planned and retired codes stay
indistinguishable. A retired code still needs non-empty `stages` (`load`, by the class-order test). The module
docstring ("each such code's class names the step that brings its producer") also needs a line. **Fix (unverified):**
add a `RETIRED` constant beside `BUILT`, and a test that the retired codes are exactly `{cutoff_truncates}`, have no
producer in src, and keep their stage.

## What I checked

- I read common.md, the brief, validity_floor.md, rules.md, the chemistry_v1 and 6_0b, 6_1 and content_store briefs.
- I ran `git grep` over the tree at 859ef99 for every renamed and retired name, excluding `docs/design/reviews/`:
  - src: chemistry.py, fuel_catalogue.py, fuel_feeds.py (its module docstring and `_fed_first` docstring name
    `Feeds.largest`).
  - scripts: gate_rows.py rows `Cutoff.lowest_cut_k` and `Feeds.largest`.
  - tests: test_chemistry.py, test_fuel_catalogue.py, test_validation.py, and `Feeds.largest` in
    `test_a_melts_liquid_can_hold_all_its_solids_share`.
  - fixtures: fire/v0/v1 chemistry, schemas.txt.
  - docs: two known gaps and their generated index, plus history in decisions and spikes. `spikes/physics/solid` has
    its own `t_cut_k`, not the format's.
  - No design other than validity_floor.md names these symbols. fire_solid §5.1's row already says v2.
- The refusal registry: `SHIPPED` is unchanged and the `refusal.codes` marker lists codes only, so `contracts.md`
  needs no edit. That is correct as the brief says.
- Header goldens: `"name":"chemistry","version":1` and digest `7559a8…` appear only in `formats/v0|v1/intent_log_header.json`
  and `replay/v0|v1/alley.log`. There are no client wire fixtures and no other committed logs. `INTENT_LOG` is v1
  with migration {0}, and the header goldens are regenerated from `_header_doc()` with `encode_line`.
- I measured `set -e` with `!`, the fix, and the v0 replay message (W6), with the worktree's `.venv`. I wrote nothing to
  the worktree.
