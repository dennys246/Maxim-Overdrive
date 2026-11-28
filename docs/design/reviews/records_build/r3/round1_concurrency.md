# R3 round 1: Concurrency and lanes

Reviewer: Concurrency and lanes lens. Trees `1f22cf5` and `af9df85` over `825e75c`. Recorded verbatim, apart from its hypothetical lesson numbers, written as "lesson number `n`" so
`lint_ids` doesn't read them as citations.

One side effect to report first. In one scratch clone (`regions2`) I forgot `commit.gpgsign=false` before committing.
One GPG pinentry prompt was launched and then cancelled, and nothing was signed. After that I set the config in every
clone. Nothing in the worktree, nor in any other worktree, was written.

Setup: `scratchpad/r3/concurrency/setup.sh` builds a bare origin. Its objects come read-only from the real repository
through alternates. Main is a merge commit with parents a5cf4bd and C2, where C2 sits on C1, which sits on 825e75c and
carries the two trees given. The origin also holds `pre` (a5cf4bd) and copies of `ea5b1c7` (regions-design) and
`33b1755` (slice2-design). `clones.sh` makes the clones. `mb.sh` runs main-co's `scripts/records.py migrate-branch <b>
--into <clone>` with the worktree's `.venv` python and `GIT_*` unset. Every path below is under
`<scratchpad>/r3/concurrency/`.

### C1 BLOCKER: scripts/records_branch.py::branch_diff — after a merge of the migrated main, the replay targets `migration^`, not the commits' own base, so it fails on slice2-design

When the base is migrated, `old_base = git.merge_base(f"{migration}^", branch)`. Once the branch has merged the
migrated main, it contains `migration^` (825e75c), so `old_base` is 825e75c itself. That is main's tip just before R3,
not the base the branch's commits were written against (1268f4e for slice2). The branch's own commits are then applied
with a plain `git apply --cached`, which has no 3-way fallback, onto files that main changed in the meantime. Slice2's
commit 2c644ed appends lesson number `44` at the end of `lessons_maxim_in_games.md`. At 825e75c, main has already appended
lesson 45 at that same end, so the patch's context doesn't match.

Failure scenario, run on the real branch:
- `slice2b`: clone slice2-design, `git merge origin/main`, take main's side of the conflicted files
  (`git checkout --theirs`), commit, then `mb.sh phase1/slice2-design slice2b`. Result: rc 1, `commit 2c644ed Draft the
  person-valence questions … edits the old files in a way today's form can't take`.
- `twice.sh` case B: slice2 merges pre-R3 main (a5cf4bd) first, then the R3 main, then runs migrate-branch. Same
  refusal.
- By hand, with a temporary index in the scratch directory: the patch fails on 825e75c's files, applies cleanly on
  1268f4e's, and `apply --3way` on 825e75c conflicts.

Consequences:
- The refusal wrongly blames a valid commit.
- The session is stuck once its merge is committed. The pre-merge route is gone, because the base now holds the
  migration, and the only way back is to reset away its merge commit.
- §8 says the command "works before the branch merges `main` and after", and `MERGE_NEXT` advertises the merge-first
  route. That route fails for one of the two real late branches, and for any branch whose hunks in the old files sit
  where main changed them between the branch's fork and R3.
- Regions-design passes only by luck: nothing on main touched `world_model.md` between cf289a2 and 825e75c.
- The tests can't see this. `tests/test_records_branches.py::_migrated_main` builds a main that doesn't change the old
  files between the branch's fork and the migration, so `test_migrate_branch…` after a merge can't fail on it (SF-5's
  gap, still open).

Fix (unverified as code): compute `before` and `after` exactly as the pre-merge path does, at the branch's last commit
before the merge that brought in the migration (that merge's first parent), and refuse only the branch's own commits
after it that touch the old files. I verified that this computation gives the right result. In `twice.sh` case A (the
run made at that commit) and in `slice2` (the pre-merge run), it writes only `docs/lessons/44-…`, rc 0.

### C2 SHOULD-FIX: scripts/records_branch.py::MERGE_NEXT — "for one it wrote, keep yours" throws away main's later edit of that record: caught by the lint for a lesson, silent for a backlog row or a gap

`_edited`'s race check compares only against origin/main at run time. If main edits the same record between the run
and the merge, the add/add conflict on that record is resolved by the printed rule as `--ours`, and main's edit is
gone.
- `race.sh`: the branch edits lesson 41's body in today's form, migrate-branch runs and is committed, then main amends
  lesson 41 (body plus `amended` entry) and merges. Following the rule gives `MAIN EDIT kept? 0`. `lint_records`
  catches it ("a lesson's amended trail only grows").
- `raceb.sh`: the same with B47's body. `MAIN EDIT kept? 0`, `lint_records: PASS`. Main's edit is silently reverted,
  and the PR's diff shows it as an ordinary allowed body edit.

The D3 test (`test_the_merge_after_a_pre_merge_run_keeps_mains_later_amendment_when_resolved_as_printed`) covers only
a record the run didn't write. No change is proposed here; this is the residual of D3's "can revert main's edits".

### C3 SHOULD-FIX: docs/design/records_layout.md §5/§6, RL8/RL9 vs RL19 — the seal turns every concurrent edit within a family into a merge conflict, which the contract doesn't say

`seal.sh`: two branches each edit the body of a different Known gap, and the first merges. The second's merge
conflicts in `docs/known_gaps.md` on the marker line alone, while the bodies merged cleanly. `index` resolves it
(rc 0) and `lint_records` passes. The same holds for any two branches that change different records of one family: a
backlog status, a lesson amendment, two decisions in different logs (via `decisions_index.md`).

Is this a problem, or the detector working?
- For the id families it is the detector working. `dup.sh` confirms it on the real tree:
  - two lessons numbered `46` conflict in the lessons file;
  - after `index`, `lint_standards` fails, naming both files and the renumber command;
  - `renumber 46=47` renames the second branch's record, rewrites only its own citation, lists main's citation, and
    `lint_standards` and `lint_records` pass.
- For gaps, which carry no id, and for edits of existing records, the conflict detects nothing. Its cost is the one
  RL8 gives for keeping "require up to date" off: GitHub refuses the second PR, so merges serialize behind a local
  merge, `index` and a gate.

§5 and RL9 say a conflict arises when two branches add to one family. Neither says that any concurrent edit of the
family now conflicts. The owner should rule on this knowingly, or the text should say so.

### C4 SHOULD-FIX: commit 1, docs/plans/foundations_plan.md — rewritten outside the brief's file list, and it conflicts with regions-design

Commit 1 replaces §4's decision tables (112 lines) with a pointer to `decisions_index.md`. That file isn't in the
brief's "Files you may touch"; only `check_plan.py` is. regions-design edits a line inside that block
(`| D31, … D37, D38 | Structure |`), plus its §3 rows. So:
- `git merge origin/main` on regions conflicts in `foundations_plan.md` on both routes (`regions`, `regions2`).
- The brief describes regions as editing only `checklists.md` and `roadmap.md`, "settled as an ordinary merge". The
  branch also edits `foundations_plan.md` and `long_term_features.md`.
- Nothing printed or written tells the late session how to resolve this one.

It is easy to resolve. With the D38 line dropped, `check_plan` passes because decision ids are no longer required
(run in `regions`). But it is an unforeseen conflict for a late branch, and a scope question for the Architecture
lens.

### C5 NIT: scripts/records_branch.py::_replayed — two overlapping runs into one worktree share the replay index

`rev-parse --git-path records-replay-index` is per worktree. In `race-wt` it resolves to `.git/worktrees/race-wt/…`,
and in the records-build worktree to `.git/worktrees/records-build/…`. So two different worktrees never collide. Two
runs into the same `--into` at once do share the file, and one run's `finally: unlink` deletes it under the other. The
second run's next `apply --cached` then sees an empty index, and it refuses a valid commit by name, or its
`write-tree` gives an empty tree, and every entry is refused as deleted. It fails loudly and needs two runs into one
worktree, which one session per worktree makes unlikely. (Reasoned, not run.)

### C6 NIT: scripts/records_branch.py::MERGE_NEXT and the tests' `_merge_main_taking_its_old_files` — "taking main's side of the four old files" assumes they conflict

On regions-design, `docs/design/decisions/world_model.md` merges cleanly: git splices the branch's D38 row into main's
generated file. `git checkout --theirs` on it is then a no-op ("Updated 0 paths"), and the hand-merged row stays. This
is harmless, because migrate-branch regenerates over it, and `regions2` ends byte-identical to `regions` in
`docs/design/decisions/` and `docs/generated/`. But the helper's docstring ("so they conflict") is false for the real
branch, and the printed rule names no command that works when there is no conflict
(`git checkout origin/main -- <files>` would).

### What I checked and found sound

- **Pre-merge path, both real branches:**
  - **regions:** writes only `D38-cell-regions-move-in-whole-0-2-m-steps-objects-move-by-pose.md` and prints
    `MERGE_NEXT`. The merge that follows conflicts only in `world_model.md` and `decisions_index.md` (both generated,
    which `index` resolves during the merge) and `foundations_plan.md` (C4). No record conflicts, because main's
    records arrive as identical add/adds. After it, `lint_records`, `lint_ids` (via `lint_standards`) and
    `check_plan` pass, and the diff against origin/main is D38 plus its two generated lines.
  - **slice2:** writes only `44-an-answer-about-what-maxim-lacks-is-a-claim-to-check-in-its.md`. The merge conflicts in
    the lessons file (resolved by `index`) and in `docs/maxim_upstream/README.md`, which comes from main's #82/#83 and
    not from R3. The lints pass.
- **Post-merge path for regions** (`regions2`) works and matches the pre-merge result byte for byte.
- **A branch that merged pre-R3 main and then runs pre-merge** (`twice.sh` A): base a5cf4bd, correct result. The
  post-merge variant is C1.
- **Reserved ids:** none taken. Lessons on the tree run 1–43 and 45, with no 44. `world_model` decisions end at D37,
  with no D38. Decision and backlog ids match the base's (B1–B48, RL1–RL19), so R3 adds no new id.
- **Duplicate check and renumber** across the new record files, on the real migrated tree (`dup.sh`): sound, as in C3.
- **`index` during a merge** resolves conflict markers in generated files with rc 0.
- **The temporary index is per worktree** (C5 aside).
- **Fetches:** `fetch_base` fetches only `origin main`, and the base is the merge base with it (RL12).
- **No GitHub update merge needed:** both late PRs, migrated pre-merge, then merge main cleanly apart from the
  conflicts listed above (RL8).
