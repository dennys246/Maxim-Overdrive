"""Redaction of a session log, so a playtest's evidence can be public while the player's words stay private.

The owner chose redacted copies in the repository and the originals off it (O139, O140;
``docs/plans/playtest_data_note.md`` §3, §5). Two texts can hold a person's words: a ``say`` intent's text, and a
vendor line's text (``{"line": {"text": ...}}``), since the vendor's prompts carry what the player said. Each becomes
the placeholder repeated to the same length, so the intent parser still reads a ``say`` (1 to 200 characters) and a
line keeps its length. Neither text reaches the simulation's digest or the playtest numbers (the note's §3), so a
redacted log replays and measures as its original does; the tests check that on a log, and the step checks it on
every committed log.

Records with neither text are copied byte for byte: the meta line is written with JSON's default separators and the
rest compactly (``server._log_line``), and a copy keeps whichever each had.
"""

from __future__ import annotations

import json
from pathlib import Path

from slice2_server.metrics import LogRefused

PLACEHOLDER = "x"


def _blank(text: object, where: str) -> str:
    if not isinstance(text, str):
        raise LogRefused(f"{where}: a text that isn't a string can't be redacted")
    return PLACEHOLDER * len(text)


def _redacted(record: dict[str, object], where: str) -> dict[str, object] | None:
    """The record with its texts replaced, or None if it holds none."""
    changed = False
    intents = record.get("intents")
    if isinstance(intents, list):
        new_intents: list[object] = []
        for intent in intents:
            if isinstance(intent, dict) and intent.get("type") == "say":
                new_intents.append({**intent, "text": _blank(intent.get("text"), where)})
                changed = True
            else:
                new_intents.append(intent)
        record = {**record, "intents": new_intents}
    line = record.get("line")
    if isinstance(line, dict):
        record = {**record, "line": {**line, "text": _blank(line.get("text"), where)}}
        changed = True
    return record if changed else None


def redact_log(source: Path, target: Path) -> int:
    """Write ``source``'s redacted copy to ``target``, which must not exist yet; return how many records changed."""
    if target.exists():
        raise LogRefused(f"{target} exists; redaction never writes over a file")
    out, changed = [], 0
    for number, raw in enumerate(source.read_text().splitlines(), 1):
        where = f"{source.name} line {number}"
        try:
            record = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise LogRefused(f"{where} isn't a whole record ({exc.msg})") from exc
        if not isinstance(record, dict):
            raise LogRefused(f"{where} isn't a record")
        redacted = _redacted(record, where)
        if redacted is None:
            out.append(raw)
        else:
            out.append(json.dumps(redacted, separators=(",", ":")))
            changed += 1
    target.write_text("".join(f"{line}\n" for line in out))
    return changed
