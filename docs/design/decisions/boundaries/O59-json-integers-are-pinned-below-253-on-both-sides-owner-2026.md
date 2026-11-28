---
version: 1
id: O59
slug: json-integers-are-pinned-below-253-on-both-sides-owner-2026
title: JSON integers are pinned below 2⁵³, on both sides (owner, 2026-11-22).
date: '2026-11-22'
legacy:
  rows:
  - log: boundaries
    position: 22
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §9.1
---
**JSON integers are pinned below 2⁵³, on both sides (owner, 2026-11-22).** Measured on Godot 4.7.2, `JSON.parse` reads 9007199254740992 and 9007199254740993 as one double, so "at most 2⁵³" let 2⁵³ + 1 through a double-based reader. Python refuses a magnitude of 2⁵³ or more; Godot refuses a parsed magnitude of 2⁵³ or more, which 2⁵³ + 1 rounds to. Fixtures: 2⁵³ − 1 accepted, 2⁵³ and 2⁵³ + 1 refused.
