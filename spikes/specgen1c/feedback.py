"""Stage 1c's sentences (brief §4, §5), from ``feedback.yaml``: the list call's faults, the list check's fault and a
round's history lines. Every sentence's slots are fixed per key and checked when the file is read, so a message can
hold only whole numbers this code wrote and names the model wrote in its list, each held to r1's part-name pattern
(brief §3's one exception): the list call's faults name parts as the model did, never by an index it never wrote
(O165a; the prompt review's S-9).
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


def template_fields(template: str) -> set[str]:
    """The slots a ``str.format`` template names, or ValueError (the one rule texts.py's templates are held to too).
    A slot with a conversion or a format spec (``{round!r}``, ``{round:{x}}``) is refused: it could parse here and
    still fail when filled."""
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
            named = template_fields(text)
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


def _texts_of(raw: object, depth: int, what: str) -> list[str]:
    """The sentences a mapping of ``depth`` levels holds, or FileRefused for any other shape."""
    if not isinstance(raw, dict):
        raise FileRefused(f"{what}: a mapping is required, not {type(raw).__name__}")
    if depth > 1:
        return [s for key, inner in raw.items() for s in _texts_of(inner, depth - 1, f"{what}: {key}")]
    if not all(isinstance(text, str) for text in raw.values()):
        raise FileRefused(f"{what}: each sentence must be text")
    return list(raw.values())


_SHAPED_1B = {
    "spec_faults",
    "rule_faults",
    "place_codes",
    "closing",
    "parse_failure",
    "world_outcome",
    "world_outcome_codes",
    "never_fed",
}


def _shaped_1b(path: Path) -> None:
    """The shape stage 1b's frozen reader assumes and doesn't check (delta 1, N-f): its sentences nested as it reads
    them, its code lists lists of text, and every sentence a template ``format`` can fill. Its own checks then run."""
    raw = read_yaml_mapping(path)
    missing = sorted(_SHAPED_1B - set(raw))  # unknown keys are the frozen reader's to refuse
    if missing:
        raise FileRefused(f"{path.name}: missing keys {missing}")
    sentences = [*_texts_of(raw["spec_faults"], 2, "spec_faults"), *_texts_of(raw["rule_faults"], 1, "rule_faults")]
    sentences += _texts_of(raw["place_codes"], 1, "place_codes")
    frozen = set(feedback_1b.load_sentences().place_codes)  # a code missing here would raise only when it fires
    if set(raw["place_codes"]) != frozen:
        raise FileRefused(f"{path.name}: place_codes must hold exactly stage 1b's codes, {sorted(frozen)}")
    sentences += _texts_of({k: raw[k] for k in ("closing", "parse_failure", "world_outcome")}, 1, path.name)
    for key in ("world_outcome_codes", "never_fed"):
        if not isinstance(raw[key], list) or not all(isinstance(code, str) for code in raw[key]):
            raise FileRefused(f"{path.name}: {key} is a list of codes")
    for text in sentences:
        try:
            template_fields(text)
        except ValueError as exc:
            raise FileRefused(f"{path.name}: {text!r} isn't a format string ({exc})") from exc


def read_sentences_1b(path: Path) -> feedback_1b.Sentences:
    """Stage 1c's corrected copy of stage 1b's sentences: held to the shape stage 1b's reader assumes, then read by
    that reader (O165), so a malformed copy is refused, never a traceback."""
    _shaped_1b(path)
    return feedback_1b.read_sentences(path)


@cache
def load_sentences_1b() -> feedback_1b.Sentences:
    return read_sentences_1b(SENTENCES_1B)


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
    the model wrote it, for the names a sentence uses, and must come from ``parts.read_parts``: that reader holds
    every name and ``on`` entry to the part-name pattern by a full match, so nothing else reaches a message (delta 1,
    N-d; step 4's ``round-1`` list goes through it too)."""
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
