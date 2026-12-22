---
version: 1
id: O252
slug: 5b-pr2-planning-over-floor
title: 'Step 5b PR (2) last round: a plan keeps to floor, and the spawn band is a Known gap (owner, 2026-12-19).'
date: '2026-12-19'
who: owner
owner_section:
- log: tile_and_client
  path: docs/design/tile_and_client.md
  cell: §2.3 (R1)
---
**Step 5b PR (2) last round: a plan keeps to floor, and the spawn band is a Known gap (owner, 2026-12-19).** Source:
the owner, choosing the author's recommendation on each of two questions PR (2)'s last review round (O237 R4) raised
(`docs/design/reviews/bodies_code/pr2_state/delta2_physics.md`).
- **R1, planning over floor** (Physics S2). A plan crossed a hole, O237 R1's walking settle dropped the body in, and
  it couldn't step out. A walk-grid node, a pruned segment's samples and each step along a path need support within
  the 50 mm foot clearance below the feet, so a planned walk never strands a body. A held `move` still can; that and
  climbing are a Known gap.
- **R2, the spawn band** (Physics N-2). A spawn's clearance stays a test on cells, like walking (O224 R1); a Known
  gap states its band with the numbers.
