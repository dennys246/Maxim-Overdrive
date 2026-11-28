---
version: 1
id: O65
slug: guest-text-refuses-every-default-ignorable-code-point-owner
title: Guest text refuses every default-ignorable code point (owner, 2026-11-22; amends O61; step 7 review T-B2, E-S4).
date: '2026-11-22'
legacy:
  rows:
  - log: boundaries
    position: 28
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §5.3
---
**Guest text refuses every default-ignorable code point (owner, 2026-11-22; amends O61; step 7 review T-B2, E-S4).** O61's joiners stay as ruled. Beyond them, one U+FE0E or U+FE0F right after a character with text and emoji forms passes (a red heart), and every other default-ignorable code point is refused: variation selectors, U+034F, Hangul fillers, the Mongolian selectors. A message that draws nothing (spaces, blanks such as U+2800) is refused. The tables come from Unicode 16.0's data, committed with their version.
