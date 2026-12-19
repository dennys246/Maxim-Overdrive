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
**A child segment's cache is keyed to the saved header, never to when an entry was written (owner, 2026-12-19; NF-2).**
Source: the inference fold's question 1, on the status pass's NF-2 (`reviews/inference_placement/
status_determinism.md`), which O229 rated BLOCKER-class. The owner: "agreed overall with your recommendations"
(2026-12-19, relayed by the coordinating session), choosing (A). This record is the ruling. Each live thought's header
records its request not yet landed (in flight or held) with its `(hash, index)`, and a `held_reply` also carries its
canonical request. The child's copy holds the parent's entries below each hash's saved counter, less exactly those keys;
a held one is rebuilt from its `held_reply`, and an in-flight one is re-dispatched at its saved index. So the cut
depends on the saved header alone, and no ordering of the cache write and the hold can leave one key with two texts.
**Made buildable in place before merge (owner, 2026-12-19, D2-1 (b)):** the first text kept entries for "the requests
the header shows landed", which the header has no field for, and rebuilt an entry without its canonical request, so it
could not pass the hash check. The saved in-flight keys also answer NF-3. Not chosen: (B) one atomic arrival event on
the lane that takes the snapshot, a concurrency rule every lane would have to keep; (C) snapshotting the cache file
under the header's lock. **Author's note (2026-12-19, D3-1):** a later fold (DD-1) widened the rule, and
`inference_placement.md` §4.2 owns it: the header saves each unlanded request's canonical request too, and an in-flight
one is re-dispatched with those saved bytes. Where this record's text is narrower, §4.2 wins.
