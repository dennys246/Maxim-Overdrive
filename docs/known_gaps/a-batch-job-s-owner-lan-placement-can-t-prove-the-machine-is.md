---
version: 1
id: a-batch-job-s-owner-lan-placement-can-t-prove-the-machine-is
slug: a-batch-job-s-owner-lan-placement-can-t-prove-the-machine-is
title: A batch job's `owner_lan` placement can't prove the machine is the owner's.
date: unknown
legacy:
  position: 18
  group: '**Known gaps (tracked, not gated yet):**'
kind: trust boundary
gate: unknown
closes_at: 'unscheduled: resolved with the peer-mesh refinement between Maxim and Overdrive, which has no step'
---
**A batch job's `owner_lan` placement can't prove the machine is the owner's.** The generation harness hard-codes
local egress (`loopback` or `owner_lan`), but a cloud VM joined to the owner's tailnet is `owner_lan` by design
(IG §7, IP §6.3), and no check tells them apart. Accepted as a declaration (owner, 2026-11-22,
`design/generation_harness.md` §2). Resolved with the peer-mesh refinement between Maxim and Overdrive.
