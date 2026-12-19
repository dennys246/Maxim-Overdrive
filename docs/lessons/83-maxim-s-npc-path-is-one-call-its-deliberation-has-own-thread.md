---
version: 1
id: 83
slug: maxim-s-npc-path-is-one-call-its-deliberation-has-own-thread
title: Maxim's NPC path is one model call with no memory, and its deliberation proposes on its own thread
date: '2026-12-19'
section: Working with Maxim
amended: []
---
**A host can call Maxim's NPC path today, but what it calls is one model call with no memory between turns, and
Maxim's real deliberation takes its goals from a thread of its own on the wall clock; so wanting "real Maxim in the
NPCs" sooner is decided upstream, not by how this game cuts its own work.** *Evidence:* the agent line's audit ran
Maxim `origin/main` `2f6aeb16d` (2026-12-19) offline in a clone of its own, with an audit hook that saw no connect,
lookup or spawn (`docs/design/reviews/agents_audit/audit.md` §2). `AgentFactory.create_npc_agent` with
`AgentPool.run_turn` is a synchronous call a host can make on its own step, through a router the host injects, but
the model is called inside the turn (`agent_pool.py:423`), not returned as a request; turn 2's prompt held nothing of
turn 1; both factory paths start a `concept-extractor-worker` thread (`bio_stack.py:702`); Maxim's code read the wall
clock 10 times per turn (lower bounds). Deliberation is `MaximAgent.propose_intent` (`agents/maxim_agent.py:343`),
which throttles on `time.time()` and takes its goals from `ExecAgent`'s worker thread (`exec_agent.py:2003–2005`).
`Hippocampus` (on a world clock) and `NAc` driven directly start no thread, and two processes then agree byte for byte
only with the wall clock frozen and `uuid4` ids (`hippocampus.py:931`) replaced. The embedded entry point that would
fix the first is unscheduled: our draft waits on Maxim's acceptance, and Maxim's
`overdrive_refactor_candidates.md:417` waits on the draft passing review, which it did (SOUND, v7). *Consequence:*
for the world, the agent line builds the host's side to v7 of the contract against a scripted double behind the real
worker channel, with real NPCs a strict red gate; the swap to Maxim is a worker change until the stepped `think`'s
design lands, when the frozen agent half reopens. For Maxim, the deadlock (owner's route (b), 2026-12-19) and the
stepped `think`'s date are the critical path.
