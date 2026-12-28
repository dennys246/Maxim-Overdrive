---
version: 1
id: replay-cannot-see-whether-a-tick-ran-or-was-quiet
slug: replay-cannot-see-whether-a-tick-ran-or-was-quiet
title: Replay cannot see whether a tick ran or was quiet, so frame sequence numbers can drift while it reports exact.
date: '2026-12-24'
kind: trust boundary
gate: 'none: the run decision is in no logged or digested value, so no replay check can fail on it (owner, 2026-12-24, O282)'
closes_at: 'the next intent-log or digest version change (6.0b''s raw-4): the tick line or the digest carries whether the tick ran'
---
**Replay cannot see whether a tick ran or was quiet, so frame sequence numbers can drift while it reports exact.**
`sim_core.md` §4's four causes (O282) decide whether a tick runs and publishes a frame. Nothing records that decision.
It isn't a digest member. A quiet tick's tick line says `published`, like any tick that returned a report, and its
digest is the state at rest, which a run that changed nothing would leave too. A frame's sequence number counts the
ticks that ran, so a run rule that differs between recording and replay moves every later sequence number. The
replay still compares equal.
Measured on `tests/_log.py`'s 74-tick session (no needs, tissue alone, so the five ticks with no record, no physics and
no row are quiet): recorded under O282, it publishes 69 frames. Replayed with cause (3) planted to hold on every tick,
it publishes 74, five frames more by tick 74, and `replay` reports `exact` over all 74 ticks (probe kept with the
build's evidence). A frame id is a tick (tile §4), and neither the wire nor the SEM bridge reads `sequence` (searched
`simcore/protocol`, `adapters/sem`), so no reader is misled today. The drift reaches the first one that counts frames.
The owner ruled it a Known gap, closed at the next format change that can carry the bit.
