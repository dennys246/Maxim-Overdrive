# Executor review, round 1 (validity floor build, 4b4880b)

Reader: Executor lens (`docs/code_review.md`). Tree: my export of `4b4880b` at `<export>`, checked byte-equal to the
commit for four files and diff-equal to `diff.patch` as a whole (23 files, +426 −421). To run the exit test's `git diff`
lines and `lint_standards.py --base origin/main`, I made `<export>` a local repository: a base commit from `git archive
origin/main` (the sealed spec-gen test sets excluded at archive time), recorded as `refs/remotes/origin/main`, then the
export's own tree as the head commit. `git diff --stat origin/main HEAD` there equals `diff.patch`'s file list and
counts. Every run below used `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:. <venv>/bin/python`, and every mutation was
undone with `git checkout` before the next.

Counts: 0 BLOCKER, 1 SHOULD-FIX, 4 NIT.

## Findings

### E1 — SHOULD-FIX (pre-existing on main, not introduced here) — `src/simcore/core/fuel_feeds.py::_downstream`

**Defect.** No test checks that a liquid more than one reaction away is reached. `Feeds.liquids_reached` promises
"at any depth", and the retention cap sizes a loading or skeleton by every liquid it can become through
`_liquid_density` and `_melts_retained`. Cutting the walk to one hop (`todo.append(target)` → `pass`, so `seen` gets
only the direct targets) leaves every test green.

**Failure scenario.** Someone "optimises" `_downstream` to direct successors only. A recipe whose skeleton becomes a
wax liquid through two reactions (cellulose → char → wax liquid) is then admitted by the catalogue, though its liquid
cannot be held in the void: the retention cap (fire_model §2.3) silently stops applying at depth two, and nothing goes
red.

**What I ran.** The mutation above on the branch: `tests/test_fuel_catalogue.py tests/test_chemistry.py
tests/test_validation.py` gave **489 passed**. The same mutation in a worktree of `origin/main`
(`test_fuel_catalogue.py`, `test_chemistry.py`) gave **204 passed**, so the gap predates this branch. The deleted tests
never covered it either: they read `Feeds.largest`, which walked `order`/`sources` rather than `_downstream`. I raise it
here because the brief requires that `liquids_reached` stays tested (scope 3), this branch rewrites `fuel_feeds.py`,
and the file is on the brief's touch list. For comparison, two other mutations were caught: not joining melt pools
(`pool[b] = a` → `pass`, 4 tests red) and ignoring the liquid's density in `_liquid_density` (2 red).

**Proposed fix (verified).** Add a test like this to `tests/test_fuel_catalogue.py`:

```python
def test_a_liquid_two_reactions_down_is_reached():
    def chain(doc: dict[str, Any]) -> None:
        _smoke(doc, "char_wax_like", "char_like", {"wax_liquid_like": 0.1})

    feeds = Feeds.of(_chemistry(chain))
    assert feeds.liquids_reached("char_like") == ("wax_liquid_like",)
    assert feeds.liquids_reached("cellulose_like") == ("wax_liquid_like",)  # through char, two reactions down
```

It passes on `4b4880b` and fails under the one-hop mutation (run as `-k probe_a_liquid` with the test appended, then
removed). A catalogue-level variant, a refused recipe at depth two, would also hold the retention cap end to end;
that variant is unverified.

### E2 — NIT — `src/simcore/core/fuel_feeds.py::Feeds.of` (the `sources` yields and the pool-mate exclusion)

**Defect.** `Feeds.largest` was the only reader of the yield values in `Feeds.sources`. `_downstream` reads only the
(target, source) pairs, so summing `into[...] += y` per target now computes a number nothing reads. The pool-mate
exclusion (`pool[product] != src`) no longer changes any result either: a self-edge cannot change a walk that already
starts at its own pool. The tests that held both were deleted with `largest`: `test_a_reaction_within_one_pool_moves_no_mass_into_it`
and `test_a_product_with_two_feeders_waits_for_both_and_sums_what_each_gives`.

