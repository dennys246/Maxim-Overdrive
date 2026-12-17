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
seed order shows and the set is the same however the runs were passed. Every header names the set's **draw**, the
SHA-256 of its key's rows: a set drawn again under its name is another draw, so labels (and the page's browser
storage) never join a draw they weren't made on (review 5b, S5). The readers refuse an unknown version, value,
reason or id, an id twice, a key whose ids aren't in blind order or whose draw isn't its rows', and files of two
sets or two draws.
"""

from __future__ import annotations

import hashlib
import json
import re
import tempfile
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from specgen1b import labelsets as labelsets_1b
from specgen1b.strict import FileRefused, exact_keys, read_jsonl, write_jsonl

from specgen1c import draws
from specgen1c.instrument import load_instrument
from specgen1c.outcomes import Outcome
from specgen1c.records import SampleKey

VERSION = 1
SHEET, ITEMS, KEY, LABELS = "specgen1c-sheet", "specgen1c-items", "specgen1c-key", "specgen1c-labels"
RATERS = ("owner", "judge")
VALUES = ("yes", "not_yes")
REASONS = ("missing_part", "another_object", "placement", "proportions", "world_type", "other")  # brief §7
FINAL = "final"
DRAW = re.compile(r"sha256:[0-9a-f]{64}")  # a header's draw; the page pastes it into its script (review 5b, D1-S1)
_BATCH_SET = re.compile(r"([A-Z][A-Z0-9]*)-b([0-9]{2})")
_HEADER = {"kind", "format", "version", "label_set", "draw"}
_KEY_ROW = {"id", "step", "pipeline", "prompt_set", "prompt_id", "seed"}


def set_name(step: str, batch: int) -> str:
    """Batch b of an R&D step's label set's name, the one place it is built."""
    return f"{step}-b{batch:02d}"


def set_batch(label_set: str) -> tuple[str, int] | None:
    """The R&D step and batch a set's name names (``draws``' steps, b up to the instrument's ``max_batches``), None
    for the final test's; refused otherwise."""
    if label_set == FINAL:
        return None
    m = _BATCH_SET.fullmatch(label_set)
    if not (m and m[1] in draws.R_AND_D and 1 <= int(m[2]) <= load_instrument().max_batches):
        raise FileRefused(f"label set {label_set!r} is neither <step>-b<bb> of an R&D step's batch nor {FINAL}")
    return m[1], int(m[2])


def _key_digest(key_rows: Sequence[Mapping[str, Any]]) -> str:
    return "sha256:" + hashlib.sha256(json.dumps(list(key_rows), sort_keys=True).encode()).hexdigest()


def _blind_digest(record: Mapping[str, Any]) -> bytes:
    return hashlib.sha256(json.dumps(record, sort_keys=True).encode()).digest()


@dataclass(frozen=True)
class Label:
    label_set: str
    sample: SampleKey
    value: str
    reason: str | None


def header(fmt: str, label_set: str, draw: str, **extra: str) -> dict[str, Any]:
    return {"kind": "header", "format": fmt, "version": VERSION, "label_set": label_set, "draw": draw, **extra}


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
    if not isinstance(head["label_set"], str) or not (isinstance(head["draw"], str) and DRAW.fullmatch(head["draw"])):
        raise FileRefused(f"{path.name}: a header's label set is a text and its draw sha256:<64 hex digits>")
    set_batch(head["label_set"])
    return head, found[1:]


@dataclass(frozen=True)
class Key:
    label_set: str
    draw: str
    samples: Mapping[str, SampleKey]  # by blind id


def read_key(path: Path) -> Key:
    """A key's label set, its draw and each blind id's sample: its ids in blind order, its draw its rows', and every
    sample of its set's step (an R&D set's)."""
    head, found = rows(path, KEY)
    batch = set_batch(head["label_set"])
    key: dict[str, SampleKey] = {}
    for row in found:
        where = f"{path.name}: {row.get('id')!r}"
        exact_keys(row, _KEY_ROW, where)
        texts = all(isinstance(row[k], str) for k in ("id", "step", "pipeline", "prompt_set", "prompt_id"))
        if not (texts and type(row["seed"]) is int):
            raise FileRefused(f"{where}: an id and its key's four texts, and a whole-number seed")
        if row["id"] in key:
            raise FileRefused(f"{where}: appears twice")
        if batch is not None and row["step"] != batch[0]:
            raise FileRefused(f"{where}: a sample of step {row['step']!r} in set {head['label_set']}")
        key[row["id"]] = SampleKey(row["step"], row["pipeline"], row["prompt_set"], row["prompt_id"], row["seed"])
    order = sorted(key, key=lambda i: _blind_digest(key[i].record()))
    if order != [f"r{n + 1:03d}" for n in range(len(key))]:
        raise FileRefused(f"{path.name}: its ids aren't r001... in the blind order of their samples")
    if head["draw"] != _key_digest(found):
        raise FileRefused(f"{path.name}: its header's draw isn't the digest of its rows")
    return Key(head["label_set"], head["draw"], key)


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
    """The rater and every label, by blind id, joined through the key of the same set and draw."""
    k = read_key(key_path)
    label_set, key = k.label_set, k.samples
    head, found = rows(labels_path, LABELS, frozenset({"rater"}))
    if head["label_set"] != label_set:
        raise FileRefused(f"{labels_path.name} labels set {head['label_set']!r}; its key is set {label_set!r}")
    if head["draw"] != k.draw:
        raise FileRefused(f"{labels_path.name} labels another draw of set {label_set} than its key's")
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
    order = sorted(drawn, key=lambda o: _blind_digest(o.key.record()))
    return [(f"r{n + 1:03d}", o) for n, o in enumerate(order)]


def page_prims(o: Outcome) -> list[dict[str, Any]]:
    """The scored object as the page draws it: stage 1b's form (``labelsets.page_prims``, which reads an outcome's
    spec and key only)."""
    return labelsets_1b.page_prims(o)  # type: ignore[arg-type]  # stage 1b's reads .spec and .key alone


def write_set(out_dir: Path, label_set: str, drawn: Sequence[Outcome], texts: Mapping[str, str]) -> int:
    """The sheet (each id's prompt, for reading beside the page), the page's items and the key under ``key/``, into
    a new directory: never into an existing one, and never half a set (the files are written in a sibling and moved
    in whole). Returns the item count."""
    if out_dir.exists():
        raise FileExistsError(f"{out_dir} exists; label its set, or draw into a new directory")
    if not drawn:
        raise FileRefused(f"set {label_set} has no C1 candidate to label")
    blinded = blind(drawn)
    key_rows = [{"id": i, **o.key.record()} for i, o in blinded]
    d = _key_digest(key_rows)
    out_dir.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out_dir.parent) as tmp:
        new = Path(tmp) / "set"
        (new / "key").mkdir(parents=True)
        write_jsonl(
            new / "sheet.jsonl",
            [header(SHEET, label_set, d), *({"id": i, "prompt": texts[o.key.prompt_id]} for i, o in blinded)],
        )
        write_jsonl(new / "key" / "key.jsonl", [header(KEY, label_set, d), *key_rows])
        write_jsonl(
            new / "items.jsonl",
            [
                header(ITEMS, label_set, d),
                *({"id": i, "prompt": texts[o.key.prompt_id], "prims": page_prims(o)} for i, o in blinded),
            ],
        )
        new.rename(out_dir)  # one rename: the set appears whole (a directory made since the check above: an empty
        # one is replaced, a full one refuses the rename with an OSError; only that race reaches either)
    return len(blinded)
