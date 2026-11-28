---
version: 1
id: O14
slug: guest-sessions-with-real-maxim
title: Guest sessions with real Maxim
date: '2026-11-16'
legacy:
  rows:
  - log: npcs_and_sem
    position: 16
who: owner
owner_section:
- log: npcs_and_sem
  path: docs/design/npcs_and_sem.md
  cell: §5.2, §12.1
amended_by_external:
- path: docs/design/reviews/docs_contracts/rulings.md
  ruling: '45'
---
*(Text edited 2026-11-17 to match Maxim's answer on redaction; §12.1 item 1.)* **Guest sessions with real-Maxim NPCs wait for five gates** (replaces §12.1 item 1's single prompt test): the worker process (O13); a no-effect test (no file reads or writes, sockets or spawns outside the agent home); a dialogue-level bypass test (prefetch, the short-question shortcut as a regression target since Maxim deleted it, #1689, the parse-failure template, phrase commands); line separators refused in `speak` (U+2028 and U+2029 may forge prompt headers; a related Maxim issue is a private advisory, OD-I5); and memory provenance by speaker with a purge path.
