# Round 1, Concurrency and lanes lens: phase1/id-claim 567cc1c (base a961fda)

## Verdict

The command really does only read, and the experiments below back that up. Nothing in any worktree's git dir changed on the real repository or in a test repository, including with another worktree's `index.lock` held, a merge conflict in progress, and stat-dirty files where a plain `git status` does rewrite the index. Concurrent writers don't make it crash or misreport, apart from two narrow crash windows (NIT 4).

There is one correctness hole in "every worktree": commits on a detached HEAD are invisible, so `next-id` hands out an id that is already held (SHOULD-FIX 1; reproduced, and a fix sketch verified). The other gap is honesty. Neither the output nor the docstrings say:
- that two sessions running at once can mint the same id;
- that other clones and machines are invisible until they push and you fetch;
- that the default run skips the fetch O177 requires.

No BLOCKER.

## Findings

**SHOULD-FIX 1. `scripts/records_claims.py::worktree_claims` / `::ref_claims`: a record committed on a detached HEAD is held by no one.**
- `ref_claims` reads only `refs/heads` and `refs/remotes`.
- `worktree_claims` subtracts every name at the worktree's HEAD (`committed`).
- So a record committed in a detached worktree is in neither set.

Scenario, reproduced: `git worktree add --detach .worktrees/det main`, then commit `O2-detached.md` there. `records.py next-id O` prints `O: next free O2`, with no line naming O2.

The same hole covers:
- a commit made during a rebase's `edit` or `exec` step;
- `git checkout <sha>` followed by work;
- a draft worktree like the real `.worktrees/rulings-draft`, which is detached, if its session ever commits.

The header line ("every worktree's uncommitted records") is literally true but misleads: these records are committed, just not on any branch.

Fix sketch, **verified** on the reproduction: in `ref_claims`, add each worktree's HEAD when it is `detached` and `merge-base --is-ancestor <HEAD> origin/main` fails. After that change the output was `O: next free O10`, naming both O2 and O9 as held by that worktree's HEAD. It needs a test: a detached worktree with a committed record.

