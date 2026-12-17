---
version: 1
id: B70
slug: two-test-workers-may-write-one-path-in-the-worktree
title: Two test workers may write one path inside the worktree (velocity suite review, 2026-12-16)
date: '2026-12-16'
rule: Assume other agents are working in this repository right now
lands_with: 'the next test that writes inside the worktree, or the first flake under xdist'
status: open
---
The gate runs pytest on every core (`scripts/prepush.sh`, dev velocity V1), so tests of one session now run at once.
`tests/test_isolation.py` keeps tests out of other sessions' paths (temp directories, home, ports, `GIT_DIR`) but
allows writes inside the worktree, so it can't see two workers writing one fixed path there: `build/`, the default work
directory of `scripts/godot_check.py`, or `.remote_gate/`. None does today: a full default-tier run under
`-n 4 --dist loadgroup` left only `.hypothesis/` and `__pycache__/` new (velocity suite round 1, Concurrency SF2). The
check: compare `git status --ignored --porcelain` before and after the gate's pytest, or extend the isolation scan to
writes into the worktree outside `tmp_path`.
