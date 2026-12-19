# Slice 2 playtests (week 3)

Slice 2's week 3 (`docs/plans/slice2.md` §4; brief `docs/plans/next_steps/slice2.md`): tuning, one change per play
session with its reason, then three playtests on the Mac mini, each in its own clone with its own venv and a Godot
import. A session counts only if its replay MATCHES (plan §3.7). Logs follow O139, O140 and O196: the originals go to
the owner's external drive and the mini's playtest-log folder, outside any clone; redacted copies are committed; raw
logs never are. Players: R7 rules that the first fresh player plays slice 2. Session 1 may be the owner's, and the
owner names the fresh players before session 2.

## Tuning log

One change per play session, chosen after the session, with its reason. Session 1 is played untuned, on the data at
week 2's close, as slice 1's was.

| Session | Player | Change | From → to | Why | Log |
|---|---|---|---|---|---|
| 1 | owner | none (baseline) | | | `20261217T222148.jsonl` |
| 2 | owner | none: the new baseline after O199's fix pass | | session 1 found bugs, not tuning (O199) | `20261218T124656.jsonl` |
| 3 | owner | "the fire" is a target, and a fire word alone asks for a spray (owner's choice) | the burning fuel the AI can spray nearest its camera; before, none | session 2: 0 of 11 lines to the AI understood; this rule, replayed on them, understands 2 | `20261218T132617.jsonl` |
| 4 | owner | the AI's heard label: "AI heard you: <act>", or "AI heard you (no action asked)" (owner's choice) | "AI heard: <act>" or "AI heard: no request" | session 3: the owner read "no request" as no reply, though the AI answers every line it hears | `20261218T150330.jsonl` |
| 5 | owner | the puddle moves to the alley's end corner (owner's choice) | (3.0, 0.4, 4.4, 1.6) → (10.4, 2.4, 11.6, 3.6) | session 4: in the puddle the core rose 89.0 → 103.2 °C under five fires; at the new spot boiling outruns them all at peak | `20261218T200035.jsonl` |
| 6 | owner | none: session 5's change, played again because session 5 never reached the puddle | | session 5: core peaked at 43.1 °C, 0 s in the puddle | `20261218T202709.jsonl` |
| 7 | owner | each voice's facts come from a typed snapshot of its speaker when the line is asked for; the persona drops "tired" (owner's choice) | facts from the last change of state; the mouth whatever the refuge | session 5: "energy" in 4 of 16 vendor lines; lines naming a body state 7 of 120 → 0 of 120 on the same model | `20261218T223655.jsonl` |

## Sessions

One file per session, each with what was predicted or measured before it was played:
- `session1.md`: session 1, the owner's untuned baseline, and what it found.
- `session2.md`: O199's fix pass, then session 2, the re-baseline.
- `session3.md`: the fire-word change, measured before play, then session 3.
- `session4.md`: the heard label's wording, then session 4.
- `session5.md`: the puddle moved away from the fuels, measured before play, then session 5 and session 6, the same rules played again.
- `session7.md`: the voices grounded in a typed snapshot, measured before play.
- `session7_review.md`: session 7's change, its pre-push review and folds.
