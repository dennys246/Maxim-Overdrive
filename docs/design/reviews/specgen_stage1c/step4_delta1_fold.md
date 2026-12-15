# Stage 1c step 4, delta 1: fold

One reader (Executor with Trust boundary, Architecture with Wire integrity, Determinism and replay) reviewed round
1's fold on a working-tree export (`step4_delta1.md`). It found 0 BLOCKER, 1 SHOULD-FIX and 4 NIT.

**A correction comes first.** Round 1's fold table said `m2_drop_c` was unreachable: that no reply passing M1 could
raise `c_floating` with B3. That was false. `plan_rest` holds a part up by any one of its primitives, so a part's
second primitive can hang in the air and the object still passes M1. The tree already had that case in
`test_specgen1c_view.py::test_a_floating_primitive_inside_a_grounded_part_is_shown`. I didn't look for it before
claiming the opposite. The table's mutant count was also off by one: 44 red and 6 survivors, not 43 and 7. Both are
corrected in `step4_round1_fold.md`.

Each "red" below was run in the author's mutation export with `PYTHONDONTWRITEBYTECODE=1`, the file restored and
compared afterwards. The proposed statuses are **the author's**; no further round is planned, so the owner or a later
reader sets the reviewer column.

| Id | Finding | What was done | Author's proposal |
|---|---|---|---|
| SF-1 | Dropping `c_floating` kept a revision that trades a step 5 overlap for a hanging leg; the flag pin reached only `b_one_material` | `test_a_revision_that_trades_an_overlap_for_a_floating_leg_is_not_kept` (the reader's verified test); FLOATING added to the property test's menu; the flag-by-flag pin now runs SINGLE, GOOD, steel legs, FLOATING, BROKEN and a seat alone (fails M1 with a spec), asserts every flag is reached, and that none is raised without M1. Red: `m2_drop_c`, `m2_any`, `m2_drop_b`, and `m2_m1gate` (which the first version of the new pin let survive, since it had dropped the old seat-alone case) | fixed |
| NIT-a | Mutant count | Corrected in round 1's table: 44 red and 6 survivors before this fold; 45 red and 5 equivalent after | fixed |
| NIT-b | The spawn entry's comment omitted `PYTHONDONTWRITEBYTECODE` | The comment names it | fixed |
| NIT-c | The property test took its start from the last attempt, not the scored one | It takes stage 1b's choice (`loop.scored`) over the sample's geometry calls | fixed |
| NIT-d | The plan is at 2,500 words, so SF1, SF5 or SF2's caller can't fold without cuts | Unchanged: all three wait for the owner's rulings, and each ruling's text will bring its own cut | open (owner) |
