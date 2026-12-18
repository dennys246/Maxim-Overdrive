# id-claim: delta round 1 (Executor, Architecture, Wire integrity, Concurrency and lanes)

Diff reviewed: `git diff 567cc1c..6206e38`. Tree read at 6206e38. Experiments ran in an export
(`git archive 6206e38`) under `<scratchpad>/delta-review/export`, with the worktree's interpreter and
`PYTHONDONTWRITEBYTECODE=1`. Nothing was edited in the worktree. Baseline: `tests/test_records_claims.py`, 38 passed.

**Summary.** No BLOCKER. 1 SHOULD-FIX, 3 NITs. Of the 16 round 1 rows: 9 fixed, 7 deferred (four of them partly
fixed, with only the remaining part deferred), 0 rejected, 0 open. All four guard proofs I spot-checked turn red
exactly as the fold says. The read-only claim held on the real repository. Output was byte-identical across two
runs and across a run with a different hash seed.

## Round 1 status table

| Finding | Status | Evidence (from the tree, not the fold's claim) |
|---|---|---|
| Arch S1, Conc SF3: nothing enforces it, race unstated, "whole check" overstates | fixed | The module docstring has a "What it can't do" paragraph. `_claim_header` prints "nothing reserves an id: write the record right after, and renumber what still collides (§5)" on every run, and `test_the_report_names_mains_tip_and_what_it_cannot_see` asserts it. `grep "whole check"` finds nothing in scripts/, records_layout or the README. |
| Arch S2: §5 Allocation stale; rule in four places | deferred (the §5 part is fixed) | §5 now points to O177 and names `next-id`, and it is shorter than before, so the no-growth rule holds. `docs/plans/next_steps/rules.md:53-54` still restates O177 with `ls-tree`. That is the operative rule, and changing it is the owner's call. Trigger: the owner's ruling on making `next-id` the rule. |
| Arch S3, Exec SF, Wire SF1: false collisions; row grammar parsed outside lint_ids | fixed | Roadmap ids come from `lint_ids.roadmap_items` only, and no cell is parsed (`row_ids`). `main_claims` unions the tip with `log --no-renames --diff-filter=A`. `_colliding` needs different records in different lanes. On the real repository I count 17 COLLISION lines, all from `.worktrees/rulings-draft` (D1–D15, PH2-S2, S4), each a draft name main never held. Mutation M4 below proves the history guard. |
| Arch S4: exit 0 on collision; next-id not capturable | fixed | `claimed` returns 1 when any named counter has a collision. `next-id` prints only `held[0].next_id()` to stdout. M2 below. Related new NIT-2. |
| Conc SF1, Wire SF2: detached HEAD commit held by no one | fixed | `_worktree_claims` reads a detached HEAD that `--is-ancestor` says is outside main. M1 below. |
| Conc SF2: no default fetch; staleness unstated | deferred (staleness is fixed) | The header line names main's tip, its date, "as last fetched", and that other machines show only after a push and a fetch, and a test asserts it. Whether to fetch by default is left to the owner. Trigger: the owner's answer on the PR. |
| Arch N1: file-name rule re-derived | fixed | `records.id_of_file` sits beside `file_name`. `test_id_of_file_inverts_file_name` covers it. I checked digit-led slugs (`O23-12-s-...`): `NUMBERED_ID` needs a capital after the `-`, so the head stays `O23`. |
| Arch N2: decision prefix `B` shares the counter | deferred | No `B` decision prefix exists. Trigger: one is added. |
| Arch N3: `Git` at 11/12 public methods | deferred | I count 11 public methods (no 12th was added; `texts_at` only gained a check). Trigger: a 12th method. |
| Arch N4: labels assume the first worktree is main | deferred | Labels only. Trigger: a bare main repository. Note that the lane defect in SF-1 below is a separate problem. |
| Conc N4: worktree removed mid-scan crashes | deferred | It crashes rather than misreports. Trigger: a reported crash. |
| Conc N5, Exec N3: optional locks and index read untested; `GIT_*` kept | deferred (index read and `GIT_*` are fixed) | `test_a_roadmap_item_staged_then_reverted_on_disk_is_still_held` covers the index read. `reading` drops the seven repository-locating variables, and M3 proves it. `GIT_OPTIONAL_LOCKS=0` is still unguarded: M5 deletes it and nothing goes red. That matches the fold. No command run (`ls-files` without flags, `ls-tree`, `cat-file`, `log`, `merge-base`, `for-each-ref`, `worktree list`, `rev-parse`) takes optional locks. Trigger: the module's first `status`, `diff`, or other index-refreshing command. |
| Conc N6: rulings-draft collisions every run | deferred | 17 remain and they are real by name. Since S4's fold, `claimed` now exits 1 on every run on this machine. Trigger: the rulings-draft session commits, renames or drops its drafts. That is not this branch's work. |
| Exec N1: rename looks like a collision | fixed | Same lane under two names is not a collision. Covered by `test_one_lane_holding_an_id_under_two_names_is_a_rename_not_a_collision`. |
| Exec N2: id main deleted is handed out again | fixed for records | `test_an_id_main_deleted_is_not_handed_out_again`. Roadmap items are not covered: see NIT-1. |
| Wire N3: `texts_at` newline spec | fixed | `ValueError` and a test. |

## Guard proofs spot-checked (mutation in the export, restored and checked with `cmp`)

| Mutation | Fold's count | Red in my run |
|---|---|---|
| M1: detached-HEAD branch disabled (`if False and ...`) | 1 | 1: `test_a_record_committed_on_a_detached_head_is_held` |
| M2: `claimed` returns 0 on a collision | 2 | 2: `..._is_a_collision_and_exits_1`, `test_a_worktree_holding_mains_id_as_another_record_is_a_collision` |
| M3: `reading` keeps every variable | 1 | 1: `test_reading_drops_a_git_dir_that_points_elsewhere` |
| M4: no main history (tip only) | 2 | 2: `test_an_id_main_deleted_...`, `test_a_record_main_renamed_after_a_branch_forked_...` |
| M5: `GIT_OPTIONAL_LOCKS` dropped | "untested" | 0 (the fold says so too) |

My first attempt at these mutations had a bad backup path and stacked M2–M5 on top of M1. I threw those results
away and re-exported. The table shows only the clean reruns, plus M1's clean first run.

## New findings

### SF-1 SHOULD-FIX: `records_claims.py::main_claims`, `Holdings.beyond_main`, `_colliding`: the local `main` branch and the main checkout share origin/main's lane

`main_claims` gives `origin/main` the lane string `"main"`, and `beyond_main` and `_colliding` decide what is main's
with `c.lane == "main"`. Two other holders get that same lane through ordinary naming:

- **The main checkout.** `_worktree_claims` sets `lane = branch` for a worktree, and the main checkout's branch is
  `main`. Its uncommitted records therefore land in main's lane.
- **A local `main` ahead of origin/main.** `refs()` lists it (it isn't merged into origin/main), and `all_claims`
  gives it lane `name.removeprefix("origin/")`, which is `"main"`.

Failure scenarios, both reproduced with tests I added to the export's fixture (`repo`):

1. The owner drafts `O50-owner-draft.md` uncommitted in the main checkout. `claimed O` doesn't list O50 at all.
   `beyond_main` treats it as on main and drops it, so the line "held beyond origin/main" misses a record on this
   machine. That contradicts the module docstring ("each worktree's staged and uncommitted records").
2. A commit `O60-local-main` on local `main`, not yet pushed, is hidden the same way.

These records also join `mains` in `_colliding`, so their names are treated as "a name main gave the id". Another
lane carrying that same name is then never flagged, and in a collision listing the uncommitted draft sits in main's
role. `next_id` is unaffected, because it takes the maximum over every claim. Today the bug is latent: the real main
checkout is clean and local `main` equals origin/main. But the main checkout is the owner's, and the owner does edit
there. Cost of fixing: three lines.

**Fix (verified):** give main its own lane, `Holder(MAIN, MAIN, MAIN)`, and compare with `c.lane == MAIN` /
`!= MAIN` in `beyond_main` and `_colliding`. I ran this in the export: all 38 existing tests pass, both probes above
now pass, and a probe where the main checkout's draft collides with branch `local`'s O3 still reports the collision
and exits 1. The fix should ship with those probes as tests.

### NIT-1: `records_claims.py::main_claims`: a roadmap item main deleted is handed out again

Records count every name main ever added. Roadmap items are read from the tip only
(`texts_at([f"{MAIN}:{ROADMAP}"])`). Probe: push `OD-C20` to main, then push its removal. `next-id OD-C` gives
`OD-C4`, not `OD-C21`. On the real history no OD row has ever been deleted: I compared every roadmap revision on
origin/main with its tip, 82 ids against 82, so this is latent. Fix (unverified): union `row_ids` over
`git log --format=%H MAIN -- docs/roadmap.md` revisions, or record "roadmap items are never deleted" as the rule the
tool relies on. Trigger if left: the first deleted OD row.

### NIT-2: `records_cli.py::claimed`: `next-id` exits 0 when its counter has a collision

`claimed` exits 1 on a collision. `next-id` returns 0 unconditionally (probe: a branch adds `O3-other` alongside
`local`'s `O3-local`, and `next-id O` exits 0). The id it prints is still free, so this is defensible. But a script
doing `id=$(records.py next-id O) || exit 1` never learns about a collision that touches its own counter, unless
someone reads stderr. Either say so in the help text, or exit 1 while still printing the id. Author's call.

### NIT-3: `records_cli.py::_claim_header` and `--fetch` use the caller's environment, but the scan doesn't

`all_claims` drops `GIT_DIR`, `GIT_INDEX_FILE` and the other locating variables. `_claim_header`'s `log -1`, the
`fetch`, and `_dispatch`'s `rev-parse --show-toplevel` keep them. Under a `GIT_DIR` that points at another
repository (a hook, or a stray export), the header names that repository's origin/main tip, and `--fetch` fetches
into it, while the scan reads the repository at cwd. Unverified; the impact is a wrong header line. Fix: run those
calls through `reading(git)` too, except `fetch`, which needs only the dropped locators.

## Read-only and determinism

**Read-only.** I enumerated every git command the scan runs and found none that writes:
`for-each-ref`, `worktree list`, `log`, `ls-tree`, `ls-files` (without `--refresh`), `cat-file --batch`,
`merge-base`, `rev-parse`. All run with `GIT_OPTIONAL_LOCKS=0` and without the locating variables. Disk reads are
`rglob` and `read_text`.

On the real repository I ran `scripts/records.py claimed` twice from the id-claim worktree. Around the two runs I
snapshotted the name, mtime and ctime of every `index`, `HEAD`, `ORIG_HEAD`, `FETCH_HEAD`, `packed-refs` and `*.lock`
under `.git` to depth 3: 80 files, including every worktree's index. Nothing changed. The fixture test
`test_reading_writes_nothing_in_any_worktree_or_the_repository` snapshots the whole repository and `origin.git`, and
the fold reports a planted write turning it red. One caveat: the fixture has no detached worktree, so the detached
`merge-base`/`commit_claims` path isn't under that snapshot. Those commands are read-only by construction.

`--fetch` writes by design: it updates `refs/remotes/origin/*` and `FETCH_HEAD` in the shared common directory, so
every worktree sees the new remote refs. It is opt-in and the docs say so. The default-fetch question stays with the
owner (Conc SF2).

**Determinism.** The two runs on the real repository were byte-identical (exit 1 both times, from the 17
rulings-draft collisions). A third run with `PYTHONHASHSEED=7` was byte-identical too. Every output collection is
sorted (`sorted(set(claims))`, and sorted keys in `render` and `_holders`). Notes follow `git worktree list` order,
which is stable. The only time-varying field is main's short SHA and commit date, both functions of the ref.

## Not checked

I did not run `scripts/prepush.sh`. `mypy` in my export fails on import resolution (the venv's editable install
points at the worktree's `src`), which says nothing about the branch. The gate's PASS line for 6206e38 is the
author's to show. `ruff check` on the touched files passes.
