---
version: 1
id: O199
slug: slice-2-fixes-its-bugs-before-session-2-and-re-baselines
title: Slice 2's first session found bugs, not tuning; they are fixed in one reviewed pass before session 2, which is played untuned as the new baseline (owner, 2026-12-17).
date: '2026-12-17'
who: owner
owner_section: []
---
**Slice 2's first session found bugs, not tuning; they are fixed in one reviewed pass before session 2, which is
played untuned as the new baseline (owner, 2026-12-17).** Session 1, the owner's untuned baseline (log
`20261217T222148.jsonl`, replaying on 994de1d), showed that the data center's AI could not be reached. All 8 of the
player's lines went to the vendor. In front of the window the AI hears at 0 of 221 floor points, because the say
intent names no listener and the server guessed one by distance (`spikes/slice2/slice2_server/hearing.py`). The
session also showed:
- none of the 8 lines mapped to a request;
- the vendor fled into the burning dumpster and stayed pinned there for at least 105 s, because its movement has no
  way around an obstacle and its safe spot is past that fire;
- it switched between flee and warn 6 times in 3 s, because its threshold has no hysteresis;
- nothing showed the player who had heard them.

Three parallel reviews (session forensics, the talk pipeline's code, and Maxim at fb34a4b0d; kept in
`docs/design/reviews/slice2_build/session1_*.md`) traced the root cause
to an addressee that nothing in the stack decides. A tuning change, one value per session, can't fix any of this, so
the owner chose a fix pass:
- the say intent names its listener, chosen by the player;
- each listener has its own range, checked by the server;
- every say records and shows who heard it;
- the vendor's flee goes around obstacles, away from the fire, with hysteresis;
- tests sweep the floor the player uses.

The pass gets one review round and a delta, then the gate. Session 2 is then played untuned as the new baseline, and
the tuning log restarts from it. Lesson 78 records what week 2's tests missed. The Maxim side of the addressee
question goes to the upstream lane through the verdict (brief: the Phase 3 asks are not this lane's).
