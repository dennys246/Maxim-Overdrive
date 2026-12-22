---
version: 1
id: O241
slug: agent-line-part-0-s-three-rulings
title: Agent line part 0's three rulings - the speaker-trust pushback, the inspector's receipt key, and the channel's own design (owner, 2026-12-19).
date: '2026-12-19'
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/agent_channel.md
  cell: whole
---
**Agent line part 0's three rulings: the speaker-trust pushback, the inspector's receipt key, and the channel's own
design (owner, 2026-12-19, "agreed with your recommendations", relayed by the coordinator).** (1) Every speaker
reaches an embedded agent as `InputSource.UNKNOWN`, which Maxim gates like a room microphone, so an NPC told by anyone
to act above the voice ceiling is refused. That is a Phase 3 item, OD-C25, with its draft later in
`docs/maxim_upstream/`; nothing goes to Maxim without the owner's separate go. (2) `npc_inspector.md` §7 and §8 are
edited to drop their stale copies of the receipt key, which is `(actor_id, seq)` (`sem_stimuli.md` §6.2), and to
name OD-A18, not OD-A15, for the audit record. (3) The worker channel's contract (process, environment, framing, the
codec's kinds and errors, the pid check, what is fatal, failure and restart) moves out of `npcs_and_sem.md` §6.6 into
a new design, `agent_channel.md` (at most 6,000 words), with its `contracts.md` rows; §6.6 keeps the agent-side
meaning and links to it. The delta round reviews the new document whole.
