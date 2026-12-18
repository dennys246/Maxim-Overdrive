"""Committed playtest logs hold no player's words (O139, O140): every spike's, on every gate run.

Slice 2's build review (round 1, Architecture A4, Wire integrity W2) found the check ran once, in slice 2's brief,
over slice 1's folder only, so an unredacted log committed later would pass every gate. This reads every
``spikes/*/playtest_logs/*.jsonl`` and every string and key in it, outside the meta record's ``data`` (the data files
the session ran on, authored text): each string must be the placeholder or a closed word at its place, and each key
one the server writes (an allowlist, so a new free-text field fails until it is redacted; delta 2 found keys and the
rest of the meta record unread, trust SF1, wire WX3). The meta record stands on the first line only. It checks the
hashes too.
"""

import hashlib
import json
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = sorted(ROOT.glob("spikes/*/playtest_logs"))
LOGS = sorted(p for folder in FOLDERS for p in folder.glob("*.jsonl"))


# The only strings a redacted log may hold outside its meta record (the data files it ran on, authored text) that
# aren't the placeholder: a few closed words and the end's digest (slice 2's build review, delta DA2, trust SF2).
WORDS = {
    ("intents", "type"): {"move", "kindle", "strike", "say", "ask"},
    # slice 2's ask: the request the server mapped from words the AI heard, public by O196 (ai.REQUESTS)
    ("intents", "act"): {"fan_on", "fan_off", "spray_room", "spray_dumpster", "spray_stall"},
    ("intents", "to"): {"vendor", "ai"},  # slice 2, O199: who the player's words were for (intents.LISTENERS)
    ("line", "type"): {"npc_line"},
    # the vendor's states, and slice 2's AI's (both slices' config.LINE_STATES)
    ("line", "state"): {
        "flee",
        "douse",
        "doused",
        "warn",
        "comment",
        "idle",
        "down",
        "fan_on",
        "fan_off",
        "spray_room",
        "spray_dumpster",
        "spray_stall",
    },
    ("line", "speaker"): {"vendor", "ai"},  # slice 2: who spoke a line
    ("line", "source"): {"llm", "canned"},
    ("client",): {"joined", "left"},
}
HEX = set("0123456789abcdef")
VERSION = re.compile(r"[a-z0-9-]{1,40}")  # a log's or rules' version, the meta record's only strings outside its data
# Every key the server writes outside the meta record's data, by where it stands (``server._log_line``,
# ``metrics.log_meta``): a key in the right set at the wrong place is text out of place (delta 3, wire WY4).
STATS = {"ticks", "tick_cpu_ms_mean", "tick_cpu_ms_max", "encode_cpu_ms_mean", "state_kb_mean", "overruns"}
KEYS = {
    (): {"meta", "tick", "intents", "line", "stats", "work_j", "end", "crashed", "client", "why"},
    ("meta",): {"log", "rules", "dx_m", "tick_s", "engine", "data"},
    ("meta", "engine"): {"tick_us", "physics_every"},
    ("intents",): {"type", "dir", "effort", "overdrive", "text", "act", "answered", "to", "heard"},
    ("line",): {"type", "text", "state", "source", "latency_s", "queued_s", "why_canned", "reply", "speaker"},
    ("stats",): STATS,
    ("end",): {"tick", "digest"},
    ("crashed",): {"tick"},
}


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    record = dict(pairs)
    assert len(record) == len(pairs), "a repeated key: what a reader sees isn't what is written"
    return record


def _strings(value: object, path: tuple[str, ...] = ()) -> list[tuple[tuple[str, ...], str]]:
    """Every string and key in a record outside its meta's data, with its path of keys (list positions dropped); a
    key is found at its own path with ``#key`` appended."""
    if path[:2] == ("meta", "data"):
        return []
    if isinstance(value, str):
        return [(path, value)]
    if isinstance(value, list):
        return [found for item in value for found in _strings(item, path)]
    if isinstance(value, dict):
        return [f for key, item in value.items() for f in [((*path, key, "#key"), key), *_strings(item, (*path, key))]]
    return []


def _allowed(path: tuple[str, ...], text: str) -> bool:
    if path[-1:] == ("#key",):
        return text in KEYS.get(path[:-2], set())
    if path == ("end", "digest"):
        return len(text) == 64 and set(text) <= HEX
    if path in {("meta", "log"), ("meta", "rules")}:
        return VERSION.fullmatch(text) is not None
    return text in WORDS.get(path, ()) or (bool(text) and set(text) == {"x"})


