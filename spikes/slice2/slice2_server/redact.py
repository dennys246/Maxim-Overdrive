"""Redaction of a session log, so a playtest's evidence can be public while the player's words stay private.

The owner chose redacted copies in the repository and the originals off it (O139, O140;
``docs/plans/playtest_data_note.md`` §3, §5). Two texts can hold a person's words: a ``say`` intent's text, and a
vendor line's text (``{"line": {"text": ...}}``), since the vendor's prompts carry what the player said. Each becomes
the placeholder repeated to the same length, so the intent parser still reads a ``say`` (1 to 200 characters) and a
line keeps its length. Neither text reaches the simulation's digest or the playtest numbers (the note's §3), so a
redacted log replays and measures as its original does; the tests check that on a log, and the step checks it on
every committed log.

It fails closed (slice 2's build review, trust SHOULD-FIX 1 and delta SHOULD-FIX 1): a record is redacted only in a
shape the server writes (``server._log_line``), with every value the type or the closed word it must be: each intent
as the slice's own parser reads it, a line's state and source from their vocabularies, numbers as numbers, a digest as
hex. Any other shape or value, a repeated key, a line that isn't UTF-8 JSON or a target that exists is refused,
writing nothing. The meta record's ``data`` is the data files the session ran on, authored text and not a player's,
and is copied as it is. Server-made reasons that are free text (a line's ``why_canned``, a client's ``why``) are
blanked too. Records with no text are copied byte for byte: the meta line is written with JSON's default separators
and the rest compactly, and a copy keeps whichever each had.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from pathlib import Path

from simcore.core.checks import shown
from slice2_server.config import NPC_STATES
from slice2_server.intents import parse
from slice2_server.metrics import LogRefused
from slice2_server.wire import WireRefused

PLACEHOLDER = "x"
# Each record the server logs, by its keys; and each intent the parser takes, by its keys (``intents.parse``).
RECORDS = (
    {"meta"}, {"tick", "intents"}, {"line", "tick"}, {"stats", "tick", "work_j"}, {"end"}, {"crashed"},
    {"client", "tick"}, {"client", "why", "tick"},
)  # fmt: skip
LINE = {"type", "text", "state", "source", "latency_s", "queued_s", "why_canned"}  # and "reply", from session 3
META = {"log", "rules", "dx_m", "tick_s", "engine", "data"}  # "rules" from 2026-12-03
SOURCES = ("llm", "canned")


def _blank(text: object, where: str) -> str:
    if not isinstance(text, str):
        raise LogRefused(f"{where}: a text that isn't a string can't be redacted")
    return PLACEHOLDER * len(text)


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    record = dict(pairs)
    if len(record) != len(pairs):
        raise LogRefused("a record repeats a key, so what a reader sees isn't what is written")
    return record


def _number(value: object) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool)


def _whole(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _require(ok: bool, what: str, where: str) -> None:
    if not ok:
        raise LogRefused(f"{where}: {what} the server doesn't log")


def _intent(intent: object, where: str) -> object:
    _require(isinstance(intent, dict), "an intent", where)
    assert isinstance(intent, dict)
    try:
        parse(intent)
    except WireRefused as exc:
        raise LogRefused(f"{where}: an intent the server doesn't log ({exc})") from exc
    return {**intent, "text": _blank(intent["text"], where)} if intent["type"] == "say" else intent


def _line(line: object, where: str) -> dict[str, object]:
    _require(isinstance(line, dict) and LINE <= set(line) <= LINE | {"reply"}, "a line", where)
    assert isinstance(line, dict)
    _require(line["type"] == "npc_line" and line["state"] in NPC_STATES and line["source"] in SOURCES, "a line", where)
    _require(_number(line["latency_s"]) and _number(line["queued_s"]), "a line's timing", where)
    _require(isinstance(line.get("reply", False), bool), "a line's reply flag", where)
    why = line["why_canned"]
    return {**line, "text": _blank(line["text"], where), "why_canned": why if why is None else _blank(why, where)}


def _plain(record: dict[str, object], where: str) -> None:
    """The records with no text: each value the type the server writes."""
    meta, end, stats = record.get("meta"), record.get("end"), record.get("stats")
    _require("tick" not in record or _whole(record["tick"]), "a tick", where)
    _require("work_j" not in record or _number(record["work_j"]), "a body's work", where)
    _require(meta is None or (isinstance(meta, dict) and set(meta) <= META), "a meta record", where)
    _require(end is None or _is_end(end), "an end record", where)
    _require("crashed" not in record or record["crashed"] == {"tick": _tick_of(record["crashed"])}, "a crash", where)
    _require(stats is None or (isinstance(stats, dict) and all(map(_number, stats.values()))), "a stats record", where)
    client = record.get("client")
    _require(client is None or client == ("left" if "why" in record else "joined"), "a client record", where)


def _is_end(end: object) -> bool:
    if not isinstance(end, dict) or set(end) != {"tick", "digest"} or not _whole(end["tick"]):
        return False
    digest = end["digest"]
    return isinstance(digest, str) and len(digest) == 64 and set(digest) <= set("0123456789abcdef")


def _tick_of(crashed: object) -> object:
    tick = crashed.get("tick") if isinstance(crashed, dict) else None
    return tick if _whole(tick) else object()


def _redacted(record: dict[str, object], where: str) -> dict[str, object] | None:
    """The record with its texts replaced, or None if it holds none; a shape the server doesn't write is refused."""
    _require(set(record) in RECORDS, f"a record with keys {sorted(record)[:8]}", where)
    _plain(record, where)
    if "intents" in record:
        _require(isinstance(record["intents"], list), "intents that aren't a list:", where)
        intents = [_intent(i, where) for i in record["intents"]]  # type: ignore[union-attr]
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
        except ValueError as exc:  # an integer past Python's digit limit
            raise LogRefused(f"{where} can't be read: {shown(str(exc))}") from exc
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
