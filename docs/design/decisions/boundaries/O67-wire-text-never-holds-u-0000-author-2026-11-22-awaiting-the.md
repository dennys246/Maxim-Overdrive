---
version: 1
id: O67
slug: wire-text-never-holds-u-0000-author-2026-11-22-awaiting-the
title: Wire text never holds U+0000 (author, 2026-11-22; awaiting the owner).
date: '2026-11-22'
legacy:
  rows:
  - log: boundaries
    position: 30
who: author
owner_section:
- log: boundaries
  path: docs/design/boundaries.md
  cell: §9.1
---
**Wire text never holds U+0000 (author, 2026-11-22; awaiting the owner).** Godot 4.7.2 can't hold U+0000 in a String (measured: it becomes U+FFFD), so the two decoders can't read such text alike; both refuse it (`bad_json`) and the server's encoder never writes it. A contract call made in step 7's fold to keep O63's code-for-code parity, for the owner to confirm or overrule.
