---
version: 1
id: the-pinned-godot-evaluates-a-po-plural-forms-header-as-code
slug: the-pinned-godot-evaluates-a-po-plural-forms-header-as-code
title: The pinned Godot 4.7.2 is reported to run code from a `.po` file's Plural-Forms header.
date: '2026-12-11'
kind: trust boundary
gate: 'none: nothing in tests/ can run the exploit; tests/test_client_project.py::test_the_client_ships_no_translation_while_its_godot_evaluates_plural_forms keeps it unreachable (the creator-content review''s S8, D2)'
closes_at: the Godot upgrade that ships the fix (an upgrade is its own branch), before the client loads any translation or any file it didn't ship with
---
**The pinned Godot 4.7.2 is reported to run code from a `.po` file's Plural-Forms header.** An oss-security post of
2026-10-26 (`https://openwall.com/lists/oss-security/2026/10/26/19`) reports that Godot 4.1.0 to 4.7.2 evaluates a
translation file's Plural-Forms header with `Expression`, which reaches `bytes_to_var_with_objects` and runs
attacker GDScript; it was unpatched when posted. The client ships no `.po` or translation file and reads only its
token file and the server's frames, so nothing is exposed today (checked 2026-12-11: no `.po`, `.translation` or
`.csv` under `client/`). It becomes reachable the day the client loads a translation, such as a creator pack's
(`docs/plans/creator_content_note.md` CC8). A test refuses any `.po`, `.pot`, `.mo`, `.translation` or `.csv` file
under `client/` and any translation setting, and the upgrade that ships the fix removes it with this gap.
