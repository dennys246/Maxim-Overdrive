# id-claim: delta round 2 (Executor, Architecture, Wire integrity, Concurrency and lanes)

Diff reviewed: `git diff 6206e38..1695bc3`. Tree read at 1695bc3. Experiments ran in an export (`git archive 1695bc3`)
under `<scratchpad>/delta2-review/export`, with `<worktree>/.venv/bin/python -m pytest -p no:cacheprovider` and
`PYTHONDONTWRITEBYTECODE=1`. Nothing was edited, staged or checked out in the worktree. Baseline:
`tests/test_records_claims.py`, 45 passed.

**Summary.** No BLOCKER. 2 SHOULD-FIX (one is in code that predates the diff, outside its scope), 2 NIT. Delta 1
statuses: SF-1 fixed, NIT-1 fixed, NIT-2 fixed, NIT-3 **open** (the header and `--fetch` are fixed, but the
`rev-parse` in `_dispatch` that delta 1 named still runs with the caller's environment, and its impact is worse than
delta 1 estimated: see SF-A). The coordinator's dating request: fixed as built, and the staleness policy is deferred
to the owner. All four guard proofs I spot-checked turn red exactly as the fold says. The tool stayed read-only on the
real repository, and its output was byte-identical across hash seeds and time zones.

## Delta 1 status table (reviewer's)

| Finding | Status | Evidence (from the tree) |
|---|---|---|
| SF-1: the main checkout and a local `main` shared `origin/main`'s lane | fixed | `main_claims` uses `Holder(MAIN, MAIN, MAIN)`. `beyond_main` and `_colliding` compare against `MAIN`. Tests `test_the_main_checkout_and_a_local_main_ahead_are_held_beyond_origin_main` and `test_the_main_checkout_reusing_an_id_of_origin_main_is_a_collision` cover both scenarios from delta 1. M1 below: 12 red. |
| NIT-1: a roadmap item main deleted was handed out again | fixed (for `next-id`) | `_removed_rows` unions every `-` row from `log -p -U0` of the roadmap into main's claims. `roadmap_items` is line-based, so feeding it concatenated removed lines is sound. M2: 1 red. On the real repository, 48 removed-row ids, all still at the tip (82), so output is unchanged today. The fold has a side effect, NIT-B. |
| NIT-2: `next-id` exited 0 on a collision | fixed | The `return 0` is gone. The id still goes to stdout. `test_next_id_prints_the_id_and_exits_1_when_its_counter_has_a_collision`. M3: 1 red. |
| NIT-3: the header and `--fetch` used the caller's `GIT_DIR` | **open** | `claimed` now starts with `git = reading(git)`, which covers the header and the fetch (M4: 1 red). Delta 1 also named `_dispatch`'s `rev-parse --show-toplevel`, which is unchanged and still runs with the caller's environment. The fold's claim "every git call ... reads the repository the scan reads" is not true of the call that picks the root. See SF-A. |
| Coordinator: date each holder, drop nothing for age | fixed; the staleness threshold is deferred | Commits are dated by `%(committerdate:short)` / `%cs`, uncommitted work by the newest file's mtime in UTC (`_newest`). No claim is filtered by date. `test_each_holder_beyond_main_is_dated_and_none_is_dropped_for_its_age` pins the mtime with `os.utime`, so it doesn't depend on the clock. The threshold is deferred with reason: it is a policy against today's date, so it's the owner's call. Trigger: the owner's answer on the PR. |

## Guard proofs spot-checked (mutating the export, restored and checked with `cmp`)

| Mutation | Fold's count | Red in my run |
|---|---|---|
| M1: `main_claims` holder lane back to `"main"` | 12 | 12 (the same 12, including both SF-1 tests and the dates test) |
| M2: `\| _removed_rows(git)` deleted | 1 | 1: `test_a_roadmap_item_main_deleted_is_not_handed_out_again` |
| M3: `return 0` restored after `next-id` prints | 1 | 1: `test_next_id_prints_the_id_and_exits_1_...` |
| M4: `git = reading(git)` removed from `claimed` | 1 | 1: `test_the_header_reads_the_repository_the_scan_reads` |

I did not plant "date lines not printed".

## New findings

### SF-A SHOULD-FIX: `records_cli.py::_dispatch`: with `GIT_DIR` set, the root comes from the caller's environment, and from a subdirectory the scan silently loses every committed record

This is delta 1's NIT-3 residue. `_dispatch` runs `Git(cwd, env).run("rev-parse", "--show-toplevel")` with the
caller's `GIT_DIR`. With `GIT_DIR` set and no `GIT_WORK_TREE`, git reports the **cwd** as the top level. `claimed`
then builds `reading(Git(<subdir>, ...))`, so every `ls-tree`, `log -- <ROOTS>` and `names_at` runs from the
subdirectory. Those pathspecs are relative to cwd, so they match nothing.

Probe (export, fixture `repo`): `cli.main(["claimed"], cwd=repo/"docs", env=isolated_env(GIT_DIR=repo/.git))` exits 0.
Its output differs from the same command run at the root. The whole `O` counter is gone (O1, O2, O3, O4), and main's
lesson 1 and B1 are missing. `lesson` and `B` still print a "next free" value only because a worktree's uncommitted
claims are read at each worktree's own root. **Failure scenario:** a hook or wrapper that exports `GIT_DIR` and runs
`next-id lesson` from `docs/` gets the number after the highest uncommitted one, which can be an id main already
holds. Exit 0, no warning. A second probe, with `GIT_DIR` pointing at a bare repository, refuses loudly: "this
operation must be run in a work tree", exit 1. The refusal is correct, but it is the stray repository's error.

