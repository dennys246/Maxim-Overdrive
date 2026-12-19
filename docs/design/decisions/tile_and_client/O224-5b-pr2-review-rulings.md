---
version: 1
id: O224
slug: 5b-pr2-review-rulings
title: 'Step 5b PR (2) review: the walking band, a failed agent, `douse`, event causes, pilots, pruning, the fuzz bar, body keys and resting bodies (owner, 2026-12-19).'
date: '2026-12-19'
who: owner
owner_section:
- log: tile_and_client
  path: docs/design/tile_and_client.md
  cell: §2.3 (R1, R7, R10), §3.1 (R5), §3.2 (R3, R6); sem_stimuli.md §4.5 (R2)
---
**Step 5b PR (2) review: the walking band, a failed agent, `douse`, event causes, pilots, pruning, the fuzz bar,
body keys and resting bodies (owner, 2026-12-19).** Source: the owner, choosing the author's recommendation on each of
ten questions PR (2)'s review round raised (`docs/design/reviews/bodies_code/pr2_state/`).
- **R1, walking across grids** (Physics F1). Blocking stays a test on solid cells, where destruction lives. A three-grid test holds every grid to the same outcome outside a band one coarse cell (0.2 m)
  wide; inside it grids may disagree, and the Known gap states the band with its numbers.
- **R2, a failed agent** (Bio-faithful SF-2). `agent_failed` halts its actor's body (no path, no held direction), and
  that actor's acts are refused with a stage-2 code appended to `refusals.py` until a later `agent_ready`.
- **R3, `douse` ends a pilot** (Architecture S3, Bio-faithful SF-1). A `douse` that removes a pilot's source ends that
  pilot, emits `pilot_ended` and starts its restrike wait: a pilot ends on expiry, leave or douse.
- **R4, v0 `ignite`'s bounds** (Architecture S2, Wire N2). Vocabulary v0's region-aimed `ignite` keeps the radius
  bounds it had before PR (2), 0.3 to 3.0 m, as constants frozen with v0's other forms, not in `actions.yaml` v2.
- **R5, an event's cause** (Bio-faithful SF-1). An event's `cause` names the intent whose stage 2 produced it (a
  douse's `pilot_ended` carries the douse); an event no intent produced (expiry, a path blocked by a world change)
  carries its owner's own intent.
- **R6, one pilot per region** (Physics F3). A `kindle` is refused `pilot_live` while any live pilot targets the same
  region, restoring the old `ignite`'s one fire per region under the 500 kW ceiling.
- **R7, pruning's reach** (Performance S2). From each kept point, pruning tests at most the next 16 waypoints, so a
  plan costs time linear in its length; the replay golden is re-recorded.
- **R8, the scene fuzz bar** (Executor S8). The scene fuzzers' reach bars count examples, like the imagine fuzzer's,
  and the generator's weight rises until every measured seed clears 30% per example.
- **R9, a shared body key** (Trust N2). A `join` whose `body_key` a live body holds is refused `duplicate_id`, naming
  `body_key`; a key is free again once its body leaves.
- **R10, resting bodies** (Physics F5). When the cells under a body change, it re-rests by the rule items use. Falling
  does no harm until body physics.
