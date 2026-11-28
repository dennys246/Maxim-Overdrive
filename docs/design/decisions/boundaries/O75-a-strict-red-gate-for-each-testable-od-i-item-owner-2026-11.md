---
version: 1
id: O75
slug: a-strict-red-gate-for-each-testable-od-i-item-owner-2026-11
title: A strict red gate for each testable OD-I item (owner, 2026-11-23; planning after `v0.1.0`).
date: '2026-11-23'
legacy:
  rows:
  - log: boundaries
    position: 38
who: owner
owner_section: []
---
**A strict red gate for each testable OD-I item (owner, 2026-11-23; planning after `v0.1.0`).** OD-I1, OD-I3 and OD-I6, each fixed in Maxim but in no release Overdrive locks, get a strict red gate that runs against the locked pymaxim. The weekly drift job installs the newest release, so the gate turns red there the week a release carries the fix, and that is the signal to move the lock. A gate flips and is removed when the lock moves past the fix.
