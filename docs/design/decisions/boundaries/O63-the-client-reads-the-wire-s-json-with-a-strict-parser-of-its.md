---
version: 1
id: O63
slug: the-client-reads-the-wire-s-json-with-a-strict-parser-of-its
title: The client reads the wire's JSON with a strict parser of its own (owner, 2026-11-22; step 7 review E-S1, W-S1, C-S1).
date: '2026-11-22'
legacy:
  rows:
  - log: boundaries
    position: 26
who: owner
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §9.1
---
**The client reads the wire's JSON with a strict parser of its own (owner, 2026-11-22; step 7 review E-S1, W-S1, C-S1).** Godot 4.7.2's `JSON` accepts leading zeros, trailing commas and raw control characters and stops at a NUL (measured), and patching it with text scans missed cases twice. A GDScript parser of RFC 8259 with the wire's rules built in (O59, O60, depth 32, UTF-8 held to the standard) replaces it, and one hostile corpus in the shared fixtures is judged alike by both decoders, code for code. Wire names are printable ASCII on both sides, so neither needs Unicode tables.
