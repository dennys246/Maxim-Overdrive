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
use?"); the AI, its fan, its tank and the fires. The decision carries the refuge by name (`npc.refuge`), kept on the
simulation as derived state, never in its digest. Two changes of a speaker's state in one tick (a douse begun and
done) make one line, about the state that stands. The persona drops "tired". Server only: the rules, the logs and
their replay are unchanged (the committed fixture still MATCHES), and the client is untouched.

Each fact has a test in `tests/test_slice2_grounding.py`; each test went red with its fact removed (the refuge always
the mouth, the answer from a snapshot taken at the last change, a line per event, the water and the tank facts
dropped, "tired" back in the persona).

Measured before play, on the mini's `qwen2.5:3b`, the old prompts against the new for the same situations (the vendor
idle, warning, fleeing to the far end, just doused, and answering "how are you doing?" idle and "where are you
going?" fleeing), 20 lines each, counted and never read (a word list: tired, energy, exhausted, hungry, sleepy, weary, beat, drained,
rest; "rest" and "beat" can match other senses, the same way in both columns):

| | Lines naming a body state (tired, energy, rest...) | "mouth" while fleeing to the far end |
|---|---|---|
| Old prompts | 7 of 120 | 10 of 40 |
| New prompts | 0 of 120 | 0 of 40 |

The trades: the AI is now told its tank is full, so it may say so, which makes its choice not to spray easier to read
than in sessions 1 to 6 (the next slice's question; this slice can't separate the two). The prompt's "say nothing
about yourself that this doesn't tell you" is an instruction a small model may still break; the counts above are what
it does today. Neither voice is told why it acts (the AI's scores), which stays a carried finding.
