"""Stage 1c's sentences (brief §4, §5), from ``feedback.yaml``: the list call's faults, the list check's fault and a
round's history lines. Every sentence's slots are fixed per key and checked when the file is read, so a message can
hold only whole numbers this code wrote and, for ``parts_count``, a listed part's name (brief §3's one exception).
"""

from __future__ import annotations

import string
from collections.abc import Mapping
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

from specgen1b.faults import Fault
from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

from specgen1c import HERE
from specgen1c.parts import PartsList

FEEDBACK = HERE / "feedback.yaml"
LIST_SLOTS = {
    ("parts_read", "truncated"): set(),
    ("parts_read", "form"): set(),
    ("parts_ref", "duplicate_name"): {"part", "other"},
    ("parts_ref", "floor_name"): {"part"},
    ("parts_ref", "on_unknown"): {"part", "entry"},
    ("parts_ref", "on_self"): {"part"},
    ("parts_ref", "no_chain"): {"part"},
    ("parts_budget", "parts"): {"limit"},
    ("parts_budget", "primitives"): {"limit"},
}
COUNT_SLOTS = {"part", "name", "count", "built"}
ROUND_OUTCOMES = ("kept", "failed_m1", "not_kept")


@dataclass(frozen=True)
class Sentences:
    list_faults: dict[tuple[str, str], str]
    closing_list: str
    parts_count: str
    rounds: dict[str, str]


def _fields(template: str) -> set[str]:
    """The slots a sentence names. A slot with a conversion or a format spec (``{round!r}``, ``{round:{x}}``) is
    refused: it could parse here and still fail when filled."""
    fields = set()
    for _, name, spec, conversion in string.Formatter().parse(template):
        if name is None:
            continue
        if spec or conversion:
            raise ValueError(f"slot {{{name}}} carries a conversion or format spec")
        fields.add(name)
    return fields


def _held(texts: Mapping[Any, str], slots: Mapping[Any, set[str]], what: str) -> None:
    if set(texts) != set(slots):
        raise FileRefused(f"{what}: sentences for {sorted(map(str, texts))}, expected {sorted(map(str, slots))}")
    for key, text in texts.items():
        if not isinstance(text, str):
            raise FileRefused(f"{what}: {key}'s sentence must be text")
        try:
            named = _fields(text)
        except ValueError as exc:
            raise FileRefused(f"{what}: {key}'s sentence isn't a format string ({exc})") from exc
        if named != slots[key]:
            raise FileRefused(f"{what}: {key}'s sentence must name exactly {sorted(slots[key])}")


def _list_faults(raw: object, what: str) -> dict[tuple[str, str], Any]:
    """``list_faults``: a mapping of codes, each a mapping of causes to sentences; any other shape is refused."""
    if not isinstance(raw, dict) or not all(isinstance(causes, dict) for causes in raw.values()):
        raise FileRefused(f"{what}: list_faults maps each code to a mapping of its causes' sentences")
    return {(code, cause): text for code, causes in raw.items() for cause, text in causes.items()}


def read_sentences(path: Path) -> Sentences:
    """``feedback.yaml``: version 1, every sentence present and naming exactly its slots. A file of another shape is
    refused, never a traceback."""
    raw = read_yaml_mapping(path)
    exact_keys(raw, {"version", "list_faults", "closing_list", "parts_count", "rounds"}, path.name)
    version(raw, 1, path.name)
    fixed = _list_faults(raw["list_faults"], path.name)
    if not isinstance(raw["rounds"], dict):
        raise FileRefused(f"{path.name}: rounds maps each outcome to its sentence")
    _held(fixed, LIST_SLOTS, path.name)
    _held({"closing_list": raw["closing_list"]}, {"closing_list": set()}, path.name)
    _held({"parts_count": raw["parts_count"]}, {"parts_count": COUNT_SLOTS}, path.name)
    _held(raw["rounds"], {key: {"round"} for key in ROUND_OUTCOMES}, f"{path.name}: rounds")
    return Sentences(fixed, raw["closing_list"], raw["parts_count"], dict(raw["rounds"]))


@cache
def load_sentences() -> Sentences:
    return read_sentences(FEEDBACK)


def _filled(template: str, slots: set[str], f: Fault, **extra: object) -> str:
    if set(f.at) | set(extra) != slots:
        raise KeyError(f"{f.code} names {sorted(slots)}, the fault carries {sorted(f.at)}")
    return template.format(**f.at, **extra)


def list_message(f: Fault, s: Sentences | None = None) -> str:
    """The user turn after a refused list call: its one fault, then the closing sentence."""
    s = load_sentences() if s is None else s
    assert f.cause is not None
    key = (f.code, f.cause)
    return f"{f.code}: {_filled(s.list_faults[key], LIST_SLOTS[key], f)} {s.closing_list}"


def count_sentence(f: Fault, listed: PartsList, s: Sentences | None = None) -> str:
    """A ``parts_count`` fault's words, the part's name looked up in the list by its index."""
    s = load_sentences() if s is None else s
    return f"{f.code}: " + _filled(s.parts_count, COUNT_SLOTS, f, name=listed.parts[f.at["part"]].name)


def history_line(round_k: int, outcome: str, s: Sentences | None = None) -> str:
    s = load_sentences() if s is None else s
    return s.rounds[outcome].format(round=round_k)
