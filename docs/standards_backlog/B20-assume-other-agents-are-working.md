---
version: 1
id: B20
slug: assume-other-agents-are-working
title: Assume other agents are working
date: unknown
rule: Assume other agents are working
lands_with: open
status: open
---
Checked: the gate refuses `main` and the main checkout (GitHub Actions exempt, and its PASS line says so); a scan keeps Python's paths, environment reads and test ports private to a session and routes tests' git calls through `tests/_gitutil.py`; the gate never offers an install into a venv outside the worktree. Held by review: no bare `git stash`/`stash pop`; no pruning, deleting, resetting or force-moving another session's branch or worktree; looking before deleting; no `pip install` into a shared venv; no `git config` write without `--worktree` (config and hooks are shared by every worktree); no long-running server left behind. Not covered: editing or committing in the main checkout is caught only at the gate (a pre-commit hook, which every worktree shares, would catch it at commit time); a detached HEAD on main's commit passes; non-Python files (a `.sh` writing to `/tmp`) and computed paths aren't scanned; the fixed-port rule reads literals only (an address in a variable, asyncio's `create_connection(f, host, port)`), and reads `socket.create_server`'s positional backlog as a port (asyncio's `start_server` layout; port_delta3.md NITs 1 and 2); pytest's `tmp_path` lives under a shared basetemp, safe by pytest's own locking (`--basetemp` inside the worktree would make it private). A session claim file per worktree could follow. Once real Maxim agents run in tests, the scan must cover Maxim's shared paths too (`~/.maxim`, working-directory `data/`), which `npcs_and_sem.md` O13 keeps in each worker's agent home.