**SHOULD-FIX 2. `scripts/records_cli.py::claimed`: by default the answer is stale, and the output doesn't say how stale or what it can't see.**
- O177 mints "after `git fetch origin`". The default run doesn't fetch, and its header only says "as last fetched; --fetch fetches origin first".
- A session that runs `next-id O` without the flag gets an id that may already be pushed by a session on another machine or clone (the mini's clones, the Windows PC). Nothing tells it whether "last fetched" was a minute or a week ago.
- Local branches in other worktrees are always current, while `origin/*` holders are as old as the last fetch. The output tells them apart only by the `origin/` prefix, and never says so.
- It never says that other clones, on this machine or another, are invisible until they push.

Failure: two sessions, one on this Mac and one in a mini clone, each run `next-id O` without `--fetch` after the other pushed, and both mint O199.

Possible fixes, all unverified:
- print the age of the remote-tracking state, for example from the last entry of `refs/remotes/origin/main`'s reflog, and add one line that other clones count only once pushed and fetched;
- or make `next-id` fetch by default.

Fetching by default writes shared state (`refs/remotes/origin/*`, objects, and possibly `gc --auto`). It is the same write O177 already asks for, but whether a "reads only" command should do it is the owner's call.

**SHOULD-FIX 3. The simultaneous-mint race is not stated anywhere** (`scripts/records_claims.py` module docstring, the CLI help, the output).
- Two sessions that run `next-id O` before either writes its file both get O199. The tool can't close this.
- O177 accepts late collisions ("`records.py renumber` settles a late collision"), so no lock is required. But the tool presents itself as "the whole check", and CLAUDE.md's honesty rule wants the gap stated.

What the code does give, and should say: an id is visible to every same-machine session as soon as its file exists on disk in any worktree, since untracked files count (verified: `6-untracked` was reported). So the window is the time between `next-id` and writing the file. That gives the practical rule: write the record file immediately after `next-id`.

Closing the race properly needs an atomic claim, for example an `O_EXCL` file under the common git dir or push-to-claim on origin. That is a write into shared state and a process change, so it needs the owner's ruling, not a fold. Unverified.

**NIT 4. `scripts/records_claims.py::all_claims` / `::worktree_claims`: two time-of-check/time-of-use crash windows.**
- `path.is_dir()` is checked, then `own.run("ls-files")` runs with `cwd=root`. If another session runs `git worktree remove` in between, `subprocess` raises `FileNotFoundError`, which `main`'s `CalledProcessError` handler doesn't catch, so the user sees a traceback.
- The same applies to `disk.is_file()` followed by `read_text`.
- Vanishing directories during `rglob` are safe: Python 3.12's pathlib swallows `OSError` from `scandir` (checked in the source).

These cause a crash, not a misreport, and a rerun fixes it. Unverified; inferred from the code, not timed.

**NIT 5. `scripts/records_claims.py::reading`: `GIT_OPTIONAL_LOCKS=0` guards nothing today, and no test fails without it.** The commit message says so itself. Under "prove a guard by deleting it", it is untested defence. Either add a test that runs a status-like read in a worktree with stat-dirty files, or note the omission.
- `reading` also keeps every other `GIT_*`: `GIT_COMMON_DIR`, `GIT_OBJECT_DIRECTORY`, `GIT_NAMESPACE`, `GIT_CONFIG_PARAMETERS`. Dropping every `GIT_*` except the lock switch would match `tests/_gitutil.py`'s stance. Unverified; no concrete trigger found.

**NIT 6. A stale detached worktree reports COLLISION lines on the real repository.**
- `.worktrees/rulings-draft` makes `COLLISION O91` and `COLLISION 49` appear on every run (output below), from superseded drafts.
- Permanent COLLISION noise teaches sessions to skim past the one line that matters. This is a lanes problem, since the worktree is another session's and can't be cleaned from here.
- Unverified suggestion: show the worktree's last-modified age, or mark a collision whose other side is on `origin/main` as "draft vs main".

## What I ran

- **Read the diff, O177 and the commit message.** O177 accepts renumbering as how late collisions are settled.
- **Tests, in my export:** `pytest tests/test_records_claims.py tests/test_isolation.py`: 100 passed in 14.5 s.
  - The new tests use `tmp_path` only, run git through `tests/_gitutil.py` or `records_git._git` (already in `ALLOWED_SPAWNS`) with `isolated_env()`, and use no fixed paths or ports.
  - The out-of-tree worktree is in `tmp_path/outer`.
- **Real repository, read-only, from the id-claim worktree:** `records.py claimed O lesson B`, rc 0, 1.8 s, output O199 / lesson number 77 / B73.
  - I recorded size and mtime of the main `.git/index`, all 39 `.git/worktrees/*/index` and `FETCH_HEAD` files, and `packed-refs`, before and after. They were identical.
- **Test repository** (`<scratchpad>/idc-conc-exp`, global config off):
  - **Detached HEAD:** a detached worktree committed O9 and then O2; `next-id O` printed `next free O2`. This reproduces SHOULD-FIX 1. A patched copy (`<scratchpad>/idc-conc-patch`) printed O10 and named both.
  - **Index lock held:** I held `.git/worktrees/lockb/index.lock` while that worktree had one staged and one untracked record. Both were reported, rc 0, and no file under `.git` changed after a timestamp file.
  - **Merge conflict:** a conflict on `docs/roadmap.md` in progress (`UU`), giving index stages 1 to 3 and conflict markers on disk. Reported correctly with no crash: the index stage-0 lookup returns `missing` and is handled.
  - **Stat-dirty files:** after touching tracked files in the main checkout, `claimed` left every index unchanged. A control `git status` did rewrite the main index, so `ls-files`, `cat-file` and `ls-tree` really don't refresh.
  - **`--fetch`:** it wrote only `.git/worktrees/lockb/FETCH_HEAD` (the invoking worktree's own git dir), plus shared `refs/remotes/origin/*` and objects when there is something new. That is the same write as any O177 fetch. `FETCH_HEAD` is written even when the fetch fails; the failure is reported as `records: git fetch -q failed`, not a traceback.
- **Determinism, read in the code:** claims are a sorted set, `for-each-ref` output is sorted by refname, and holders are sorted. The only part that depends on the environment is the absolute path of a worktree outside the main checkout, which appears only in local output.
