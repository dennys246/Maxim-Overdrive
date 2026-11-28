---
version: 1
id: O61
slug: guest-text-lets-zwnj-and-zwj-through-only-between-two
title: Guest text lets ZWNJ and ZWJ through only between two visible characters (owner, 2026-11-22; TB-N5).
date: '2026-11-22'
legacy:
  rows:
  - log: boundaries
    position: 24
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §5.3
---
**Guest text lets ZWNJ and ZWJ through only between two visible characters (owner, 2026-11-22; TB-N5).** Never first or last, never doubled, never beside another format character; every other format character (bidi controls, zero-width space, BOM, tag characters) is refused, and NFC runs before the length cap. Persian, Indic conjuncts and emoji sequences keep working, and zero-width runs that could carry hidden bits are refused; tag-sequence flags are refused with the tag characters.
