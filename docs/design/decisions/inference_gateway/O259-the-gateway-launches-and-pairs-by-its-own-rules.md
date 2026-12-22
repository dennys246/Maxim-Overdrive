---
version: 1
id: O259
slug: the-gateway-launches-and-pairs-by-its-own-rules
title: "The gateway's launch and channel rules are its own, not the worker's: `Popen` with `-I`, the worker codec's framing without `actor_id` or its pairing, and the gateway's own order rules (author, 2026-12-22)."
date: '2026-12-22'
who: author
owner_section:
- log: inference_gateway
  path: docs/design/inference_gateway.md
  cell: §2, §3
---
**The gateway's launch and channel rules are its own, not the worker's: `Popen` with `-I`, the worker codec's framing
without `actor_id` or its pairing, and the gateway's own order rules (author, 2026-12-22).** Errata to the text O240
accepted, carrying part 0's AD-S7 and Exec S1 (`reviews/agents_design/`), deferred to this step. Part 0 moved the
worker's process and codec into `agent_channel.md` (O242), and IG's two links to it then pointed at rules that
contradict the gateway (`reviews/ig_worker_errata/`):

- **§2 said a gateway is spawned "like a worker": `spawn`, `-I`.** A worker is started with `subprocess.Popen` over a
  `socket.socketpair()`, run `-s -P`, never `-I` (it would ignore `PYTHONHASHSEED`) and never `multiprocessing`
  (whose `recv()` unpickles). A gateway now takes `Popen`, the socket pair and the worker's handling of the pair's
  ends (passed alone, the host's copy closed, reaped), and keeps `-I`: only workers take a `PYTHONHASHSEED`
  (`boundaries.md` §6.3).
- **§3 said "the worker codec's rules apply (`agent_channel.md` §4)".** §4 requires `actor_id` on every frame, and
  "the worker codec's rules" reads as taking §5's one message outstanding too, under which a gateway dies on its
  second concurrent `dispatch` or any `cancel`. IG §3 now takes §4's framing and encodings with no frame-level
  `actor_id` and its own `codec_version`, 1, and states its own order rules: a frame answering nothing, a kind sent
  the wrong way, any `chunk`, and an unknown kind, field or version are protocol errors, and on EOF the host reads
  every whole frame received before declaring the gateway dead.
- **The `open` check** cites §7's address and `cleartext` checks for the class, not its proxy rule. §7's
  private-address refusal (O232) had no code: a failure at any resolved address is `error(endpoint_refused)`, down
  for the session (§4), and a failed lookup is `error(transport_unavailable)`. Whether that error, or any but the two
  session-down codes, counts toward `max_failed_starts` stays unsaid, as on main: the owner sent start counting to
  part 6 (2026-12-22).
- **§2 states the environment is an allowlist** and a `pong` must echo a `ping` sent and not yet answered (§3).

Cuts hold IG at its budget (O22): reasons whose rule stands without them (among them the unset-`HOME` fallback,
`agent_channel.md` §3's), the Status line's history and Phase 5 note (O28), §9's back-pointer, an example, and
restatements of O231's reasoning and of what `player_text` refuses (`npcs_and_sem.md` §6.6's).
