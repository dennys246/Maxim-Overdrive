"""Stage 1c's labels (brief §7, §9): ``specgen1c-labels`` v1, and the blind set the owner labels. Throwaway spike code.

A **label set** is every C1 candidate of one R&D batch, both pipelines' together, blind to arm (brief §7): set
``<step>-b<bb>`` (``P-b01``), or ``final`` at the final test (step 6). Four JSON-lines files, each a versioned header
naming its set, then one row per item:

- **sheet** (``specgen1c-sheet``): each blind id and its prompt, nothing of the key;
- **items** (``specgen1c-items``): what the label page draws, each id's prompt and primitives, nothing of the key;
- **key** (``specgen1c-key``, under ``key/``): each id's sample key (step, pipeline, prompt set, prompt, seed);
- **labels** (``specgen1c-labels``, the page's output): the header names the rater (``owner`` or ``judge``), then
  ``{"id", "value", "reason", "note"?}`` per labelled id: ``value`` yes or not_yes, ``reason`` null for a yes and one
  main reason for a not-yes.

The order is blind: ids ``r001``... follow the SHA-256 of each sample key's canonical JSON, so no arm, prompt or
seed order shows and the set is the same however the runs were passed. The readers refuse an unknown version, value,
reason or id, an id twice, and files of two sets.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from specgen1b import labelsets as labelsets_1b
from specgen1b.strict import FileRefused, exact_keys, read_jsonl, write_jsonl

from specgen1c.outcomes import Outcome
from specgen1c.records import SampleKey

VERSION = 1
SHEET, ITEMS, KEY, LABELS = "specgen1c-sheet", "specgen1c-items", "specgen1c-key", "specgen1c-labels"
RATERS = ("owner", "judge")
VALUES = ("yes", "not_yes")
REASONS = ("missing_part", "another_object", "placement", "proportions", "world_type", "other")  # brief §7
SET_NAME = re.compile(r"(P|T[1-4])-b(0[1-9]|10)|final")
_HEADER = {"kind", "format", "version", "label_set"}
_KEY_ROW = {"id", "step", "pipeline", "prompt_set", "prompt_id", "seed"}


def set_name(step: str, batch: int) -> str:
    """Batch b of an R&D step's label set's name, the one place it is built."""
    return f"{step}-b{batch:02d}"


@dataclass(frozen=True)
class Label:
    label_set: str
    sample: SampleKey
    value: str
    reason: str | None


def header(fmt: str, label_set: str, **extra: str) -> dict[str, Any]:
    return {"kind": "header", "format": fmt, "version": VERSION, "label_set": label_set, **extra}


def rows(path: Path, fmt: str, extra: frozenset[str] = frozenset()) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """A file's header, checked to be this format's at this version, and its rows."""
    found = read_jsonl(path)
    if not found:
        raise FileRefused(f"{path.name} is empty")
    head = found[0]
    exact_keys(head, _HEADER | extra, f"{path.name}: header")
    if head["kind"] != "header" or head["format"] != fmt:
        raise FileRefused(f"{path.name}: not a {fmt} file")
    if type(head["version"]) is not int or head["version"] != VERSION:
        raise FileRefused(f"{path.name}: {fmt} version {head['version']!r} is not {VERSION}")
    if not (isinstance(head["label_set"], str) and SET_NAME.fullmatch(head["label_set"])):
        raise FileRefused(f"{path.name}: label set {head['label_set']!r} is neither <step>-b<bb> nor final")
    return head, found[1:]


def read_key(path: Path) -> tuple[str, dict[str, SampleKey]]:
    """A key's label set and each blind id's sample."""
    head, found = rows(path, KEY)
    key: dict[str, SampleKey] = {}
    for row in found:
        where = f"{path.name}: {row.get('id')!r}"
        exact_keys(row, _KEY_ROW, where)
        texts = all(isinstance(row[k], str) for k in ("id", "step", "pipeline", "prompt_set", "prompt_id"))
        if not (texts and type(row["seed"]) is int):
            raise FileRefused(f"{where}: an id and its key's four texts, and a whole-number seed")
        if row["id"] in key:
            raise FileRefused(f"{where}: appears twice")
        key[row["id"]] = SampleKey(row["step"], row["pipeline"], row["prompt_set"], row["prompt_id"], row["seed"])
    return head["label_set"], key


def _value(row: Mapping[str, Any], where: str) -> tuple[str, str | None]:
    exact_keys(row, {"id", "value", "reason"}, where, optional={"note"})
    value, reason = row["value"], row["reason"]
    if value not in VALUES:
        raise FileRefused(f"{where}: value {value!r} is not one of {list(VALUES)}")
    if (reason is not None) if value == "yes" else (reason not in REASONS):
        raise FileRefused(f"{where}: a yes has no reason; a not_yes has one main reason of {list(REASONS)}")
    if "note" in row and not isinstance(row["note"], str):
        raise FileRefused(f"{where}: a note is text")
    return value, reason


def read_labels(key_path: Path, labels_path: Path) -> tuple[str, dict[str, Label]]:
    """The rater and every label, by blind id, joined through the key."""
    label_set, key = read_key(key_path)
    head, found = rows(labels_path, LABELS, frozenset({"rater"}))
    if head["label_set"] != label_set:
        raise FileRefused(f"{labels_path.name} labels set {head['label_set']!r}; its key is set {label_set!r}")
    if head["rater"] not in RATERS:
        raise FileRefused(f"{labels_path.name}: rater {head['rater']!r} is not one of {list(RATERS)}")
    out: dict[str, Label] = {}
    for row in found:
        where = f"{labels_path.name}: {row.get('id')!r}"
        if not isinstance(row.get("id"), str) or row["id"] not in key:
            raise FileRefused(f"{where}: no such id in the key")
        if row["id"] in out:
            raise FileRefused(f"{where}: labelled twice")
        value, reason = _value(row, where)
        out[row["id"]] = Label(label_set, key[row["id"]], value, reason)
    return head["rater"], out


def blind(drawn: Sequence[Outcome]) -> list[tuple[str, Outcome]]:
    """Ids ``r001``... in the order of each sample key's SHA-256: no arm, prompt or seed order shows."""
    order = sorted(drawn, key=lambda o: hashlib.sha256(json.dumps(o.key.record(), sort_keys=True).encode()).digest())
    return [(f"r{n + 1:03d}", o) for n, o in enumerate(order)]


