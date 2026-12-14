"""Redaction of a session log, so a playtest's evidence can be public while the player's words stay private.

The owner chose redacted copies in the repository and the originals off it (O139, O140;
``docs/plans/playtest_data_note.md`` §3, §5). Two texts can hold a person's words: a ``say`` intent's text, and a
vendor line's text (``{"line": {"text": ...}}``), since the vendor's prompts carry what the player said. Each becomes
the placeholder repeated to the same length, so the intent parser still reads a ``say`` (1 to 200 characters) and a
line keeps its length. Neither text reaches the simulation's digest or the playtest numbers (the note's §3), so a
redacted log replays and measures as its original does; the tests check that on a log, and the step checks it on
every committed log.

It fails closed (build review, round 1, trust SHOULD-FIX 1): a record is redacted only in a shape the server writes
(``server._log_line``), and any other shape, a repeated key, a line that isn't UTF-8 JSON or a target that exists is
refused, writing nothing. Server-made reasons that are free text (a line's ``why_canned``, a client's ``why``) are
blanked too. Records with no text are copied byte for byte: the meta line is written with JSON's default separators
and the rest compactly, and a copy keeps whichever each had.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from pathlib import Path

from slice2_server.metrics import LogRefused

PLACEHOLDER = "x"
# Each record the server logs, by its keys; and each intent the parser takes, by its keys (``intents.parse``).
RECORDS = (
    {"meta"}, {"tick", "intents"}, {"line", "tick"}, {"stats", "tick", "work_j"}, {"end"}, {"crashed"},
    {"client", "tick"}, {"client", "why", "tick"},
)  # fmt: skip
INTENTS = {
    "move": {"type", "dir", "effort", "overdrive"},
    "kindle": {"type"},
    "strike": {"type"},
    "say": {"type", "text"},
}
LINE = {"type", "text", "state", "source", "latency_s", "queued_s", "why_canned"}  # and "reply", from session 3


def _blank(text: object, where: str) -> str:
    if not isinstance(text, str):
        raise LogRefused(f"{where}: a text that isn't a string can't be redacted")
    return PLACEHOLDER * len(text)


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    record = dict(pairs)
    if len(record) != len(pairs):
        raise LogRefused("a record repeats a key, so what a reader sees isn't what is written")
    return record


def _intent(intent: object, where: str) -> object:
    if not isinstance(intent, dict) or set(intent) != INTENTS.get(str(intent.get("type")), set()):
        raise LogRefused(f"{where}: an intent the server doesn't log")
    return {**intent, "text": _blank(intent["text"], where)} if intent["type"] == "say" else intent


def _line(line: object, where: str) -> dict[str, object]:
    if not isinstance(line, dict) or not LINE <= set(line) <= LINE | {"reply"}:
        raise LogRefused(f"{where}: a line the server doesn't log")
    why = line["why_canned"]
    return {**line, "text": _blank(line["text"], where), "why_canned": why if why is None else _blank(why, where)}


def _redacted(record: dict[str, object], where: str) -> dict[str, object] | None:
    """The record with its texts replaced, or None if it holds none; a shape the server doesn't write is refused."""
    if set(record) not in RECORDS:
        raise LogRefused(f"{where}: a record the server doesn't log, keys {sorted(record)[:8]}")
    if "intents" in record:
        if not isinstance(record["intents"], list):
            raise LogRefused(f"{where}: intents that aren't a list")
        intents = [_intent(i, where) for i in record["intents"]]
        return {**record, "intents": intents} if intents != record["intents"] else None
    if "line" in record:
        return {**record, "line": _line(record["line"], where)}
    if "why" in record:
        return {**record, "why": _blank(record["why"], where)}
    return None


def _records(source: Path) -> list[tuple[str, dict[str, object]]]:
    read: list[tuple[str, dict[str, object]]] = []
    try:
        lines = source.read_bytes().decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise LogRefused(f"{source.name} isn't UTF-8 (byte {exc.start})") from exc
    for number, raw in enumerate(lines, 1):
        where = f"{source.name} line {number}"
        hook: Callable[[list[tuple[str, object]]], Mapping[str, object]] = _unique
        try:
            record = json.loads(raw, object_pairs_hook=hook)
        except json.JSONDecodeError as exc:
            raise LogRefused(f"{where} isn't a whole record ({exc.msg})") from exc
        except LogRefused as exc:
            raise LogRefused(f"{where} can't be read: {exc}") from exc
        except RecursionError as exc:
            raise LogRefused(f"{where} can't be read: nested too deep") from exc
        if not isinstance(record, dict):
            raise LogRefused(f"{where} isn't a record")
        read.append((raw, record))
    return read


def redact_log(source: Path, target: Path) -> int:
    """Write ``source``'s redacted copy to ``target``, which must not exist yet; return how many records changed."""
    out, changed = [], 0
    for number, (raw, record) in enumerate(_records(source), 1):
        redacted = _redacted(record, f"{source.name} line {number}")
        out.append(raw if redacted is None else json.dumps(redacted, separators=(",", ":")))
        changed += redacted is not None
    try:
        with target.open("x") as f:  # never over a file, nor through a dangling link to one
            f.write("".join(f"{line}\n" for line in out))
    except FileExistsError as exc:
        raise LogRefused(f"{target} exists; redaction never writes over a file") from exc
    return changed
