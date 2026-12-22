# Mass ledger, delta 1: Architecture

Diff reviewed: `dfc76eea..455f0b3a` (the fold). Date: 2026-12-19. Reader: Architecture lens (`docs/code_review.md`).
Environment: an export of `455f0b3a` at `<scratchpad>/delta1/architecture`, run with `PYTHONDONTWRITEBYTECODE=1
PYTHONPATH=src:.` and the mass-ledger worktree's venv. Every probe edit was restored afterwards (checked by grep).

## Summary

1 new BLOCKER, 1 new SHOULD-FIX (the residue of A-B1), 2 NIT. Of my round-1 findings, 8 are fixed or accepted
as deferred or rejected. A-B1 is fixed in its blocker parts: §5.4's equation and `subcell_solids` §7.2. One clause of
it is still open: `removed_with_mass` still names a cell, so a cell destroyed by fire still has two destinations.

The new BLOCKER came in with the fold. `DebrisPool` and `AirFill` now refuse a negative J, but J is measured above
0 °C. In a valid scene with a sub-zero ambient, an ordinary strike raises out of `Simulation.step`.

## Fold status (reviewer-set, from the tree)

| Finding | Status | Evidence |
|---|---|---|
| A-B2 (with D1, W1): `SCHEME` still `raw-1` | **deferred** | O251 rules the order: merge after 5b's code, take the scheme after `raw-2`, re-record the goldens on CI's Linux image. Trigger: 5b's code merged into this branch. `SCHEME` is still `raw-1` and `test_the_digest_of_one_tick_is_its_golden_bytes` fails, as expected. No PASS is claimed. |
| A-B1 (with W3): the destroyed heat goes to two places, and §5.4 has no pool or air-fill term | **open (narrowed to SHOULD-FIX, AD-S1)** | Fixed: §5.4's equation now has `+ air_fill` among the inputs and `+ Δ(debris pool)` in storage. `subcell_solids` §7.2 now sends both mass and heat to the pool. `debris.py` points at §5.4. Not fixed: the `removed_with_mass` clause (AD-S1 below). Round 1 asked that this clause be reworded to what still uses it (`fire_solid` §1.1's `removed_kg`, gas). The fold dropped "or destroyed" and kept "a burned-away cell's heat". |
| A-S1 (with D2, W2): §9 lists the debris members under `raw-2` | **fixed** | §9 member 4 now reads "after `raw-2` (O251), `debris_pool` … then `air_fill`". The scheme after `raw-2` is unnamed, which is right while O251 holds the number. |
| A-S2: O249's aerosol fraction is carried nowhere | **fixed** | `world_model.md` §2 now reserves "its fragment size and aerosol fraction". Placement is a NIT (AD-N2). |
| A-N1 (with Executor SF, W6): the `debris` read gate checks one field | **fixed** | `MaterialGrid.debris` now requires both fields. Verified by deleting `require_read("air_fill")`: `test_reading_the_debris_takes_both_its_fields` went red. Restored, green. |
| A-N2: `booked` builds its own density array | **rejected; I accept the rejection** | I tested the cheap alternative: `lookup=0.0` on `density_kg_m3` in `materials.MATERIAL`, and `booked` reading `materials.lookups`. `tests/test_formats.py::test_every_formats_schema_is_the_one_committed` then failed, and it passes on the unmodified export. So the change really does move a committed format schema, as the author says. The cost is real for one reader. |
| A-N3: `grid.py` near 500 lines | **deferred; accepted** | It is now 499 of 500. The size lint is clean (`lint_sizes.check_sizes` over `src/` and `scripts/`: no problems). Trigger: 6.0b's edit to `grid.py`, which must split it along a responsibility. The fold table names this for 6.0b's brief, but nothing in the tree carries it to that brief yet. |
| A-N4 (with Determinism N1, W7): the pool defaults to empty | **fixed** | `MaterialGrid.__init__` takes `debris: Debris` with no default, `empty` passes `nothing_destroyed(materials)`, and `checked` refuses a pool built for another table. Its validation brings a defect with it: AD-B1. |
| A-N5: roadmap citation, D1's status word | **fixed** | The roadmap row now cites O249 and O251. D1 now reads "fixed (author's, after the owner's ruling, O236)", which is in O25's vocabulary. |
| A-N6 (with W9): "§9 member 4b/4c" | **fixed** | The docstrings now name "§9 member 4's `debris_pool`" and "§9 member 4's `air_fill`". |

