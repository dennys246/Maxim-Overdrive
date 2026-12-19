# Round 1, Architecture lens: `phase1/destroy-mass` at 510c65b9 (against e48e5176)

Reader: Architecture. Tree: a `git archive` export of 510c65b9. I read the six changed files and three generated
indexes, and checked them against `world_model.md` §2, §4, §7, §10; D22, D26, O203; `reviews/world_model/physics.md`
B4; `records_layout.md` §6; `grid.py::MaterialGrid.destroy`, `topology.py::apply`, `damage/thermal.py`; and also
`tile_and_client.md` §5.4, `fire_solid.md` §1.1 and §5.4, `subcell_solids.md` §5.3 and §7.2, and the 6.0b brief.

## What holds

- **The code claim is true.** `MaterialGrid.destroy` sets `material = AIR_ID` and `integrity = 0` and leaves
  `temperature` as it was. Its only callers are `topology.apply` on `Destroy` requests, which come from
  `damage.loads` (the strike) and `damage.thermal`. No ledger, zone or fines code exists in `src/` (grep:
  `ledger`, `removed_with_mass`, `fines` find nothing).
- **The D22/D26 reading of the mass half is accurate.** §2 marks "Mass is never silently deleted" as "D22's
  foundation", §7 repeats it, and D26 moves "zones, combustion per zone, products" to Phase 2. §10's row 8b (the
  "Fines from destroyed mass" row) is superseded by D26's "§10's order is replaced for Phase 1", and O203 already names
  §10 as stale.
- **Stopping at red gates plus known gaps is the right call.** CLAUDE.md's verification bar asks for "a strict red
  gate plus a Known gap with its numbers, fixed in a named step". The real fix adds new world state (a written,
  digested field with a declared writer), which is bigger than a review-sized task, so the "stop and ask" rule
  applies, and the owner has ruled (O226). Both gates are `strict=True, raises=AssertionError`, and their
  preconditions raise `RuntimeError`, which the charter's rule asks for.
- **It is not a band-aid.** Nothing is special-cased or loosened, and the gates bind the books (cells plus ledger) as
  the invariant. A ledger line is the existing pattern for this kind of loss (`tile_and_client.md` §5.4's
  `removed_with_mass`), not something that routes around the problem.
- **O226 marks its interpretation honestly.** The fines-versus-debris question is clearly labelled as the author's
  reading and left open, and it cites B4 correctly ("open" under O203, which names "Physics B4 with Bio BM-2").
- **The second finding is correctly sent to its owner.** The 2.4× thermal disagreement belongs to
  `fires-diverge-across-rigs-mid-burn-…`, which is gated and names `damage/thermal.py`'s cell-mean threshold.
- **Budgets.** The new gap's body is 372 words (budget 400), O226's is 216 (budget 400) and the edited gap's is 78.
  The roadmap row sits just before 6.0b, and its "—" brief cell matches the "Load" row's.

## Findings

### A1. SHOULD-FIX: the heat half already has a contract owner, and O226 and the gaps assign it to a second one
`docs/design/decisions/world_model/O226-…md` ("The step"); `docs/known_gaps/destroyed-solid-mass-leaves-the-books.md`
("Why it was never built"); `docs/roadmap.md` row "Mass ledger".

`tile_and_client.md` §5.4 already owns this line: "**`removed_with_mass`** books a burned-away or destroyed cell's
sensible heat, never deleting it silently". That is a cell-side contract, written as the fold for the very gap
`destroying-a-cell-removes-its-heat` (`reviews/tile_v1/architecture.md` lines 71 and 84).
- `fire_solid.md` §5.4 lists `removed_with_mass` as an output of 6.0b's ledger.
- The 6.0b brief's item 7 builds "the digest and ledger (§5.4)".
- `subcell_solids.md` §7.2 sends a destroyed object's remaining mass "in Phase 1 to `removed_with_mass`".

Yet the new gap calls these "object-side contracts" with "a Phase 1 form for energy… but not for cell mass". O226 and
the roadmap row then hand "the destroyed cells' heat" to a new "world-level ledger" without naming
`removed_with_mass` or its owner section.

**Failure scenario:** the mass-ledger step builds its own heat total for destroyed cells. Then 6.0b builds
`removed_with_mass` from `tile_and_client.md` §5.4, which also books destroyed cells' sensible heat. The same joules
are booked twice, and 6.0b's ledger closure (in − Δstored − out) fails. Or 6.0b finds the line already taken and
has to decide which owner wins. Either way the contract now has two owners, which "One owner per contract" forbids.

