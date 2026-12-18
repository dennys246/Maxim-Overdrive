# Architecture review, delta round (validity floor build, fold fd17532..7e96e90)

Reader: Architecture lens. I read only the fold's diff (`fold.patch`, `git diff fd17532 7e96e90`), the commit message
of 7e96e90, and the author's account in `docs/design/reviews/validity_floor_build/README.md` ("The fold"), checked
against the tree at `<export>` (my export of 7e96e90). I ran the following from `<export>` with `PYTHONDONTWRITEBYTECODE=1
PYTHONPATH=src:. <venv>/bin/python`:
- `-m pytest -q -p no:cacheprovider tests/test_fuel_catalogue.py tests/test_chemistry.py tests/test_refusals.py`:
  223 passed. Round 1's count was 222; the new two-hop test is the one added.
- `ruff check` on `src/simcore/core`, `scripts`, `tests/test_fuel_catalogue.py` and `tests/test_chemistry.py`: clean.
- `mypy` on `fuel_feeds.py`, `fuel_catalogue.py` and `refusals.py`: clean.

Counts: 0 BLOCKER, 0 SHOULD-FIX, 0 NIT new. Round-1 statuses: 3 fixed (A1, A4, A5), 3 deferred (A3, A6, A7), 1
open (A2).

## 1. Round-1 statuses, read from the tree

| Finding | Status | Evidence |
|---|---|---|
| A1 SHOULD-FIX `fuel_feeds.py::Feeds` (dead `pool`, `sources`, yields, pool-mate exclusion) | **fixed** | `Feeds` holds one field, `reach`. `Feeds.of` builds a set adjacency (`feeds_into`) with no weights and no exclusion. `_downstream` takes that adjacency directly. Both docstrings describe reachability only ("a yield of it lands in", "a species leaves the object"). Nothing in `src/`, `scripts/` or `tests/` reads a removed field (ruff, mypy and the three test modules pass). The `Feeds` gate rows (`Feeds`, `Feeds.of`, `Feeds.liquids_reached`) still name symbols that exist. The fold also adds a depth-two reach test (`test_a_liquid_two_reactions_away_is_reached`), which I didn't ask for and which covers the walk that the remaining structure exists for. |
| A2 SHOULD-FIX `docs/known_gaps/hess-admission-near-its-bounds-depends-on-the-machine.md` | **open** | Unchanged in the fold. It still says "the truncation bounds read `math.exp`" and quotes the truncated-mass and heat margins. See below. |
| A3 NIT `fuel_fields.py::SURFACE_T_HALF_DIGIT_K` (one reader) | **deferred** | Reason: the brief keeps it in `fuel_fields` and limits that file to comments and docstrings. Trigger, as the README records it: the next code edit to `fuel_fields.py`, or 6.1 adding a second reader. |
| A4 NIT stale comments (the `CUTOFF_TRUNCATES` member comment; `tests/test_chemistry.py`'s docstring and fuzz comments) | **fixed** | The member comment now reads "chemistry v1's truncation bounds (O179); retired with them by the validity floor (O197 R6), produced by nothing". The test module's docstring says the bounds are retired, and the two fuzz comments name "floors" / "the floors' rule", which is the check the chemistry edits still reach (`_floors_clear`). The docstring's opening words "Chemistry v1's physics content" remain. They name when that content was built, not a live format, so I don't count them as stale. |
| A5 NIT `chemistry.py::Cutoff.lowest_floor_k` docstring | **fixed** | It now names both readers: the Hess solve's sensible heats and `fuel_catalogue.first_node_m`. |
| A6 NIT `refusals.py::RefusalClass.producer` as one `str` | **deferred** | Reason: the brief prescribed a `RETIRED` constant beside `BUILT`, and a tagged type is a separate change. Trigger: the next time a code's class changes kind. The README records this. |
| A7 NIT the load probes live untested in the review README | **deferred** | Reason: no home in the gate until the budget has a check (B5). Trigger: B5's load-work budget. The README records this. The fold makes the point stronger: the second probe (Trust's `melts.py` shape) also imports the private `_melts_retained` and `_loadings_fit` from `fuel_catalogue`. The status and trigger stay the same, but whoever re-measures at the trigger should expect both probes to need rebuilding. |

