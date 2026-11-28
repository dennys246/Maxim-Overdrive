---
version: 1
id: O76
slug: maxim-s-issue-is-the-one-owner-of-a-maxim-item-s-status
title: Maxim's issue is the one owner of a Maxim item's status (owner, 2026-11-23).
date: '2026-11-23'
legacy:
  rows:
  - log: boundaries
    position: 39
who: owner
owner_section: []
---
**Maxim's issue is the one owner of a Maxim item's status (owner, 2026-11-23).** A Phase 3 row cites the issue or PR by number and states only which release holds the fix and which release the lock is on. It never restates Maxim's discussion, which drifts within a day (lesson 39). The automated check of each cited `#n` and draft `file::symbol` against Maxim's `origin/main` is deferred to backlog B48, and is kept out of the drift job, so that job stays a dependency signal.
