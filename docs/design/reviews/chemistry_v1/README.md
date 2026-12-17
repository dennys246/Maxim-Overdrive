# Chemistry v1's review

The step's brief is `docs/plans/next_steps/chemistry_v1.md`. The diff reviewed is `phase1/chemistry-v1` against
`origin/main` (3d1f59f), frozen at 6d2edec after `scripts/prepush.sh` passed there on the Mac mini.

## Lenses

Executor, Architecture and Wire integrity (always), Trust boundary (every loader is a gate), Physics and resolution
(the closure, the cutoff bounds and the node rule) and Determinism and replay (the intent-log header and the replay
golden changed). Each read independently and was not given the author's reasons; their reports are kept here verbatim,
one file per lens and round.

## The stop rule (written before round 1)

- A BLOCKER or SHOULD-FIX is folded, or answered in writing, or goes to the owner where it changes contract.
- A fold that changes code gets one delta round on the fold's diff, from the lenses whose findings were folded and
  Wire integrity. A BLOCKER the delta round finds goes to the owner, not to another round.
- A NIT is the author's call, recorded here with its reviewer's trigger.
- Reviewers, not the author, set each finding's status (O25).

## Round 1

| Lens | BLOCKER | SHOULD-FIX | NIT |
|---|---|---|---|
| Executor | 0 | 4 | 2 |
| Architecture | 0 | 2 | 4 |
| Wire integrity | 0 | 0 | 5 |
| Trust boundary | 1 | 5 | 1 |
| Physics and resolution | 0 | 5 | 5 |
| Determinism and replay | 0 | 0 | 2 |

The owner ruled four findings on 2026-12-17 (O188): P1 is fixed in v1, P3's bound is per residue, A2's two bounds are
confirmed, and T2's remaining load time is a known gap until step 8.