def _unredacted(raw: str, *, first: bool = False) -> list[str]:
    """What in one log line is neither the placeholder, a closed word or key at its place, nor the end's digest; and
    a meta record anywhere but the first line, or a first line that isn't one."""
    record = json.loads(raw, object_pairs_hook=_unique)
    bad = [] if (isinstance(record, dict) and "meta" in record) == first else ["meta"]
    return bad + ["/".join(path) for path, text in _strings(record) if not _allowed(path, text)]


def test_there_are_committed_logs_to_check() -> None:
    # Pinned: step 10 deletes the spike folders, and slice 1's logs must move first (plan §10 item 6).
    assert "spikes/slice/playtest_logs" in [p.relative_to(ROOT).as_posix() for p in FOLDERS]
    assert len(LOGS) >= 6


@pytest.mark.parametrize("log", LOGS, ids=lambda p: p.name)
def test_every_string_in_a_committed_log_is_the_placeholder_or_a_closed_word(log: Path) -> None:
    lines = enumerate(log.read_text().splitlines(), 1)
    bad = [f"{n}:{where}" for n, raw in lines for where in _unredacted(raw, first=n == 1)]
    assert not bad, f"{log.name}: unredacted text at {bad[:10]}"


@pytest.mark.parametrize("folder", FOLDERS, ids=lambda p: p.parent.name)
def test_every_committed_log_has_its_hash_and_matches_it(folder: Path) -> None:
    pairs = [line.split(maxsplit=1) for line in (folder / "SHA256SUMS").read_text().splitlines()]
    sums = {name: digest for digest, name in pairs}  # sha256sum writes the digest, then the name
    assert sorted(sums) == sorted(p.name for p in folder.glob("*.jsonl"))
    for name, digest in sums.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, name


@pytest.mark.parametrize(
    "raw",
    [
        '{"tick": 3, "intents": [{"type": "say", "text": "hello"}]}',
        '{"line": {"type": "npc_line", "text": "xx", "why_canned": "timed out"}, "tick": 3}',
        '{"client": "left", "why": "eof", "tick": 4}',
        '{"tick": 3, "intents": [{"type": "move", "dir": "hello"}]}',
        '{"line": {"type": "npc_line", "state": "hello"}, "tick": 3}',
        '{"crashed": {"tick": 3, "error": "hello"}}',
        '{"end": {"tick": 3, "digest": "hello"}}',
        '{"tick": 3, "intents": {"type": "say", "text": "hello"}}',
        # Delta 2 (trust SF1, wire WX3): text in a key, or in the meta record outside its data, or a second meta.
        '{"stats": {"hello": 1}, "tick": 1, "work_j": 0}',
        '{"tick": 3, "intents": [{"type": "move", "hello": 1}]}',
        '{"stats": {"digest": 1}, "tick": 1, "work_j": 0}',  # a key the server writes, at another place
        '{"tick": 3, "intents": [{"type": "move", "state": 1}]}',
        '{"tick": 3, "intents": [{"type": "say", "text": "xx", "to": "hello", "heard": true}]}',  # O199's listener
    ],
)
def test_the_scan_finds_any_text_outside_the_meta(raw: str) -> None:
    # The scan's own proof: each shape the build review planted, as a server could write it, fails.
    assert _unredacted(raw)


@pytest.mark.parametrize(
    "raw",
    [
        '{"meta": {"engine": "hello"}}',
        '{"meta": {"log": "Hello there"}}',
        '{"meta": {"hello": {"data": 1}}}',
        '{"meta": {"text": 1}}',
    ],
)
def test_the_scan_reads_the_meta_record_outside_its_data(raw: str) -> None:
    assert _unredacted(raw, first=True), "on the first line, where a meta record may stand: its text is still read"


def test_the_scan_refuses_a_repeated_key_and_passes_a_redacted_line() -> None:
    with pytest.raises(AssertionError, match="repeated key"):
        _unredacted('{"line": {"text": "xx"}, "line": {"text": "hello"}, "tick": 3}')
    assert (
        _unredacted('{"line": {"type": "npc_line", "text": "xx", "state": "warn", "source": "llm"}, "tick": 3}') == []
    )
    assert _unredacted('{"meta": {"log": "slice-log-2", "data": {"npc": {"persona": "authored"}}}}', first=True) == []
    said = '{"tick": 3, "intents": [{"type": "say", "text": "xx", "to": "ai", "heard": false}]}'  # O199's say
    assert _unredacted(said) == []
    assert _unredacted('{"meta": {"log": "slice-log-2"}}') == ["meta"], "a meta record off the first line"
    assert _unredacted('{"tick": 3, "intents": []}', first=True) == ["meta"], "a first line that isn't a meta record"
