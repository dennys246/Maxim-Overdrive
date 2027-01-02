---
version: 1
id: O301
slug: the-composed-window-closes-o290-s-limit
title: "`fire_solid.md`: the composed window closes O290's limit; mid-window fuel reads wait for PR (4b) (owner, 2027-01-02)."
date: '2027-01-02'
who: owner
owner_section:
- log: fire_model
  path: docs/design/fire_solid.md
  cell: "§1.1"
amends:
- O290
---
**`fire_solid.md`: the composed window closes O290's limit; mid-window fuel reads wait for PR (4b) (owner,
2027-01-02).** Source: the owner, "agreed with your recommendations on both" (2027-01-02, relayed by the coordinating
session), answering 6.0b PR (4a)'s round 1 (`reviews/fuel_objects/window_4a_wire.md`, W4; `window_4a_concurrency.md`,
C1; `window_4a_architecture.md`, A2). O290 is unchanged; this record amends its limit. **W4:** O290 said no ownership
scan sees `FuelStore.commit` until PR (4). PR (4a) removes the public `draft` and `commit`: the store changes only
inside `FuelStore.drafting`, its own write window (one owner, commit or roll back), which `World.writing` holds around
the grid's and which `tests/test_ownership.py` names as a window owner, so code that keeps a store it built can no
longer change it outside a window except by reflection, which no scan here sees (`docs/plans/checklists.md`, "The
store's state, beyond its source scan");
`tests/test_fuel_objects.py::test_the_stores_tables_and_version_change_only_in_its_commit` holds where `fuel.py` writes
its tables, version and draft, and `FuelStore` is `final`. **C1/A2:** readers inside a tick keep reading the committed
store, as before; reading the draft's tables waits for PR (4b), when `imagine` first inserts fuel mid-tick, and is
tested there on the real path, not by planting a draft in 4a (`docs/plans/checklists.md`, "Mid-tick fuel").
**Rejected:** exposing the draft to in-window readers in 4a, where nothing inserts fuel mid-tick, so no shipped path
could test it.
