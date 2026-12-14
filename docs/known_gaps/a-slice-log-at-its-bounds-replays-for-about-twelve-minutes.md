---
version: 1
id: a-slice-log-at-its-bounds-replays-for-about-twelve-minutes
slug: a-slice-log-at-its-bounds-replays-for-about-twelve-minutes
title: A slice log at its data's bounds replays for about twelve minutes.
date: '2026-12-14'
kind: performance
gate: 'none: the slices read only logs their own server wrote'
closes_at: 'an unattended reader of slice logs it did not write; step 10 deletes both spikes otherwise (O135)'
---
**A slice log at its data's bounds replays for about twelve minutes.** O135 bounds a slice log at two hours of play
(72,000 ticks), which on the shipped data replays in about 3.4 minutes. The data's `body.substeps` may be anything up to
its bound of 64, and at 64 a tick costs about 3.5 times as much: about 4.3 minutes at the delta 5 machine's load, about
12 minutes on delta 4's per-tick figure (slice 2's build review, delta 5, Trust NIT1, measured 2026-12-14). Nothing
crashes or grows memory; the cost is time. A session at the bound replays to its digest in 42 s (slice 2) and 59 s
(slice 1) on the shipped data (delta 5, Executor). No reader today takes a log it did not write. Recorded under O135.
