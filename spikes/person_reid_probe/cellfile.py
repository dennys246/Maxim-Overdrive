"""The probe's cell files and plan listings: the one owner of their format (standard library only).

Stage 2 and Stage 3 write a cell file per cell through this module, and both readers read them through it, so the
format is stated once. ``stage2.py`` holds ``Cell`` to ``SETTINGS`` and the centre kinds to ``CENTRE_KINDS`` when
it is imported. A cell file has one row per (layer, threshold): the cell's settings as Python prints them (``None``
as empty), then ``layer`` and ``grid`` (the layer's thresholds, comma-joined), the selections and bars, and the
rates. A plan listing (``stage2_cells.json``, ``stage3_cells.json``) names every planned cell by index, kind and
settings; a cell file is trusted only where it matches its listing entry.
"""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path

SETTINGS = (
    "arm", "n", "ranges", "sigma_w", "p", "stress", "twins", "names",
    "centroid", "min_delta", "units", "e", "place", "identity", "gain_on",
)  # fmt: skip
CENTRE_KINDS = {"person": "centre", "world": "centre:world"}
LAYERS = ("ideal", "shipped")
BOOL_TEXT = ("True", "False")
LISTING_VERSION = 1


class CellFileError(SystemExit):
    """A cell file or listing that can't be trusted; raised, never handled, so the run stops with its reason."""


def as_text(value: object) -> str:
    """A setting as a cell file prints it: Python's str, None as empty."""
    return "" if value is None else str(value)


def file_name(index: int, kind: str) -> str:
    return f"{index:03d}_{kind.replace(':', '-').replace('=', '-')}.csv"


def index_of(path: Path) -> int:
    return int(path.name.split("_", 1)[0])


def _tmp_of(path: Path) -> Path:
    """A temporary name of this process's own, so two processes never share one (review, determinism NIT-C)."""
    return path.with_name(f"{path.name}.{os.getpid()}.tmp")


def write_cell(path: Path, rows: list[dict[str, object]]) -> None:
    """Write a cell file whole: a crash leaves only the .tmp, which no reader globs."""
    tmp = _tmp_of(path)
    with tmp.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), restval="")
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def _check_header(path: Path, header: list[str]) -> None:
    if "kind" not in header or "layer" not in header:
        raise CellFileError(f"cellfile: {path.name} has no kind or layer column")
    found = tuple(header[header.index("kind") + 1 : header.index("layer")])
    if found != SETTINGS:
        raise CellFileError(f"cellfile: {path.name} has settings columns {found}, not {SETTINGS}")


def _check_layer(path: Path, layer: str, rows: list[dict[str, str]]) -> None:
    if not rows:
        raise CellFileError(f"cellfile: {path.name} has no {layer} rows")
    grid = rows[0]["grid"]
    if any(r["grid"] != grid for r in rows):
        raise CellFileError(f"cellfile: {path.name} mixes {layer} grids")
    if [r["threshold"] for r in rows] != grid.split(","):
        raise CellFileError(f"cellfile: {path.name} {layer} rows don't match its grid (truncated or reordered)")
    bars = [k for k in rows[0] if k.startswith(("meets_band_", "meets_well_", "game_bar_"))]
    bad = {k: rows[0][k] for k in bars if rows[0][k] not in (*BOOL_TEXT, "")}
    if bad:
        raise CellFileError(f"cellfile: {path.name} has bar values that are not True or False: {bad}")


def _check_widths(path: Path, rows: list[dict[str, str]]) -> None:
    """Refuse a short row (DictReader fills None) or a long one (a None key): a row cut mid-field, say (SF-A)."""
    for number, row in enumerate(rows, start=2):
        if None in row or any(v is None for v in row.values()):
            raise CellFileError(f"cellfile: {path.name} line {number} has the wrong number of fields")


def read_cell(path: Path) -> dict[str, list[dict[str, str]]]:
    """A cell file's rows by layer, refused unless every layer is complete and the columns are the format's."""
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        _check_header(path, list(reader.fieldnames or []))
        rows = list(reader)
    _check_widths(path, rows)
    by_layer = {lay: [r for r in rows if r["layer"] == lay] for lay in LAYERS}
    if len(rows) != sum(len(v) for v in by_layer.values()):
        raise CellFileError(f"cellfile: {path.name} has rows of an unknown layer")
    for layer, mine in by_layer.items():
        _check_layer(path, layer, mine)
    return by_layer


def settings_of(rows: dict[str, list[dict[str, str]]]) -> dict[str, str]:
    first = rows["ideal"][0]
    for r in (*rows["ideal"], *rows["shipped"]):
        if any(r[k] != first[k] for k in ("kind", *SETTINGS)):
            raise CellFileError("cellfile: a cell file's rows disagree on its settings")
    return {k: first[k] for k in SETTINGS}


def check_finished(path: Path, kind: str, settings: dict[str, str], shipped_grid: str) -> None:
    """A finished cell is skipped on resume only if its file is complete and holds this very cell."""
    rows = read_cell(path)
    found = settings_of(rows)
    if rows["ideal"][0]["kind"] != kind or found != settings:
        diff = {k: (found[k], settings[k]) for k in SETTINGS if found[k] != settings[k]}
        raise CellFileError(f"cellfile: {path.name} holds another cell ({diff}); use a fresh output directory")
    if rows["shipped"][0]["grid"] != shipped_grid:
        raise CellFileError(f"cellfile: {path.name} was written with another shipped grid")


def listing_entry(index: int, kind: str, settings: dict[str, object], **extra: object) -> dict[str, object]:
    return {"index": index, "kind": kind, "settings": {k: as_text(settings[k]) for k in SETTINGS}, **extra}


def write_listing(path: Path, entries: list[dict[str, object]], **header: object) -> None:
    """Write a plan listing, refusing to replace one that plans different cells (another run's directory)."""
    body = {"version": LISTING_VERSION, **header, "cells": entries}
    if path.exists():
        old = read_listing(path)
        ident = [(e["index"], e["kind"], e["settings"]) for e in entries]
        if [(e["index"], e["kind"], e["settings"]) for e in old["cells"]] != ident:
            raise CellFileError(f"cellfile: {path} plans other cells; use a fresh output directory")
    tmp = _tmp_of(path)
    tmp.write_text(json.dumps(body, indent=1))
    tmp.replace(path)


def read_listing(path: Path) -> dict:
    body = json.loads(path.read_text())
    if not isinstance(body, dict) or body.get("version") != LISTING_VERSION:
        raise CellFileError(f"cellfile: {path} is not a version {LISTING_VERSION} plan listing")
    indices = [e["index"] for e in body["cells"]]
    if indices != list(range(len(indices))):
        raise CellFileError(f"cellfile: {path} doesn't list cells 0..{len(indices) - 1} in order")
    return body


def planned_files(cells_dir: Path, listing: dict) -> tuple[dict[int, Path], list[int]]:
    """Each listed cell's file, and the listed cells without one; refused on a stray or duplicate file."""
    found: dict[int, Path] = {}
    for path in sorted(cells_dir.glob("*.csv")):
        index = index_of(path)
        if index in found:
            raise CellFileError(f"cellfile: two files for cell {index} in {cells_dir}")
        found[index] = path
    names = {e["index"]: file_name(e["index"], e["kind"]) for e in listing["cells"]}
    stray = [p.name for i, p in found.items() if names.get(i) != p.name]
    if stray:
        raise CellFileError(f"cellfile: files in {cells_dir} that the listing doesn't name: {stray}")
    return found, [i for i in names if i not in found]
