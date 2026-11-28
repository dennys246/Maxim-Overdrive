---
version: 1
id: 20
slug: evidence-is-claimed-when-the-test-exists-and-an-id-the-host
title: Evidence is claimed when the test exists, and an id the host can refuse must still come back
date: '2026-11-19'
section: Working with Maxim
amended: []
---
**Two failures of the same kind: claiming what isn't there yet.** First, a design must not say a red gate "carries
the evidence" before the gate exists; until it lands and runs, the evidence is the partner's code read and our
arithmetic, and the text says so in the future tense. Second, when an agent mints an id for an action the host may
then refuse, defer or drop, every minted id must still come back exactly once, or it is an orphan the partner's
gates count as a broken join. *Evidence:* Maxim's review of the draft v5 (`docs/design/reviews/agent_draft_v3/
maxim_review_v5.md`). Our cover note said the strict red gates for OD-A20 and wall-clock forgetting "carry the
evidence", but PR #8 was docs only and `tests/` had no such file. And on the loop path `Executor._run_started`
mints the invocation pid and can still refuse before `tool.run`; embedded, the agent mints at `step` and our host
can refuse, defer past a budget or drop the intent afterwards, while GL3.B2's gate requires every pid to resolve to
exactly one event. The same review caught a third claim-ahead: step 4 listed the pid, but `PhysicalEventId` and
`EventSequencer` come with Maxim's autonomic G17 stage, unbuilt at 95af47d2. *Consequence:* the documents use
"will carry, once the agent PR lands them"; a settle invariant (one terminal receipt per minted pid, refusals as a
typed receipt, never a physical event) with exit test OD-EA16; and the `invocation` field reserved as null until
G17, refusing any stand-in such as a uuid (`npcs_and_sem.md` §6.4, §6.6; `checklists.md` steps 5b and the agent
PR). For any engine: a command id is a promise of exactly one outcome record, refusals included, and a field filled
with a look-alike before its type exists is worse than an empty one, because replay will trust it.
