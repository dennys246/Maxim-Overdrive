# The planning sweep: round 1's fold

Round 1 read 041cdce: `round1_architecture.md` (1 BLOCKER, 7 SHOULD-FIX, 5 NIT), `round1_executor.md` (0, 4, 6) and
`round1_wire_integrity.md` (0, 3, 4). Findings that name one defect are folded as one. Every status below is the
**author's**, pending the delta reviewer, who sets each from the tree (O25).

| Finding | Defect | Fold | Status (author's) |
|---|---|---|---|
| A-B1, E-S1 | `radiant_emitters`' sorted-sum test deleted from Step 5a, homed nowhere | checklist "The SEM stimulus laws" gains it, citing `sem_stimuli.md` §7.1; row 155 names the home | fixed |
| A-S1, E-S2 | BF3's agent-line half (the port) lost | "The agent line's PR" gains it; step 7's line names the host recorder's half only; row 240 names both homes | fixed |
| A-S2 | 3b.b2's remainder (stage-1 parsing onto the schema at step 7) dropped | step 7 gains it; row 3b.b2 says so | fixed |
| A-S3, W-S2, E-N1 | the gap's bounds refusal cites `fire_solid.md` §5.2 (recipe ranges) | `closes_at` and body cite §1.3, as `outside_extent` (§5.3) | fixed |
| A-S4, E-N5 | `generation_harness.md` §2: "only an `imagine` record writes the world" is too broad and drops "specs"; no scene build calls `judge` | first rule reads "Specs enter the world only as `imagine` records"; the second says no scene build calls `judge` yet; README open item | fixed |
| A-S5 | `boundaries.md`'s status line says "built" | "partly built"; README row follows | fixed |
| A-S6, W-S3 | five code files cite the deleted "checklist step 3b" | README open item (code is outside a documents-only step) | deferred: each file's next edit |
| A-S7, W-N3 | `chemistry.yaml`'s engine/Apache row has no ruling | row kept; README puts the classification to the owner | deferred: the owner's ruling on the PR |
| E-S3 | `fire_model.md` §9.2: "`imagination.judge` creates fuel objects", though `judge` writes nothing | "`imagine` creates fuel objects for sub-cell geometry; `judge` stops refusing objects …" | fixed |
| E-S4, W-S1 | `spec.place` in `world_model.md` §8 and a known gap, missed by the exit grep | README open item (both files outside the list) | deferred: each file's next edit |
| A-N1, E-N4 | rows 114 and 176 say "UNSURE" | both "kept in Step 5a", 176 with its reason | fixed |
| A-N2 | Step 9's `body_key` clause cites `npcs_and_sem.md` §3.4, which doesn't state it; 5b's `join` reads it first | not folded | deferred: 5b's code or step 9, whichever reads `body_key` first (reviewer's trigger) |
| A-N3 | Step 5a lost its "says how its test fails" rule; `set_material` has no trigger | not folded | deferred: the section's next edit (reviewer's trigger) |
| A-N4 | row 261 says the sub-question has no home | "its open sub-question kept in Step 5a" | fixed |
| A-N5 | two different "v0" SpecIds side by side | not folded | deferred: stage 1c's docstring fix (README) |
| E-N2 | row 199 says `Applier(` is only in `simulation.py` | "on the shipped path …; two tests build one directly" | fixed |
| E-N3 | row 162 says "already listed" | "kept in Step 5a" | fixed |
| E-N6 | a double blank line before "## Step 5b" | none found at 041cdce (no three newlines in a row) | rejected: not in the tree |
| W-N1 | Step 5a's `reviews/sem_stimuli/fold.md` doesn't resolve from `docs/plans/`, and the statuses span four tables | "the fold tables in `../design/reviews/sem_stimuli/`" | fixed |
| W-N4 | the records say they were checked at 9815992; HEAD merges b9028a9 | `checklist_sweep.md` says round 1 rechecked at 041cdce | fixed |
