"""What a stage 1b run ran on, and what the scorer re-derives its verdicts with (plan §7; build round 1, DB2, X5).

Re-derivation runs more than stage 1b's frozen files: stage 1's modules (``protocol``, ``geometry``, ``score``),
simcore's ``place`` in ``src/``, ``data/`` and the numerical stack the lockfile pins. A run's header records each, and
the scorer refuses a run whose record differs from the tree it scores on (``drift``), as stage 1's scorer refused a
data change. A deliberate rescore on a moved tree (plan §6, when the S steps land) is an explicit flag that the
output names, never a silent change of the pre-registered numbers.
"""

from __future__ import annotations

import hashlib
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import protocol  # stage 1's, read-only

from specgen1b import HERE, freeze
from specgen1b.strict import FileRefused

DATA = ("materials/core.yaml", "world/actions.yaml")
# The header fields re-derivation depends on, compared at scoring. Not `simcore_commit` (it moves with any commit;
# `src_tree` names the engine) or stage 1b's `spike_tree` (it covers the unfrozen host side; `frozen` covers the rest).
COMPARED = ("src_tree", "lockfile", "data_sha256")


def spike_tree(base: Path = HERE) -> str:
    """One digest of stage 1b's code and data (every file at the root and in packs/, by name)."""
    h = hashlib.sha256()
    for path in sorted([*base.glob("*.py"), *base.glob("*.yaml"), *(base / "packs").glob("*.yaml")]):
        h.update(path.relative_to(base).as_posix().encode() + b"\0" + path.read_bytes() + b"\0")
    return h.hexdigest()


def engine() -> dict[str, Any]:
    """The tree re-derivation runs on, outside the freezes: refused unless src is committed (``engine_tree``)."""
    lock = f"py{sys.version_info.major}.{sys.version_info.minor}.txt"
    try:
        src_tree = protocol.engine_tree()
    except RuntimeError as exc:  # stage 1's refusal of an uncommitted or borrowed src: reported as this one's
        raise FileRefused(str(exc)) from exc
    return {
        "src_tree": src_tree,
        "lockfile": {"name": lock, "sha256": protocol.sha256_file(protocol.ROOT / "constraints" / lock)},
        "data_sha256": {p: protocol.sha256_file(protocol.ROOT / "data" / p) for p in DATA},
        "stage1_tree": protocol.spike_tree(),
    }


def provenance(base: Path = HERE) -> dict[str, Any]:
    """What ran, for the header: refused unless stage 1's and stage 1b's frozen files are the frozen ones."""
    frozen = {"stage1": protocol.check_frozen(), "stage1b": freeze.check(base)}
    now = engine()
    return {
        "frozen": frozen,
        "simcore_commit": protocol.git(protocol.ROOT, "rev-parse", "HEAD"),
        "src_tree": now["src_tree"],
        "spike_tree": {"stage1": now["stage1_tree"], "stage1b": spike_tree(base)},
        "lockfile": now["lockfile"],
        "data_sha256": now["data_sha256"],
    }


def drift(head: Mapping[str, Any], now: Mapping[str, Any]) -> list[str]:
    """The header fields re-derivation depends on that differ from the tree being scored on."""
    moved = [k for k in COMPARED if head[k] != now[k]]
    if head["spike_tree"]["stage1"] != now["stage1_tree"]:  # typed by records._check_header
        moved.append("spike_tree.stage1")
    return moved
