---
version: 1
id: B14
slug: the-client-is-untrusted-input
title: The client is untrusted input
date: unknown
rule: The client is untrusted input
lands_with: Phase 1 step 5a (the hand-off from the network lane to the simulation lane)
status: done in part
done_in: 'PR #57'
---
Step 7 landed the server's refusal tests (`tests/test_host.py`: any `Origin` header, a wrong or reused token, a newer protocol, malformed and oversized messages, loopback only) and put asyncio's clock under the determinism scan, with the handshake deadline its one allowed use. Still review-held: a test that nothing from the transport but validated intent values reaches `World` (no wall-clock duration reaches the clock, including a websockets `ping()` round trip, which the scan can't see), which needs the dispatch to the simulation lane; and a per-world cap on heat sources and total power, so many valid `ignite`s on many regions stay bounded (one source per region today).
