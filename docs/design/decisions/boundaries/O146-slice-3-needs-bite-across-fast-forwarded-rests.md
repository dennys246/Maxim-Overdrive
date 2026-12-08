---
version: 1
id: O146
slug: slice-3-needs-bite-across-fast-forwarded-rests
title: Slice 3 runs on one clock with nothing scaled; needs bite across fast-forwarded rests (owner, 2026-12-07).
date: '2026-12-07'
who: owner
owner_section: []
---
**Slice 3 runs on one clock with nothing scaled; needs bite across fast-forwarded rests (owner, 2026-12-07).** Round 1 showed that no faithful need bites in a shift of played minutes, and that scaling store sizes broke their books. The owner chose fast-forwarded rests: hours pass on the world's clock, stepped faster than real time through the same simulation step, with every store and rate at its faithful value. A rest is the time dial's sleep preset (`docs/design/world_v2.md` §0, items 2, 4 and 8): the player asks for it and, in a single-player slice, the host takes it, logged as a host act, never an intent kind; "nothing scaled" means stores and rates, not the dial (owner, 2026-12-07, on review finding AD2). S3-4.
