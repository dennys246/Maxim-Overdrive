---
version: 1
id: O9
slug: a-reply-s-content-may-only-make-it-land-later-never-earlier
title: A reply's content may only make it land later, never earlier.
date: '2026-11-16'
legacy:
  rows:
  - log: npcs_and_sem
    position: 10
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §4.2, §4.7
---
**A reply's content may only make it land later, never earlier.** The substrate schedules the earliest onset from what the body knows, and logs it. Content (a dispreferred answer, a long one) may add delay, capped in `thought_budget.yaml` and counted against the session's dilation budget; it may never pull the onset earlier, since that would rewrite a logged time. Resolves BF2-2 against TB2-S5.
