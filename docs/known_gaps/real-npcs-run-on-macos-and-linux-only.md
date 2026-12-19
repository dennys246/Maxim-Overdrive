---
version: 1
id: real-npcs-run-on-macos-and-linux-only
slug: real-npcs-run-on-macos-and-linux-only
title: Real NPCs run on macOS and Linux only
date: '2026-12-19'
kind: trust boundary
gate: 'none: no worker code yet; the agent line''s part 2 refuses a worker off POSIX with a typed error, tested'
closes_at: 'a Phase 3 item, only if the owner wants Windows NPCs before Phase 8; otherwise Phase 8'
---
A real NPC's worker relies on POSIX: Maxim's offline latch (`maxim._offline`) ships for POSIX only, and the worker
sets its own `RLIMIT_AS`, `RLIMIT_NOFILE` and `RLIMIT_FSIZE` (`npcs_and_sem.md` §6.6). So until this closes the host
refuses to spawn a worker on Windows, and a Windows host runs the world with no real NPCs; the scripted double, which
needs neither, is unaffected. Guest sessions with real NPCs also need an OS sandbox, which Windows lacks today
(`npcs_and_sem.md` §6.6, O30). Recorded by the agent line's part 0 (`docs/plans/checklists.md`, "Platform and latch").
