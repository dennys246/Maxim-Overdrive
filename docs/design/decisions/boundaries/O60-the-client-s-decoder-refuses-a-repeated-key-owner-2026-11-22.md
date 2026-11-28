---
version: 1
id: O60
slug: the-client-s-decoder-refuses-a-repeated-key-owner-2026-11-22
title: The client's decoder refuses a repeated key (owner, 2026-11-22).
date: '2026-11-22'
legacy:
  rows:
  - log: boundaries
    position: 23
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §9.1
---
**The client's decoder refuses a repeated key (owner, 2026-11-22).** Godot 4.7.2's `JSON` keeps the last of a repeated key silently (measured), so after it parses a header, a pass over the known-valid text refuses a repeated key, compared decoded, so both decoders refuse the repeated-key fixture.
