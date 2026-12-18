# Trust boundary review, delta round (validity floor build, fold fd17532..7e96e90)

Reader: Trust boundary lens. I read only the fold's diff (`git diff fd17532 7e96e90`), against a fresh export of
`7e96e90` at `<export>`. Every probe ran from `<export>` as `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src:. <venv>/bin/python
...`; the probe scripts are under `<export>/_probe/` and are not committed. The load average was 39 to 79 during the
timing runs.

Counts: 0 BLOCKER, 0 SHOULD-FIX, 1 NIT (new). Round 1: T1 fixed, T2 fixed, T3 deferred.

## Round-1 statuses (read from the tree)

### T1: fixed

The fold does more than T1 asked. It removes the cost instead of only recording it. `_melts_retained` now finds each
component's held density (`_liquid_density`) once per catalogue, in `held`, and no longer recomputes it at every
corner. The rewritten gap names the retention cap's shape, cites `melts.py` in the review README, and keeps the
before/after comparison within one measurement.

**Rerun.** I ran `melts.py 96` from the README twice on the fold's export, with the gap's DT2 probe (`probe.marginal(3)`)
interleaved. I then ran `melts.py` once on the round-1 export (`4b4880b`) in the same minutes.

| run | `melts.py` marginal per recipe | full 16 MiB directory | DT2 marginal |
|---|---|---|---|
| fold, 1 | 0.0070 s | 1.3 min | 0.0058 s |
| fold, 2 | 0.0393 s | 7.5 min | −0.031 s (noise) |
| `4b4880b`, same minutes | 0.751 s | 143 min | not run |

The gap reports 0.018 and 0.019 s after the fold and about 3.5 minutes for a full directory, at a load average of about
130. Those numbers sit inside my range, and the speed-up is 20 to 100 times in the same minutes, so the numbers hold.
The gap's worst-case claim also holds as a measurement: the shape it times has the most loadings (32) and the most
corners (2⁸). After the hoist, per-corner work depends only on those two counts, and `max_nodes_per_part` is capped at
256, so no other per-recipe term competes. The wording of that claim is now partly stale: see TD1. The machine noise
is large (one DT2 marginal came out negative), which the gap's "here" and "best of 3" already concede.

### T2: fixed

All three stale comments in `tests/test_chemistry.py` were reworded: the module docstring, the comment above
`_CHEM_NEAR` ("the floors' rule") and the catalogue fuzz's list ("floors"). Calling the floor rule one of "the
catalogue's own checks" is loose, since it is the chemistry's rule. But the fuzz does reach it through its chemistry
edits: 8 of 300 examples in round 1. No new finding.

### T3: deferred (author's status, accepted)

The README lists it under NITs left, with my round-1 trigger: 6.1, the first caller of `rate_per_s`. Reason: no code
in `src/` calls the method, and its gate row is "no input". In the tree, `rate_per_s(nan)` still returns nan. That is
expected, since this is a deferral.

## New findings in the fold

### TD1 (NIT) `docs/known_gaps/fuel-catalogue-load-time-inside-the-file-budgets.md` (body)

**Defect.** The body still says "The cap's worst shape is not the dense graph but loadings that each reach many
liquids". After the fold's own hoist, how many liquids a loading reaches costs nothing per corner. It costs only
`held`, once per catalogue, at most 256 components × 128 liquids. So per-corner work now scales with loadings ×
corners alone, and the reason the gap gives for the worst shape is the pre-fold one.

**Failure scenario.** A reader sizing the load-work budget (B5) from this record would build probes with many liquids,
and would spend effort on a dimension that no longer matters. The numbers are not wrong, because the probed shape also
has the most loadings and corners.

**What I ran.** The timings in T1 above. I also ran a zero-recipe catalogue over 254 components with 108 melts: 0.021 s
best of 3, which is all `Feeds.of` plus `held`.

**Fix (unverified).** One clause: the worst shape is the most loadings at the most corners, and reaching many liquids
cost per corner only before the fold.

## What I checked in the fold and found sound

- **The `held` hoist in `fuel_catalogue._melts_retained`.**
  - *Keys.* `held` is keyed by every component of the chemistry. A corner's keys are a recipe's loadings: the recipe's
    own plus its variants' picks, and `_references_resolve` requires each variant's loading to be one of those.
    `_references_resolve` also requires every loading to be a component, and it runs before `_loadings_fit` and
    `_melts_retained`. So `held[n]` cannot raise `KeyError` on any catalogue that reaches it.
  - *Values.* `_liquid_density` takes `density[x]` only for liquids in `reach`, and every liquid there is a melt's
    product, which the chemistry holds to be a component. So building `held` cannot raise either.
  - *Refusals.* No refusal moves: `held` is built before the recipe loop, never raises, and leaves the skeleton refusal
    and the void refusal in their order, with the same codes, fields and messages.
  - *Same results.* The floats are the same: the same `min` over the same values, divided the same way inside `fsum`.
    The retention-cap tests pass unchanged.
  - *Cost with no recipes.* `cat.feeds` was already built on that path before the fold, and `held` adds at most
    256 × 128 comparisons (0.021 s in total, above).
- **The reduced `Feeds.of`.**
  - *What changed.* The pool-mate exclusion is gone, so a reaction now adds its own pool to `feeds_into`. `_downstream`
    seeds `seen` with the start pool, so that self-edge changes nothing. The yields are gone too; zero yields never
    pruned an edge before either.
  - *Differential test.* `<export>/_probe/feeds_eq.py` loads the old module from `4b4880b` beside the new one. It
    compares `reach` over 20,000 random graphs: 1 to 12 components, 0 to 3 species, 0 to 6 melts and evaporations
    (with evaporations sometimes into components), and 0 to 10 reactions with yields into components, species and their
    own reactant, including zero and 1e-300 yields and cycles. Result: 0 differences and 0 crashes.
  - *Inputs.* `pool[reaction.reactant]` and `pool[product]` (guarded by `product in pool`) index only components, and
    the chemistry's own rules hold reactants to that.
- **The new test.** `test_a_liquid_two_reactions_away_is_reached` passes, and the author records it failing with
  `_downstream` cut at one hop.
- **Refusal codes.** `refusals.py`: the comment on `CUTOFF_TRUNCATES` and `render()`'s new sentence change no code.
  `docs/generated/refusals.md` was regenerated, and `tests/test_refusals.py` passes, including its byte comparison.
- **Tests.** `tests/test_chemistry.py`, `tests/test_fuel_catalogue.py` and `tests/test_refusals.py`: 223 passed.
