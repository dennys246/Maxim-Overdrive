---
version: 1
id: 19
slug: an-efference-copy-across-a-process-boundary-needs-an
title: An efference copy across a process boundary needs an invocation id on every effect
date: '2026-11-19'
section: Working with Maxim
amended: []
---
**When an agent's actions run in the host, the agent can tell its own consequences from the world's only if every
effect the host reports names the action that caused it.** *Evidence:* Maxim's staleness (hybrid §A.1b.5) excludes
self-caused events by attribution, through GL3.B2's invocation-pid join (`thalamic_relay.md` §5.2): in a robot the
pid is minted at `Executor._run_started` and travels with the tool's own transduction. Embedded, the intent leaves
the agent and its effects arrive later as frame and receipt events from the host; Maxim's delta review noted that
without the dispatching pid on them every self-caused reafference reads as non-self-caused, and every in-flight
reply goes stale. Our intents already had an id, `(actor_id, seq)`, and receipts carried it; frame events did not.
*Consequence:* bodies-part events and pilots rows gain `cause`, the intent record an opaque `invocation`, and the
codec carries the pid (`tile_and_client.md` §3.1, `npcs_and_sem.md` §6.6; plan steps 5b and 7). The agent's own
sequencer mints it and the host only copies it (lesson 20). In any game engine,
an effect record names its causing command from the start, since adding it after the wire freezes is a version bump.
