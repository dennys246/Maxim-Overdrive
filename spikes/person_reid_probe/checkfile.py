"""The A-world encoding check's file formats, and their one owner (standard library only).

encoding_check.py writes, and read_encoding_check.py reads, under <out>:
- check.json: {"version", "notes", "code", "maxim", "stage3": {plan: {"path", "sha256"}}}, written by the first
  process and required to be identical in every later one (shards of one run);
- cells/<plan>_<index>.json: {"version", "plan", "index", "kind", "settings", "code", "maxim", "plans",
  "thresholds", "replay", "layers"}. replay holds L-online-ideal's false-match and miss over the report seeds at
  REPLAY_THRESHOLDS (stage2.summarize's percentile columns), recomputed from the check's own embeddings, to
  compare with the run's recorded cell file; plans is check.json's stage3, the plans its index was read in;
  layers holds each of LAYERS' Stage 1 selection, verdicts and curves.
Every reader refuses a version it doesn't know, a stray file in cells/, and a file whose name isn't its cell's.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

VERSION = 1
HEAD = ("version", "plan", "index", "kind", "settings", "code", "maxim", "plans", "thresholds")
LAYERS = ("encoding", "encoding_ungained", "features")
REPLAY_THRESHOLDS = (0.70, 0.85)
REPLAY_RATES = ("false_match", "miss")
REPLAY_PERCENTILES = ((50, "med"), (10, "p10"), (90, "p90"))  # stage2.summarize's columns
# Settings that don't reach the vector the check scores (the EC's mechanisms, and units, whose embeddings are equal
# either way): cells that differ only in these are replicates of one condition, on other seeds (review, bio S4).
NOT_IN_VECTOR = ("centroid", "min_delta", "units")


class CheckFileError(SystemExit):
    pass


def file_name(plan: str, index: int) -> str:
    return f"{plan}_{index}.json"


def write(path: Path, body: dict) -> None:
    """Atomically, through a temporary file of this process's own."""
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps({"version": VERSION, **body}, indent=1))
    tmp.replace(path)


def create(path: Path, body: dict) -> None:
    """Atomically and only if absent: FileExistsError if another process made it first."""
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps({"version": VERSION, **body}, indent=1))
    try:
        os.link(tmp, path)
    finally:
        tmp.unlink()


def read(path: Path) -> dict:
    body = json.loads(path.read_text())
    if body.get("version") != VERSION:
        raise CheckFileError(f"checkfile: {path} is version {body.get('version')!r}; this reader knows {VERSION}")
    return body


def read_cells(cells_dir: Path) -> list[dict]:
    """Every cell file, refused if the directory holds anything else or a file holds another cell than its name's."""
    out = []
    for path in sorted(cells_dir.iterdir()):
        body = read(path) if path.suffix == ".json" else None
        if body is None or path.name != file_name(body["plan"], body["index"]):
            raise CheckFileError(f"checkfile: {path} is not a cell file of its own name (a stray or a leftover)")
        out.append(body)
    return out


def condition(settings: dict[str, str]) -> tuple[tuple[str, str], ...]:
    """The settings that reach the check's vector: a cell's condition."""
    return tuple((k, v) for k, v in sorted(settings.items()) if k not in NOT_IN_VECTOR)
