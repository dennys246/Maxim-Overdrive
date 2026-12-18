"""Redaction of a session log, so a playtest's evidence can be public while the player's words stay private.

The owner chose redacted copies in the repository and the originals off it (O139, O140;
``docs/plans/playtest_data_note.md`` §3, §5). Two texts can hold a person's words: a ``say`` intent's text, and a
spoken line's text (``{"line": {"text": ...}}``, whoever speaks it), since a speaker's prompts carry what the player
said. Each becomes
the placeholder repeated to the same length, so the intent parser still reads a ``say`` (1 to 200 characters) and a
line keeps its length. Neither text reaches the simulation's digest or the playtest numbers (the note's §3), so a
redacted log replays and measures as its original does; the tests check that on a log, and the step checks it on
every committed log.

It fails closed: it redacts only what ``logbook.read`` accepts, the one strict reader it shares with the replay
(slice 2's build review: trust SHOULD-FIX 1, delta SF1, delta 2 SF1 and SF3), and refuses anything else, writing
nothing; a target that exists is refused too, and so is a log at another version than the slice's (its data can't
be checked; delta 4, wire WZ2). The meta record's ``data`` is the data files the session ran on,
authored text and not a player's, and is copied as it is. Server-made reasons that are free text (a line's
``why_canned``, a client's ``why``) are blanked too. Records with no text are copied byte for byte: the meta line is
written with JSON's default separators and the rest compactly, and a copy keeps whichever each had. A value the
server chose from a closed set after hearing the words (slice 2's ``ask``, its ``act``) is kept: whether such a value
is private waits on the owner's ruling (slice 2's week 2 review, Wire SF2).
"""

from __future__ import annotations

import json
from pathlib import Path

from slice2_server.logbook import LogRefused, read

PLACEHOLDER = "x"


def _blank(text: str) -> str:
    return PLACEHOLDER * len(text)


def _redacted(record: dict[str, object]) -> dict[str, object] | None:
    """The record with its texts replaced, or None if it holds none. ``logbook.read`` has checked its shape."""
    if "intents" in record:
        intents = record["intents"]
        assert isinstance(intents, list)
        if not any(i["type"] == "say" for i in intents):
            return None
        return {**record, "intents": [{**i, "text": _blank(i["text"])} if i["type"] == "say" else i for i in intents]}
    if "line" in record:
        line = record["line"]
        assert isinstance(line, dict)
        why = line["why_canned"]
        return {**record, "line": {**line, "text": _blank(line["text"]), "why_canned": why and _blank(why)}}
    if "why" in record:
        why = record["why"]
        assert isinstance(why, str)
        return {**record, "why": _blank(why)}
    return None


def redact_log(source: Path, target: Path) -> int:
    """Write ``source``'s redacted copy to ``target``, which must not exist yet; return how many records changed."""
    out, changed = [], 0
    for raw, record in read(source):
        redacted = _redacted(record)
        out.append(raw if redacted is None else json.dumps(redacted, separators=(",", ":")))
        changed += redacted is not None
    try:
        with target.open("x") as f:  # never over a file, nor through a dangling link to one
            f.write("".join(f"{line}\n" for line in out))
    except FileExistsError as exc:
        raise LogRefused(f"{target} exists; redaction never writes over a file") from exc
    return changed