**Failure scenario.** No behaviour is wrong today. A later reader takes `sources`' yields for checked numbers, but
nothing has held them since this commit. The module docstring still opens on "fire_solid §4.2", the cutoff section,
though only fire_model §2.3's retention cap reads the module now.

**What I ran.** Dropping the pool-mate exclusion (`if product in pool and pool[product] != src:` → `if product in
pool:`) gave 489 passed in the three files above. By reading the code: no reader of `sources`' second element remains
in `src/` or `scripts/` (grep of `Feeds`, `.sources`, `.reach`).

**Proposed fix (unverified).** Store each pool's feeder set without yields, or keep the yields and say in the
docstring that nothing reads them. The brief retires `largest`, `order` and `_fed_first` by name; this is their
residue, not a requirement it states.

### E3 — NIT — `docs/known_gaps/fuel-catalogue-load-time-inside-the-file-budgets.md`

**Defect.** The comparison "about 2 to 12 minutes, against about 89 before" sets this branch's measurement against
the old text's 89 minutes, which came from a different measurement: Trust DT2's 0.39 s per recipe. The gap's own
same-minutes `main` figures, 1.03 to 1.29 s per recipe × 13,700 recipes, put "before" at about 235 to 295 minutes. So
the before/after pair uses two methods (CLAUDE.md asks for one). It understates the improvement, so it is not a safety
problem.

Two smaller points:
- "The graph and the chemistry are built once per catalogue (0.7 to 1.3 s here)". `Chemistry.from_document` runs
  before and outside the catalogue. In my runs the chemistry took 0.48 to 0.66 s and the feed graph 0.06 to 0.18 s
  (cProfile: `Feeds.of` 0.175 s, `_downstream` 0.148 s of it).
- The probe's dense case has no melt transitions, so `_melts_retained`'s liquid path never runs at any corner. DT2 is
  the worst case for the retired, edge-heavy bound. The brief asks for "the budgets' worst case", and no one has shown
  that DT2 is still the worst case for the code that remains.

**What I ran.** The README's probe, extracted verbatim, `probe.marginal(3)` twice on each tree, back to back (load
average 18 to 30): branch **0.0037 and 0.0037 s** per recipe, `main` **0.83 and 0.54 s**. `probe.main(3)`: chemistry
0.659 s (branch) and 0.484 s (main). The gap's direction and order of magnitude hold (my branch figure is below its
0.010 to 0.051 s, at a lower load), and so do the arithmetic and the edge count (7,168 = 224 × 32). My `yaml.safe_dump`
of the probe recipe is 1,368 bytes, not 1,225. That moves "13,700 recipes" to about 12,300, which does not matter.

**Proposed fix (unverified).** State "before" from the same-minutes `main` run, and either measure one dense case with
melts or say the probe has none.

### E4 — NIT — `tests/test_validation.py::_fire_v2_chemistry`

**Defect.** The docstring still says "Every value of the v1 chemistry golden", but the helper now holds the v2 golden.
Its component helper is still named `_fire_v1_component`.

**Failure scenario.** A reader searching for what holds the v1 golden lands on a v2 helper. **What I ran.** grep.
**Fix (unverified):** say v2.

### E5 — NIT — `docs/roadmap.md` (the Floor row)

**Defect.** Scope 6 requires "the roadmap's Floor row is marked done with the PR and commit". At `4b4880b` the row
(line 128) still describes the step as planned. Commit `8115962` says this waits for a PR number. It is an open scope
item, named by the author, not hidden. **What I ran.** grep of `docs/roadmap.md`.

## Checked and found sound

- **Exit test, in-tree lines:** all pass from `<export>`. `version: 2` is shipped. `CHEMISTRY.version == 2`. The
  retired-names grep over `src scripts` finds nothing. The v2 golden exists. `INTENT_LOG.version` is 1. The `RETIRED`
  set is `{CUTOFF_TRUNCATES}`. `lint_standards.py --base origin/main` reports PASS with 0 findings.
