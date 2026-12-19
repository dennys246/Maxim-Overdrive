# Slice 2, session 7's change: pre-push review

Round 1 on `1ced340b` (the voices grounded in a typed snapshot, `session7.md`): four independent readers, each in its
own export without the sealed set, Executor, Architecture, Wire integrity, and Determinism and replay. No BLOCKER.
Statuses below were set by the delta round's reviewer, reading `bda24503`: every row fixed, both rejections upheld.

| Id | Lens | Finding | Fold | Status |
|---|---|---|---|---|
| A-S1 | Architecture | `Sim`: state, target and refuge in three fields nothing made agree; one set alone told a voice "the None is burning" | one frozen `npc.Doing` checked in `__post_init__`; `vendor_state` a property; `grounding.VendorNow` holds the `Doing`; the "safety" fallback gone | fixed |
| A-S2 | Architecture | `AiNow.exposure` is not among the AI's inputs | named in `AiNow`'s docstring as the one count its data center keeps; a test holds each snapshot to its speaker's fields | fixed |
| A-S3 | Architecture | lesson 46's amendment credits the snapshot with the body-state drop, measured with three levers changed at once | a second run, one lever at a time: the persona drives it, the snapshot drives the refuge; lesson and record say so | fixed |
| A-N1 | Architecture | refuge names in three places; `decide` computes the refuge twice | a test holds `REFUGES` to `REFUGE_WORDS`; `decide` computes the name once | fixed |
| A-N2, D-N2, W4 | three lenses | the import guard didn't name `grounding`, nor `ai`, `data_center`, `tank`, `room`, `rack` | the guard covers both and all of them | fixed |
| A-N3 | Architecture | `vendor_now` built from seven positional arguments | keyword arguments, both snapshots | fixed |
| W1 | Wire integrity | the counts had no kept output | scripts, prompts and outputs in `.worktrees/_durable/slice2_session7/`, cited | fixed |
| W2 | Wire integrity | the AI's prompts changed and were never measured | measured old against new, 20 lines each in three situations: no invented spray either way; the tank named in 15 of 60 | fixed |
| W3 | Wire integrity | when two vendor changes share a tick isn't said | the record says: only within reach of a fire at first sight; none in sessions 5, 6 or the fixture | fixed |
| W5 | Wire integrity | a bark in the tick the core falls under the warning omits the temperature | true and harmless: the bark tells the core only while it is over the warning | rejected: the fact is true at that tick (upheld) |
| D-N1 | Determinism | "derived, outside the digest" held only by review | the reviewer's poison run as a test: target and refuge rewritten every tick, the same end digest | fixed |
| D-N3 | Determinism | `decide` computes the refuge twice | as A-N1 | fixed |
| D-note | Determinism | line counts from session 7 on aren't one-for-one with sessions 1 to 6 | said in `session7.md` | fixed |
| E-S1 | Executor | the doused fire and the aim kept every tick had no guard | a real douse through the fire's step; `_vendor_becomes` keeping a flipped refuge with no event | fixed |
| E-S2 | Executor | no test that every state has words; a missing one raises on the tick thread | every `NPC_STATES` and `ai.STATES` state, parametrized | fixed |
| E-S3 | Executor | "each went red" was false for the empty tank and the fires | tests for both; the record lists every mutation that now goes red | fixed |
| E-N1 | Executor | the "safety" fallback hid a lost refuge | gone with A-S1 | fixed |
| E-N2 | Executor | the tests' event dicts are dead beyond `"what"` | kept: they are what the server is handed in play | rejected (upheld: sessions 5, 6 and the fixture never put two vendor changes in one tick) |

Each fold's guard was proven by mutation: the reviewers' five surviving mutants (tank always full, doused without its
fire, aim kept only on a change, `spray_room` without words, fires always none) and three more (the derived refuge fed
back into the walk, `Doing` unchecked, an AI snapshot field its rules lack) each turn a test red. Reports:
`<scratchpad>/s7_review_{exe,arch,wire,det}.md`, copied to `.worktrees/_durable/slice2_session7/`.

## Delta round

On the fold, `1ced340b` to `bda24503`: no BLOCKER. D1 (SHOULD-FIX, `grounding.py::_burning`): which fires burn was read
from the simulation under no test; `return ()` left the suite green. Folded: the fleeing vendor's prompts must name the
burning dumpster (red under that mutant). D2 (NIT): "the snapshot alone" and "did nothing" overstated one sample per
cell with the snapshot and the instruction changed together; reworded in `session7.md` and lesson 46. D3 (NIT): the
AI's 15 of 60 tank lines sit 13 in one situation; `session7.md` gives the split. D4 (note): a bad `npc.Doing` would
raise on the tick thread; every constructor was traced and none can on a shipped path, and replays of sessions 5 and 6
and the fixture agree. Report: `.worktrees/_durable/slice2_session7/s7_delta_review.md`.
