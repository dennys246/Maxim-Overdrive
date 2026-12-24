# Physics and resolution verifier: the delta fold a5d52f22 on a581d600

## What I read and ran

Read: BRIEF.md, commit.txt, all of fold.diff, `delta/physics.md`, `fold.md`'s last section, and from the tree
`body/store.py` (`Points`, `PointsDraft`, `Found`), `simulation.py::_run`, `physics.py::run_tick`, `needs/run.py`,
`needs/registry.py`'s `linear` step (`store - rate * s.dt_s`), `stage2.py::room_for`, `::drop`, `walk.py::open_point`,
`::rest_z`, `scene.py`'s extent alignment and item bounds, `body/world.py::_scene_items`, sem_stimuli.md §4.1, the
crate gap record and its generated copy, the crate gate's reason, and `tests/test_walk.py`'s leg test.

Ran in `work-physics/` (`simcore` resolved to the copy): `test_need_run`, `test_need_laws`, `test_bodies`,
`test_walk_perf`: 146 passed, 2 xfailed (baseline). Plants, each restored and `cmp`-checked against `tree/`:

- P1 `room_for` without `z // d < top`: only `test_room_for_passes_an_item_resting_on_the_extent_s_top_face` red.
- P2 `found()` returning the live `self.rows`: the joiner-order test and the store-view test red.
- P3 `_run` handing `self._body.points` as `held` (the old code): the joiner-order test and
  `test_a_body_is_charged_only_the_ticks_it_lived_of_its_first_period[10-1]` red.
- Exact rationals for the `linear` bars: one step to 9.9 g is 0 ε from `float(9.9)` (1.6 ε from the decimal value);
  six steps to 9.4 g are 8.0 ε from `float(9.4)` (9.6 ε from the decimal value). The bars are 12 ε and 42 ε.

A process note: a scratch `cp` of my own went into `/tmp/x/` (an existing directory not mine), creating
`/tmp/x/stage2.py`. The directory's mtime showed the entry was new, so I removed only that file; nothing else there was
touched.

## The three points

**1. `PointsDraft.found`.** True as §4.1 now states it. Before the need laws, the store changes only through
`PointsDraft.add` (join) and `remove` (leave), in step 1. Nothing else in `src/` calls `add`, `remove`, `writable` or
`narrow` on the points draft, and `writable` raises outside `narrow`. So the snapshot taken after step 2 gives a body
that was there its committed, tick-start rows, and a joiner its join's rows. Every row is frozen: `Points.__init__`
and `commit` use `_frozen`, `add` uses `_frozen`, and `narrow`'s exit freezes what it handed out. `writable` replaces
the dict entry with a copy. `found` copies each field's dict into a `MappingProxyType`. So a later write, join or
leave can't change a row the view holds (P2 proves the guard). `run.py` reads other needs' fields and plant inputs
from `held` and its own and body-law fields from the draft, which matches §4.1. Plant inputs are written only by
couplings, which run after the need laws.

**2. `room_for`'s top-face skip.** It is the only out-of-grid index left, and the skip is correct.
- Extents are whole multiples of 0.2 m (`scene.py`), so `shape · d` equals the extent at 0.2, 0.1 and 0.05 m.
- Scene items and `drop` points are half-open, `0 ≤ c < extent`, so x and y are always in the grid.
- `rest_z` returns at most `nz · d`, so z ≤ the top. `z = nz · d` is the only out-of-range value, and it is in the
  cell above the world, which no edit can fill.
- The skip is the same in millimetres at every grid, so it is grid-independent.

The skip is tested, and P1 turns the test red. The existing parametrized test still refuses an item inside the grid.

**3. Physics N4.** Not fixed, and the fold made it worse. The 900 s values are now marked as `ignite`'s, and the gap
gives `kindle`'s 0.4663 against 0.6296 (the round-1 report's order, 0.2 then 0.1 m). But the fold put the new
`kindle` sentence, ending "the lag holds only at the gated 0.7 crossing (below)", directly before "It falls below 0.7
at 830 s at 0.2 m against 629.5 s at 0.1 m (31.9%, the bar 15%; 2026-11-22)". Those numbers are `ignite`'s: the gate's
reason says "With v0's ignite at the centroids it was 830 s against 629.5 s". Before the fold that sentence followed
"On `ignite`, …". Now it reads as `kindle`'s 0.7 crossing and contradicts the bullet below it (559.5 s against
483.5 s, 15.7%). The same text is in `docs/known_gaps.md`.

## Status of my lens's delta findings that fold.md names

| id | status | reason |
|---|---|---|
| Round-1 N4: the gap's `ignite` sentence | open | The 900 s values are marked. The 830 s / 629.5 s (31.9%) sentence now sits after the `kindle` sentence and reads as `kindle`'s (point 3). |
| Delta NIT 1: the linear bars leave out their reference's rounding; mixed units | fixed | 9.4 g: `7 * STEP_ERROR_G`. 9.9 g: `12 * EPS`. The comment is now in grams. The arithmetic checks: half an ulp of 10 g is 4 ε, half an ulp of 0.1 g is ε/32, and half an ulp of 1 s times 0.1 g/s is 0.05 ε, which is under 0.1 ε. The sum, about 4.1 ε, is under 6 ε. The reference term, half an ulp of 10 g (4 ε), fits inside one more `STEP_ERROR_G`. Two input terms go unnamed: the rate's representation error (ε/40) and `dt_s`'s error carried through the period (at most 0.025 ε g). They fit in the slack. Measured errors: 0 ε and 8 ε against bars of 12 ε and 42 ε. |
| Delta NIT 2: "lags in the burn" | fixed (remainder rejected, reason accepted) | The gate's reason now names the 0.7 crossing. The gap's body confines the lag to that crossing. The title stays because the id is built from it, and the body now qualifies the title. |

## New findings

### SHOULD-FIX: the crate gap now states `ignite`'s 0.7 crossing as `kindle`'s

`docs/known_gaps/late-in-a-burn-the-coarsest-rig-lags.md`'s opening paragraph (and its generated copy). This is
point 3, introduced by the fold's reordering. Failure scenario: a reader of the Known gaps index takes the current lag
at the gated crossing to be 31.9%, more than twice the true 15.7%. That misjudges how near the gate is to flipping
(3.5 s of a 72.5 s bar), which is the margin the gap's own "Two regimes" bullet warns about.

Fix (*unverified*): "On `ignite` it fell below 0.7 at 830 s at 0.2 m against 629.5 s at 0.1 m (31.9%, the bar 15%;
2026-11-22)", placed in the `ignite` sentence before the `kindle` one. Then run `scripts/records.py index`. Also
re-wrap the over-long line 13.

### NIT: a grams bar borrowed for seconds and a mean

`tests/test_need_run.py::test_a_joiner_s_first_effector_mean_is_over_the_ticks_it_lived` holds `dt_s` (seconds) and
the draw's mean to `STEP_ERROR_G`, which is derived for the `linear` law's grams. Both values come out exact:
`float(2) * 0.1` is the same expression as `2 * T3.tick_seconds`, and the mean is (1.0 + 1.0) / 2. So the bar is
neither derived nor needed, which is the round-number pattern B30 names. Failure scenario: a change that makes the
period off by a few ε passes unseen where `==` would catch it.

Fix (*unverified*): compare with `==`, or derive a bar per quantity.

Nothing else the fold added changes a grid-dependent outcome. `test_walk_perf`'s reference comparison now runs at
0.2 m only, and `test_walk.py::test_every_leg_mask_is_its_footfalls_walkable_one_by_one` covers 0.1 m and 0.05 m,
so every grid is still compared against the reference.
