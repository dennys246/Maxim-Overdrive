---
version: 1
id: O72
slug: no-ink-lists-every-character-that-draws-nothing-without-a
title: '`NO_INK` lists every character that draws nothing without a property saying so; names are not matched (author''s call, confirmed by the owner, 2026-11-23; review E-N1).'
date: '2026-11-23'
legacy:
  rows:
  - log: boundaries
    position: 35
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §5.3
---
**`NO_INK` lists every character that draws nothing without a property saying so; names are not matched (author's call, confirmed by the owner, 2026-11-23; review E-N1).** Matching BLANK or FILLER in a name caught U+2422 BLANK SYMBOL and seven gap fillers, whose chart glyphs are ink, so a Bhaiksuki manuscript's three gap fillers were refused as a run. The list now holds the braille blank, the hieroglyph blanks, Khitan's filler, U+1D159 and O71's joiners; a test holds every character named BLANK or FILLER to the list, the default-ignorables or a reviewed set of eight that draw, so an upgrade that adds one fails until it is sorted.
