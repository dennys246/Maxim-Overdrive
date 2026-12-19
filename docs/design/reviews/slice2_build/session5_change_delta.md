# Slice 2, session 5's change: delta review

Lenses: Executor; Architecture and Wire integrity (one reader); Physics and resolution. Three reviewers read the diff
`1ff5eae..bf1af7f` on an export of `bf1af7f` without the sealed set, 2026-12-18. Their reports, condensed; their
numbers are as they gave them.

**Verdict: one BLOCKER, two SHOULD-FIXes, seven NITs.**

What the reviewers ran:
- Planted puddles (the old spot, beside the far crate, between the pallet and the end, the south-east corner): the new
  test goes red at each, and the walk test at the last two; with the old spot planted, the committed replay goes red.
  The rebuilt fixture differed in its end digest only.
- The worst flux at 13 × 13 and at 121 × 121 samples: 3,608 W/m² at the corner (10.4, 2.4) at both; 19,214 W/m² at the
  old spot; 4,279 W/m² with every line of sight open. The peak envelope is a true bound on `Fuel.power_w`; a real
  all-fires run peaked at 3.04 kW/m² there.
- `heat_debt.step` from 89.0 °C with 3% coolant: 10.5 s to the trip, 52.8 s to the warning, 74.74 °C at 38.8 s, 45.0
  °C settled; 103.25 °C at 7.5 kW/m². The walk traced tick by tick: no collisions, it ends at rest at (10.80, 2.95).
- `replay` on the committed playtest logs at both commits: sessions 2 to 4 match at `1ff5eae`, none at `bf1af7f`.
- The puddle's air through 120 s of five fires at peak: 20.000 °C.

| # | Finding | Status |
|---|---|---|
| B1 | `__init__.py::RULES_VERSION`/`LOG_VERSION` not bumped though old logs now replay differently: session 4's log reads "does NOT match", and logs 4 and 5 would share one header | fixed (author's status): rules 7, log 7; the log-6 fixture kept in `OLD_FIXTURES` |
| S1 | "no floor inside the walls passes the stronger bar" (session5.md, alley.py) is false: the puddle's north-east corner reads 1.43 kW/m², and Overdrive held there settles near 80 °C (two lenses) | fixed (author's status): both reworded with the numbers and the temperature each bar is taken at |
| S2 | the test's bound holds for today's geometry only: the pallet and the stall shade the crate and the dumpster, and strikes can break them | fixed (author's status): the test opens every line of sight (4.28 kW/m², a 5% margin) |
| N1 | `docs/plans/slice2.md` §3.1: "The puddle stays where it is." | fixed (author's status): points to `playtests.md` |
| N2 | `alley.py` restates the measured numbers the test owns | fixed (author's status): cites the test only |
| N3 | session5.md's 103.2 °C holds at the session's 7.5 kW/m², not the old spot's envelope; "6 to 8 m" only from the dumpster and the stall | fixed (author's status) |
| N4 | `test_slice2_sim_room.py::SOUTH_OF_IT`'s "off the puddle" is stale | fixed (author's status) |
| N5 | session5.md's 74.8 °C is 74.7 at the stated start; the walk ends at (10.80, 2.95), not (10.9, 2.9) | fixed (author's status) |
| N6 | session5.md's "behind the far crate": it is the puddle's nearest fuel, 70% of its flux | fixed (author's status) |
| N7 | the bar leaves convection out, safe only while the air reads under the boiling point; nothing pins that (the air reads 20 °C beside fires, a carried finding) | left (author's status): the verdict carries the air finding |
| — | a stray fragment in session5.md | rejected (author's status): the line is the wrapped end of the bullet above |
| — | the client's "standing water" hint may be off-screen from the fires (not run) | noted in session5.md's trade |

## Delta 2

One reviewer (Executor, Wire integrity, Physics) read the fold `5f8ac92..a1e078a` on an export of `a1e078a` without
the sealed set: the slice suite at every tier, 658 passed, 1 xfailed. Statuses set by that reviewer, from the tree:
B1, S1, S2 and N1 to N6 fixed; N7 deferred, its trigger the verdict; the stray fragment rejected (agreed). Evidence:
the log-6 fixture is byte-identical to `1ff5eae`'s and `replay` refuses session 4's log by name; a puddle planted
at (10.4, 2.0, 11.6, 3.2) is red with the open-sight line and green without it.

| # | Finding | Status |
|---|---|---|
| D1 | session5.md's "coolest floor" dropped "inside the walls": the mouth's pavement reads 1.09 kW/m² | fixed (author's status) |
| D2 | session5.md quotes the shaded 19.2 kW/m²; the committed test fails the old spot at 19.8 | fixed (author's status) |
| D3 | the plan's sentence contradicts itself and names an ambiguous `playtests.md` | fixed (author's status) |

The D fixes are wording only, not read by a reviewer.
