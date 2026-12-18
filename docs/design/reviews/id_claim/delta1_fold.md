# id-claim delta 1: the fold

The delta reviewer's report is `delta1_report.md` (one reader, all four lenses, on `567cc1c..6206e38`). It set
every round 1 row's status: 9 fixed and 7 deferred, none open or rejected. This file folds its four new findings and
one request from the coordinator. **Every status below is the author's** and waits for the next reader.

| Finding | Status (author's) | What changed |
|---|---|---|
| SF-1: the main checkout and a local `main` shared `origin/main`'s lane | fixed | `main_claims` holds as `Holder(MAIN, MAIN, MAIN)`, and `beyond_main` and `_colliding` compare lanes with `MAIN`. A local `main` and the main checkout are now a branch's lane like any other. |
| NIT-1: a roadmap item main deleted was handed out again | fixed | `_removed_rows` reads every row main's history removed (one `log -p -U0` of the roadmap), and `main_claims` holds them. A row that a merge's resolution alone removed is not seen; the docstring says so. |
| NIT-2: `next-id` exited 0 with a collision in its counter | fixed | It still prints the id, and exits 1 like `claimed`. |
| NIT-3: the header and `--fetch` used the caller's `GIT_DIR` | fixed | `claimed` takes `reading(git)` first, so every git call reads the repository the scan reads. |
| Coordinator: a stale worktree's drafts count as claims | fixed in part | Each holder beyond `origin/main` is dated: a commit by its committer date, and uncommitted work by its newest file's time (UTC). The dates come from git and the disk, never the clock, so the output stays a function of the repository. Nothing is dropped for its age: an age that counts as stale is a threshold against today's date, which is a policy for the owner (the PR asks). |

## Guard proofs

Each plant was run against `tests/test_records_claims.py` (45 tests), then restored and checked with `cmp`.

| Plant | Red |
|---|---|
| `main_claims`' lane back to `"main"` | 12 |
| `_removed_rows` not read | 1 |
| `next-id` returns 0 | 1 |
| `claimed` without `reading` | 1 |
| date lines not printed | 1 |

## On this machine

`claimed` exits 1, and the 17 collisions are all counter D in `.worktrees/rulings-draft`. That worktree is now listed
as "last changed 2026-11-28". The coordinator confirmed it is stale and put its removal in the owner's queue. Next
free: O199, lesson number 77, B73, OD-C21, OD-I15, unchanged by the fold. A run takes about 2 s.
