---
version: 1
id: O155
slug: remote-play-is-a-goal-the-host-is-its-own-process
title: 'Remote play is a goal; the host is its own process, and a client is told where it is (owner, 2026-12-11).'
date: '2026-12-11'
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §5.3
---
**Remote play is a goal; the host is its own process, and a client is told where it is (owner, 2026-12-11).**
(1) **The goal.** Players host worlds that others join: trusted guests first (O28's co-op, behind Phase 4's guest
gates), then strangers who find servers through a central listing server, which is Phase 9 in `docs/roadmap.md`.
`docs/architecture.md`'s transport costs, which put internet play out of scope, now defer it to Phase 9: no part of
Phase 9 is built before its design is reviewed, with Trust boundary and Bio-faithful integration among its lenses. (2)
**The host is its own process.** Step 7's shipped path starts the host as a process with no window; the game may start
it on the same machine, but nothing assumes it did. A client is given the host's address, its port and a token (§5.3's
delivery), and shares no other file with it. This is decided before step 7 writes the launcher, since splitting a
launcher that assumes one process is a rewrite. (3) **The bind is unchanged.** The server still binds the literal
`127.0.0.1` until a ruling for guests beyond the machine changes it. Until then a second machine reaches a host through
an ssh tunnel over a private network (the owner's tailnet), its forward bound to loopback (`ssh -N -L
127.0.0.1:<port>:127.0.0.1:<port>`, never `-g`); what that leaves to the player is a Known gap
(`a-second-machine-plays-with-the-host-token-over-a-tunnel`). (4) **No code without its caller.** `NetClient.open` takes
the host's address when its first caller, step 8's `main.tscn`, lands; `HostConfig` gains no bind setting until a ruling
allows a second value. (5) **Windows.** The client has a Windows Desktop export preset (B27 done); its shader compile on
D3D11 waits for the owner's PC (B40 item 4). A host with real NPCs runs on macOS or Linux until the owner decides on
Windows NPCs, an open question (`docs/plans/checklists.md`).
