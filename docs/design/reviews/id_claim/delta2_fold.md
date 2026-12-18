# id-claim delta 2: the fold

The delta 2 reader's report is `delta2_report.md` (one reader, all four lenses, on `6206e38..1695bc3`). It set the
delta 1 rows: SF-1, NIT-1 and NIT-2 fixed; the dating request fixed as built, its staleness threshold deferred to the
owner; **NIT-3 open**. Delta 1's fold had claimed NIT-3 fixed. That was wrong: the root lookup in `_dispatch` still ran
with the caller's `GIT_DIR` (SF-A below). **Every status below is the author's.**

| Finding | Status (author's) | What changed |
|---|---|---|
| NIT-3 and SF-A: the root lookup under the caller's `GIT_DIR` emptied the scan from a subdirectory | fixed | For `claimed` and `next-id`, `_dispatch` finds the root through `reading`, which drops `GIT_DIR`. The other commands keep their behaviour: they predate this branch. |
| SF-B: no `OD-` id can collide | deferred (author's; the owner may overrule) | A roadmap row's text is edited in place (OD-I1 gained "Moot at v1.3.5"), so only its id names it. Keying on the text brings back the false collisions of a branch's edit. Telling an addition from an edit needs each lane's merge base with main, one more read per branch: the design the records dropped. Meanwhile `next_id` stays past every id, and two branches adding a row meet in one file, where `check_roadmap_ids` refuses the second. The module docstring states the limit, and a test pins it. Trigger: an `OD-` id that collides on main despite this, or the owner's ruling on the PR. |
| NIT-B: a branch reusing a roadmap id main deleted shows nowhere | deferred with SF-B | Same cause and trigger. Latent: main has never deleted an `OD-` row. |
| NIT-A: `log.showSignature` adds gpg lines to parsed `log` output | fixed | Every parsed `log` passes `--no-show-signature`. The test scans the two modules' `log` calls; a behavioural test would need a signing key in the test. |

## Guard proofs

Each plant was run against `tests/test_records_claims.py` (48 tests), then restored and checked with `cmp`.

| Plant | Red |
|---|---|
| `_dispatch` finds the root under the caller's environment | 1 |
| one `log` without `--no-show-signature` | 1 |

The rounds stop here: one round and two deltas, as the brief set. Anything further goes to the PR for the owner.

The report is verbatim but for one mention of the next-free lesson number, which now reads "lesson number 77", for
the lesson-citation lint (as in round 1).
