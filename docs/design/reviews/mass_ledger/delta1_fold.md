# Mass ledger, delta 1: the fold

Delta 1 read the round-1 fold, `dfc76eea..455f0b3a` (2026-12-19), through the same five lenses; their reports are
this directory's `delta1_*.md`. It found one new BLOCKER, which the round-1 fold introduced and which four readers
found independently, one SHOULD-FIX (two readers) and ten NITs. This is the last round (the step's brief: one round
and one delta); the readers' check of this fold was on its diff alone.

## Round 1's findings, as the delta's readers set them

| Finding | Status (reader) |
|---|---|
| A-B2, D1, W1: the scheme tag | deferred (Architecture, Determinism, Wire): O251; then fixed in `489daea0` (Determinism, Wire, `raw3_*.md`) |
| A-B1, W3: three answers for a destroyed solid's heat | open, narrowed to `removed_with_mass`'s wording (Architecture AD-S1, Wire F2); folded below |
| A-S1, D2, W2: §9's members under `raw-2` | fixed (Architecture, Determinism, Wire) |
| A-S2: the aerosol fraction | fixed (Architecture); its placement is AD-N2, below |
| D3: the determinism digest | fixed (Determinism, Executor: a hash-seed plant in `booked` goes red) |
| D4: the replay session destroys nothing | deferred (Determinism): trigger D1's re-record; then fixed in `489daea0` (Determinism, `raw3_determinism.md`) |
| Executor SF, A-N1, W6: the read gate | fixed (Executor, Architecture, Wire: dropping either `require_read` goes red) |
| Physics P1: the books claim | fixed (Physics: the scope is right for shipped code) |
| Executor N1: the rollback test's precondition | fixed (Executor) |
| Executor N2: the guard-proof counts | fixed (Executor, fold check, on the author's quote of `455f0b3a`'s message, lines 39–41: 13 cases and 7 heat cases) |
| A-N2: `booked`'s density array | rejection accepted (Architecture: a density lookup fails the committed schema test) |
| A-N3: `grid.py` at 499 lines | deferred, accepted (Architecture): trigger 6.0b; carried by 6.0b's kickoff (split `grid.py` along a responsibility before editing it), which also carries the new `removed_with_mass` wording so 6.0b doesn't book a destroyed cell twice |
| A-N4, Determinism N1, W7: the pool's validation | fixed (Architecture, Determinism, Wire), but its sign rule was the new BLOCKER |
| A-N5, A-N6, W9: citations and stale text | fixed (Architecture, Wire) |
| Determinism N2: registry flags | fixed (Determinism, Executor); one direction only, X1 below |
| W4: sim_core §2's table | rejection accepted (Wire) |
| W5: "in order" | fixed (Wire, Determinism) |
| W8: `air_fill`'s unit | rejection not accepted (Wire: `-` meant a keyed table); folded below |
| Physics P2, P4, P6 | fixed (Physics: every number reproduces) |
| Physics P3: `REL` a round bar | fixed (Physics: listed in B30, accepted as world_model §4's existing bar reused) |
| Physics P5: the air fill's nominal kg | fixed (Physics); its 0.27 is DP1, below |

## Delta 1's findings

The readers set these statuses in their fold check of `4236bde1` (this directory's `check_*.md`); none found a defect the fold introduced.

| Finding | Severity | What was done | Status |
|---|---|---|---|
| Determinism X0, Architecture AD-B1, Wire F1, Physics DP4: the pool refuses negative J, and J is relative to 0 °C, so a scene below 0 °C stops at its first destruction (reproduced: −10 °C wall strike, `ValueError` inside `MaterialGrid.destroy`) | BLOCKER | `debris.py`: kg finite and never negative, J finite of either sign; docstrings say "relative to 0 °C". `tests/test_destroyed_mass.py::test_a_strike_below_0_c_books_its_negative_heat` (0.2, 0.1 m): red on `455f0b3a`, green with the fix; it requires negative J in the pool and the fill, and both books closed to `REL`. A `fill-negative` kg case joins the refusals | fixed (Determinism, Architecture, Wire, Physics, Executor: the old J rule put back turns the sub-zero test red) |
| Architecture AD-S1, Wire F2: §5.4's `removed_with_mass` still books "a burned-away cell's heat", which the pool books too, so 6.0b could book it twice | SHOULD-FIX | The bullet reads heat leaving as gas (`fire_solid.md` §1.1, `removed_kg`); a destroyed cell's is Δ(debris pool). The test module's docstring cites §5.4's Δ(debris pool) | fixed (Architecture, Wire) |
| Wire W8: `-` meant a keyed table | NIT | `fields.UNITS["-"]` now reads "a table or record whose rows or members carry their own"; `docs/generated/fields.md` regenerated | fixed (Wire) |
| Determinism X1: the flags test checks one direction | NIT | It also requires each member named for a registry field to be digested, and each saved cell field to be in the checkpoint's `fields`. Proven: `air_fill` unflagged goes red; `integrity` dropped from `checkpoint.take` goes red | fixed (Determinism, Executor: both new plants go red) |
| Executor NIT 1: no test reaches the grid's `checked` | NIT | The checkpoint test restores a pool one row short, refused "rows, got". Proven: with `checked` removed from `MaterialGrid.__init__` it goes red | fixed (Executor) |
| Executor NIT 2: no case sends inf | NIT | A pool with infinite J is refused. Proven: without `isfinite` on J, it and `fill-inf` go red | fixed (Executor) |
| Architecture AD-N1: `debris.py` restates the closure | NIT | It names §5.4 as the ledger's owner and no longer restates the identity | fixed (Architecture) |
| Architecture AD-N2: fragment size reserved in §2 and §7 | NIT | §2 reserves the aerosol fraction and points at §7 for fragment size | fixed (Architecture) |
| Wire F3: "1.9e-11" | NIT | 1.9e-8, recomputed: 3.015 J of 156.8 MJ at 0.05 m | fixed (Wire, Physics) |
| Wire F4, Physics DP2: the imagined crate's share and the hot-air case | NIT | The gap names the world (after a 500 kW fire's 150 s), gives 2.8% for a fresh scene, and carries Physics' hot-air numbers: 0.68 and 0.84 MJ from no source | fixed (Wire, Physics) |
| Wire F5, Physics DP1: 0.27 kg/m³ | NIT | 0.26 | fixed (Wire, Physics) |
| Physics DP3: the admin `set_material` would bypass the books | NIT | The imagined-object gap says so, and that its step books through Topology's destroy or adds a line | fixed (Physics) |

Word counts against `origin/main` after this fold: `world_model.md` 3663 → 3662, `tile_and_client.md` 5223 → 5222.
