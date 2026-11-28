---
version: 1
id: O62
slug: the-server-s-json-carries-integers-only-owner-2026-11-22
title: The server's JSON carries integers only (owner, 2026-11-22).
date: '2026-11-22'
legacy:
  rows:
  - log: boundaries
    position: 25
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §9.1
---
**The server's JSON carries integers only (owner, 2026-11-22).** Every number the server writes is a whole number within O59's pin: quantities travel in integer units (µm, mm, ticks) or as a [num, den] pair, never as a float. The server's encoder refuses a float; the client refuses any number literal with `.`, `e` or `E` (`not_int`; as `protocol`, `bad_version`). It follows from the integer clock and the integer wire quantities, and removes float-formatting differences between Python and Godot from the wire.
