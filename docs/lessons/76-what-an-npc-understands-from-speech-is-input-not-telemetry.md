---
version: 1
id: 76
slug: what-an-npc-understands-from-speech-is-input-not-telemetry
title: What an NPC takes from the player's speech is world input, so a replayable log cannot redact it
date: '2026-12-17'
section: Acting, refusals and learning
amended: []
---
**The player's words can be redacted from a replayable log only while nothing in the simulation reads them. Once an
NPC acts on what it understood, that understanding is an input like a keypress: a log that blanks it describes another
session, so privacy and replay can't both be kept by redaction.** *Evidence:* slice 1's vendor only spoke, so its logs
replayed the same with every word and line blanked (O139, O140). Slice 2's AI weighs a request the server maps from the
words (`spikes/slice2/slice2_server/hearing.py`). Replaying the committed log
(`spikes/slice2/tests/fixtures/session_slice2-log-5.jsonl`) with its one request blanked, on 2026-12-17, did not match:
the AI kept its tank instead of spraying the stall, the doused fires went from 2 to 1, and the AI's exposure from 3 to
2. *Consequence:* each NPC that acts on speech has to state, for its logs, which part of what it heard is input: logged,
replayed and public, or private and lost to replay. O196 chose the first for slice 2, with the request shown to the
player so they see what was logged. A Maxim NPC that interprets speech with a model makes the same split, with its
interpretation recorded for the tier-2 rerun: whatever it takes from the words is part of the world's history, and the
game's privacy rules have to name it.
