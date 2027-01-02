# Step P judge, delta 3: the fold

Delta 3 read the delta-2 fold (beeb2a89) with one reader, Executor, glancing at Trust boundary, Wire integrity and
Architecture for the small diff. Its report sits beside this one. It set delta 2's new findings from the tree: Exec N1
(the open half), Exec NIT 1 with Wire D2-1, Exec NIT 2 and the Arch NIT on the `:root {` anchor all fixed. None open.

Its one new finding, and what this fold did. The status is **the author's claim**; the next reader sets it.

| Finding | Lens | What the fold did | Author's claim |
|---|---|---|---|
| The report-line check reads the loop's leftover `name, t`, so it pins pack 5 only by `RUNS`'s order, and pack 4's line isn't pinned as text | Exec NIT (delta 3) | the loop keeps each run's report by name; the test asserts both lines O293 cites, "of 88 attempts: parts_overlap 174 (in 31 attempts)" and "of 94 attempts: parts_overlap 239 (in 41 attempts)" | fixed |

Guard proven by deleting what it guards, restored after (checked with `cmp`): the report printing fault instances,
`(in {v} attempts)`, fails the evidence test on pack 4's line by name.

**The owner's ruling** (relayed by the coordinator, 2026-12-29; recorded by the author): "agreed, run delta 4 then
apply the stop rule". Delta 4 is one Executor reader on this fold. From delta 4 on, a finding blocks only if it is a
false claim, a broken gate or a shipped-behaviour defect; anything else, NITs included, its reviewer defers to a named
trigger in the fold table instead of folding it. If delta 4 finds nothing blocking, the rounds on this branch close.
