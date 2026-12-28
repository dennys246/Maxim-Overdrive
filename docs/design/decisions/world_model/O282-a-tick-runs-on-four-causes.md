---
version: 1
id: O282
slug: a-tick-runs-on-four-causes
title: 'A tick runs on four causes, and a per-tick store law runs it only while its store holds a row (owner, 2026-12-24).'
date: '2026-12-24'
who: owner
owner_section:
- log: world_model
  path: docs/design/sim_core.md
  cell: §4
amends:
- O195
---
**A tick runs on four causes, and a per-tick store law runs it only while its store holds a row (owner,
2026-12-24).** Source: the owner, relayed by the coordinating session: "agreed with your recommendations on all six",
the coordinator's recommendation for the rule, found building 5b PR (3b). Tissue and warmth are per-tick laws that
write only `body_points` fields. Under 5a's rule, any per-tick law made every tick run, so a world with no body would
have published a frame every tick. The 3b session's first rule (runs while any body row exists) was replaced by this
one.
- Tick T runs, publishing its frame, if any of these holds: (1) a record, applied or refused; (2) physics is due;
  (3) a per-tick store law is due at T and its store holds at least one row; (4) a store's declared busy predicate
  is true (today `BodyState.busy`). Otherwise it is quiet.
- A per-tick law with no store keeps the every-tick behaviour O195 item 3 assumed.
- Stated once, in `sim_core.md` §4; tile §4 links to it and keeps no list of its own.
- **Amends O195 item 3**, whose amended clause refused "a per-tick law that writes outside the cells … until 5b
  gives such a law a store token". 5b gives it one, so such a law is admitted. It runs a tick only under cause (3),
  never on every tick.