def page_prims(o: Outcome) -> list[dict[str, Any]]:
    """The scored object as the page draws it: stage 1b's form (``labelsets.page_prims``, which reads an outcome's
    spec and key only)."""
    return labelsets_1b.page_prims(o)  # type: ignore[arg-type]  # stage 1b's reads .spec and .key alone


def write_set(out_dir: Path, label_set: str, drawn: Sequence[Outcome], texts: Mapping[str, str]) -> int:
    """The sheet and the page's items, the key under ``key/``; never over an existing set. Returns the item count."""
    sheet, key_path, items = out_dir / "sheet.jsonl", out_dir / "key" / "key.jsonl", out_dir / "items.jsonl"
    for existing in (sheet, key_path, items):
        if existing.exists():
            raise FileExistsError(f"{existing} exists; label it, or move it aside to draw a new set")
    if not drawn:
        raise FileRefused(f"set {label_set} has no C1 candidate to label")
    blinded = blind(drawn)
    key_path.parent.mkdir(parents=True, exist_ok=True)
    write_jsonl(sheet, [header(SHEET, label_set), *({"id": i, "prompt": texts[o.key.prompt_id]} for i, o in blinded)])
    write_jsonl(key_path, [header(KEY, label_set), *({"id": i, **o.key.record()} for i, o in blinded)])
    write_jsonl(
        items,
        [
            header(ITEMS, label_set),
            *({"id": i, "prompt": texts[o.key.prompt_id], "prims": page_prims(o)} for i, o in blinded),
        ],
    )
    return len(blinded)
