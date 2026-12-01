"""Stage 1b's label formats (brief §7, W10, W11; build checklist): a label set's blind sheet, its key and the owner's
labels, each a JSON-lines file whose first line is a versioned header naming the label set.

- **Sheet** (``specgen1b-sheet``): what the labelling page shows, by blind id: the prompt, and nothing of the key.
- **Key** (``specgen1b-key``): each blind id's sample key (pack, model, arm, prompt, seed), why it was drawn, and its
  weight, the inverse of its chance of being drawn (4 for the final test's 25% sample, plan §5; a cell's candidates
  over the four drawn at an iteration). Its header names the models whose B-arm labels were cut at the draw
  (plan §5: only S, only at the final test), which the rule then reads (build round 1, A4).
- **Labels** (``specgen1b-labels``): the page's output, one row per labelled id: ``label`` (yes, partly or no), the
  optional ``failures`` ticked from the instrument's ten themes (brief §7, O97), and an optional ``note``.

A label's key is (label set, item id), so sets from different iterations never collide (W10). The reader refuses an
unknown version, label, failure theme, id, a repeated id or theme, or files of different label sets.
"""

from __future__ import annotations

import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from specgen1b.instrument import Instrument
from specgen1b.records import SampleKey
from specgen1b.strict import FileRefused, exact_keys, read_jsonl

VERSION = 1
SHEET, KEY, LABELS = "specgen1b-sheet", "specgen1b-key", "specgen1b-labels"
LABEL_VALUES = ("yes", "partly", "no")
DRAWN_AS = ("c1", "c0", "fault_sample")  # a C1 candidate; a C0 candidate (the A3 rerun); plan §5's 25% sample
_HEADER = {"kind", "format", "version", "label_set"}
SET_NAME = re.compile(r"^(test|k[0-9]{2})$")  # the final test's set, or iteration k's
_KEY_ROW = {"id", "pack", "model", "arm", "prompt_id", "seed", "drawn_as", "weight"}
_LABEL_ROW = {"id", "label", "failures"}
TEST_SET = "test"


def iteration_set(k: int) -> str:
    """Iteration k's label set's name, the one place it is built (build delta 2, NA1)."""
    return f"k{k:02d}"


def set_name(split: str, iteration: int | None) -> str | None:
    """The one label set a run set's context reads: the final test's, iteration k's, or none for the A3 rerun scored
    alone."""
    if split == "test":
        return TEST_SET
    return iteration_set(iteration) if split == "tuning" and iteration is not None else None


@dataclass(frozen=True)
class Label:
    label_set: str
    sample: SampleKey
    label: str
    failures: tuple[str, ...]
    drawn_as: str
    weight: float


def header(fmt: str, label_set: str, *, cut: list[str] | None = None) -> dict[str, Any]:
    head = {"kind": "header", "format": fmt, "version": VERSION, "label_set": label_set}
    return head if cut is None else {**head, "cut": cut}


