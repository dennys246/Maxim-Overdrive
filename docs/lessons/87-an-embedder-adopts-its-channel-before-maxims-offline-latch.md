---
version: 1
id: 87
slug: an-embedder-adopts-its-channel-before-maxims-offline-latch
title: An embedder adopts its channel before Maxim's offline latch, and rests on a residual Maxim lists as a gap
date: '2026-12-21'
section: Working with Maxim
amended: []
---
**A process that embeds a Maxim agent and talks to its host over a socket must adopt that socket before it engages
Maxim's offline latch. From then on it depends on the one residual the latch names as a gap: a connection opened
before the latch keeps sending.** *Evidence:* at pymaxim 1.3.5 (`maxim/_offline.py`, its docstring and `_hook`), the
latch refuses `socket.socket(fileno=fd)` (fd adoption with no family reports `family=-1`), every `connect`, every
spawn and every name lookup. It lets `send` and `recv` pass on a socket opened before it went up. Agent line part 2's
worker (`simcore.host.agent_worker.seal`) adopts its `--fd` first, then engages. In a spawned, sealed worker,
`tests/test_agents_worker_seal.py::test_the_latch_is_up_and_the_pre_opened_pair_survives_it` shows the pair still
carrying bytes, with connect, spawn and a fresh adoption of a dup of the same descriptor each refused
(`OfflineRefusal`). *Consequence:* the order is part of the worker's seal, and the residual is load-bearing for every
embedded agent. If Maxim closed it (say, by auditing `send` on sockets made before the latch), every worker would
lose its channel. Overdrive asks Maxim, through the upstream lane, to keep it or to give pre-latch descriptors a
named allowance (checklists "Platform and latch"). A second finding for any embedder: CPython ignores `SIGXFSZ` at
start, so a write past `RLIMIT_FSIZE` raises `EFBIG` rather than killing the process. The worker's own ignore guards
only against a library restoring the default before the seal (the test goes red when the default is planted).
