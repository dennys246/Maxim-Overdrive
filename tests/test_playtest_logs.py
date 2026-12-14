"""Committed playtest logs hold no player's words (O139, O140): every spike's, on every gate run.

Slice 2's build review (round 1, Architecture A4, Wire integrity W2) found the check ran once, in slice 2's brief,
over slice 1's folder only, so an unredacted log committed later would pass every gate. This reads every
``spikes/*/playtest_logs/*.jsonl`` and every string in it outside the meta record, which must be the placeholder or a
closed word at its place (an allowlist, so a new free-text field fails until it is redacted), and checks the hashes.
"""

import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = sorted(ROOT.glob("spikes/*/playtest_logs"))
LOGS = sorted(p for folder in FOLDERS for p in folder.glob("*.jsonl"))


# The only strings a redacted log may hold outside its meta record (the data files it ran on, authored text) that
# aren't the placeholder: a few closed words and the end's digest (slice 2's build review, delta DA2, trust SF2).
WORDS = {
    ("intents", "type"): {"move", "kindle", "strike", "say"},
    ("line", "type"): {"npc_line"},
    ("line", "state"): {"flee", "douse", "doused", "warn", "comment", "idle"},
    ("line", "source"): {"llm", "canned"},
    ("client",): {"joined", "left"},
}
HEX = set("0123456789abcdef")


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    record = dict(pairs)
    assert len(record) == len(pairs), "a repeated key: what a reader sees isn't what is written"
    return record


def _strings(value: object, path: tuple[str, ...] = ()) -> list[tuple[tuple[str, ...], str]]:
    """Every string in a record outside its meta, with its path of keys (list positions dropped)."""
    if isinstance(value, str):
        return [(path, value)]
    if isinstance(value, list):
        return [found for item in value for found in _strings(item, path)]
    if isinstance(value, dict):
        return [found for key, item in value.items() if path or key != "meta" for found in _strings(item, (*path, key))]
    return []


def _unredacted(raw: str) -> list[str]:
    """What in one log line is neither the placeholder, a closed word at its place, nor the end's digest."""
    bad = []
    for path, text in _strings(json.loads(raw, object_pairs_hook=_unique)):
        if path == ("end", "digest") and len(text) == 64 and set(text) <= HEX:
            continue
        if text in WORDS.get(path, ()) or (text and set(text) == {"x"}):
            continue
        bad.append("/".join(path))
    return bad


def test_there_are_committed_logs_to_check() -> None:
    # Pinned: step 10 deletes the spike folders, and slice 1's logs must move first (plan §10 item 6).
    assert "spikes/slice/playtest_logs" in [p.relative_to(ROOT).as_posix() for p in FOLDERS]
    assert len(LOGS) >= 6


@pytest.mark.parametrize("log", LOGS, ids=lambda p: p.name)
def test_every_string_in_a_committed_log_is_the_placeholder_or_a_closed_word(log: Path) -> None:
    bad = [f"{n}:{where}" for n, raw in enumerate(log.read_text().splitlines(), 1) for where in _unredacted(raw)]
    assert not bad, f"{log.name}: unredacted text at {bad[:10]}"


@pytest.mark.parametrize("folder", FOLDERS, ids=lambda p: p.parent.name)
def test_every_committed_log_has_its_hash_and_matches_it(folder: Path) -> None:
    sums = dict(reversed(line.split(maxsplit=1)) for line in (folder / "SHA256SUMS").read_text().splitlines())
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
    ],
)
def test_the_scan_finds_any_text_outside_the_meta(raw: str) -> None:
    # The scan's own proof: each shape the build review planted, as a server could write it, fails.
    assert _unredacted(raw)


def test_the_scan_refuses_a_repeated_key_and_passes_a_redacted_line() -> None:
    with pytest.raises(AssertionError, match="repeated key"):
        _unredacted('{"line": {"text": "xx"}, "line": {"text": "hello"}, "tick": 3}')
    assert (
        _unredacted('{"line": {"type": "npc_line", "text": "xx", "state": "warn", "source": "llm"}, "tick": 3}') == []
    )
    assert _unredacted('{"meta": {"data": {"npc": {"persona": "authored"}}}}') == []
