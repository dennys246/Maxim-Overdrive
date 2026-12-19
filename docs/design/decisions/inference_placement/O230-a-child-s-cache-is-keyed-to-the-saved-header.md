---
version: 1
id: O230
slug: a-child-s-cache-is-keyed-to-the-saved-header
title: "A child segment's cache is keyed to the saved header, never to when an entry was written (owner, 2026-12-19; NF-2)."
date: '2026-12-19'
who: owner
owner_section:
- log: inference_placement
  path: docs/design/inference_placement.md
  cell: §4.2
---
**A child segment's cache is keyed to the saved header, never to when an entry was written (owner, 2026-12-19;
NF-2).** Source: the inference fold's question 1, on the status pass's NF-2 (`reviews/inference_placement/
status_determinism.md`), which O229 rated BLOCKER-class. The owner: "agreed overall with your recommendations"
(2026-12-19, relayed by the coordinating session), choosing (A). This record is the ruling. The child's copy holds the
parent's entries for the requests the header shows landed, and an entry rebuilt from each `held_reply`; every other
request is re-dispatched by the child. So the cut depends on the header alone, and no ordering of the cache write and
the hold can leave one key with two texts. Not chosen: (B) one atomic arrival event on the lane that takes the
snapshot, a concurrency rule every lane would have to keep; (C) snapshotting the cache file under the header's lock.