Word budgets, measured by reverse-applying the fold's diff to the four documents and running `wc -w`. All four
columns come from that measurement except `origin/main`, which is from round 1:

| Document | origin/main | dfc76eea | 455f0b3a |
|---|---|---|---|
| world_model.md | 3663 | 3661 | 3662 |
| tile_and_client.md | 5223 | 5223 | 5223 |
| subcell_solids.md | 5993 | 5992 | 5990 |
| sim_core.md | 3755 | 3754 | 3755 |

None of the four grows against main, and the fold table's numbers are right. The fold adds one word to world_model
and one to sim_core relative to `dfc76eea`, but both stay at or under main. The words cut to make room (world_model
§10 row 1's "(review complete, awaiting the owner)", "'s foundation") carry no contract.

## BLOCKER

### AD-B1. `src/simcore/core/debris.py::DebrisPool.__post_init__`, `::AirFill.__post_init__`, `::_amount`: J "above 0 °C" may not be negative, so a strike in a sub-zero scene crashes the step

The fold's validation requires every value to pass `_amount`: `type(v) is float and math.isfinite(v) and v >= 0.0`.
That applies to the J of the pool and of the air fill as well as to the kg. But J is defined as ρc·T·V above 0 °C
(world_model §2, and `heat.heat_energy_j`'s reference), and T is in °C. A cell below 0 °C has negative J, and the
scene format allows that: `scene.py` declares `ambient_c` as `Real(lo=-273.15, lo_open=True, hi=MAX_AMBIENT_C)`.
`AirFill`'s comment, "never negative, as nothing is drawn out", is true of kg but not of J.

**Failure scenario (verified).** `<scratchpad>/delta1/arch_probe2.py` sets the test scene (`tests/test_simulation.py::
SCENE`) to `ambient_c = -10.0`, runs 4 ticks, and then steps a valid `STRIKE` record on `wall`. `Simulation.step`
raises `ValueError: a debris pool is one finite, non-negative float of kg and of J per material id`. A cold-storage
level or an outdoor winter scene, both legal scenes, would crash on the first strike or thermal destruction. The
server cannot turn that into an error reply, because the intent was valid. A checkpoint holding a negative pool J
would be refused on restore for the same reason. On `dfc76eea` the same run booked −4.73 MJ and stepped normally,
so the fold introduced this.

No test reaches it. `tests/test_debris.py::test_a_pool_that_cant_be_one_is_refused` checks a negative kg but no
negative J, and no test of the books (`test_destroyed_mass.py`) runs below 0 °C.

Layering note: this is the "invariants in types" rule put on the wrong invariant. The type now claims something about
J that the physics doesn't guarantee, and that claim sits on Topology's path inside the step's window.

**Proposed fix** (*verified in the export, then reverted*): hold kg finite and non-negative, and J finite only, still
`type(...) is float`. With that change the probe steps (pool J −4.73 MJ) and `tests/test_debris.py` passes (11).
The fix also wants a cold-scene case in `test_destroyed_mass.py`'s books, and a negative-J case among the accepted
values. Not verified: whether the step-11 sensor layer or any client code assumes the pool's J is non-negative (no
reader exists today).

## SHOULD-FIX

### AD-S1. `docs/design/tile_and_client.md` §5.4, the `removed_with_mass` bullet: a cell burned away by fire is both "a burned-away cell" and "a destroyed solid"

The bullet now reads: "`removed_with_mass` books a burned-away cell's heat; a destroyed solid's is Δ(debris pool)."
In the engine, a cell burns away in exactly one way. `damage.thermal` lowers its integrity and Topology destroys it
(`damage/thermal.py`'s docstring), and `MaterialGrid.destroy` books it to the pool. That is the very case
`tests/test_destroyed_mass.py::test_destruction_by_fire_keeps_its_heat_on_the_books` gates (O250). Fuel that leaves as
gas is booked per object: `fire_solid.md` §1.1, "`removed_kg` (mass gone as gas) is stored, for `removed_with_mass`".
It is not booked per cell. So "a burned-away cell" names nothing that isn't also "a destroyed solid". The two
documents give `removed_with_mass` two meanings: tile §5.4 says cell heat, and fire_solid §1.1 says the gas mass of
an object. This is A-B1's failure in a narrower form.

**Failure scenario.** A builder of 6.0b or the Phase 1 exit ledger reads §5.4. They see that a fire-destroyed crate
cell is "burned away" and book its heat to `removed_with_mass`, while `MaterialGrid.destroy` has already put it in
Δ(debris pool). The heat is then counted twice. At 0.1 m, under O250's run, that is 81.84 MJ: the ledger is off by
about 91% of the fire's 90 MJ and fails at the first burn-through. A builder who avoids the double count has no
document to say which reading is right.

**Proposed fix** (*unverified*): word the bullet as round 1 proposed. `removed_with_mass` books what leaves as gas
(`fire_solid` §1.1's `removed_kg`), and every destroyed cell, burned or struck, is Δ(debris pool). This is about zero
net words.

## NIT

### AD-N1. `src/simcore/core/debris.py` module docstring: it restates the closure identity that §5.4 now owns

The fold made §5.4's equation the identity's one owner, which is good, and the docstring points there. But the
docstring still states the identity in its own words: "the cells' heat + the pool's - the air fill's, before and
after, differ only by what the inputs added". The one-owner rule governs documents, and this is code. Still, if §5.4
changes (a latent-heat term at step 9, a zone split), this copy goes stale. A pointer alone would do.

### AD-N2. `docs/design/world_model.md` §2: the fragment-size reservation is now in two sections

§7 ("Laid now, so that Phase 2 adds behaviour without changing a format") already reserves "Fragment size is a length
in metres from the start". §2 now also reserves "its fragment size and aerosol fraction". Round 1 proposed §7's
reserved list. In §2 the aerosol fraction is visible to a Phase 2 zones builder, which A-S2 asked for. But §7, the
list a Phase 2 builder reads for what was laid, still lacks the aerosol fraction, and fragment size is now reserved
in both §2 and §7. A later edit to one section can leave the other stale. One clause in §7, cut from §2, keeps the
word budget.

## Checked, no finding

- **Layering and imports:** `debris.py` adds only `math` (stdlib). `tests/test_input_allowlist.py` passes. `grid.py`
  imports `checked` and `nothing_destroyed`, and no longer imports the dataclasses. The empty value now lives with
  its type rather than in the grid, which is the right owner.
- **`checked` against `__post_init__`:** row count against the table is `checked`'s job, and shape and float-ness are
  the dataclasses' job. A pool's own `__post_init__` makes `len(kg) == len(j)`, so checking `kg` alone is enough.
  Each concern has one owner.
- **`test_every_digested_registry_field_is_a_member_and_every_saved_one_a_checkpoints`:** its slot map is written by
  hand. A new saved non-cell field missing from the map gives `slot.get(...) = None`, which isn't a slot, so the
  test fails, as it should.
- **Determinism digest:** `repr(g.debris)` hashes the frozen dataclasses' float reprs. Those are exact (shortest
  round-trip), so this is bit-faithful for the hash-seed test.
- **Tests run on the export:** `test_input_allowlist`, `test_laws`, `test_tick_digest`, `test_debris` and
  `test_checkpoint`: 206 passed, 1 failed. The failure is the known golden
  (`test_the_digest_of_one_tick_is_its_golden_bytes`, O251). `test_debris`, `test_destroyed_mass` and
  `test_formats` all passed. `test_validation`: `test_every_shipped_data_file_is_at_its_formats_current_version` fails
  on the unmodified export with a `CalledProcessError` from a subprocess, which I take to be environmental: the
  export has no repository.
- **Sizes:** `lint_sizes.check_sizes` over `src/` and `scripts/`: no problems.
- **Rejected items from other lenses (W4, W8):** not this lens's to set. I note that W4's reason, "§2's table names
  the `MaterialGrid`, which holds the pool", agrees with my round-1 "Layer and owner" check.
