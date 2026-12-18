# Architecture review, round 1 (validity floor build, 4b4880b)

Reader: Architecture lens. Read: `diff.patch` (origin/main..4b4880b), the brief
(`docs/plans/next_steps/validity_floor_build.md`), the contract (`docs/design/validity_floor.md`), `fire_solid.md`
§4.2 and §5.1, `docs/design/contracts.md`, the commit messages of 1c1a8d1, 85cad1e and 8115962, and the touched modules
in `<export>`. Ran from `<export>` with `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:. <venv>/bin/python -m pytest -q -p
no:cacheprovider ...`; every mutation below was restored and checked with `diff -q` against a saved copy.

Counts: 0 BLOCKER, 2 SHOULD-FIX, 5 NIT.

## Findings

### A1 SHOULD-FIX. `src/simcore/core/fuel_feeds.py::Feeds` (`pool`, `sources`, the yield sums and the pool-mate exclusion in `Feeds.of`): the retirement left the graph's mass accounting in place, with nothing reading it

**Defect.** `Feeds.largest` was the only reader of yield weights and of `sources` as data. Now the only reader of
`Feeds` is `liquids_reached`, which returns the precomputed `reach`. Still in the tree:
- the public fields `Feeds.pool` and `Feeds.sources`, which nothing in `src/`, `scripts/` or `tests/` reads (grep for
  `.pool`, `.sources` and `Feeds` outside `fuel_feeds.py` finds only `Feeds.of` and `liquids_reached`);
- the yield arithmetic in `Feeds.of` (`into[pool[product]] = into.get(...) + y`, stored as `(src, y)`). `_downstream`
  uses only adjacency;
- the pool-mate exclusion `pool[product] != src` ("a pool-mate keeps the pool's mass"). It only mattered to
  `largest`'s mass shares. For reachability a self-loop changes nothing, because `_downstream` already seeds each walk
  with its start;
- the module docstring's "A reaction feeds each pool its yields land in from its reactant's pool, **by yield**" and
  the class docstring's "`sources` each pool's feeders as (pool, yield)". Both describe the weighting that no longer
  has a reader.

The tests that held these values went with `largest`: `test_a_reaction_within_one_pool_moves_no_mass_into_it`,
`test_a_share_fed_past_the_whole_object_is_held_to_one` and
`test_a_product_with_two_feeders_waits_for_both_and_sums_what_each_gives`. So `sources`' contents are now public,
gated (`scripts/gate_rows.py` row `Feeds`) and untested.

**Failure scenario.** 6.1, or the 6.0b recipe work, reads `catalogue.feeds.sources` as "mass each pool can receive, by
yield". The field looks maintained: it is frozen, public, documented and has a gate row. But no test now holds its
values. A later edit breaks the pool-mate exclusion or the yield sum, and the whole suite stays green. Measured:
1. Removing the fields `pool` and `sources` (so `Feeds` holds only `reach`): `tests/test_fuel_catalogue.py
   tests/test_chemistry.py tests/test_refusals.py` give 222 passed, and mypy is clean on `fuel_feeds.py` and
   `fuel_catalogue.py`.
2. Deleting `and pool[product] != src`: `tests/test_fuel_catalogue.py tests/test_chemistry.py` give 187 passed. The
   exclusion is inert.

**Fix (verified by the two runs above, as far as tests and types go).** Reduce `Feeds` to what its one reader needs:
`reach`, built from an adjacency without weights. Drop the exclusion, or keep it only as reachability with its comment
rewritten, and fix the two docstrings. Or, if a reader is planned (6.1 reading yields), name that reader and give the
kept fields a test now. This is the same "only it read" reasoning the brief applied to `Feeds.order` and `_fed_first`;
it stops one level short here.

### A2 SHOULD-FIX. `docs/known_gaps/hess-admission-near-its-bounds-depends-on-the-machine.md` (body): a third known gap still describes the retired bounds as live

**Defect.** The brief named two gaps that go stale (scope 6), and the branch rewrote both. This one went stale too.
Its body says "the truncation bounds read `math.exp`; both may round differently by platform library" and cites as
evidence "truncated mass at most 0.0135 of its cap and heat 0.0031 of 0.05 K". After this build nothing evaluates
`rate_per_s` at load, the bounds and their caps are gone, and so half of the gap's mechanism and half of its evidence
describe code that no longer exists. `docs/known_gaps.md` (generated, line 363) carries the same text. Known gaps have
one owner each, and this record is now partly false.

**Failure scenario.** A reader auditing machine-dependent admission (the Determinism lens, or whoever closes the gap at
its trigger, "replay across machines grades admission") looks for a truncation bound that reads `math.exp`, finds
none, and can't tell whether the gap was silently fixed or the record is wrong. The quoted margins (0.0135, 0.0031)
cannot be reproduced on any tree after 4b4880b.

