# Slice week 4: playtest notes

Working notes for step 5 (`docs/plans/next_steps/5_slice_week4.md`). The verdict note
(`docs/plans/vertical_slice_verdict.md`) is written from these. Records wait for step 4 (O81).

## Pre-flight bars on the Mac mini, set before measuring (2026-11-24)

Each bar is a limit the slice already enforces, not a chosen number:

- **Tick CPU:** p95 below the 0.1 s tick (`ENGINE.tick_us`), and zero overruns in the pre-flight run. A tick
  over its period slips the fixed timestep, and the feel being judged changes with it.
- **Voice:** p95 latency below the 2.5 s timeout (`data/npc.yaml` `voice.timeout_s`). Above it a line falls back
  to canned text, and the playtest judges the canned vendor instead.
- **Tests:** `pytest spikes/slice/tests` passes there, and the committed `slice-log-2` fixture replay MATCHES.

## Pre-flight results on the Mac mini (2026-11-24, `03c465b`)

Load average about 1.6. Session -18's specgen chain was live (its R window, a 27B `llama-server`, idle at the
time); a playtest that overlaps one of its generations shares the GPU with the voice.

- **Tests: pass.** 175 passed in 18.75 s; Godot 4.7.2 imported the project; the `slice-log-2` fixture's replay
  MATCHES the recorded end.
- **Tick CPU: pass.** `Sim.step` thread CPU over the fixture, then a re-kindled crate for 3,000 ticks (it spread to
  the pallet, peaked at 401 kW and burnt out): p95 0.36 ms with no fire, 0.43 ms with one, 0.45 ms with two; max
  0.79 ms; no tick over 100 ms. Snapshot encoding and the socket are not in this number; each session log's stats
  carry them.
- **Voice, warm: pass.** 30 lines through `voice.ollama` at the 2.5 s timeout: p50 0.36 s, p95 0.50 s, max 0.51 s,
  none failed.
- **Voice, cold: miss.** With the model unloaded (Ollama unloads it after 5 minutes idle), the first line timed out
  at 2.51 s and fell back. The p95 bar passes and hides this: a session's first line, and any line after five quiet
  minutes, would be canned.
- **B47 (open item 3): no trigger.** The vendor-line test took 2.92 s and the hello deadline 0.91 s, both under
  3 s, no flake. The vendor test's margin is 0.08 s; its time is read again in each later run. (2026-12-03: a third
  such test was added in this branch; B47's slice part then landed, review round 1, `review.md`.)

## Open item 1: does `src` coverage lean on the slice's tests? (2026-11-24, `03c465b`, on the mini)

No. Branch coverage of `src`, every tier and the Godot fixtures (`MAXIM_OVERDRIVE_ALL_TIERS=1`,
`MAXIM_OVERDRIVE_GODOT=1`, `--cov=src --cov-branch`):

- **with** `spikes/slice/tests`: 100.00% (3,636 statements, 784 branches, none missed), 3,928 passed, 9 xfailed;
- **without** them (`pytest tests`): 100.00% (the same 3,636 and 784, none missed), 3,753 passed, 9 xfailed.

No `src` line is covered only by the slice, so deleting it at step 10's close leaves the floor where it is.

A trap in the first try: `--ignore=spikes/slice/tests` dropped nothing (3,832 collected either way, 175 under
`spikes/slice`), because pytest treats each `testpaths` entry as an explicit argument and `--ignore` doesn't
remove an explicit argument. Passing `tests` as the path, or `--ignore-glob=spikes/slice/tests/*`, drops all 175.
The first "without" run was a second "with" run, and its number is discarded.

## Before each session (owner, 2026-11-24)

- **Pause session -18's specgen chain** for the session, so the voice doesn't share the GPU with its 27B model.
- **Warm the voice:** one request to Ollama for `qwen2.5:3b` with `keep_alive` of 30 minutes, just before the
  server starts, so the first line isn't cold. Not a code change: the slice's voice stays as on main.
- Restart the server, so the world starts fresh, and keep the session log.

## Tuning log

