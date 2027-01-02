---
version: 1
id: stage-1-receipts-are-outside-replay
slug: stage-1-receipts-are-outside-replay
title: Stage-1 receipts are outside replay.
date: '2026-12-30'
kind: trust boundary
gate: 'none: no per-NPC lane is built yet (agent line part 4 builds them); a stage-1 refusal is never logged, so no replay test can fail on it'
closes_at: 'none planned: logging stage-1 refusals would put untrusted bytes in the log (refusals.STAGES); revisit if a replay must prove what an NPC was refused'
---
**Stage-1 receipts are outside replay.** A bound lane digests only the receipts of logged records (`npc_lanes.md` §3;
owner, 2026-12-30, O271). Stage 1 (SHAPE, VALUE) is never logged (`refusals.STAGES`), and an `agent_down` for an agent
that failed before the merge has no record either, so replay can't rebuild those receipts and no lane checks them.
Counted on the v1 receipt vocabulary (`sem_stimuli.md` §6.2, 9 kinds): 2 are never checked (the two that only stage 1
sends), 2 only in part (stage 1's `limit`, an unlogged `agent_down`), and the other 5 always. A replay passes whatever
stage-1 receipts the recorded NPCs were sent, right or wrong. Found by agent line part 4's paper round (Architecture
A-B1, Bio-faithful BIO-1, `docs/design/reviews/agents_log/`).