**Fix** (*unverified*): in O226 and the gap, name `tile_and_client.md` §5.4's `removed_with_mass` as the owner of the
destroyed-cell heat line, and say that the mass-ledger step builds that line, or say that it doesn't and why. Correct
"object-side" in the gap. If the owner's ruling really meant a separate line, that is a contract move that
`tile_and_client.md` §5.4 has to carry in this branch, or a question for the owner.

### A2. SHOULD-FIX: the 6.0b brief, which owns its start conditions, doesn't wait for the new step
`docs/plans/next_steps/6_0b_fuel_objects.md` (its opening paragraph, "Start when…"), against `docs/roadmap.md` row
6.0b.

The roadmap says each step runs "from a committed brief that is the one owner of its done". The roadmap row for 6.0b
now says it waits for "the mass ledger step (O226)". The brief's "Start when" list still names only 5b's code, the
budget step, O208 and O215–O220, and it says "if any hasn't [merged], stop and tell the owner".

**Failure scenario:** a 6.0b session follows its brief, starts before `phase1/mass-ledger` merges, and builds item 7's
ledger (with `removed_with_mass`) first. That is the opposite of the order O226 ruled, and it lands straight in A1's
collision.

**Fix** (*unverified*): add the mass-ledger step to the brief's start line in this branch, citing O226. The roadmap
row then points at what the brief says instead of restating it.

### A3. SHOULD-FIX: O226 records specifics the quoted ruling doesn't show
`O226-…md` (its body).

The only words quoted from the owner are "Agreed overall with your recommendations". The recommendation itself isn't
committed anywhere. The record then states as the ruling a world-level total, a declared writer inside the window,
"saved and in the tick digest", "Phase 2's zones later split it by place", and the placement before 6.0b.

**Failure scenario:** the step's session treats "in the tick digest" as owner-ruled and breaks every replay golden's
per-tick digest on that authority, though nobody can check what the owner actually agreed to. "Overall" also hints
at reservations that the record doesn't capture. This is the overstatement O25 exists to stop.

**Fix** (*unverified*): quote the coordinating session's recommendation as it was relayed, or mark the itemised terms
as "the recommendation the owner agreed to (relayed)". Either way, a reader can tell the owner's words apart from
their expansion.

### A4. NIT: "saved" has no save to go into before 6.0b
`O226` and the roadmap row ("saved and digested").

`checkpoint.py` says a `Checkpoint` "has no file format; step 9's save serializes it", and `fire_solid.md` §5.5
hands its save requirements to step 9. **Scenario:** the step's brief reads "saved" as building a save format ahead
of step 9. **Fix** (*unverified*): write "held in the `Checkpoint` and handed to step 9's save v0", as
`fire_solid.md` §5.5 does.

### A5. NIT: O226 names only §2 as the stale text the brief must edit
`O226` (the "author's reading" bullet), "§2's sentence is edited there".

Four other passages state the same fines destination and go stale with the ruling:
- `world_model.md` §7, "destroyed solid mass goes to fines";
- `world_model.md` §10, row 8b;
- `subcell_solids.md` §7.2, "its zone's fines species, or in Phase 1 to `removed_with_mass`";
- `tile_and_client.md` §5.4, the A1 overlap.

**Fix** (*unverified*): list them so the step's brief edits every copy. Also add an `amends`/`confirms` relation if
O226 changes §2's destination for Phase 1.

### A6. NIT: the gates don't cover the thermal path, and the mass gate doesn't cover 0.1 m
`tests/test_destroyed_mass.py::test_a_strike_keeps_the_mass_it_destroys_on_the_books` and the new gap's "Measured".

The gap puts numbers on thermal destruction (33.6 kg and 81.6 kg), and its gate's reason quotes "at 0.2 and 0.1 m".
The mass gate runs only strikes, at 0.2 m only. Both destroy paths go through `MaterialGrid.destroy`, so a fix at that
one point covers both. But a ledger written in `damage.loads` (strike only) would flip the gate while thermal
destruction (the tile's own exit path: the crate burns away) still loses mass.

**Fix** (*unverified*): either gate the thermal path too, or reword the reason and the gap so the 0.1 m and thermal
numbers read as measured, not gated.

## Checked, no finding

- Root-cause wording on D26 against the text of D26: accurate.
- The B4 citation and O203's status: accurate.
- The generated indexes carry the new rows.
- The heat gap's `closes_at` agrees with the mass gap's and with the row.
- No `src/` change, which matches the commit message.

I couldn't see the parent's version of `destroying-a-cell-removes-its-heat` (there is no `.git` in the export), so I
haven't checked whether an earlier `closes_at` was dropped.
