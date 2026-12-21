# Delta round 1, Architecture lens: `phase1/destroy-mass` at 778fa66a (fold 510c65b9..778fa66a)

Statuses read from the tree (an export of 778fa66a).

## Round-1 findings

| Finding | Status | Evidence in the tree |
|---|---|---|
| A1 (heat half has an owner) | fixed | O226 (author's reading), both gaps and the roadmap row name `tile_and_client.md` §5.4's `removed_with_mass` as the owner and the mass ledger step as its builder for cells; "object-side" is gone. A leftover copy is N4 |
| A2 (6.0b brief's start line) | fixed | `6_0b_fuel_objects.md` now lists "the mass ledger step (O226)"; it agrees with the roadmap's 6.0b row |
| A3 (O226 overstates the ruling) | fixed in O226 | It quotes the recommendation, says "what it rules is that recommendation, no more", and marks the rest "author's reading, not ruled". Two copies elsewhere put the unruled terms back under O226's name: N2 |
| A4 ("saved") | fixed | O226: "the checkpoint, handed to save v0"; row: "digested and checkpointed" |
| A5 (stale copies of the destination) | fixed | O226 lists §2, §7, §10 row 8b, `subcell_solids.md` §7.2 and `tile_and_client.md` §5.4. No `amends` relation is needed: O226 doesn't change §2 itself |
| A6 (thermal path, 0.1 m) | fixed for mass | `test_destroying_keeps_the_mass_on_the_books` runs whole, partial and fire at 0.2 and 0.1 m, so a strike-only ledger XPASSes some cases and still fails the fire cases. The same hole is still open for heat: N3 |

## New findings

### N1. SHOULD-FIX: the ruled words say "fines", and the author's reading reopens that
`O226` (the quoted recommendation against the author's-reading bullet).

The ruling is now the quoted recommendation: "Destroyed mass becomes a counted **fines** total". The author's reading
then says "What the total is made of is open", and points at Physics B4, which refuses fines in the gas and proposes
an inert debris pool. Both can't be read as the ruling.

**Failure scenario:** the step's brief picks B4's debris pool, citing O226 as leaving it open. That departs from the
words the owner agreed to, with no ruling. The other way round: a session reads "fines" as ruled and puts the mass in
the gas, which is the reading B4 (open, O203) calls a BLOCKER.

**Fix** (*unverified*): in the author's reading, say that the recommendation's "fines" predates B4, and that the
brief takes the choice to the owner for a ruling rather than settling it alone. The roadmap row's "it settles what
the total is made of" and the gap's last paragraph need the same change.

### N2. SHOULD-FIX: the roadmap row and the mass gap present the author's reading as O226's
`docs/roadmap.md` ("Mass ledger" row); `docs/known_gaps/destroyed-solid-mass-leaves-the-books.md` ("The fix (O226)").

The row says the heat goes "through `removed_with_mass` … digested and checkpointed (O226)", and the gap says "The
fix (O226): … digested and checkpointed". In O226, the digest member, the checkpoint and the `removed_with_mass`
builder all sit under "author's reading, not ruled". The step's session reads the row first, so A3's scenario returns: a
digest break and a `raw-1` re-record "on O226's authority".

**Fix** (*unverified*): write "(O226; the digest, checkpoint and heat line are the author's reading, for the
brief)", or cut the specifics and link O226.

### N3. SHOULD-FIX: the heat gate covers strikes only, but the heat gap's headline loss is thermal
`tests/test_destroyed_mass.py::test_a_strike_keeps_the_heat_it_destroys_on_the_books`;
`destroying-a-cell-removes-its-heat`.

The gap's first measurement is a burn: "42.2 of 84.0 MJ to 14 destroyed cells". That is destruction by
`damage.thermal`. The gate parametrizes only `WHOLE` and `PARTIAL` strikes.

**Failure scenario:** the step books `removed_with_mass` where `damage.loads` asks for a strike's destruction. All
four heat cases XPASS, the gate is removed and the gap is closed, but burn-through, the gap's own case, still deletes
heat.

**Fix** (*unverified*): add a fire cause, whose bar needs the source's input in the books (the "only the strike acts"
precondition can't hold during a fire). Or reword the gap and the reason to say the gate holds the strike path only,
and name the step's test for the thermal path.

### N4. NIT: two more passages still make 6.0b the builder of `removed_with_mass`
`fire_solid.md` §5.4 (the ledger's outputs include `removed_with_mass`) and `6_0b_fuel_objects.md` item 7 ("The
digest and ledger (§5.4)").

Neither says that the cell half exists before 6.0b, and O226's edit list names neither.

**Scenario:** the 6.0b session builds the line again from item 7, which is A1's double booking, now mitigated only by
the start order.

**Fix** (*unverified*): add both to O226's list while O226 is still unmerged, or to the step's roadmap row.

## The questions asked

- **O226 edited in the branch:** acceptable. `records_layout.md` §4, "What may change", compares with the base, and
  O226 isn't on `main`, so against `origin/main` it is a new record. The owner ruled on the relayed recommendation,
  not on the record's prose, and the fold made the record narrower, not wider. Once it merges, it is frozen.
- **The merged mass gate:** sound. One named red gate per gap (W11) forces one function. Cause × spacing keeps every
  case strict, and the partial case catches region-level and region-mean bookings.
- **Moving the Hypothesis property:** sound, and it matches the owner's brief ("the natural conservation test **for
  the fix**"). A second `xfail` for the same gap would break W11. While red, Hypothesis stops at its first failing
  `@example`, so it would test nothing beyond the examples. It is tracked in the roadmap row and in the gap, and the
  CLAUDE.md rule (B9, open) is a backlog row, not a per-step bar.
- **Budgets:** the mass gap's body is 332 words, the heat gap's 107 and O226's 294 (limit 400).
- **6.0b start line:** consistent with the roadmap row.
- **The generated index:** the O226 row matches the record. Outside this lens: the 0.1 m fire case (180 s) is unmarked `slow` and untimed.

## What I checked

FOLD.diff; O226; both gaps; the test module; the 6.0b brief; the roadmap rows; `tile_and_client.md` §5.4;
`fire_solid.md` §5.4–5.5; a `removed_with_mass` grep; `records_layout.md` §4; B9.
