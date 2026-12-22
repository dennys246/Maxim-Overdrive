---
version: 1
id: O257
slug: anthropic-moves-into-the-maxim-extra
title: "`anthropic` moves from the `dev` extra into the `maxim` extra (owner, 2026-12-21)."
date: '2026-12-21'
who: owner
owner_section:
- log: inference_placement
  path: docs/design/inference_placement.md
  cell: "§2.2"
---
**`anthropic` moves from the `dev` extra into the `maxim` extra (owner, 2026-12-21).** Source: the openai lock's
review (Architecture A4): `inference_placement.md` §2.2 names three transports, and `anthropic`'s SDK was declared
only in `dev`, for stage 1b's C2, so an install of `.[maxim]` without `dev` could build `openai_compatible` but not
the `anthropic` transport, the gap O256 closes for `openai`. The owner: "move anthropic into the maxim extra too"
(2026-12-21, to the openai lock session). This record is the ruling. The floor stays `>=2.16`, C2's, above pymaxim
1.3.5's `llm-anthropic` floor (`>=0.40.0`). The move changes no lockfile line: `anthropic==2.16.0` was
already locked, via this package's own requirements. C2 still imports it, since the gate installs both extras. `maxim_peer`, the third
transport, needs no SDK beyond pymaxim's own.
