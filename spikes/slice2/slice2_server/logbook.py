"""A session log's records, read strictly: the one reader the redactor and the replay share.

Slice 2's build review (delta 2, trust SF1 and SF3) found two readers of one format at two strictnesses: the redactor
refused what replay then crashed on (a tick of ``1e400``, a stats value that is text), and neither looked at a key or a
meta value. ``read`` is now both readers' first step. A record is accepted only in a shape the server writes
(``server._log_line``, ``metrics.log_meta``), with every key from its closed set and every value the type or closed word
it must be: each intent as the slice's own parser reads it, a line's state and source from their vocabularies, numbers
finite, ticks whole and within two hours of play, a digest as hex, the meta record on the first line only, at this
slice's log version and grid, with ``data`` this slice's data reader takes (``config.parse``, with its bounds; delta 3
and 4, trust SF2) and a world built from it (the world's own checks). Records come in the server's order: ticks never
run backwards, one intents record a tick, nothing after the end (delta 3, trust NIT3). A line that isn't UTF-8 JSON, a
repeated key, a ``NaN`` or an integer past the digit limit is refused too. The ``data`` is the data files the session
ran on, authored text and not a player's: its keys and values are the data reader's to hold, and its strings are copied
as they are.
"""

from __future__ import annotations

import json
import math
import re
from collections.abc import Callable, Mapping
from pathlib import Path

from simcore.core.checks import shown
from slice2_server import LOG_VERSION, SPACINGS_M, config
from slice2_server.config import LINE_STATES
from slice2_server.intents import Intent, check_order, parse
from slice2_server.sim import ENGINE as CADENCE
from slice2_server.sim import Sim
from slice2_server.wire import WireRefused


class LogRefused(ValueError):
    """A session log this slice can't read: another layout or engine cadence, data that doesn't parse, a record the
    server doesn't write, or a file that isn't a whole log (a server killed mid-write). The message says which."""


# Each record the server logs, by its keys.
RECORDS = (
    {"meta"}, {"tick", "intents"}, {"line", "tick"}, {"stats", "tick", "work_j"}, {"end"}, {"crashed"},
    {"client", "tick"}, {"client", "why", "tick"},
)  # fmt: skip
LINE = {"type", "text", "state", "source", "latency_s", "queued_s", "why_canned"}
OPTIONAL_LINE = {"reply", "speaker"}  # "reply" from session 3; "speaker" from slice 2, and absent is the vendor
SOURCES = ("llm", "canned")
STATS = {"ticks", "tick_cpu_ms_mean", "tick_cpu_ms_max", "encode_cpu_ms_mean", "state_kb_mean", "overruns"}
META = {"dx_m", "tick_s"}  # and "log" and "engine" from slice-log-1, "rules" from 2026-12-03, "data" from slice-log-2
OPTIONAL_META = {"log", "engine", "rules", "data"}  # optional, so metrics can refuse an older log by its version
ENGINE = {"tick_us", "physics_every"}
VERSION = re.compile(r"[a-z0-9-]{1,40}")  # a log's or rules' version, as "slice-log-2"
# Two hours of play at the slice's 10 Hz (owner, 2026-12-14; O135): a replay of it runs about 3.4 minutes, where a day's
# ran about 41 (delta 4, trust SF3). The longest playtest so far reached tick 20310. The server stops there.
MAX_TICK = 2 * 3600 * 10


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    record = dict(pairs)
    if len(record) != len(pairs):
        raise LogRefused("a record repeats a key, so what a reader sees isn't what is written")
    return record


def _no_constant(name: str) -> object:
    raise LogRefused(f"{name} isn't a number the server writes")