**Read:** `grep -rn "truncation bound" docs src` outside `reviews/`. Besides the two rewritten gaps and the brief, it
finds only this gap and its generated copy. The file is not in the brief's "Files you may touch". Either the
coordinator widens the list, or the PR names it as left stale and gives it a trigger. **Fix (unverified):** cut the
`math.exp` clause and the truncation margins, leaving the SVD half, whose gate and close condition still hold.

### A3 NIT. `src/simcore/core/fuel_fields.py::SURFACE_T_HALF_DIGIT_K`: one reader left in a module whose stated job is constants more than one fuel module reads

`SURFACE_T_HALF_DIGIT_K` is now read only by `chemistry.py::_balances_close` (grep: `chemistry.py` and `fuel_fields.py`
only; `fuel_closure.heats_close` takes the tolerance as an argument). The chemistry_v1 Architecture A1 moved it to
`fuel_fields` because the catalogue and the closure both read it. That reason is gone. The module docstring now carves
out a special case ("..., and the Hess tolerance (`SURFACE_T_HALF_DIGIT_K`)") instead of applying its own rule.
**Scenario:** the next constant with a single reader gets parked here by precedent, and the module's "shared fuel
vocabulary" boundary erodes. The brief told the author to keep it there, and limited `fuel_fields.py` to comments and
docstring, so this follows the brief. Recorded, with this trigger: move it beside `_balances_close` when
`fuel_fields.py` is next edited for code, or when 6.1 adds a second reader (which would make the current placement
right). **Read:** grep counts above.

### A4 NIT. `src/simcore/core/refusals.py::RefusalCode.CUTOFF_TRUNCATES` (member comment) and `tests/test_chemistry.py` (module docstring, the comments at `_CHEM_NEAR` and in `test_the_catalogue_builds_or_refuses_any_edit_of_good_recipes_never_crashes`): text that still describes the removed check as live

- `refusals.py` line 87: "# chemistry v1: a recipe whose cutoffs drop more than fire_solid §4.2's bound (O179)".
  fire_solid §4.2 no longer states such a bound (it now links to `validity_floor.md`), so the pointer leads nowhere.
  The module docstring explains the retirement, but the member's own comment doesn't. Suggest appending "retired by
  O197 R6".
- `tests/test_chemistry.py` lines 1–2: "Chemistry v1's physics content ... the retention cap and the truncation bound in
  temperature". The test of that bound is deleted, and the format is v2.
- line 589: "the cutoff bounds and node sizes"; line 597: "(limits, loadings, retention, nodes, cutoffs)". The fuzz no
  longer reaches any cutoff check.

**Scenario:** someone reads the fuzz's coverage claim from its comment and assumes the catalogue still has a cutoff
check to reach. **Read:** `grep -rn -i "cutoff\|truncat" src scripts tests/test_chemistry.py`.

### A5 NIT. `src/simcore/core/chemistry.py::Cutoff.lowest_floor_k` (docstring): it names one of its two downstream readers

