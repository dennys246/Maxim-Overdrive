---
version: 1
id: 79
slug: no-layer-decides-whom-speech-is-for
title: No layer decides whom the player's speech is for, so a game guesses, and a wrong guess fails silently
date: '2026-12-18'
section: Perception and the body
amended: []
---
**Hearing words is not being addressed by them. When several NPCs can hear the player, something must decide which
of them the words were for. Neither Maxim nor Overdrive's design decides it today, so a game falls back on a guess,
and a wrong guess loses the player's words without a trace.** *Evidence:* slice 2's server gave the player's words to
whichever listener was nearer. In session 1 all 8 lines meant for the AI went to the vendor, whose stall stands under
the AI's camera, and the player saw nothing to say so (`docs/design/reviews/slice2_build/session1_forensics.md`,
`session1_talk_pipeline.md`). At `fb34a4b0d`, Maxim's `runtime/loop_perception.py` reads "addressed" from an
observation's source channel (`ADDRESSED_SOURCES`), so whoever builds the percept decides it, and Maxim's `src/` has
no addressee, joint-attention or turn-taking model (`session1_maxim_search.md`, with the terms searched). Overdrive's
design delivers speech as sound to every listener in earshot (`npcs_and_sem.md` §5.2, `boundaries.md` §4.4 B-13) and
names no step after that. *Consequence:* slice 2 now lets the player name the listener, shows who heard, and logs it
(O199). That is a slice simplification, not the answer. Before Maxim NPCs hear speech, the game needs a contract for
who decides "addressed to me" (the speaker's choice, the listener's inference from gaze, facing, name and distance,
or both), and Maxim needs the listener's half. The slice 2 verdict carries this as a Phase 3 question to Maxim's
`addressed=` (#1928) and floor-holding (C5) owners. Whatever decides it, the player must always see who heard.
