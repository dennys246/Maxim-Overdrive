---
version: 1
id: O70
slug: guest-text-holds-no-run-of-more-than-two-characters-that
title: Guest text holds no run of more than two characters that draw nothing, and U+1D159 is listed as one (owner, 2026-11-23; step 7 review T4-S1, N-N2).
date: '2026-11-23'
legacy:
  rows:
  - log: boundaries
    position: 33
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §5.3
amends:
- O65
---
**Guest text holds no run of more than two characters that draw nothing, and U+1D159 is listed as one (owner, 2026-11-23; step 7 review T4-S1, N-N2).** A run of spaces and blanks carried about 4.8 hidden bits a character at any length ("hi", 496 of them and "!" hid about 2,390 bits). Capped at two, a gap between visible characters holds at most about 9.8 bits (29 such characters, measured on Python 3.12), so the channel is bounded, not closed. U+1D159 MUSICAL SYMBOL NULL NOTEHEAD draws nothing though no Unicode property or name says so; it goes in a hand-kept list (`text_tables.NO_INK`), re-checked on a Unicode upgrade, and is treated as a blank: never a message's only ink, and counted in a run. Amends O65.
