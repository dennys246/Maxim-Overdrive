---
version: 1
id: O259
slug: the-gateway-launches-and-pairs-by-its-own-rules
title: "The gateway's launch and channel rules are its own, not the worker's: `Popen` with `-I`, the worker codec's framing without `actor_id` or its pairing (author, 2026-12-22)."
date: '2026-12-22'
who: author
owner_section:
- log: inference_gateway
  path: docs/design/inference_gateway.md
  cell: §2, §3
---
**The gateway's launch and channel rules are its own, not the worker's: `Popen` with `-I`, the worker codec's framing
without `actor_id` or its pairing (author, 2026-12-22).** Errata to the text O240 accepted, carrying part 0's AD-S7
(`reviews/agents_design/delta1_architecture.md`, deferred to this step) and Exec S1. Part 0 moved the worker's process
and codec into `agent_channel.md` (O242), and IG's two links to it then imported rules that contradict the gateway:

- **§2 said a gateway is spawned "like a worker": `spawn`, `-I`.** A worker is now started with `subprocess.Popen` over a
  `socket.socketpair()`, run `-s -P`, never `-I` (it would ignore `PYTHONHASHSEED`) and never `multiprocessing` (its
  `recv()` unpickles; the scans ban it in `simcore.host` and `simcore.adapters`). The gateway now takes `Popen` and the
  socket pair, and keeps `-I`: only workers take a `PYTHONHASHSEED` (`boundaries.md` §6.3), so `-E` costs it nothing.
- **§3 said "the worker codec's rules apply".** `agent_channel.md` §4 requires `actor_id` on every frame, and §5 allows
  one message outstanding and calls a frame answering nothing a violation. A gateway carries many attempts at once and
  takes a `cancel` while its `dispatch` is out, so a codec built from that link would kill it on the first concurrent
  dispatch or any cancel. IG §3 now takes §4's framing and encodings only, with the gateway codec's own `codec_version`
  and no `actor_id`, and its binding rules replace §5's pairing.

The worker's launch arguments (part 2's `--limits`, O254) stay `agent_channel.md`'s; IG doesn't restate them. To keep
IG within its word budget (O22), restatements were cut: §3's `open` check now cites §7's class rules instead of
repeating two of them, which also gives §7's third, the private-address refusal (O232), its code,
`error(endpoint_refused)`, where IG named none; §5's O231 sentence keeps the ruling and drops its reasoning (in O231), §7 drops
what `player_text` refuses (`npcs_and_sem.md` §6.6's), and §1, §4 and §6 lose a clause each. No other contract moves.
