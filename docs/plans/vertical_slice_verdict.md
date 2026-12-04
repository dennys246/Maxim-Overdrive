# Vertical slice verdict: is heat debt in a burning alley fun?

The plan's question (`vertical_slice.md`): is Overdrive-as-heat-debt in a burning alley fun for ten minutes, and why
or why not? The evidence is in `docs/design/reviews/slice_week4/` (`playtests.md`, `session4.md`).

## The verdict (the owner's words)

**Fun, because of the NPC, not the heat.** The owner, after session 4 (2026-12-03): "the NPC was uniquely responsive
to me and the environment in a way I'd never experienced with an NPC and I loved that lack of rigidity I typically
see with game NPCs." And after sessions 1 to 3: "I never anticipated having fun with this until we define an
objective and build out the assets ... That being said chatting with the NPC was a ton of fun and I think this will
definitely be a highlight of the game, NPC interaction."

## How it departs from the plan

- **All sessions were played by the owner,** not the owner and two people new to the design: nobody else plays
  until a game objective exists (O112). So reading the alley untold has no fresh player behind it.
- **No YAML value was tuned.** Each change between sessions was a rule or readability change the owner chose
  (`playtests.md`, "Tuning log"). Nothing on the cut list was cut.
- **The vendor changed after session 2.** From session 3 it answers each `say` at once; the plan (§3.5) had words
  reach only its next state line. The vendor this verdict praises is the answering one.

## The three playtests on the current rules

Session 1 replays only on `a147467`, before the Overdrive rule change, so these are sessions 2 to 4. Each was replayed
on `6e105cc`, after the review's folds, which left the simulation's arithmetic unchanged:

- Session 2 (2026-11-24, `20261124T211433.jsonl`): "replay MATCHES the recorded end"
- Session 3 (2026-11-24, `20261124T231031.jsonl`): "replay MATCHES the recorded end"
- Session 4 (2026-12-03, `20261203T163328.jsonl`): "replay MATCHES the recorded end"

| Number | Session 2 | Session 3, free play | Session 4, to last input |
|---|---|---|---|
| Minutes played | 7.8 | 7.35 | 8.8 |
| Overdrive, s per min | 13.1 | 0.15 | 0.0 to 0.1 |
| Trips by overheat | 1 (216 s) | 0 | 1 (21 s) |
| Puddle | never | 9 s | 84 s, 3 entries |
| Fires lit with F, all on purpose | 4 | 2 | 7 |
| Model lines; canned fallbacks | 8; 0 | 12 answers; 0 | 35; 0 |
| Voice p95 | 0.41 s | 0.42 s | 0.74 s |

Session 3 became a directed check after 7.35 min. Session 4's server ran 2.1 min past the last input.

## 1. Is heat debt the core loop?

**No, not as built.** The owner: "I didn't really change my behavior because of heat, but heat also doesn't really
affect me at the moment ... it needs to be tangentially related to the objective I think before I would change my
behavior." The numbers agree: Overdrive fell from 13.1 to near zero seconds per minute once the trip had been felt.
Heat costs something only if Overdrive buys something the player wants, and the slice has nothing to want. The
pressure has to come from an objective (`playtests.md` has the owner's first idea).

## 2. Which fire behaviours did the player notice and use?

- **Used:** fire on purpose, "to try and destroy the box". Every fire in sessions 2 to 4 was lit with F.
- **Noticed:** the vendor reacting to fire, in every session; in session 4, the labelled puddle's cooling and its
  steam.
- **Not read untold:** the heat view, glow and spread. "I kind of read the alley's state but honestly just because
  I'm a coder."
- **For the fire ladder's stopping rung:** nothing showed a need for finer fire before an objective exists.

## 3. Did the scripted vendor feel alive? What must a Maxim NPC do that it couldn't?

**Yes.** The owner: "I loved that it remembered me and reacted to me in relation to the environment, the fact it got
sassy with me because of the fire is exactly the type of NPC interactions this game is for."

What it couldn't do, from the logs (`session4.md`):
- **Its words weren't tied to its body.** Its one extinguisher charge was gone, yet it claimed buckets, hoses and a
  mop. Its prompt carries the state's name, not what the body did or can still do.
- **It chattered.** It switched between flee and warn about every 8 s, nine times, because one threshold has no
  hysteresis.
- **It parroted** the player and contradicted its own actions (session 3).
- **It sensed by oracle**, which a Maxim NPC may not (lesson 24).

The player hit the same wall: no way to put a fire out. The owner's idea, an inventory and action bar built on SEM
entities, waits for step 5b's design (lesson 46; `action_bar_dive.md`).

## 4. Did the budgets hold?

**Yes.**
- **Tick:** CPU max 6.5 ms against the 100 ms tick, with no overrun in any session.
- **Voice:** p95 at most 0.74 s against the 2.5 s timeout, warmed first (a cold model times out).
- **State:** about 1.5 KB per snapshot.

## Step 10's open items

1. **Coverage,** at `6e105cc`: `src` branch coverage is 100.00% with `spikes/slice/tests` and 100.00% without them (3,641 statements and 788 branches, none missed). Deleting the slice leaves the floor where it is.
2. **`Voice.ready()` after `close()`:** untouched; no caller was added.
3. **B47:** the slice's part landed (owner, 2026-12-03). The branch had added a third wall-clock test (2.96 s). The
   server can now start after the player's hello, and every slice server test runs under 0.15 s.

## Findings, not fixed (owner, 2026-12-03)

In step 5b's roadmap row, for its design: a player `douse`; a vendor voice that sees its affordances and its last
action's result; hysteresis on flee; more than one extinguisher charge.
