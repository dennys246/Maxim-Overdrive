---
version: 1
id: O196
slug: the-ai-s-request-is-public-and-shown-to-the-player
title: The request the server maps from the player's words to the AI stays in redacted logs, and the player sees it (owner, 2026-12-17).
date: '2026-12-17'
who: owner
owner_section: []
---
**The request the server maps from the player's words to the AI stays in redacted logs, and the player sees it (owner,
2026-12-17).** Slice 2's AI weighs a request, one of `ai.REQUESTS` or none, that the server takes from words the
player says under its camera, and the server logs it as an `ask` record that replay reads (`spikes/slice2/slice2_server/hearing.py`).
The week-2 review asked whether that request is private under O139 and O140 (Wire SF2). The owner first ruled
it private. A replay of the committed log (`spikes/slice2/tests/fixtures/session_slice2-log-5.jsonl`) with its one
request blanked then did not match: the AI no longer sprayed the stall, the fires went from 2 doused to 1, and its
exposure from 3 to 2. A blanked request would break O139's "verdict rerunnable by anyone" for every session in which
the player asked the AI for something. The owner chose from four options: keep the request public; keep it and show the
player what the AI heard; blank it and amend O139; or take requests from a menu instead of words. The owner chose the
second. So redaction keeps an `ask`'s `act` and `answered` and blanks only the words and the lines (`redact.py`). The
client shows "AI heard: <request>" (or "no request") under the player's line when the server's `heard` message
arrives (O199 moved it there from the `ai_heard` event; `spikes/slice2/godot/scripts/main.gd::_show_heard`, `HEARD_AS`). A misreading of the words is then visible
the moment it happens, and the player knows what was logged. Lesson 76 holds what this teaches about speech that NPCs
act on.
