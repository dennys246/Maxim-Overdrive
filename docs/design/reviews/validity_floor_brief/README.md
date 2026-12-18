# The validity floor build brief's review

The brief is `docs/plans/next_steps/validity_floor_build.md` at `859ef99`. The owner asked for it before #164 merges
(relayed by the coordinating session, verbatim: "yes, review the brief before merging 164"): one round with Executor
and Wire integrity, one delta on the fold, then stop. Reports are kept verbatim.

## Round 1

| Lens | BLOCKER | SHOULD-FIX | NIT |
|---|---|---|---|
| Executor | 1 | 3 | 4 |
| Wire integrity | 1 | 4 | 4 |

Both BLOCKERs are one finding (E1, W1): the exit test's `! grep` cannot fail under `set -e`, so a build that only
bumps the version passes it.

**The fold** (the author's account): every round-1 finding, in `1fde825` on `phase1/exact-catchup`. That branch had
merged as #164 (`7cdde39`) before the round began, so the review and its fold moved to `phase1/floor-brief-fix`, a fresh
branch from main (Wire's delta D1).

## Delta round (fold `ff654e3..1fde825`)

| Lens | BLOCKER | SHOULD-FIX | NIT |
|---|---|---|---|
| Executor | 0 | 2 | 3 |
| Wire integrity | 1 | 0 | 4 |

All round-1 findings fixed (the reviewers' statuses). Wire's BLOCKER was the delivery (#164 merged first); this branch
answers it. Folded: `validity_floor.md` back under main's count (D-E1, N1); the frozen golden directories derived from
`INTENT_LOG.version` in the exit test, shown to fail on an edited v0 golden in a scratch copy (D-E2, N3); the v1 reason
avoiding the old key (D-E3); `RETIRED` beside `BUILT` (D-E4, N4); the frozen v1 fixture's comment (D-E5); the Load row
in reach (N2). The rounds stop here.