The docstring says "no validity floor may sit below it, and the Hess solve's sensible heats start there". It is also
the temperature `fuel_catalogue.first_node_m` reads each RAMP at to size the first node ("where nodes are allocated at
insertion"; `test_the_first_node_reads_each_ramp_at_the_ambient_cap_plus_its_margin`). So the property serves as
"T∞,max + δ, the insertion temperature" more than as a floor, and with its new name a reader of `first_node_m` sees a
"floor" used as an allocation temperature. The name itself is the contract's (`validity_floor.md` §4), so the only
NIT is the docstring. Suggest listing both readers. **Read:** grep of `lowest_floor_k` (`chemistry.py` lines 407 and
428, `fuel_catalogue.py` line 327).

### A6 NIT. `src/simcore/core/refusals.py::RefusalClass.producer`: three meanings in one `str`

`producer` is now the sentinel `BUILT`, the sentinel `RETIRED`, or free text naming a planned step. Equality with a
string literal is the only thing that tells them apart. A typo (`producer="Retired"`, or a step text that happens to
read "retired") classes a code as planned, and nothing types it. The new test catches only the one-code case it pins.
The brief prescribed "a module-level `RETIRED` constant beside `BUILT`", so this follows the brief. Pushing the
invariant into a type (a small tagged union: built, retired, or planned with its step) would be a separate change.
Trigger: the next time a code's class changes kind (a step-5b or step-6 code becomes built). **Read:** `refusals.py`
lines 154–168 and 226.

### A7 NIT. `docs/design/reviews/validity_floor_build/README.md` (the load probe): a known gap's only evidence is untracked code that imports test-private helpers

`fuel-catalogue-load-time-inside-the-file-budgets` cites the probe for its numbers. The probe is a code block in a
review README. It imports `tests.test_fuel_catalogue`'s private `_chemistry` and `_recipe` and `RECIPE_DOCS`, nothing
runs it, and its instructions say to drop it in an unnamed `<probe dir>`. **Scenario:** the next refactor of
`test_fuel_catalogue.py` (a renamed `_chemistry`) breaks the probe, and nothing notices until whoever re-measures at the
gap's trigger (the Store step or 6.0b) has to rebuild it. The budget rule's guard is a backlog row (B5), so there is no
home for it in the gate yet. Recorded rather than asked to move. Trigger: B5's load-work budget, at which point the
probe becomes a `slow` test or a `scripts/` tool. **Read:** the README and the gap record.

## Checked and found sound

- **The retirement's deletions.** `_cuts_negligible`, `_truncated`, `_Cut`, the four constants, `Feeds.largest`,
  `Feeds.order` and `_fed_first` are gone from `src/` and `scripts/`, along with their imports: `math` was dropped from
  `fuel_feeds.py`, while `fuel_catalogue.py` still uses `math` and `Sequence` (for `_corners`). Ruff is clean on
  `src/simcore/core/`, `scripts/gate_rows.py` and the three touched test modules. `_corners` is not orphaned: two
  readers remain (`_loadings_fit`, `_melts_retained`). `FuelCatalogue.feeds` keeps one reader (`_melts_retained`).
  Caching it is now cheap and harmless. Its docstring was updated and its gate row stands.
- **`RETIRED` as a class.** It is a module constant beside `BUILT` and is stated in the module docstring, which
  explains why a code is retired rather than removed (append-only). `CUTOFF_TRUNCATES` keeps a non-empty stage list
  (`load`). `render()` emits `retired` in the Producer column. `docs/generated/refusals.md` changes in that row alone,
  and the `refusal.codes` marker (the contract, `contracts.md` row `refusal.codes`, owner `generated/refusals.md` §1) is
  byte-identical, as the brief requires. The new test distinguishes retired from planned. Proved here: setting
  `CUTOFF_TRUNCATES` to `producer="step 9"` fails `test_the_retired_codes_are_exactly_cutoff_truncates_...` and the
  artifact test (2 failed, 33 passed), and restoring it gives 35 passed. Its second assertion repeats what the
  existing no-producer test already implies for any non-`BUILT` code. That is redundant but harmless.
- **One owner per contract.** The floor's semantics live in `validity_floor.md` §1. `fire_solid.md` §4.2 links to it
  and doesn't restate it. §5.1's chemistry row says v2 and points at §4. The code's docstrings cite
  `validity_floor.md` without restating its numbers. `_V1_REFUSED` gives a reason and cites, using `schema.py`'s
  existing `refused` mechanism rather than a second one. No design document is edited. The one restatement I found is
  the rewritten gap's quote of §2's estimate (4.6×10⁻⁵ of the mass, 0.03 s). It is labelled as the reviewer's estimate
  and cites §2. I let it stand, because a gap record is meant to carry its numbers.
- **Naming.** `validity_floor.md` §4 rules that the `cutoff:` block and its fields keep their names, that
  `lowest_cut_k` becomes `lowest_floor_k`, and that each reaction's field becomes `t_valid_k`. The code matches. The
  YAML comment and the `Cutoff` docstrings were reworded to "validity floor", so the leftover word `cutoff` is the
  contract's decision, not drift. The rename to `_floors_clear` and its refusal field `t_valid_k` are consistent
  throughout. The SEM header's `cutoff_floors` slot in `intent_log.py` is an unrelated Maxim constant.
- **The two rewritten gaps.** `cutoff-heat-bound-...` keeps its id. Of its 15 citations, 11 are in verbatim review
  reports that cannot be edited, and `validity_floor.md` §3, the owner, names it as the verification question. Title,
  body and gate now describe the measured verification distance. The gate names 6.1's §4.6 runs and says plainly that
  nothing checks at load. The close condition matches §3. `fuel-catalogue-load-time-...` has one owner. Its gate
  "none" is true, its close condition (the roadmap's Load row) is unchanged, and its arithmetic checks out:
  16 MiB / 1,225 B ≈ 13,700 recipes; × 0.010 s ≈ 2.3 min; × 0.051 s ≈ 11.6 min.
- **Layering.** No new imports cross a layer. `refusals.py` is unchanged in its dependencies.
- **Not checked by this lens:** the roadmap Floor row, which the author says is marked done once the PR has a number;
  this is the Executor's to confirm at hand-off. The CI-image re-recording of `alley.log` belongs to Determinism.
