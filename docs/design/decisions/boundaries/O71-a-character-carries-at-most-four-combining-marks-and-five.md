---
version: 1
id: O71
slug: a-character-carries-at-most-four-combining-marks-and-five
title: A character carries at most four combining marks, and five invisible joiner marks are listed (owner, 2026-11-23; review E-S1, TW-S1).
date: '2026-11-23'
legacy:
  rows:
  - log: boundaries
    position: 34
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §5.3
amends:
- O70
---
**A character carries at most four combining marks, and five invisible joiner marks are listed (owner, 2026-11-23; review E-S1, TW-S1).** O70 was ruled on the author's false claim that capping blank runs bounded guest text's hidden channel: marks (Mn, Me) stack without limit, so "h", 497 of them and "i!" hid about 4,805 bits (measured), and a mark on a space ended a blank run. Now at most four marks follow one character, counted after NFC, a number measured: the tallest stack in 533 UDHR translations is four (Burmese, once; 349 stacks of three), as is pointed Hebrew with a cantillation mark. A mark neither ends a blank run nor starts one. U+2D7F, U+1107F, U+11A47, U+11A99 and U+11F42, joiners that draw nothing and no property marks, join `NO_INK` and are refused. What stays open, as upper bounds on Python 3.12: about 43 bits per visible character (four of 1,706 marks) and 95 per gap, so "hi!" hides at most about 508 bits; bounded, not closed. Amends O70.
