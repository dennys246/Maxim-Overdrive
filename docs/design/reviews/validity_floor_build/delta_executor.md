# Executor review, delta round (validity floor build, fold fd17532..7e96e90)

Reader: Executor lens. This round reviews only the fold's diff (`fold.patch`, 12 files). Tree: my export of `7e96e90` at
`<export>`, made a local git repository so mutations could be undone with `git checkout`. Every run used
`PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:. <venv>/bin/python`. To compare against the code before the fold, I
reconstructed it with `git show fd17532:<file>` for the two changed modules (read-only on the worktree's repository).

Counts: 0 BLOCKER, 1 SHOULD-FIX (it predates the fold), 0 NIT. Statuses of my five round-1 findings: 4 fixed,
1 deferred.

## Round-1 statuses (read from the tree)

| Id | Status | Evidence |
|---|---|---|
| E1 | **fixed** | `tests/test_fuel_catalogue.py::test_a_liquid_two_reactions_away_is_reached` is present. With `_downstream` cut to one hop (`todo.append(target)` → `pass`), that test fails alone (1 failed, 106 passed). With no reach at all (`out[start] = frozenset({start})`), it fails with four others. Restored, it passes. |
| E2 | **fixed** | `Feeds` holds only `reach`. `pool`, `sources`, the yields and the pool-mate exclusion are gone, and the docstrings no longer cite fire_solid §4.2. Equivalence is shown under "The fold's code" below. |
| E3 | **fixed** | The gap now compares within one measurement (0.37 and 1.04 s before, 0.018 and 0.019 s after, from the same runs), measures the retention cap's worst shape (melts) rather than the dense graph, and no longer cites the old 89 minutes. I reran its second probe (`melts.py 96`, extracted verbatim from the README) at load average about 25: before the fold, 0.0939 and 0.0888 s per recipe; after, 0.0058 and 0.0067 s. `reach of l000: 96`. Recipe 1,470 bytes, 11,413 recipes in 16 MiB. The direction holds. My ratio is about 14×; the author's 20 to 55× was taken at load average 130. The "about 3.5 minutes" figure is 11,413 × 0.018 s, consistent. I did not check the "98% of the build" profile figure. |
| E4 | **fixed** | The docstring says v2, and the helper is renamed `_fire_v2_component`. `test_the_committed_v2_chemistry_still_loads` passes. |
| E5 | **deferred** | The roadmap's Floor row is still unmarked at `7e96e90`. Reason: the row must carry the PR number, which does not exist yet. Trigger: the PR's opening; the row is marked in a commit on this branch before the hand-off for merge. |

## The fold's code: what I checked

**The reduced `Feeds` gives the same `liquids_reached`.** The new `Feeds.of` adds an edge for every yield landing in
a component, pool-mates included, and the old one skipped pool-mates. A self-edge cannot change `_downstream`'s walk:
its start pool is already in `seen`, so `feeds_into[p] - seen` drops it. Species are skipped by `product in pool`, as
before. Yields are always above 0 (`_FRACTION` is open at 0), so the old `into` never held an edge the new set lacks.
I measured the equivalence two ways, with a probe that ran 4b4880b's `Feeds.of` (copied verbatim) beside the new one
on every call and asserted `reach` equal for every component:

- **Inside the suites.** Loaded as a pytest plugin on `tests/test_fuel_catalogue.py`, `tests/test_chemistry.py`
  (including its Hypothesis fuzz of the catalogue, `test_the_catalogue_builds_or_refuses_any_edit_of_good_recipes_never_crashes`),
  `tests/test_validation.py`, `tests/test_formats.py` and `tests/test_inputs.py`: 3,055 passed. 132 `Feeds.of` calls
  compared equal, 125 of them with some component reaching a liquid. None of those calls had a component reaching two
  or more liquids; that bears on D1 below.
- **Random graphs.** 20,000 duck-typed chemistries (seed 1): 1 to 12 components, 0 to 3 species, 0 to 5 transitions
  (melts and evaporations), 0 to 10 reactions with self-yields, pool-mate yields, cycles and species. All equal;
  15,069 had a non-empty reach and 9,619 a component reaching two or more liquids.

**The `_melts_retained` hoist is exactly equivalent.** `held[n]` is `_liquid_density(n, feeds, density)`: the same
function, arguments and floats as the per-corner call it replaces. Every corner key is a loading name, and a loading
resolves to a component (`_references_resolve` runs first), so `held` has every key a corner can name. Computing
`held` for every component before the skeleton check cannot raise where the old code didn't: `reach` has every
component, and each liquid is a component with a density. If `held` were wrong in the sense of ignoring the liquids
(`held = dict(density)`), a test catches it: `test_a_loading_that_reacts_into_a_liquid_is_sized_as_that_liquid[250.0-False]`
fails. If it picked the wrong one of several liquids, no test catches it (D1).

**Other checks.**
- ruff and mypy are clean on `fuel_feeds.py`, `fuel_catalogue.py` and the changed tests.
- `tests/test_refusals.py`, `test_replay.py` and `test_intent_log.py` pass (163); the regenerated `refusals.md` header
  is byte-equal to `render()`.
- The `lowest_floor_k` docstring is true: `fuel_catalogue.first_node_m` reads it.

## New findings

### D1 — SHOULD-FIX (predates the fold; surfaced by the hoist's question) — `src/simcore/core/fuel_catalogue.py::_liquid_density`

**Defect.** The retention cap sizes a melted loading as "the least dense of the liquids it can become" (`min`), but
no test holds the choice. No fixture in the suites has a component reaching two or more liquids (the probe above
counted 0 such calls), so `min` → `max` is invisible. The hoisted `held` inherits this: it is only as well guarded as
`_liquid_density`.

**Failure scenario.** A resin loading can react into the wax's liquid (780 kg/m³) or a denser tar liquid
(2,000 kg/m³). With `max`, 250 kg/m³ of resin beside the wax's 200 is sized as 200/780 + 250/2000 = 0.38 of the
0.5 void and admitted. As the least dense liquid it fills (200 + 250)/780 = 0.58 and must be refused. The catalogue
admits an object whose melt overflows its void, and every test stays green.

**What I ran.** `return min(...)` → `return max(...)` in `_liquid_density`:
`tests/test_fuel_catalogue.py tests/test_chemistry.py` gave 188 passed. The same function was unchanged on main and
at `4b4880b`, so this predates the fold. It sits on the line the fold hoisted, and the coordinator's question
("does a test fail if `held` were wrong?") has the answer: only for the no-liquid error, not the wrong-liquid one.

**Proposed fix (verified).** Add to `tests/test_fuel_catalogue.py`:

```python
def test_a_loading_reaching_two_liquids_is_sized_as_the_least_dense():
    def two(doc: dict[str, Any]) -> None:
        doc["components"]["tar_like"] = {**copy.deepcopy(doc["components"]["wax_like"]), "id": 9}
        doc["components"]["tar_liquid_like"] = {**copy.deepcopy(doc["components"]["wax_liquid_like"]), "id": 10}
        doc["components"]["tar_liquid_like"]["density_kg_m3"] = 2000.0
        melt = copy.deepcopy(doc["transitions"]["wax_melt_like"])
        melt.update(reactant="tar_like", product="tar_liquid_like")
        doc["transitions"]["tar_melt_like"] = melt
        doc["components"]["resin_like"] = {**copy.deepcopy(doc["components"]["wax_like"]), "id": 11}
        doc["components"]["resin_like"]["density_kg_m3"] = 1500.0
        _smoke(doc, "resin_melt_like", "resin_like", {"wax_liquid_like": 0.5, "tar_liquid_like": 0.5})

    def loaded(docs: list[dict[str, Any]]) -> None:
        docs[1]["loadings"]["resin_like"] = 250.0

    chem_ = _chemistry(two)
    assert Feeds.of(chem_).liquids_reached("resin_like") == ("tar_liquid_like", "wax_liquid_like")
    build = partial(_catalogue, loaded, chemistry=chem_)
    assert _refused(RefusalCode.RETENTION_CAP, build, "melted loadings").field == "loadings"
```

It passes at `7e96e90` and fails with `min` → `max` (run with the test appended, then removed). It also gives the
suites their first fixture with two reachable liquids.

No other defect found in the fold's diff.
