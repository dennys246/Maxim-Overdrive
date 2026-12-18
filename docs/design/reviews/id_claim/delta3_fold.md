# id-claim, delta 3's fold

Delta 3 read O200's implementation (`2481fb8..e44c919` on `phase1/id-claim`, cherry-picked unchanged onto
`phase1/id-claim-o200` as 0f8310f and 23bf7c5, because #167 merged at 8dc32c8 without them). It is a new round on new
code (the owner's rulings), not a fourth round on #167's fold. Every status below is the **author's**; no further
round is planned, so the owner's review of the PR reads them against the tree.

| Finding | Fold | Status (author's) |
|---|---|---|
| SF1, §5 "A family" cites CLAUDE.md, which now points back | "A family is what `lint_ids` checks" | fixed |
| SF2, O200 Q1 says CLAUDE.md's rule "says it" | Q1 names `records_layout.md` §5 as the owner, CLAUDE.md as its pointer, the placement marked the author's at the coordinator's direction | fixed |
| SF3, 15 briefs under `docs/plans/next_steps/` restate O177's weaker procedure | the coordinator decided (a) under O200: the 13 briefs no branch in flight holds are cut to "mint it as `records_layout.md` §5 says (O200)", each 29 words shorter; `6_1_solid.md` and `validity_floor_build.md` followed once #169 merged (1d776db): the first 29 words shorter, the second 7 | fixed for all 15 (author's status, set on the coordinator's call; the last 2 after #169's merge) |
| N1, `CLAUDE.md:435` is 121 characters | rewrapped | fixed |
| N2, CLAUDE.md's pointer names §5 only; "never a hand edit" is §6's | the pointer names §6 for the indexes | fixed |
| N3, "a green check doesn't prove a listed citation moved" left no design | §5's Resolution says it | fixed |
| N4, dropped "(a stacked branch, say)" | restored | fixed |
| N5, stale read-only and `--fetch` wording in this branch's files | the README's assumption marked superseded by O200; the test section header and `records_claims`' docstring name the fetch as the one write | fixed |
| N6, a ref-lock failure suggests `--no-fetch`; rules.md's "Write them last" | the message says to rerun, and what `--no-fetch` misses; rules.md: "each id minted as its record is written" | fixed |

`records_layout.md` stays at 3931 words, main's count.