- **Exit test, frozen goldens:** `git diff --quiet origin/main` is empty on `tests/fixtures/replay/v0`,
  `tests/fixtures/formats/v0` and `tests/fixtures/formats/v1/chemistry.yaml`. I checked this both in the local
  repository and as `git diff origin/main 4b4880b` in the worktree's repository, read-only.
- **The exit test's pytest list:** 3,202 passed. One test failed only because the bare export had no git
  (`test_every_shipped_data_file_is_at_its_formats_current_version`); it passed once the export was a repository.
  ruff check and format are clean on `src/simcore/core` and the touched tests. mypy is clean on the four changed
  modules. The default suite (`pytest -n 4 tests`, the 0.2 m and 0.1 m tiers): 6,303 passed, 38 skipped, 8 xfailed.
- **The floor (scope 2):** each mutation turns `test_the_rate_is_exactly_zero_below_the_floor_and_the_fitted_law_at_it`
  red:
  - `<` → `<=` (fails at `t_valid_k`);
  - floor − 1e-9;
  - floor at `nextafter(floor, 0)` (fails at the one-ulp point).
  Removing the floor outright (`if False:`) is caught by that test alone. The method has no caller in `src/` now (its
  only one was `_cuts_negligible`), so until 6.1 the floor is held by the unit test, not by a shipped path. The brief
  scopes it that way.
- **`_floors_clear`:** the refusal field is `t_valid_k`, asserted. Adding +1 K to `lowest_floor_k` turns two tests
  red. Adding +10 K to `first_node_m`'s temperature turns one red.
- **`cutoff_truncates` retired (scope 4):** each mutation goes red:
  - reclassing it planned (2 tests red: the artifact test and the new test);
  - adding a `RefusalCode.CUTOFF_TRUNCATES` producer in `fuel_catalogue.py` (new test red);
  - retiring `RETENTION_CAP` as well (new test red).
  The stage list is non-empty (`_L`). The generated artifact is byte-equal.
- **v1 refused (scope 1):** dropping `1: _V1_REFUSED` from `refused` turns the v1 test red. The reason names the floor,
  not `t_cut_k`. The test names the fixture's path, and its comment names the old holder test. The frozen file is
  unedited.
- **v2 golden:** changing `t_valid_k` 400 → 401, a provenance tag, or `margin_k` 5 → 6 each turns
  `test_the_committed_v2_chemistry_still_loads` red. It differs from the v1 golden only in the header comment, the
  version and the two renamed keys.
- **v0 replay:** the test now matches `not the log's: content, registry$` exactly, against the one message site
  (`host/replay.py::_check_world`), so losing either reason fails it.
- **Header goldens (scope 5):** a word-diff of `tests/fixtures/replay/v1/alley.log` and of
  `tests/fixtures/formats/v1/intent_log_header.json` shows one change each, chemistry `"version":1` → `2`, with the
  digest unchanged. Lines 2 to 21 of `alley.log` are byte-identical. `test_replay.py` passes locally; I did not rerun
  the Linux image.
- **Deleted tests vs what remains:**
  - `first_node_m` is still guarded (mutation above).
  - The retention cap is still guarded (melt-pool and liquid-density mutations caught).
  - `test_a_melts_solid_can_hold_what_its_liquid_is_fed` keeps its `liquids_reached` assertions.
  - The gaps are multi-hop reach (E1, pre-existing) and the now-dead yields and pool-mate logic (E2).
  - Every deleted test besides those read only removed code (`largest`, `_truncated`, `TRUNCATION_WINDOW_S`).
- **`cutoff-heat-bound-is-per-kilogram-of-the-object` rewrite:** `PMMA1` at 298.15 K gives k = 1.87×10⁻⁷ s⁻¹ and k·t·ΔH/c
  = 0.2297 K over 1,500 s, matching "0.23 K". The 4.6×10⁻⁵ and 0.03 s figures match `validity_floor.md` §2, line 37.
  The gap labels both as estimates, not runs.
- **Gate rows:** `Cutoff.lowest_floor_k` is renamed. `Feeds.largest` is removed, and `order`/`_fed_first` had no rows.
  `lint_gates` passes inside `lint_standards`.
