---
version: 1
id: 14
slug: a-staleness-basis-tied-to-frame-ids-goes-stale-every-tick
title: A staleness basis tied to frame ids goes stale every tick
date: '2026-11-19'
section: Working with Maxim
amended: []
---
**In a stepped world every tick makes a new frame, so a thought marked stale "when the frame moved on" is always
stale; staleness has to mean that something the agent didn't cause happened on a channel it tracks.** *Evidence:*
the embeddable-agent draft v3 based staleness on the step sequence and frame id, with `fresh`, `stale` and
`superseded` verdicts; Maxim's plan review found that this basis goes stale every step, and that "superseded" has no
Maxim definition (`docs/design/reviews/agent_draft_v3/maxim_review.md`). Maxim's hybrid §A.1b.5 already had the fix:
stale only when a non-self-caused event on a tracked right arrives after `basis_seq`, with the agent's own actions
excluded by attribution (efference copy), since otherwise every in-flight answer is stale. *Consequence:* O38 adopts
§A.1b.5 and routes staleness through Maxim's typed pre-emption handler (`npcs_and_sem.md` §6.6). For any game: key
staleness to typed, attributed events, never to the clock or the frame counter.
