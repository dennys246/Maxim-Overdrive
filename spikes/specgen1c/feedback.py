"""Stage 1c's sentences (brief §4, §5), from ``feedback.yaml``: the list call's faults, the list check's fault and a
round's history lines. Every sentence's slots are fixed per key and checked when the file is read, so a message can
hold only whole numbers this code wrote and names the model wrote in its list, each held to r1's part-name pattern
(brief §3's one exception): the list call's faults name parts as the model did, never by an index it never wrote
(O165; the prompt review's S-9).
"""

from __future__ import annotations

import string
from collections.abc import Mapping
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from typing import Any

from specgen1b import feedback as feedback_1b
from specgen1b.faults import Fault
from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

from specgen1c import HERE
from specgen1c.parts import PartsList

FEEDBACK = HERE / "feedback.yaml"
SENTENCES_1B = HERE / "sentences_1b.yaml"  # stage 1b's codes in stage 1c's loop (O165)
LIST_SLOTS = {
    ("parts_read", "truncated"): set(),
    ("parts_read", "form"): set(),
    ("parts_ref", "duplicate_name"): {"name"},
    ("parts_ref", "floor_name"): set(),
    ("parts_ref", "on_floor_mixed"): {"name"},
    ("parts_ref", "on_unknown"): {"name", "entry"},
    ("parts_ref", "on_self"): {"name"},
    ("parts_ref", "no_chain"): {"name"},
    ("parts_budget", "parts"): {"count", "limit"},
    ("parts_budget", "primitives"): {"count", "limit"},
}
# The indices each list fault carries (``parts.py``), from which its sentence's values come.
LIST_AT = {
    ("parts_read", "truncated"): set(),
    ("parts_read", "form"): set(),
    ("parts_ref", "duplicate_name"): {"part", "other"},
    ("parts_ref", "floor_name"): {"part"},
    ("parts_ref", "on_floor_mixed"): {"part", "entry"},
    ("parts_ref", "on_unknown"): {"part", "entry"},
    ("parts_ref", "on_self"): {"part"},
    ("parts_ref", "no_chain"): {"part"},
    ("parts_budget", "parts"): {"count", "limit"},
    ("parts_budget", "primitives"): {"count", "limit"},
}
COUNT_SLOTS = {"part", "name", "count", "built"}
ROUND_OUTCOMES = ("kept", "failed_m1", "not_kept", "list_refused")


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


@cache
def load_sentences_1b() -> feedback_1b.Sentences:
    """Stage 1c's corrected copy of stage 1b's sentences, read by stage 1b's own reader (O165)."""
    return feedback_1b.read_sentences(SENTENCES_1B)


def _filled(template: str, slots: set[str], f: Fault, **extra: object) -> str:
    if set(f.at) | set(extra) != slots:
        raise KeyError(f"{f.code} names {sorted(slots)}, the fault carries {sorted(f.at)}")
    return template.format(**f.at, **extra)


def _list_values(f: Fault, written: PartsList | None) -> dict[str, object]:
    """What a list fault's sentence may say: its whole numbers, and the names its indices point at in the list as
    written (a ``parts_read`` fault has no list; every other one was read before it was refused)."""
    values: dict[str, object] = {k: v for k, v in f.at.items() if k in ("count", "limit")}
    if "part" in f.at:
        if written is None:
            raise KeyError(f"{f.code} ({f.cause}) names a part, and no written list was given")
        part = written.parts[f.at["part"]]
        values["name"] = part.name
        if "entry" in f.at:
            values["entry"] = part.on[f.at["entry"]]
    return values


def list_message(f: Fault, written: PartsList | None = None, s: Sentences | None = None) -> str:
    """The user turn after a refused list call: its one fault, then the closing sentence. ``written`` is the list as
    the model wrote it (``parts.read_parts``), for the names a sentence uses."""
    s = load_sentences() if s is None else s
    assert f.cause is not None
    key = (f.code, f.cause)
    if set(f.at) != LIST_AT[key]:
        raise KeyError(f"{f.code} ({f.cause}) carries {sorted(LIST_AT[key])}, this fault {sorted(f.at)}")
    values = _list_values(f, written)  # every slot is among them: LIST_SLOTS and LIST_AT agree (tested)
    return f"{f.code}: {s.list_faults[key].format(**{k: values[k] for k in LIST_SLOTS[key]})} {s.closing_list}"


def count_sentence(f: Fault, listed: PartsList, s: Sentences | None = None) -> str:
    """A ``parts_count`` fault's words, the part's name looked up in the list by its index."""
    s = load_sentences() if s is None else s
    return f"{f.code}: " + _filled(s.parts_count, COUNT_SLOTS, f, name=listed.parts[f.at["part"]].name)


def history_line(round_k: int, outcome: str, s: Sentences | None = None) -> str:
    s = load_sentences() if s is None else s
    return s.rounds[outcome].format(round=round_k)
