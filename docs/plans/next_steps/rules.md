# Rules every step from the second planning session follows

This file is the one owner of how a step started from a brief in this folder runs (O113). Briefs 1a to 5 carry their
own copy of the older rules, and those copies stay as they were. Each brief from step 6a on links here and states
only its own done: its scope, the files it may touch, its exit test and its review lenses.

## Before you start

- **Your base** is the second planning PR (`phase1/planning-step6`): its roadmap ("Phase 1 at `v0.1.0`", "The next
  steps after `v0.1.0`") and rulings O113 to O118 (`docs/design/decisions/boundaries/`). Check with
  `git fetch origin && git log origin/main --oneline | grep -i 'planning-step6'`. If it hasn't merged, stop and tell
  the owner. You have one step: don't start another.
- **Brutal honesty, corrections first** (CLAUDE.md, first principle). If your brief is wrong against the tree, say so
  first and follow the tree. If the gap changes your scope, ask the owner before building.
- **Your own worktree and venv:** `git worktree add .worktrees/<name> -b <branch> origin/main`, then
  `python3.12 -m venv .venv && .venv/bin/pip install -c constraints/py3.12.txt -e '.[dev,maxim]'`. A session
  continuing a multi-session step whose branch already exists uses `git worktree add .worktrees/<name> <branch>`
  instead. Check that the worktree path doesn't exist yet: a directory that is already there belongs to someone else. Never stash. Never
  touch another session's worktree, branch or files, `.worktrees/specgen-spike` (session -18's run checkout),
  `.worktrees/_tools`, or `.worktrees/_durable/` (committed reviews cite it). Before writing a file, check whether it exists, and if it does and you didn't write it, stop.
- **Never disturb a run on the Mac mini that isn't yours:** stage 1b's final test and its scoring run there while
  they last (`spikes/specgen1b/README.md`).
- **Scope:** touch only the files your brief lists, plus, always, the record files you write and the
  indexes `scripts/records.py index` regenerates from them (Records, below). Anything else you find becomes an open item with an owner and a
  trigger, in your PR's roadmap edit or its review record. It is not work for your session.

## While you work

- **Design before code where the brief says so.** A contract your step settles goes in its one owner section
  (CLAUDE.md, "One owner per contract"). An existing design document doesn't grow, so a contract edit replaces or
  cuts text in the same section. A new design is at most 6,000 words, a plan at most 2,500, and a review report at
  most 3,000.
- **Commits are signed.** If signing fails, try once more. If the second try fails, stop and ask the owner.
- **Before your first commit, ask the owner whether another session is attached to your branch.**
- **Main moves:** merge `origin/main` in (never rebase), and merge it again before the final gate. If the merge
  changed `constraints/`, reinstall your venv from the merged lock first. Recheck word budgets after each merge. Before any commit on an open PR, check
  `gh pr view <n> --json state`, because the owner may already have merged it.

## Review

- Parallel independent readers with the lenses your brief names (`docs/code_review.md`). Reviewers, not you, set
  each finding's status (O25). Record their reports verbatim under `docs/design/reviews/<your step>/`.
- **The stop rule,** written into your review record before the round it governs:
  - A BLOCKER or SHOULD-FIX is folded.
  - If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER
    the delta round finds goes to the owner for a ruling, not to another round.
  - A NIT is your call: fix it in a fold or leave it. Either way it is recorded in the review record with its
    reviewer's trigger, and it becomes a backlog row only if it is a rule waiting for a check (O80).

## Records

Lessons, decisions, Known gaps and backlog rows are one file per record (`docs/design/records_layout.md`). Write
them last. Mint each id when you write its record (O177): `git fetch origin`, then take the next number free on
`main` and on every branch, checked with `git ls-tree` over every local and remote branch, since a session may hold
records it hasn't pushed. Regenerate the indexes with `.venv/bin/python scripts/records.py index` (never by hand). If
another branch takes the same id first, the branch merged second renumbers with `scripts/records.py renumber`
(CLAUDE.md, "A record id names one record"). A brief written before O177 that reserves ids keeps its block until its
step merges.

## Gate, push, CI, clean-up

- **Gate on the Mac mini** (owner, 2026-11-30), in a clone of your own: `OVERDRIVE_REMOTE=<ssh-alias>
  .venv/bin/python scripts/remote_gate.py --clone <step>-repo --python <abs python3.12> <branch>`. Ask the owner
  before your first SSH connection. Only if the mini can't be reached, gate on this Mac in the background, through
  the waiter: `python3 <Maxim checkout>/scripts/box_quiet.py wait --kind suite -- env PYTHON=.venv/bin/python bash
  scripts/prepush.sh`. The gate
  must print `prepush: PASS <sha>` for the exact commit you push; rerun it after every fold. Logs go to your
  scratchpad, never the worktree (the remote gate's own log is ignored there). Don't edit the tree while the gate runs.
- **Push and open the PR only with the owner's go-ahead in that turn.** Push your own branch only. Never merge.
- **CI:** after the push, wait until all six jobs exist (four `prepush`, `golden` and `windows-shaders`, O169), then
  read every one. A job that never ran (no runner, a mirror down, cancelled for capacity) is reported as not run,
  never counted as a pass.
- **After the owner merges:** remove only your own files on the mini. Before deleting any clone, run
  `git status --ignored` in it: a gitignored folder can hold the only copy of evidence a merged document cites.
- **Public repo:** no home-directory or scratchpad paths, hostnames or private addresses in committed files or PR
  text (`scripts/lint_paths.py`, B45).

## Hand-off

- The PR body carries the review summary, the last gate's sha and your exit test's output.
- Update your memory, and re-read `MEMORY.md` before adding a pointer.
- Record any lesson about Maxim in a game in the same PR (CLAUDE.md, "Record lessons as they're learned").
- **Teach** the game-engineering concepts the work touches, in each reply (CLAUDE.md, B17).
- Your session ends when the PR is handed to the owner. If `main` moves after that, the owner resumes you, or
  starts a fresh session from your brief, to merge it in and gate again (O79).
