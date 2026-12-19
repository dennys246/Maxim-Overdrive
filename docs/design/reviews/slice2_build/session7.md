# Slice 2, session 7

Part of slice 2's playtest record; the rules and the tuning log are in `playtests.md`.

## The change for session 7, before it is played

The owner chose grounding the voices (2026-12-18), as slice 2's last tuning change, after the owner read session 5's
vendor as "hamstrung with bugs on energy levels". The vendor has no energy: session 5's record found the voice told
three untrue things (`session5.md`), each a breach of lesson 46, which held only by attention:
- its persona said "tired", and the model spoke of its "energy" (4 of 16 lines);
- `voice.py::facts` told a fleeing vendor it ran "for the alley's mouth", while `npc._refuge` may pick the far end;
- an answer was told the vendor's (or the AI's) last change of state, kept by the server, which can be minutes old.

The change: each prompt's facts come from a typed snapshot of its speaker read from the simulation when the line is
asked for (`grounding.VendorNow`, `grounding.AiNow`), holding only what the speaker's rules hold, and the prompt says
that is all it knows. The vendor is also told its fires and whether it has water left (session 1: "maybe only one
use?"); the AI, its fan, its tank and the fires. The decision carries the refuge by name (`npc.refuge`), and the
simulation keeps what the vendor is doing as one checked value, `npc.Doing` (its state, the fire it is about, the refuge
it runs for), the fire and the refuge derived each tick and outside the digest. Two changes of a speaker's state in one
tick (a douse begun and done) make one line, about the state that stands. The persona drops "tired". No client change,
and none to what the simulation does: the rules, the logs and their replay are unchanged (the committed fixture still
MATCHES), and the client is untouched.

Each fact has a test in `tests/test_slice2_grounding.py`, and each test went red with its mechanism removed: the refuge
always the mouth, the answer from a snapshot taken at the last change, a line per event, the water, tank and fires facts
dropped or fixed, "tired" back in the persona, a state with no words, the doused fire lost, the vendor's aim kept only
on a change of state, and its target and refuge fed back into its walk (the first version's tests missed five of these;
the review found them, `session7_review.md`).

Measured before play, on the mini's `qwen2.5:3b`, each prompt built by the code itself (fe500f2's `voice.py` for the
old, this change's for the new), for the vendor idle, warning, fleeing to the far end, just doused, and answering
"how are you doing?" idle and "where are you going?" fleeing; 20 lines each, counted and never read. Body-state words
are a list (tired, energy, exhausted, hungry, sleepy, weary, beat, drained, rest; "rest" and "beat" can match other
senses, the same way in every column). The second run changes one lever at a time (the delta review's S3: the first
run changed three at once). Scripts, prompts and outputs: `.worktrees/_durable/slice2_session7/`.

| Vendor prompts | Lines naming a body state | "mouth" while fleeing to the far end |
|---|---|---|
| First run: old | 7 of 120 | 10 of 40 |
| First run: new | 0 of 120 | 0 of 40 |
| Second run: old (A) | 6 of 120 | 8 of 40 |
| Old facts, persona without "tired" (B) | 0 of 120 | 6 of 40 |
| Snapshot facts and the instruction, "tired" kept (C) | 7 of 120 | 0 of 40 |
| New (D) | 0 of 120 | 0 of 40 |

So the persona's "tired" is what made the vendor invent a body state, and the instruction not to say more had no
measurable effect on it (C, 7 against A's 6 of 120, one sample per cell); the snapshot facts, with the instruction (C),
are what put the vendor's flight in the right place. The AI's prompts, old against new, in its three situations (asked
for help with two fires burning and its tank full; asked what it is doing; its fan-off bark), 20 lines each: neither
claimed a spray it never made (spray words 0 of 60 both ways), and the new ones named its tank in 15 of 60 lines (0 of
60 before): 13 of 20 when asked what it is doing, 2 of 20 when asked for help, none in the bark.

The trades: the AI is told its tank is full, and says so when asked what it is doing (13 of 20 lines), which makes its
choice not to spray easier to read than in sessions 1 to 6 (the next slice's question; this slice can't separate the
two). One line per speaker per tick, not per event, so line counts from session 7 on aren't one-for-one with sessions 1
to 6; two vendor changes in one tick happen only when it is within reach of a fire the moment it first sees it (none in
sessions 5 and 6 or the fixture). The instruction "say nothing about yourself that this doesn't tell you" stays,
measured as no help here. Neither voice is told why it acts (the AI's scores), which stays a carried finding.

## Review

Pre-push round on `1ced340b` (Executor, Architecture, Wire integrity, Determinism and replay), its folds and the
reviewers' statuses: `session7_review.md`.

## Session 7 (owner, 2026-12-18, on `bda2450`)

`metrics` on `20261218T223655.jsonl`: `replay MATCHES the recorded end`. 1.9 min played, by the owner. No Overdrive,
no trips, core at most 37.0 °C, never in the puddle. Fires: 2 lit by F (1 refused), both the crate, 1 doused by the
vendor. The vendor heard all 5 lines said to it and answered with 9 model lines; nothing was said to the AI, and it
never acted. Voice latency p95 1.85 s, which is the session's first line alone (the model loading); the other 8 took
0.25 to 0.35 s. Budget: no overruns, tick CPU mean 1.1 ms, max 4.6 ms, state 1.8 KB.

What the replay shows, counted and never read:
- **No line named a body state** (0 of 9, the measurement's word list), against 4 of session 5's 16 lines saying
  "energy". One short session; the measurement before play is the stronger evidence.
- **The water fact was exercised.** The vendor doused the crate with its one charge 0.5 s after it lit; when the crate
  was lit again it warned, and its warning line named water with a negative (no, none, out, empty), as the snapshot
  told it ("you have no water left"). Its doused line did too.
- **Not exercised:** no fire grew enough to make the vendor flee, so the refuge fact went untested in play; and nothing
  was said to the AI, so its fan and tank facts were never spoken.
- **Three barks in 0.6 s.** The vendor went douse, doused and idle on three different ticks (55.6 s, 55.9 s, 56.1 s),
  so one line per tick still gave three lines; the change merges only changes within one tick.