def _number(value: object) -> bool:
    if isinstance(value, bool) or not isinstance(value, int | float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:  # an integer past a float's range
        return False


def _whole(value: object, low: int) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= low


def _tick(value: object) -> bool:
    return _whole(value, 0) and value <= MAX_TICK  # type: ignore[operator]


def _require(ok: bool, what: str, where: str) -> None:
    if not ok:
        raise LogRefused(f"{where}: {what} the server doesn't log")


def _check_intents(intents: object, where: str) -> None:
    _require(isinstance(intents, list), "intents that aren't a list", where)
    parsed: list[Intent] = []
    for intent in intents:  # type: ignore[union-attr]
        _require(isinstance(intent, dict), "an intent", where)
        try:
            parsed.append(parse(intent))
        except WireRefused as exc:
            raise LogRefused(f"{where}: an intent the server doesn't log ({exc.code})") from exc
    try:
        check_order(parsed)
    except WireRefused as exc:
        raise LogRefused(f"{where}: {exc.detail}, which the server doesn't log") from exc


def _check_line(line: object, where: str) -> None:
    _require(isinstance(line, dict) and LINE <= set(line) <= LINE | OPTIONAL_LINE, "a line", where)
    assert isinstance(line, dict)
    speaker = line.get("speaker", "vendor")
    states = LINE_STATES.get(speaker) if isinstance(speaker, str) else None
    _require(states is not None, "a line's speaker", where)
    assert states is not None
    _require(line["type"] == "npc_line" and line["state"] in states and line["source"] in SOURCES, "a line", where)
    _require(_number(line["latency_s"]) and _number(line["queued_s"]), "a line's timing", where)
    _require(isinstance(line.get("reply", False), bool), "a line's reply flag", where)
    why = line["why_canned"]
    _require(isinstance(line["text"], str) and (why is None or isinstance(why, str)), "a line's text", where)


def _is_meta(meta: object) -> bool:
    if not isinstance(meta, dict) or not META <= set(meta) <= META | OPTIONAL_META:
        return False
    versions = [meta.get("log", "-"), meta.get("rules", "-")]
    engine = meta.get("engine", dict.fromkeys(ENGINE, 1))  # an older log has none; its version refuses it
    return (
        all(isinstance(v, str) and VERSION.fullmatch(v) for v in versions)
        and _number(meta["dx_m"])
        and _number(meta["tick_s"])
        and isinstance(engine, dict)
        and set(engine) == ENGINE
        and all(_whole(v, 1) for v in engine.values())
    )


def _check_meta(meta: object, where: str) -> None:
    """The meta record's shape, then its version, then its data, each refused by name."""
    _require(_is_meta(meta), "a meta record", where)
    assert isinstance(meta, dict)
    version = meta.get("log")
    if version != LOG_VERSION:
        raise LogRefused(
            f"{where} is a {version or 'pre-version'} log; this slice reads {LOG_VERSION} only (a log replays only on"
            " the engine it was recorded on)"
        )
    try:
        cfg = config.parse(meta.get("data"))
    except (ValueError, KeyError, TypeError) as exc:
        raise LogRefused(f"{where}: data this slice can't run on ({shown(str(exc))})") from exc
    cadence = {"tick_us": CADENCE.tick_us, "physics_every": CADENCE.physics_every}
    if meta.get("engine") != cadence:
        raise LogRefused(
            f"{where} was recorded at engine cadence {shown(str(meta.get('engine')))}, this slice runs {cadence}"
        )
    _require(meta["dx_m"] in SPACINGS_M, "a grid", where)
    try:  # the world's own checks: the stall in open air, the action limits, no tunnelling (delta 4, trust SF2),
        Sim(cfg, dx_m=meta["dx_m"], tick_s=meta["tick_s"])  # and the engine's tick (delta 5, D5-SF1)
    except ValueError as exc:
        raise LogRefused(f"{where}: a world this slice won't build ({shown(str(exc))})") from exc


def _is_end(end: object) -> bool:
    if not isinstance(end, dict) or set(end) != {"tick", "digest"} or not _tick(end["tick"]):
        return False
    digest = end["digest"]
    return isinstance(digest, str) and len(digest) == 64 and set(digest) <= set("0123456789abcdef")


def _is_stats(stats: object) -> bool:
    """Every figure finite, over at least one tick (the means divide by it; delta 3, trust SF1), overruns counted."""
    if not isinstance(stats, dict) or set(stats) != STATS or not all(map(_number, stats.values())):
        return False
    return _whole(stats["ticks"], 1) and _whole(stats["overruns"], 0)


def check(record: dict[str, object], where: str, *, first: bool) -> None:
    """Refuse ``record`` unless it is a shape the server writes, every value what it must be; ``first`` says whether
    it is the log's first line, the meta record's only place."""
    _require(set(record) in RECORDS, f"a record with keys {shown(sorted(record))}", where)
    _require(("meta" in record) == first, "a meta record off the first line, or a first line that isn't one,", where)
    _require("tick" not in record or _tick(record["tick"]), "a tick", where)
    _require("work_j" not in record or _number(record["work_j"]), "a body's work", where)
    _require("end" not in record or _is_end(record["end"]), "an end record", where)
    _require("crashed" not in record or record["crashed"] == {"tick": _crash_tick(record["crashed"])}, "a crash", where)
    _require("stats" not in record or _is_stats(record["stats"]), "a stats record", where)
    joined_or_left = "left" if "why" in record else "joined"
    _require("client" not in record or record["client"] == joined_or_left, "a client record", where)
    _require(isinstance(record.get("why", ""), str), "a client's reason", where)
    if "meta" in record:
        _check_meta(record["meta"], where)
    if "intents" in record:
        _check_intents(record["intents"], where)
    if "line" in record:
        _check_line(record["line"], where)


def _crash_tick(crashed: object) -> object:
    tick = crashed.get("tick") if isinstance(crashed, dict) else None
    return tick if _tick(tick) else object()


def _decoded(raw: str, where: str) -> object:
    hook: Callable[[list[tuple[str, object]]], Mapping[str, object]] = _unique
    try:
        return json.loads(raw, object_pairs_hook=hook, parse_constant=_no_constant)
    except json.JSONDecodeError as exc:
        raise LogRefused(f"{where} isn't a whole record ({exc.msg}); was the server killed mid-write?") from exc
    except LogRefused as exc:
        raise LogRefused(f"{where} can't be read: {exc}") from exc
    except ValueError as exc:  # an integer past Python's digit limit
        raise LogRefused(f"{where} can't be read: {shown(str(exc))}") from exc
    except RecursionError as exc:
        raise LogRefused(f"{where} can't be read: nested too deep") from exc


def read(path: Path) -> list[tuple[str, dict[str, object]]]:
    """Every record of the log at ``path``, with the line it was read from, each checked; or ``LogRefused``."""
    try:
        lines = path.read_bytes().decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise LogRefused(f"{path.name} isn't UTF-8 (byte {exc.start})") from exc
    records: list[tuple[str, dict[str, object]]] = []
    order = _Order()
    for number, raw in enumerate(lines, 1):
        where = f"{path.name} line {number}"
        record = _decoded(raw, where)
        if not isinstance(record, dict):
            raise LogRefused(f"{where} isn't a record")
        check(record, where, first=number == 1)
        order.see(record, where)
        records.append((raw, record))
    if not records:
        raise LogRefused(f"{path.name} doesn't start with a meta record")
    return records


class _Order:
    """The server's order, which replay relies on: it keeps one intents record a tick and stops at the end, so a log
    out of order would replay as some other session without saying so (delta 3, trust NIT3). After the end only the
    client's leaving may come: ``Server.close`` logs the end, then drops the client."""

    def __init__(self) -> None:
        self.tick, self.intents_tick, self.ended = -1, -1, False

    def see(self, record: dict[str, object], where: str) -> None:
        _require(not self.ended or record.get("client") == "left", "a record after the session's end", where)
        tick = _tick_of(record)
        if tick is not None:
            _require(tick >= self.tick, "a tick before the one above it", where)
            self.tick = tick
        if "intents" in record:
            _require(tick is not None and tick > self.intents_tick, "a second intents record for one tick", where)
            self.intents_tick = self.tick
        if "end" in record:
            # the server logs a tick's intents, then steps it: a clean end comes a tick after them (delta 4, trust
            # NIT2); a crash mid-step is logged at the intents' own tick, for replay to reach it
            _require(tick is not None and tick > self.intents_tick, "an end at its last intents' tick", where)
        self.ended = self.ended or "end" in record or "crashed" in record  # for good (delta 4, trust SF1, DZ1, WZ1)


def _tick_of(record: dict[str, object]) -> int | None:
    held = record.get("end", record.get("crashed", record))
    tick = held.get("tick") if isinstance(held, dict) else None
    return tick if isinstance(tick, int) else None
