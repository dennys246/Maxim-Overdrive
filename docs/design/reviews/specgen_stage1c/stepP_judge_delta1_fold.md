# Step P judge, delta 1: the fold

Delta 1 read the round-1 fold (7a1876e4) and the merge of main (44954db1) with three readers: Executor (with Trust
boundary's findings), Wire integrity, and Architecture with Client and rendering. Their reports sit beside this one.
They set round 1's statuses from the tree: every finding fixed, except Arch N3, Arch N4 and Trust N2, deferred with
their triggers, and Arch N5 and Trust N5(c), rejected with their reasons accepted. None is open. The merge's index is
exactly what `scripts/records.py index` writes (Wire, regenerated on a copy).

Their new findings, and what this fold did. Each status is **the author's claim**; the next delta round sets it.

| Finding | Lens | What the fold did | Author's claim |
|---|---|---|---|
| Nothing guards where `chains.attempt` sets `stop`; O293's chains numbers are unpinned | Exec S1, Wire N1 | the evidence test runs `chains.tally` on both committed panel runs and pins the overlap's faults, checked retries, clears, unchecked retries, the attempts with it and all attempts: (174, 15, 2, 9, 31, 88) and (239, 26, 8, 9, 41, 94) | fixed |
| A pick of the side with no object decoded as a forfeit win for it | Wire N2, Exec N1 | `decode` says "<pipeline> picked, though it made no object", never a win; a test picks the empty side | fixed |
| O293 cites `chains.py` for attempts, which it printed as fault instances | Wire N3 | `chains` counts and reports the attempts with each fault (`Tally.attempts_with`, `Tally.attempts`) | fixed |
| A fixture gives `over_budget` step 5 | Exec N2, Wire N4 | step 4, as the runs record it | fixed |
| The CSS tail and the strip's join copied by hand; `removesuffix` could fail quietly | Arch NIT 1 | `panelpage.CSS_LAST`, `CSS_TAIL` and `STRIP_MAIN`; the judging page builds from them, so every anchor keeps one owner and a missing one still fails loudly | fixed |
| `chmod(0)` doesn't make a file unreadable as root (or on Windows) | Arch NIT 2 | the test feeds bytes that aren't UTF-8, unreadable to every user on every OS | fixed |

Guards proven by deleting what they guard, each restored after:
- `stop = ALL_RAN` in `chains.attempt`: the evidence test failed;
- no empty-side branch in `decode`: the judge test failed.
