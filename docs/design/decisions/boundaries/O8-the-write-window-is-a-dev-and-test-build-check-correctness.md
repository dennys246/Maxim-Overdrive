---
version: 1
id: O8
slug: the-write-window-is-a-dev-and-test-build-check-correctness
title: The write window is a dev and test-build check; correctness rests on structure.
date: '2026-11-16'
legacy:
  rows:
  - log: boundaries
    position: 20
who: owner
owner_section: []
amended_by_external:
- path: docs/design/reviews/docs_contracts/rulings.md
  ruling: '50'
---
**The write window is a dev and test-build check; correctness rests on structure.** Only the applier and the physics laws hold the write handle. The window's ownership check, and a reference-count check at window exit that finds any surviving view, run in dev and test builds, as engine job-safety checks do. A shipped build doesn't copy frames at exit: measured at about 5.7 ms against a 5 ms tick.
