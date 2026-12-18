# Slice 2: the dumpster fire, a stall and a mind (throwaway)

A prototype lane, not the engine, copied from slice 1 (O133): `docs/plans/slice2.md` and `docs/plans/vertical_slice.md` say what it is for and what is relaxed. Nothing here
is the real step 5b, 7 or 8, and nothing under `src/` changes for it.

## The engine it runs on

`Simulation` (step 5a), on today's main (owner, 2026-11-23): each tick hands its records (the fire's ignites and
douses, the player's strikes) to one `Simulation.step`, with physics on every tick (`slice2_server/sim.py`, `ENGINE`,
says why). Measured on `bfb12f8` and on the port with one script: a crate lit, then 400 s at 0.6 m, lights the pallet,
trips the body and burns the crate out on the same ticks; a 12-tick run with an Overdrive strike gives bit-identical
integrity and temperatures within 6e-12 relative. A strike still lands where the body reads it next tick, as before.
Main's gate runs the slice's tests and replays a committed session log (`tests/fixtures/`), so an engine change that
moves the slice shows there. Session logs carry `slice2-log-6`, the engine's cadence and the data played on; older
logs are refused by name.

## Run it

From the worktree root, with the worktree's own `.venv` (`CLAUDE.md`, Commands):

1. **Once per checkout, import the Godot project.** Godot keeps its import cache (`godot/.godot/`) out of git, and
   without it the scripts' class names (`SliceNet`, `SliceVoxels`) don't resolve and the client won't load:
   `Godot --headless --path spikes/slice2/godot --import`
2. **The model, for the vendor's and the AI's voices:** Ollama serving `qwen2.5:3b` on 127.0.0.1:11434 (`ollama pull qwen2.5:3b`).
   Without it, or with `--no-llm`, both speak canned lines.
3. **The server:** `cd spikes/slice2 && ../../.venv/bin/python -m slice2_server serve`. It writes this launch's port and
   token to `run/session.json` and its session log to `sessions/`. Ctrl-C stops it between ticks.
4. **The client:** `Godot --path spikes/slice2/godot`. WASD to move (relative to the camera), Shift for Overdrive, F to
   kindle, Space to strike, Enter to talk, Tab to choose who to (the vendor, or the AI through its camera on the data
   center's wall); the line over you then shows who heard, and what the AI took you to ask (O196, O199), Q/E to orbit, H
   for the heat view, C for the cut-away (walls between the camera and you stop at the waist). The data center shows
   through the glass window as a panel drawn from the room's state: the rack's lights blink faster as it heats and go
   dark when it trips, the fan turns or stands still, and the room glows brighter as its air heats.

`-- --demo` walks to the crate and kindles it (counted in server ticks); `-- --capture=<png> --frames=<n>` saves a
frame and quits; `--orbit=<deg>` and `--look=<x,y,z>` aim the camera for a capture.

## Check a session

`../../.venv/bin/python -m slice2_server replay sessions/<file>.jsonl` reruns its intents and compares the final digest.
`../../.venv/bin/python -m slice2_server metrics sessions/<file>.jsonl` replays it and prints the playtest numbers
(Overdrive seconds per minute, trips, puddle time, fires, the vendor's states, voice and budget); `--json` for the raw
numbers. It exits non-zero, and says so, when the replay doesn't match the recorded end.
The tests run in main's gate; alone, `.venv/bin/pytest spikes/slice2/tests` from the worktree root.

## Playtests

On the Mac mini (owner, 2026-11-21), with the player at its own keyboard and screen: everything local there, the
server bound to 127.0.0.1. Not over Screen Sharing, whose input lag would change the feel being judged. Before each
session, restart the server so the world starts fresh, and keep the session log for the verdict note.

**When a session ends, its log goes three places** (owner, 2026-12-05; O139, O140; `docs/plans/playtest_data_note.md`
§5): the original to the owner's external drive, and to the mini's playtest-log folder outside any clone, with its
SHA-256 added to that folder's `SHA256SUMS`; and its redacted copy (`slice2_server redact <log> <out>`) into
`playtest_logs/`, with its hash and the commit it replays on, once `replay` and `metrics` give the same output on
both. Never commit an original: its `say` and line texts hold the player's words.
