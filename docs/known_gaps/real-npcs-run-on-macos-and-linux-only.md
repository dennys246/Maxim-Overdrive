---
version: 1
id: real-npcs-run-on-macos-and-linux-only
slug: real-npcs-run-on-macos-and-linux-only
title: Real NPCs run on macOS and Linux only, with a memory cap on Linux only
date: '2026-12-19'
kind: trust boundary
gate: 'none: no worker code yet; the agent line''s part 2 refuses a worker off POSIX with a typed error, tested'
closes_at: 'a Phase 3 item, only if the owner wants Windows NPCs before Phase 8; otherwise Phase 8'
---
A real NPC's worker relies on POSIX: Maxim's offline latch (`maxim._offline`) ships for POSIX only, and the worker
sets hard `RLIMIT_NOFILE` and `RLIMIT_FSIZE` (`agent_channel.md` §3). So until this closes the host refuses to spawn
a worker on Windows, and a Windows host runs the world with no real NPCs; the scripted double, which needs neither, is
unaffected. The memory cap is Linux's alone: on macOS 26.5 (Python 3.14.6) `setrlimit` refuses `RLIMIT_AS` and
`RLIMIT_DATA` with `ValueError`, and a 3 GiB allocation then succeeds (round 1 Trust, TR-S1), so a macOS worker runs
with no memory cap. No platform has the OS sandbox guest sessions with real NPCs need (O30), so those are refused
everywhere until it lands. Recorded by the agent line's part 0 (`docs/plans/checklists.md`, "Platform and latch").