def _rows(path: Path, fmt: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    rows = read_jsonl(path)
    if not rows:
        raise FileRefused(f"{path.name} is empty")
    head = rows[0]
    exact_keys(head, _HEADER | ({"cut"} if fmt == KEY else set()), f"{path.name}: header")
    if head["kind"] != "header" or head["format"] != fmt:
        raise FileRefused(f"{path.name}: not a {fmt} file")
    if type(head["version"]) is not int or head["version"] != VERSION:
        raise FileRefused(f"{path.name}: {fmt} version {head['version']!r} is not {VERSION}")
    if not isinstance(head["label_set"], str) or not SET_NAME.match(head["label_set"]):
        raise FileRefused(f"{path.name}: label_set {head['label_set']!r} is neither test nor kNN")
    return head, rows[1:]


def _key_row(row: Mapping[str, Any], where: str) -> None:
    exact_keys(row, _KEY_ROW, where)
    strings = ("id", "pack", "model", "arm", "prompt_id", "drawn_as")
    if not all(isinstance(row[k], str) for k in strings) or type(row["seed"]) is not int:
        raise FileRefused(f"{where}: {strings} are text and seed a whole number")
    w = row["weight"]
    whole = type(w) is int  # read_jsonl holds integers below 2**53, so isfinite never sees one past it (delta 3, N1)
    if not (whole or (type(w) is float and math.isfinite(w))) or w < 1:
        raise FileRefused(f"{where}: weight {w!r} must be a finite number of at least 1 (an inverse chance)")
    if row["drawn_as"] not in DRAWN_AS:
        raise FileRefused(f"{where}: drawn as {row['drawn_as']!r}")


def read_key(path: Path) -> tuple[str, tuple[str, ...], dict[str, dict[str, Any]]]:
    """A key's label set, the models cut at its draw, and its rows by blind id."""
    head, rows = _rows(path, KEY)
    cut = head["cut"]
    if not isinstance(cut, list) or cut not in ([], ["S"]) or (cut and head["label_set"] != "test"):
        raise FileRefused(f"{path.name}: cut {cut!r}: the only pre-registered cut is S's, at the final test (plan §5)")
    key: dict[str, dict[str, Any]] = {}
    for row in rows:
        _key_row(row, f"{path.name}: {row.get('id')!r}")
        if row["id"] in key:
            raise FileRefused(f"{path.name}: id {row['id']} appears twice")
        key[row["id"]] = row
    return head["label_set"], tuple(cut), key


def _label_row(row: Mapping[str, Any], inst: Instrument, where: str) -> tuple[str, tuple[str, ...]]:
    exact_keys(row, _LABEL_ROW, where, optional={"note"})
    if row["label"] not in LABEL_VALUES:
        raise FileRefused(f"{where}: label {row['label']!r} is not yes, partly or no")
    failures = row["failures"]
    if not isinstance(failures, list) or not all(isinstance(f, str) for f in failures):
        raise FileRefused(f"{where}: failures must be a list of theme names")
    unknown = sorted(set(failures) - set(inst.failures))
    if unknown or len(set(failures)) != len(failures):
        raise FileRefused(f"{where}: failures {failures} hold unknown {unknown} or a repeat; themes: {inst.failures}")
    if "note" in row and not isinstance(row["note"], str):
        raise FileRefused(f"{where}: a note is text")
    return row["label"], tuple(failures)


def read_labels(key_path: Path, labels_path: Path, inst: Instrument) -> dict[tuple[str, str], Label]:
    """Labels joined through their key, keyed by (label set, item id)."""
    key_set, _, key = read_key(key_path)
    head, rows = _rows(labels_path, LABELS)
    label_set = head["label_set"]
    if label_set != key_set:
        raise FileRefused(f"{labels_path.name} labels set {label_set!r}, its key is set {key_set!r}")
    out: dict[tuple[str, str], Label] = {}
    for row in rows:
        where = f"{labels_path.name}: {row.get('id')!r}"
        if not isinstance(row.get("id"), str) or row["id"] not in key:
            raise FileRefused(f"{where}: no such id in the key")
        if (label_set, row["id"]) in out:
            raise FileRefused(f"{where}: labelled twice")
        value, failures = _label_row(row, inst, where)
        k = key[row["id"]]
        sample = SampleKey(k["pack"], k["model"], k["arm"], k["prompt_id"], k["seed"])
        out[(label_set, row["id"])] = Label(label_set, sample, value, failures, k["drawn_as"], float(k["weight"]))
    return out


def by_sample(labels: Mapping[tuple[str, str], Label]) -> dict[SampleKey, Label]:
    """One label per sample, refused if a sample was labelled in two sets the same scoring reads."""
    out: dict[SampleKey, Label] = {}
    for (label_set, item), lab in sorted(labels.items()):
        if lab.sample in out:
            raise FileRefused(f"{lab.sample} is labelled twice ({label_set}, {item}): score one set at a time")
        out[lab.sample] = lab
    return out


def sheet_rows(label_set: str, items: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    return [header(SHEET, label_set), *({"id": i["id"], "prompt": i["prompt"]} for i in items)]