One YAML value per play session (step 5's brief). Session 1 is played untuned, on main's data at `1ed9caa`
(owner, 2026-11-24).

| Session | Player | Value changed | From → to | Why | Log |
|---|---|---|---|---|---|
| 1 | owner | none (baseline) | | | `20261124T102756.jsonl` |
| 2 | owner | client: chat echo and mouse-drag orbit; sim: Overdrive on while held, moving or not (no YAML change) | | owner, after session 1 | `20261124T211433.jsonl` |
| 3 | owner | server: the vendor answers a `say` at once, in its current state (no YAML change, no sim change) | | owner, after the check run | `20261124T231031.jsonl` |
| 4 | owner | client: cooling made readable (a label over the water while hot, the core's trend in words, steam while the water cools) | | owner, after session 3 | |

## Session 1 (owner, 2026-11-24, on `03c465b`)

`metrics` on `20261124T102756.jsonl`: `replay MATCHES the recorded end`. 8.1 min played (the owner forgot to go on
to 15; nothing went wrong). Overdrive 0.2 s per minute, no trips. Puddle 14 s, entered 4 times, coolant full on
every entry. One fire lit with F; it spread once and the vendor doused it. 29 strikes, none in Overdrive. Vendor:
warn 2, douse 2, doused 1; 5 model lines, none canned; voice p95 1.66 s, of which queueing p95 1.09 s. Budget: 96
windows, no overrun, tick CPU max 3.1 ms, state 1.39 KB.

The owner said (2026-11-24): "everything went for the most part well". Two things weren't clear in play:
- **The heat view (H):** not sure it works. Replaying the log, every solid cell stayed at 20 C (tint 0) until
  about tick 3,000; after the crate lit, at most 19 cells of fuel passed a 15% tint, peaking at 259 C (byte 126 of
  the 20-500 C scale). The view draws solids only, so it shows warm fuel, not the radiant flux or the core
  temperature that hurt the player. The data was checked by replay; the picture wasn't.
- **Chat:** the player's own line wasn't shown, though the vendor answered it. The client never drew it.

The owner asked for a mouse-drag orbit. Both client changes go in before session 2 as its one change, with no
YAML change beside them (owner, 2026-11-24).

**Players (owner, 2026-11-24):** "without a game objective I'm hesitant to show this to any users yet, I think
they won't really be able to see the mechanics yet since they're a bit subtle". The owner plays the sessions until
an objective exists. This departs from plan §7 (the owner and two people new to the design); it is O112, filed
2026-12-03 after step 4. Its cost, for the verdict: question 3 of §7, reading the alley without being told, has no
fresh player to answer it.

**Overdrive (owner, 2026-11-24):** "oh forgot to use overdrive, I don't think I understood how to properly use it
and what it does". The log: Shift was held in 38 move intents standing still and 10 moving; of 43 strikes asked,
29 landed, none with Shift held. Standing with Shift held showed `Overdrive off` and cost no heat, though a strike
then would have been an Overdrive strike (`sim.py` gated heat and `overdrive_on` on moving, the strike on holding).
I first told the owner standing strikes were ordinary; that was wrong, and was corrected before the ruling.

**Rule change (owner, 2026-11-24):** Overdrive is on while it is held, moving or not, "especially because I'd like
all SEM embodiment components to be modifiable by overcharge, and not all of them will be related to moving". So
session 2 carries two changes, the client's and this one, and can't separate them. The change moves the slice's
replay: the committed fixture was rebuilt on purpose, and session 1's log replays only on `a147467` or earlier,
where it reported MATCHES.

Still to ask the owner: §7's five questions.

## Session 2 (owner, 2026-11-24, on `0e0febb`)

`metrics` on `20261124T211433.jsonl`: `replay MATCHES the recorded end`. 7.8 min played. Overdrive 13.1 s per
minute (session 1: 0.2); 1 trip, 216 s tripped, 46% of the session. Puddle never entered. Four fires lit with F
(7 refused), one doused. 7 strikes, all in Overdrive. Vendor: warn 3, flee 2, douse 1, doused 1; 8 model lines,
none canned; voice p95 0.41 s, queueing p95 0.17 s. Budget: 93 windows, no overrun, tick CPU max 6.5 ms.

The trip held while the core stayed at or above `trip_c`, then `trip_s` more; in still air the node's time
constant is C / hA = 1,500 / 4.5 = 333 s, and only the puddle cools fast.

**Two servers ran.** Mine started at 21:12; a second, from the same command in the walkthrough I gave, started at
21:14 and overwrote the server log, pid file and run file, so the client joined it. My walkthrough listed the
command without saying it had already run. My server's log, `20261124T211214.jsonl`, had no player and is not a
playtest. **SIGINT did not stop** the background server (sent twice, ignored); SIGTERM stopped it in 1 s with its
end digest. Cause not found; servers are stopped with SIGTERM from here.

## Check run (owner, 2026-11-24, on `0e0febb`, directed, not a playtest)

`20261124T212542.jsonl`: `replay MATCHES the recorded end`. A checklist I gave, so its numbers are steered and
don't count toward the three playtests. The owner: "overall most worked great", the echo, the drag orbit and
Overdrive while standing included.

- **Chat:** "when I send a message now the vendor doesn't seem to respond", though it reacted to the fire. The log
  has all three lines (ticks 15,922 to 17,316) and no line after them until the fire's, at 18,970. As built (plan
  §3.5): a `say` only enters the next prompt, and the vendor speaks only when its state changes, so a player in a
  quiet alley gets no answer. In session 1 a state change 53 s after "What are you doing?" carried "what's your
  job?", which read as a reply.
- **Heat view:** "I really don't feel like I'm seeing it". The replay: every solid at 20 C (byte 0, no change on
  toggle) until the crate lit near the end; peak 155 C on 7 cells, byte 71, a 24% blend toward orange on a crate
  already glowing. The view shows only solids' temperature, as hue only; the core and the radiant flux that trip the
  player aren't in it.

**Chat fix (owner, 2026-11-24, "go ahead and fix the chat first"):** a `say` now asks the voice for an answer at
once, through the same worker, timeout and canned fallback as the barks, in the vendor's current state and told
the last thing it saw. A line carries `reply`, and `metrics` counts the answers. The simulation is untouched, so
every earlier log still replays (session 2 and the check run checked: MATCHES). Not bounded: a player who types
faster than the model answers queues lines behind one worker, which shows as queueing in the voice numbers.

## Session 3 (owner, 2026-11-24, on `92d83af`)

`metrics` on `20261124T231031.jsonl`: `replay MATCHES the recorded end`. 20.0 min, in two parts. The owner
asked what hadn't been tested at 23:17:52, about tick 4,410, and I gave a checklist; from there it is a directed
check. Specgen was resumed at 23:26 (tick about 9,600), so later voice numbers share the GPU.

- **Free play, ticks 0 to 4,410 (7.35 min),** replayed alone: Overdrive 0.15 s per minute, no trips; puddle 9 s,
  one entry; two fires lit, one spread, one burnt out, one doused; one strike, not in Overdrive; vendor douse 1,
  doused 1, idle 1, warn 1 (warn held about 75 s). 12 questions, 12 answers, all from the model, p95 0.42 s,
  queueing p95 0.06 s.
- **Whole session:** Overdrive 8.1 s per minute; 1 trip, 10 s tripped; puddle 82 s in 3 entries; 13 strikes (7
  in Overdrive); vendor comment 2; 23 model lines, none canned, 14 answers; p95 0.45 s; 240 windows, no overrun,
  tick CPU max 6.2 ms.

**Answers:** fast but weak. The model parrots the player ("Why'd you put out my fire? Customer, what kind of
noodles?"), contradicts what the vendor did ("Oops, meant to warm up your noodles" of its own douse; "It's not my
fire, not my problem"), loops on "can't put it out", and once wrote the player's line ("Customer: It's bad."). Part
is the prompt: an answer also carries the last three lines as "The player said", so it sees each question twice.

**The four checks (directed):**
1. **Comment, first seen in any session:** at ticks 6,124 and 7,202, the player 2.5 m and 0.5 m away at a 70 C
   core. An answer in it spoke to the heat ("Noodles cold, tech hot. 70C. ... Why so hot?"). Comment is the
   vendor's last rule (`npc.py`): any fire within `warn_range_m` (8 m, the whole alley) makes it warn instead, so it
   fires only with nothing burning. It flapped comment, idle, comment with the core at `warn_c`.
2. **Trip and puddle:** tripped at 7,532 (85.0 C), in the puddle 7.9 s later, the trip over at 7,633: 10.1 s, the
   `trip_s` floor (session 2: 216 s without the puddle). The core went 85 to 80 C in about 2 s, 43 C on leaving.
3. **Talk during douse or flee: not testable as built.** The one douse took 3 ticks (0.3 s) to doused; no flee.
4. **"I have to move before I can hit again" (owner):** an Overdrive strike pushes the striker back 40 N s along
   its facing (`strike.recoil_ns`), and a strike lands only within `strike.reach_m` (1.0 m). At the edge of reach
   the kick carries the player out of it: struck at x = 7.31 m, pushed to 7.34 m, the next seven strikes refused
   "nothing within reach"; back at 7.32 m it landed. 7 landed and 13 refused in Overdrive, and the client shows a
   refusal only as a raw event line.

**Next (owner, 2026-11-24, agreeing to my recommendation):** no more features; record the rest as findings; answer
§7's five questions; one more free playtest, session 4, with one readability change, the cooling made readable.
Sessions 2, 3 and 4 are the three replays on the current rules; session 1 replays only on `a147467`.

## §7's five questions (owner, 2026-11-24, after sessions 1 to 3, verbatim)

1. **Heat changed where you went or fought?** "I didn't really change my behavior because of heat, but heat also
   doesn't really affect me at the moment so I'm not suprised by that, it needs to be tangentially related to the
   objective I think before I would change my behavior."
2. **Fire on purpose?** "I did use fire to try and destroy the box."
3. **Read the alley's state untold?** "I kind of read the alley's state but honestly just because I'm a coder, it
   definitely needs to be better illuminated visually/audibly/etc. and just enable user's to percieve the state
   rather than read if that makes sense, can be a long term thing as we develop assets."
4. **What the vendor added:** "honestly I loved it, I loved that it remembered me and reacted to me in relation to
   the environment, the fact it got sassy with me because of the fire is exactly the type of NPC interactions this
   game is for."
5. **When fun stopped:** "if I'm being honest I never anticipated having fun with this until we define an objective
   and build out the assets, kinda thought this initial part will be the boring but important work to refine the
   game mechanics. That being said chatting with the NPC was a ton of fun and I think this will definitely be a
   highlight of the game, NPC interaction."

**An objective idea (owner, same message), not a decision:** the player starts as a scientist or engineer who
creates an artificial superintelligence, "kinda Maxim agent with god like powers over the simulation, because able
to move around SEM computer components (maybe a core motherboard component things eminate from)"; the goal is to
interact with the Maxim ASI and work with NPCs to do something with it, perhaps "a general kind of like GTA
open-world vibe where they just go exist and are trying to learn about each other and react to each other".

**The idea, refined (owner, 2026-11-24, verbatim where quoted):** not godlike but "out of control ASI powers on
theme": "accessing essentially any motherboard (with maybe some restraints, like accessing a 'government or
corperation network' being extra slow or something) and being able to control the connected SEM components to the
extent of the motherboard with risk of exposure". Not GTA scale now, but "a more dynamic environment where a
user/NPC/Maxim can dynamically interact with it based on their state", each NPC with homeostatic signals that needs
money for food for energy, and missions and mini-games acting "directly with the entropy and homeostatic systems".
Tiles: "treat each tile as potentially combinable in the future", so two perfected tiles stitched together can both
be played. The novel will likely end with the ASI's creation; the player is a scientist with body modifications.
A first test: "expanding the alley simulation to have one of our walls be wood and a data center holding Maxim",
then little things "to explore how the user, the NPC and Maxim interact with each other to put out a dumpter fire
that will damage Maxim and/or the NPC stall".
