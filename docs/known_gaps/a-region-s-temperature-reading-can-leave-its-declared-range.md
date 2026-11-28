---
version: 1
id: a-region-s-temperature-reading-can-leave-its-declared-range
slug: a-region-s-temperature-reading-can-leave-its-declared-range
title: A region's temperature reading can leave its declared range.
date: unknown
legacy:
  position: 16
  group: '**Known gaps (tracked, not gated yet):**'
kind: physics
gate: unknown
closes_at: Phase 1's fires that go out when their fuel is gone, before the exit is gated (`docs/roadmap.md`)
---
**A region's temperature reading can leave its declared range.** `RegionInstrument` declares
`temperature_max` as [-273, 6000] °C, but the fuel gap lets legal fires drive cells far past that (about 4×10⁵ °C
after 60 turns of a 500 kW fire, once the crate has burned away). The reading isn't clipped, because clipping
would hide the gap; the fuel model is the fix.
