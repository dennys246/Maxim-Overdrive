# Round 1's fold

The author's account of what was done for each finding. Each status is the delta round's reader's, copied from
the report it names (O25).

| Finding | Severity | What the fold did | Status |
|---|---|---|---|
| Executor E1, Wire B1 | BLOCKER | The gate reasons were an f-string (`ast.JoinedStr`), which `test_records`' reason reader skips. Plain literals now; `STEP` removed. `tests/test_records.py` passes | fixed (delta1_executor, delta1_wire_integrity) |
| Architecture A1 | SHOULD-FIX | The gap called `removed_with_mass` object-side; it was wrong. `tile_and_client.md` §5.4 owns the destroyed cell's heat. The heat gap, O226 (author's reading), the roadmap row and the mass gap now name it as the owner, built for cells by the mass ledger step | fixed (delta1_architecture) |
| Architecture A2, Wire S1 | SHOULD-FIX | 6.0b's brief's start line now waits for the mass ledger step (O226); the paragraph rewrapped | fixed (delta1_architecture, delta1_wire_integrity) |
| Architecture A3 | SHOULD-FIX | O226 quotes the coordinator's recommendation verbatim and says the ruling is that, no more; the rest is marked the author's reading, not ruled | fixed in O226 (delta1_architecture; its N2 followed, folded in delta 1's fold) |
| Physics P1, Determinism 1 | SHOULD-FIX | A partial strike (1 MJ, 0.2 m sigma, a rim left standing) is a case of the mass gate and the heat gate. A region-mean heat booking now stays red on it (planted: whole cases XPASS, partial cases XFAIL) | fixed (delta1_physics, delta1_determinism) |
| Physics P2, Architecture A6 | SHOULD-FIX | Thermal destruction is a case of the mass gate: a 500 kW fire for 180 s | fixed for mass; heat half open (delta1_physics, delta1_architecture), deferred in delta 1's fold |
| Physics P3, Executor E3 | SHOULD-FIX | The mass gate runs at 0.2 and 0.1 m | fixed (delta1_physics, delta1_executor) |
| Physics P4 | SHOULD-FIX | `REL`'s comment cites world_model §4's 1e-12 of the total and the measured 1.6e-16 closure, not the author's argument | fixed (delta1_physics) |
| Physics P5 | SHOULD-FIX | The heat reason and gap state the 0 °C reference and split the 34.36 MJ: 29.96 of the 30.00 MJ the fire added, and 4.40 MJ held at the 20 °C start (re-measured) | fixed (delta1_physics) |
| Physics P6 | NIT | The wrong 1.2 MJ comment is gone | fixed (delta1_physics) |
| Physics P7 | NIT | The heat gate's precondition compares the temperature array across the strike's tick, not `report.physics` | fixed (delta1_physics) |
| Physics P8 | NIT | The gap states the spread at 180 s and 150 s, and that the owning gap's gate holds until 6.1b | fixed (delta1_physics) |
| Executor E2 | NIT | The Hypothesis property is not a gate any more: one named red gate per gap (R3's W11, `test_a_gaps_named_red_gate_is_the_one_its_record_names`), and while red it runs only its explicit examples. The mass ledger step adds it (roadmap row, gap) | fixed (delta1_executor) |
| Executor E4 | NIT | The ignition goes through `_act`, which refuses a refused action | fixed (delta1_executor) |
| Executor E5 | NIT | `_require_destroyed` raises RuntimeError on no loss or a gain | fixed (delta1_executor) |
| Executor E6 | NIT | The module docstring and both `_booked_*` docstrings name the step's edit | fixed (delta1_executor) |
| Architecture A4 | NIT | "saved" now reads digested and checkpointed, handed to save v0 | fixed (delta1_architecture) |
| Architecture A5 | NIT | O226 (author's reading) lists every copy of the destination for the step's brief to edit | fixed (delta1_architecture) |
| Determinism 2 | NIT | O226 (author's reading) names the `sim_core.md` §9 amendment, the scheme beside `raw-2` and the `raw-1` fixtures | fixed (delta1_determinism) |
| Wire N1 | NIT | The roadmap row's brief column: "brief to write; it settles what the total is made of (Physics B4)" | fixed (delta1_wire_integrity) |

**Also in the fold:** the mass gate's three test functions became one, `test_destroying_keeps_the_mass_on_the_books`,
over cause (whole, partial, fire) × spacing, because a gap has one named red gate; its gap record names it. The mass gap
was cut to its 400-word budget. O226 is edited in the branch before it merges: `lint_records --base HEAD` refuses that
until the fold is committed, and against `origin/main` it is a new record.

**Guard proofs on the fold** (planted in the worktree, restored, `PYTHONDONTWRITEBYTECODE=1`): exact per-cell mass and
heat bookings give strict XPASS on all 10 cases of the merged gates (6 mass, 4 heat); the region-mean heat booking
leaves the 2 partial heat cases red and passes the 2 whole ones.
