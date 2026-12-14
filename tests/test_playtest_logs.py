"""Committed playtest logs hold no player's words (O139, O140): every spike's, on every gate run.

Slice 2's build review (round 1, Architecture A4, Wire integrity W2) found the check ran once, in slice 2's brief,
over slice 1's folder only, so an unredacted log committed later would pass every gate. This reads every
``spikes/*/playtest_logs/*.jsonl`` and every free text the server logs in one, and checks their hashes.
"""

import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FOLDERS = sorted(ROOT.glob("spikes/*/playtest_logs"))
LOGS = sorted(p for folder in FOLDERS for p in folder.glob("*.jsonl"))


def _texts(record: dict[str, object]) -> list[object]:
    """Every free text a server log record can carry: a say, a vendor line, its canned reason, a client's reason."""
    intents = record.get("intents")
    texts: list[object] = [
        i.get("text") for i in (intents if isinstance(intents, list) else []) if isinstance(i, dict) and "text" in i
    ]
    line = record.get("line")
    if isinstance(line, dict):
        texts += [line.get("text"), *([line["why_canned"]] if line.get("why_canned") is not None else [])]
    if "why" in record:
        texts.append(record["why"])
    return texts


def test_there_are_committed_logs_to_check() -> None:
    assert [p.relative_to(ROOT).as_posix() for p in FOLDERS] == ["spikes/slice/playtest_logs"]
    assert len(LOGS) == 6


@pytest.mark.parametrize("log", LOGS, ids=lambda p: p.name)
def test_every_text_in_a_committed_log_is_the_placeholder(log: Path) -> None:
    bad = []
    for number, raw in enumerate(log.read_text().splitlines(), 1):
        record = json.loads(raw)
        assert isinstance(record, dict)
        bad += [number for text in _texts(record) if not isinstance(text, str) or not text or set(text) != {"x"}]
    assert not bad, f"{log.name}: unredacted text on lines {bad[:10]}"


@pytest.mark.parametrize("folder", FOLDERS, ids=lambda p: p.parent.name)
def test_every_committed_log_has_its_hash_and_matches_it(folder: Path) -> None:
    sums = dict(reversed(line.split(maxsplit=1)) for line in (folder / "SHA256SUMS").read_text().splitlines())
    assert sorted(sums) == sorted(p.name for p in folder.glob("*.jsonl"))
    for name, digest in sums.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest, name


def test_the_check_finds_a_spoken_line() -> None:
    # The scan's own proof: a log as the server writes it, before redaction, fails.
    said = {"tick": 3, "intents": [{"type": "say", "text": "hello"}]}
    line = {"line": {"type": "npc_line", "text": "xx", "why_canned": "timed out"}, "tick": 3}
    left = {"client": "left", "why": "x", "tick": 4}
    assert _texts(said) == ["hello"]
    assert _texts(line) == ["xx", "timed out"]
    assert _texts(left) == ["x"]
