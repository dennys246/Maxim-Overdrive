# Mass ledger, round 1: the fold

Round 1 read `origin/main...dfc76eea` (2026-12-19) through five lenses: Executor, Architecture, Wire integrity,
Physics and resolution, Determinism and replay. Their reports are this directory's `round1_*.md`. Counts: 4 BLOCKER
(three of them one finding, the scheme tag), 9 SHOULD-FIX, 21 NIT.

Every status below is the author's claim; the delta round's readers set them in `delta1_fold.md` (O25).

| Finding | Severity | What was done | Status |
|---|---|---|---|
| Architecture A-B2, Determinism D1, Wire W1: `tick_digest.py::SCHEME` still `raw-1` with two new members | BLOCKER | Not foldable on this branch: O251 rules that the ledger merges after 5b's code and takes the scheme after its `raw-2`, re-recording the goldens on CI's Linux image. The three golden tests stay red until then, so no prepush PASS is claimed. Trigger: 5b's code branch pushed, then merged in (no rebase) | deferred (author's) |
| Architecture A-B1, Wire W3: three documents, three answers for a destroyed solid's heat; §5.4's equation has no pool or air-fill term | BLOCKER, SHOULD-FIX | `tile_and_client.md` §5.4's ledger now reads inputs `+ air_fill`, storage `+ Δ(debris pool)`, and `removed_with_mass` books a burned-away cell's heat while a destroyed solid's is Δ(debris pool): the equation is the closure identity's one owner. `subcell_solids.md` §7.2: remaining mass and heat go to the debris pool. `debris.py`'s docstring points at §5.4 | fixed (author's) |
| Architecture A-S1, Determinism D2, Wire W2: §9 lists the members under `raw-2 (5b)` | SHOULD-FIX | §9 member 4 now says the pool and its air fill are members "after `raw-2` (O251)" | fixed (author's) |
| Architecture A-S2: O249's reserved aerosol fraction is carried nowhere | SHOULD-FIX | `world_model.md` §2, the pool's owner, now says its fragment size and aerosol fraction are reserved. No registry field: neither has a store or a sourced value yet | fixed (author's) |
| Determinism D3: `tests/test_determinism.py::digest` leaves the pool out | SHOULD-FIX | The digest now hashes `grid.debris`. Proven: a hash-seed term planted in `debris.booked` turned `test_runs_in_processes_with_different_hash_seeds_agree` red at 0.2 and 0.1 m; restored, green | fixed (author's) |
| Determinism D4: the replay golden's session destroys nothing | SHOULD-FIX | Deferred to the golden's re-record (D1's trigger): the session gains a strike that destroys cells and a check that the pool is non-zero, recorded on CI's Linux image with the new scheme | deferred (author's) |
| Executor SF, Architecture A-N1, Wire W6: `MaterialGrid.debris`'s read gate untested, and it checks `debris_pool` only | SHOULD-FIX | It requires both `debris_pool` and `air_fill`. `tests/test_laws.py` gains the reader's verified row (`g.debris` refused) and `test_reading_the_debris_takes_both_its_fields` (the pool alone is refused the air fill) | fixed (author's) |
| Physics P1: `debris.py` claims the world's books close, but an imagined object adds mass and heat on no line | SHOULD-FIX | The claim is narrowed to what destruction moves; the world books no input. Known gap `an-imagined-object-enters-the-books-on-no-input-line`, with the reader's 129.60 kg and 4.40 MJ | fixed (author's) |
| Executor N1: the rollback test doesn't require that the tick destroyed something | NIT | It watches `MaterialGrid.destroy` and raises `RuntimeError` if the rolled-back tick destroyed nothing | fixed (author's) |
| Executor N2: the commit's guard-proof counts are low | NIT | Corrected in the fold commit's message: 13 cases plus the checkpoint test with booking removed; 7 heat cases with the air fill's J dropped | fixed (author's) |
| Architecture A-N2: `booked` builds its own density array | NIT | Kept: `rho_cp` is the table's lookup, but the table has no density lookup, and adding one is a material-table schema change for one reader | rejected (author's) |
| Architecture A-N3: `grid.py` at 498 of 500 | NIT | Now 499 (the required pool moved its empty value to `debris.nothing_destroyed`). 6.0b's edit must split `grid.py` along a responsibility; noted here for its brief | deferred (author's): trigger 6.0b |
| Architecture A-N4, Determinism N1, Wire W7: the pool defaults to empty and isn't validated | NIT | `MaterialGrid` requires `debris`; `debris.checked` refuses a pool not of the grid's table; `DebrisPool` and `AirFill` refuse a ragged, non-float, negative or non-finite value. `tests/test_debris.py::test_a_pool_that_cant_be_one_is_refused` | fixed (author's) |
| Architecture A-N5: the roadmap cites O249 for the air fill; D1's status word isn't one of O25's | NIT | The row cites O249, O251; `destroy_mass/delta1_fold.md` D1 reads "fixed (author's, after the owner's ruling, O236)" | fixed (author's) |
| Architecture A-N6, Wire W9: "§9 member 4b/4c", the checkpoint docstring, (J, kg) | NIT | Docstrings name §9 member 4's `debris_pool` and `air_fill`; `checkpoint.py` names the pool; `world_model.md` §2 writes (kg, J) | fixed (author's) |
| Determinism N2: nothing ties the registry's `digested` and `saved` flags to the members and the checkpoint | NIT | `tests/test_tick_digest.py::test_every_digested_registry_field_is_a_member_and_every_saved_one_a_checkpoints`. Proven: with the `air_fill` member removed it goes red | fixed (author's) |
| Wire W4: `sim_core.md` §2's table doesn't list the pool; its Ledger row cites `world_v2.md` §2.6 | NIT | Not folded: §2's table names the `MaterialGrid`, which holds the pool, and sim_core can't grow; the Ledger row is the fuel and zone PRs' | rejected (author's) |
| Wire W5: the §9 trim dropped "in order" | NIT | Restored | fixed (author's) |
| Wire W8: `air_fill`'s registry unit is `-` and its dtype column holds "kg and J" | NIT | Kept: the registry's unit vocabulary has no pair unit, and `-` is its word for a row that carries its own units; adding one is a vocabulary change for one field | rejected (author's) |
| Physics P2: the bar comment says 1.6e-16 | NIT | It says 4.8e-16 at most, measured at 0.2, 0.1 and 0.05 m | fixed (author's) |
| Physics P3: `REL = 1e-12` is a round bar | NIT | Listed in B30 (round-number bars to derive), with its measured residuals | deferred (author's): B30 |
| Physics P4: the gaps give no 0.05 m numbers | NIT | Both gaps now carry 0.05 m: 1,064 cells, 1,065 °C, 88.74 MJ in the pool, 104.9 kJ and 0.160 kg of air fill (reproduced on dfc76eea) | fixed (author's) |
| Physics P5: the air fill's kg takes the table's room-temperature density | NIT | The gap says its kg is nominal, 1.2 kg/m³ where hot air holds 0.43–0.27 kg/m³ | fixed (author's) |
| Physics P6: "2.6x" names no quantity | NIT | 19x the cells, 2.43x the mass, 2.65x the heat lost | fixed (author's) |

Word counts against `origin/main` after the fold: `world_model.md` 3663 → 3662, `tile_and_client.md` 5223 → 5223,
`subcell_solids.md` 5993 → 5990, `sim_core.md` 3755 → 3755. The closure identity left `world_model.md` §2 for its
owner, §5.4's equation; `world_model.md` §10 row 1's stale "(review complete, awaiting the owner)" and §9's "its"
repetitions were cut to hold the budgets.
