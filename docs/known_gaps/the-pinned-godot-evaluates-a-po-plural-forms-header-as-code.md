---
version: 1
id: the-pinned-godot-evaluates-a-po-plural-forms-header-as-code
slug: the-pinned-godot-evaluates-a-po-plural-forms-header-as-code
title: The pinned Godot 4.7.2 is reported to run code from a `.po` file's Plural-Forms header.
date: '2026-12-11'
kind: trust boundary
gate: 'none: no strict red gate in tests/ names this gap (added 2026-12-11, the creator-content review''s S8)'
closes_at: the Godot upgrade that ships the fix (an upgrade is its own branch), before the client loads any translation or any file it didn't ship with
---
**The pinned Godot 4.7.2 is reported to run code from a `.po` file's Plural-Forms header.** An oss-security post of
2026-10-26 (`https://openwall.com/lists/oss-security/2026/10/26/19`) reports that Godot 4.1.0 to 4.7.2 evaluates a
translation file's Plural-Forms header with `Expression`, which reaches `bytes_to_var_with_objects` and runs
attacker GDScript; it was unpatched when posted. The client ships no `.po` or translation file and reads only its
token file and the server's frames, so nothing is exposed today (checked 2026-12-11: no `.po`, `.translation` or
`.csv` under `client/`). It becomes reachable the day the client loads a translation it didn't ship with, such as a
creator pack's (`docs/plans/creator_content_note.md` CC8). Nothing checks that the client holds no translation;
that check is the upgrade branch's.
