# Slice 2, session 7's change: pre-push review

Round 1 on `1ced340b` (the voices grounded in a typed snapshot, `session7.md`): four independent readers, each in its
own export without the sealed set, Executor, Architecture, Wire integrity, and Determinism and replay. No BLOCKER.
Statuses below are the author's, pending the delta round's reviewer.

| Id | Lens | Finding | Fold | Status |
|---|---|---|---|---|
| A-S1 | Architecture | `Sim`: state, target and refuge in three fields nothing made agree; one set alone told a voice "the None is burning" | one frozen `npc.Doing` checked in `__post_init__`; `vendor_state` a property; `grounding.VendorNow` holds the `Doing`; the "safety" fallback gone | fixed (author) |
| A-S2 | Architecture | `AiNow.exposure` is not among the AI's inputs | named in `AiNow`'s docstring as the one count its data center keeps; a test holds each snapshot to its speaker's fields | fixed (author) |
| A-S3 | Architecture | lesson 46's amendment credits the snapshot with the body-state drop, measured with three levers changed at once | a second run, one lever at a time: the persona drives it, the snapshot drives the refuge; lesson and record say so | fixed (author) |
| A-N1 | Architecture | refuge names in three places; `decide` computes the refuge twice | a test holds `REFUGES` to `REFUGE_WORDS`; `decide` computes the name once | fixed (author) |
| A-N2, D-N2, W4 | three lenses | the import guard didn't name `grounding`, nor `ai`, `data_center`, `tank`, `room`, `rack` | the guard covers both and all of them | fixed (author) |
| A-N3 | Architecture | `vendor_now` built from seven positional arguments | keyword arguments, both snapshots | fixed (author) |
| W1 | Wire integrity | the counts had no kept output | scripts, prompts and outputs in `.worktrees/_durable/slice2_session7/`, cited | fixed (author) |
| W2 | Wire integrity | the AI's prompts changed and were never measured | measured old against new, 20 lines each in three situations: no invented spray either way; the tank named in 15 of 60 | fixed (author) |
| W3 | Wire integrity | when two vendor changes share a tick isn't said | the record says: only within reach of a fire at first sight; none in sessions 5, 6 or the fixture | fixed (author) |
| W5 | Wire integrity | a bark in the tick the core falls under the warning omits the temperature | true and harmless: the bark tells the core only while it is over the warning | rejected (author): the fact is true at that tick |
| D-N1 | Determinism | "derived, outside the digest" held only by review | the reviewer's poison run as a test: target and refuge rewritten every tick, the same end digest | fixed (author) |
| D-N3 | Determinism | `decide` computes the refuge twice | as A-N1 | fixed (author) |
| D-note | Determinism | line counts from session 7 on aren't one-for-one with sessions 1 to 6 | said in `session7.md` | fixed (author) |
| E-S1 | Executor | the doused fire and the aim kept every tick had no guard | a real douse through the fire's step; `_vendor_becomes` keeping a flipped refuge with no event | fixed (author) |
| E-S2 | Executor | no test that every state has words; a missing one raises on the tick thread | every `NPC_STATES` and `ai.STATES` state, parametrized | fixed (author) |
| E-S3 | Executor | "each went red" was false for the empty tank and the fires | tests for both; the record lists every mutation that now goes red | fixed (author) |
| E-N1 | Executor | the "safety" fallback hid a lost refuge | gone with A-S1 | fixed (author) |
| E-N2 | Executor | the tests' event dicts are dead beyond `"what"` | kept: they are what the server is handed in play | rejected (author) |

Each fold's guard was proven by mutation: the reviewers' five surviving mutants (tank always full, doused without its
fire, aim kept only on a change, `spray_room` without words, fires always none) and three more (the derived refuge fed
back into the walk, `Doing` unchecked, an AI snapshot field its rules lack) each turn a test red. Reports:
`<scratchpad>/s7_review_{exe,arch,wire,det}.md`, copied to `.worktrees/_durable/slice2_session7/`.
