---
version: 1
id: O133
slug: slice-2-copies-slice-1-rather-than-extending-it
title: Slice 2 copies slice 1 to its own package rather than extending it (owner, 2026-12-13).
date: '2026-12-13'
who: owner
owner_section: []
---
**Slice 2 copies slice 1 to its own package rather than extending it (owner, 2026-12-13).** `docs/plans/slice2.md` §6 proposed copying `spikes/slice` to `spikes/slice2` under its own names (`slice2_server`, the `slice2-*` versions), so slice 1's committed logs keep replaying on the code they were played on while slice 2 changes the rules; commit 29e004f asked the owner, who answered "copy is fine" (`docs/plans/slice2.md` §6, §10 item 2). Slice 1's package stays until step 10 deletes both spikes.
