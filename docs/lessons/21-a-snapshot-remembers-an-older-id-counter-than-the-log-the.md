---
version: 1
id: 21
slug: a-snapshot-remembers-an-older-id-counter-than-the-log-the
title: A snapshot remembers an older id counter than the log; the authority sets the floor on restore
date: '2026-11-19'
section: Working with Maxim
amended: []
---
**When an agent's id counter is saved in snapshots and its ids are written to a log, a restore from an older snapshot
re-mints ids the log already holds.** *Evidence:* O43 saves the sequencer's high-water seq in the NPC's agent home;
if a worker dies after minting past its last save, a restart from that save would reissue pids already in the
intent log, breaking replay joins and OD-EA16's one-receipt-per-pid invariant. Found while folding Maxim's review of
v5, not by Maxim. *Consequence:* O44: on restore the high-water is the larger of the saved value and the highest pid
the host logged for that agent, and a dead worker's in-flight pids each get a typed `agent_failed` refusal receipt;
a question to Maxim whether its sequencer accepts a host-supplied floor; a crash-recovery test in the agent PR.
Maxim's review of v6 offered a simpler fix, which O45 takes: each restore opens a new log segment whose number is
part of `session_id`, so restored ids can't collide with logged ones whatever the seq, and the floor survives only
as a host-side collision test. For any engine: whoever saw every issued id (the server, the host) sets the
counter's floor after a restart, never the snapshot alone; and a fresh id namespace per restore removes the need
for a floor at all.
