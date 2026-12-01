"""How stage 1b reads its own files: simcore's strict YAML (``loaders.read_yaml``, which refuses repeated keys and
unbuildable scalars), then exact keys and a known version, or a ``FileRefused`` naming the file and what is wrong.

Every stage 1b format is versioned (CLAUDE.md, "Every format is versioned"): a reader refuses a version it doesn't
know, loudly, and never guesses at a missing key.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence, Set
from pathlib import Path
from typing import Any

from simcore.adapters.loaders import read_yaml
from simcore.core.refusals import Refused


class FileRefused(ValueError):
    """A stage 1b file isn't one this code reads: its version, its keys or a value is wrong."""


def read_yaml_mapping(path: Path) -> dict[str, Any]:
    try:
        data = read_yaml(path)
    except Refused as exc:
        raise FileRefused(f"{path.name}: {exc}") from exc
    if not isinstance(data, dict):
        raise FileRefused(f"{path.name}: a mapping is required, not {type(data).__name__}")
    return data


def exact_keys(m: Mapping[str, Any], keys: Set[str], what: str, *, optional: Set[str] = frozenset()) -> None:
    """``m`` holds every key of ``keys``, and nothing outside ``keys`` and ``optional``."""
    if not isinstance(m, Mapping):
        raise FileRefused(f"{what}: a mapping is required, not {type(m).__name__}")
    missing = sorted(keys - set(m))
    extra = sorted(set(m) - keys - optional)
    if missing or extra:
        raise FileRefused(f"{what}: missing keys {missing}, unknown keys {extra}")


def version(m: Mapping[str, Any], known: int, what: str) -> None:
    v = m.get("version")
    if type(v) is not int or v != known:
        raise FileRefused(f"{what}: version {v!r} is not {known}, the only version this code reads")


def _no_repeats(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    keys = [k for k, _ in pairs]
    if len(set(keys)) != len(keys):
        raise ValueError(f"a key appears twice in one object: {sorted(k for k in set(keys) if keys.count(k) > 1)}")
    return dict(pairs)


def _no_constant(name: str) -> Any:
    raise ValueError(f"{name} is not JSON")


def _integer(text: str) -> int:
    value = int(text)
    if abs(value) >= 2**53:  # the wire's JSON_INT_MAX: past it a double can't hold the integer exactly
        raise ValueError(f"an integer of {len(text)} characters is past 2**53")
    return value


def _real(text: str) -> float:
    value = float(text)
    if not math.isfinite(value):
        raise ValueError(f"{text[:20]} overflows a float")
    return value


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    """A JSON-lines file, each line an object; a line that isn't one is refused with its number. Numbers are held as
    the wire's strict JSON holds them (integers below 2**53, finite reals, no NaN or Infinity; build delta 3, N1), and
    no key may repeat. An unreadable file, bytes that aren't UTF-8 or nesting too deep are refused too, never a
    traceback (build delta 2, TE2). Unlike the wire, nesting depth and lone surrogates aren't bounded here: no stage
    1b reader turns either into a verdict."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise FileRefused(f"{path.name}: not a readable UTF-8 file ({type(exc).__name__})") from exc
    rows: list[dict[str, Any]] = []
    for number, line in enumerate(text.splitlines(), start=1):
        try:
            row = json.loads(
                line, object_pairs_hook=_no_repeats, parse_constant=_no_constant, parse_int=_integer, parse_float=_real
            )
        except (ValueError, RecursionError) as exc:  # JSONDecodeError is a ValueError
            raise FileRefused(f"{path.name} line {number}: not strict JSON ({str(exc)[:80]})") from exc
        if not isinstance(row, dict):
            raise FileRefused(f"{path.name} line {number}: not a JSON object")
        rows.append(row)
    return rows


def write_jsonl(path: Path, rows: Sequence[Mapping[str, Any]]) -> None:
    path.write_text("".join(json.dumps(r, sort_keys=False) + "\n" for r in rows), encoding="utf-8")