Its reach is narrow (it needs `GIT_DIR` in the environment), but the failure is silent and the fix is one line.
**Fix (verified):** for `claimed` and `next-id`, resolve the root with
`reading(Git(cwd, env)).run("rev-parse", "--show-toplevel")`. `index` and `renumber` keep the caller's environment. I
ran it in the export: the 45 existing tests pass, the subdirectory probe's output equals the root run's, and the bare
probe scans the cwd repository. It should ship with the subdirectory probe as its test.

### SF-B SHOULD-FIX (predates this diff, outside its scope): `records_claims.py::_colliding`: a roadmap id is never a collision, so `claimed` cannot exit 1 for any `OD-` counter

Every roadmap claim has `record == "roadmap"` (`_row_claims`). `_colliding` requires `a.record != b.record` between two
lanes, and it drops any claim whose record equals one of main's. So two lanes can never collide on an OD id. Probe:
branches `ra` and `rb` each commit a different row `OD-C9`. `claimed OD-C` exits 0, with no COLLISION line, only
`held beyond origin/main: OD-C9: roadmap (ra, rb)`. This contradicts the module docstring ("Two lanes holding one id is
a collision") and the exit-code contract that round 1's A-S4 fold added. Round 1's architecture report foresaw it ("a
real collision for OD ids ... still needs a key"), and the round 1 fold recorded "held by id alone" without saying that
OD collisions are now undetectable. The cost is bounded: `next-id` takes the maximum, so it never hands out a held OD
id, and `lint_ids.check_roadmap_ids` catches the duplicate row once both branches merge. **Fix (unverified, author's
or owner's call):** either key roadmap claims so that two independent additions differ (a stacked branch carries the
same row, so lane difference alone would make false collisions), or state in the docstring and help that OD
collisions are left to `check_roadmap_ids` at merge.

### NIT-A: `records_claims.py::_worktree_claims` (the new detached-HEAD date) and `records_cli.py::_claim_header`: `log.showSignature=true` puts gpg output in the parsed stdout

Both read a date with `git log -1 --format=%cs`. With `log.showSignature=true` in the user's or the repository's
config, git prints the gpg verification lines to stdout first. On the real repository,
`git -c log.showSignature=true log -1 --format=%cs a961fda` returns
`"gpg: Signature made ...\ngpg: ... \ngpg: Can't check signature: No public key\n2026-12-17\n"`. The repository's
commits are signed, so a contributor who turns that setting on gets multi-line "last changed" lines and a corrupted
header. It is not set on this machine. The same config also feeds gpg lines into `main_claims`' `ever` (that code
predates the diff; I did not check that `id_of_file` rejects every gpg line). `_removed_rows` is safe, since no gpg
line starts with `-`. **Fix (verified at the git level only):** add `--no-show-signature` to each `log` that is
parsed. With that flag, the same command prints the single line `2026-12-17`.

### NIT-B: `records_claims.py::main_claims` / `Holdings.beyond_main`: a branch that reuses a roadmap id main deleted is now invisible

The fold puts removed rows into main's claims, so `beyond_main` filters out that id, and SF-B means it never
collides. Probe: main adds and then drops `OD-C9`, and branch `ra`, forked from the new tip, adds a new `OD-C9` row.
`claimed OD-C` names OD-C9 nowhere. Before the fold, the same branch showed as "held beyond origin/main: OD-C9". After
merge, `check_roadmap_ids` sees one row and passes, so older citations of OD-C9 silently point at a different item,
which is the outcome NIT-1 set out to prevent. `next-id` is correct. This is latent: no OD row has ever been deleted on
main. Trigger if left: the first deleted OD row. Fixing SF-B covers it.

## Read-only and determinism

**Read-only.** The new git reads are `log -p -U0 --no-color --no-ext-diff --format= origin/main -- docs/roadmap.md`,
`log -1 --format=%cs <sha>`, and `for-each-ref` with one more field. All of them read, and all run under `reading`
(`GIT_OPTIONAL_LOCKS=0`, locating variables dropped). The fetch now runs under `reading` too. The new disk read is
`Path.is_file()` and `stat().st_mtime` in `_newest`, which never opens a file for writing and doesn't change an atime.
`.gitattributes` defines no diff driver for the roadmap, and `--no-ext-diff` blocks `diff.external`, so the patch text
is git's own. On the real repository I snapshotted name, mtime, ctime and change time of the 80 `index`, `HEAD`,
`ORIG_HEAD`, `FETCH_HEAD`, `packed-refs` and `*.lock` files under the common `.git` to depth 3, and ran `claimed`
three times from the id-claim worktree with the export's scripts. The snapshot was unchanged.

**Determinism.** The three runs were byte-identical: the default run, one with `PYTHONHASHSEED=7` and one with
`TZ=Pacific/Kiritimati` (UTC+14). Each exited 1, with 17 COLLISION lines, all counter D, from `.worktrees/rulings-draft`.
Dates come from git and the disk: `committerdate:short` and `%cs` use the commit's own offset, not `TZ`, and mtimes
are converted with an explicit `UTC`. Nothing reads the clock. `render_dates` sorts holder names. One detail: a
commit is dated in its committer's offset and a file in UTC, so two events at the same instant can show different
days. That is consistent and deterministic, but the docstring could say it. Output on this machine:
`next free O199, lesson number 77, B73, OD-C21, OD-I15`, matching the fold. A run takes 2.0 s.

## Not checked

I did not run `scripts/prepush.sh` or mypy. `ruff check` and `ruff format --check` on the four touched files pass, and
no line in the two scripts exceeds 120 characters. I did not plant the fold's "date lines not printed" mutation.