**On A2: I agree it is the owner's call, but not for the reason that it is optional.** The brief's file list is the
owner's scope for this step, and CLAUDE.md sends anything found outside it to the owner rather than into the branch
quietly. So the author was right not to edit the file unasked and to name it open. The finding itself stands: once
this branch merges, a known-gap record on `main` describes a mechanism the branch deleted and quotes margins no tree can
reproduce. The fix is a two-clause cut that leaves the SVD half, whose gate and close condition still hold. I
recommend the owner rule before the PR merges, either widening the file list or naming a follow-up with a trigger, so
the stale text doesn't land on `main` with no owner.

## 2. New defects in the fold's diff

None at any severity. What I checked, item by item:

### The reduced `Feeds` (`src/simcore/core/fuel_feeds.py`)

- **One job.** `Feeds` is now exactly "which liquids each component can become". Its only reader is
  `_melts_retained`, which calls it through `liquids_reached` and `_liquid_density`.
- **Behaviour.** The fold keeps self-loops: a reaction within one pool adds the pool to its own `feeds_into` set.
  `_downstream` seeds each walk with `seen = {start}`, so a self-loop adds nothing. Round 1 measured that dropping the
  exclusion changes no result (187 passed). The fold's form is that same graph.
- **The species guard.** `if product in pool` is still needed: a species is not a pool key, and without the guard the
  lookup would raise `KeyError`. It is kept, and the docstring now gives its reason ("a species leaves the object").
- **Ordering.** `_downstream` iterates `sorted(feeds_into)` and `sorted(... - seen)`, so the walk stays deterministic.
  The `reach` tuples are built in `liquids` name order, as before.
- **Leftovers.** `Pools`, `_pools` and `MappingProxyType` all still have uses. `_downstream`'s parameter is now
  `Mapping[str, set[str]]`. It is private and doesn't mutate its argument, so that is sound.

### The `held` hoist in `fuel_catalogue._melts_retained`

- **Right place, one job.** The density each loading is held at once melted depends only on the chemistry: component
  densities and `Feeds.reach`. No recipe or corner changes it. Computing it once before the recipe loop is a
  loop-invariant hoist inside the one function that owns the retention cap, and the comment says exactly that. The
  values come from the same helper (`_liquid_density`), so they are the same floats. All retention-cap tests pass
  unchanged, which they would not if a value moved, since `test_a_loading_that_reacts_into_a_liquid_is_sized_as_that_liquid`
  sizes melted loadings exactly.
- **Not a band-aid.** It hides no symptom and routes around nothing. The behaviour is identical, and the cost moves
  from per-corner to per-catalogue. This is the same pattern Trust T2 applied to the feed graph in chemistry v1, now
  applied to the graph's one remaining per-corner reader.
- **Key coverage.** `held` is keyed by every chemistry component in name order. Corner keys are a recipe's loadings,
  which `_references_resolve` has already held to components, and it runs earlier in `__post_init__`'s check tuple. So
  `held[n]` cannot raise `KeyError` on any input that reaches it.

### `render()`'s header and the regenerated `docs/generated/refusals.md`

- The header now says what each producer value means: `built`, `retired`, or the step that brings its producer. This
  matches the module docstring, which owns the classing, and the generated text comes from that same module, so there
  is no second owner. The `refusal.codes` contract marker is untouched: only the header's prose lines changed in the
  artifact, and `test_refusals.py`'s byte-for-byte comparison passes. `contracts.md`'s `refusal.codes` row needs no
  change, because no code is added or removed.

### The rewritten load gap (`docs/known_gaps/fuel-catalogue-load-time-inside-the-file-budgets.md`)

- **One owner.** It is the single record of load time. `docs/known_gaps.md` is its generated index, and the roadmap's
  Load row holds the remedies, which the gap's `closes_at` cites rather than restates.
- **Gate.** "none: no load-work budget" is still true; the fold adds no budget check.
- **Close condition.** It is unchanged and still right. The three remedies (a verdict cache, a declared recipe set and
  a load-work budget) each address the remaining per-recipe, per-corner cost.
- **Body.**
  - It names the worst shape for what remains: many liquids reached per loading, not the dense graph. It says why: the
    per-corner density, now hoisted.
  - It compares before and after within one measurement and reports the other measurement separately.
  - Its arithmetic checks out: 16 MiB / 1,470 B ≈ 11,400 recipes, and × 0.018 to 0.019 s ≈ 205 to 217 s ≈ 3.5 min,
    as stated.
  - It points to both probes in the review README, and the README holds both.
  - The title, "takes minutes", matches the body.
