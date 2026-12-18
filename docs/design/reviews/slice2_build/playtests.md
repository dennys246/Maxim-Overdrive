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
| 1 | owner | none (baseline) | | | |

## Predictions for session 1, written before it is played

Computed from `spikes/slice2/slice2_server/ai.py::scores` with `spikes/slice2/data/ai.yaml` as shipped. A score is
what an act saves, less `exposure` (0.1) and, for a spray, `water` (0.4), plus `heed` (0.3) when the player's fresh
request names an act that already saves something; an act needs 0.2 or more, and 5 s since the last act.

| Act | Best score unasked | Best score asked | Expected in play |
|---|---|---|---|
| fan off | (intake − room) / 20 K − 0.1 | + 0.3 | once the intake runs 6 K or more above the room |
| fan on | (room − intake) / 20 K − 0.1 | + 0.3 | once the intake runs 6 K or more below the room |
| spray room | 1 × (1 − 0.7) − 0.5 = −0.2 | 0.1 | never, asked or not |
| spray stall | 0.6 − 0.5 = 0.1 | 0.4 | only within 20 s of a request heard while the stall burns |
| spray dumpster | 0.6 × stall threat + hot intake − 0.5 | + 0.3 | unasked only while the fan is still on and the stall's threat is above 0.67 (with a hot intake); once the fan is off, at most 0.1 unasked |

So the predictions are:
1. The AI switches the fan off within a few seconds of the dumpster's plume reaching the intake, as in the committed
   session log.
2. It never sprays unasked, unless the stall is close to lighting before the intake heats.
3. The room head never fires.
4. Week 2's exit ("the AI fans, sprinkles and talks unscripted by the player") fails on "sprinkles": the AI sprays
   only when it is asked.
5. Answers to the player are at most one every 2 s (`reply_gap_s`), and each heard request shows over the player as
   "AI heard: ..." (O196).

A prediction that misses is a finding about the AI or about this table, and is written up with the session.
