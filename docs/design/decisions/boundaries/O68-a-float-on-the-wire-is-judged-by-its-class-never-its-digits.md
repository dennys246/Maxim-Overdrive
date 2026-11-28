---
version: 1
id: O68
slug: a-float-on-the-wire-is-judged-by-its-class-never-its-digits
title: A float on the wire is judged by its class, never its digits (author, 2026-11-22; awaiting the owner).
date: '2026-11-22'
legacy:
  rows:
  - log: boundaries
    position: 31
who: author
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §9.1
---
**A float on the wire is judged by its class, never its digits (author, 2026-11-22; awaiting the owner).** Godot 4.7.2's `String.to_float` isn't correctly rounded (about half of all literals read to another double than Python's; values below about 1e-292 read as 0, measured), and the server's JSON holds no float (O62), so both decoders agree on a float's class (finite, past the largest double, or `not_int` where integers are due) and the shared fixtures compare that alone. A correctly rounded conversion in GDScript was the alternative. A contract call made in step 7's fold, for the owner to confirm or overrule.
