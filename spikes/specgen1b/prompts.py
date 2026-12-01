"""Where a run's prompts come from (plan §3, §4): the tuning pool, iteration k's slice of it, and the sealed test set.

- **The tuning pool** is stage 1's 150 dev prompts (``protocol.load_prompts("dev")``), read-only.
- **The slice** for iteration k (from 1) is 20 of the pool's possible prompts, drawn with
  ``numpy.random.default_rng(1000 + k)`` (plan §4). Only possible prompts are drawn: the test set holds no impossible
  stratum, and rule 1 and rule 2 read possible prompts only (plan §3).
- **The test set** is read only at the final test, from the path the owner gives, and only when its SHA-256 is the
  freeze manifest's ``prompts_test``. Its format is read strictly; this code was written against fixtures, never the
  sealed file (plan §3).
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import labelling  # stage 1's, read-only: its strata, never its renderer (O100)
import numpy as np
import protocol  # stage 1's, read-only

from specgen1b.instrument import Instrument
from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

POSSIBLE = labelling.POSSIBLE  # stage 1's four possible strata
# The test prompts' keys (plan §3: every field stage 1's metrics read, plus `family` and its seen or unseen tag).
TEST_REQUIRED = {"id", "stratum", "text", "expect", "family", "seen"}
TEST_OPTIONAL = {"single_ok", "hard", "template"}


def tuning_pool() -> list[dict[str, Any]]:
    return protocol.load_prompts("dev")


def slice_ids(k: int, inst: Instrument, pool: Sequence[Mapping[str, Any]] | None = None) -> list[str]:
    """Iteration k's prompts, in the pool's file order."""
    if not 1 <= k <= inst.sizes["max_packs"]:
        raise ValueError(f"iterations count from 1 to {inst.sizes['max_packs']} (plan §4), not {k}")
    possible = [p["id"] for p in (tuning_pool() if pool is None else pool) if p["stratum"] in POSSIBLE]
    rng = np.random.default_rng(inst.seeds["slice"] + k)
    chosen = set(rng.permutation(len(possible))[: inst.sizes["slice_prompts"]].tolist())
    return [pid for i, pid in enumerate(possible) if i in chosen]


def run_ids(what: str, iteration: int | None, inst: Instrument, pool: Sequence[Mapping[str, Any]]) -> list[str]:
    """A tuning-side run's prompts: the A3 rerun samples the whole dev pool, a B-arm run iteration k's slice."""
    if what == "a3-rerun":
        return [p["id"] for p in pool]
    if what != "b-arms" or iteration is None:
        raise ValueError(f"a {what!r} run at iteration {iteration!r} has no tuning prompts")
    return slice_ids(iteration, inst, pool)


def _check_test_prompt(p: object, n: int) -> None:
    if not isinstance(p, dict):
        raise FileRefused(f"test prompt {n}: a mapping is required")
    exact_keys(p, TEST_REQUIRED, f"test prompt {p.get('id', n)!r}", optional=TEST_OPTIONAL)
    if not isinstance(p["id"], str) or not p["id"]:
        raise FileRefused(f"test prompt {n}: its id is non-empty text")
    if not isinstance(p["expect"], list) or not all(isinstance(m, str) for m in p["expect"]):
        raise FileRefused(f"test prompt {p['id']!r}: expect is a list of material names")
    if p["stratum"] not in POSSIBLE:
        raise FileRefused(f"test prompt {p['id']!r}: stratum {p['stratum']!r} isn't a possible one (plan §3)")
    texts = (p["text"], p["family"])
    if not all(isinstance(t, str) and t.strip() for t in texts) or not isinstance(p.get("template", ""), str):
        raise FileRefused(f"test prompt {p['id']!r}: text and family must be non-empty strings, a template text")
    if type(p["seen"]) is not bool:
        raise FileRefused(f"test prompt {p['id']!r}: seen must be true or false")
    if p.get("hard", "shape") != "shape" or p.get("single_ok", True) is not True:
        raise FileRefused(f"test prompt {p['id']!r}: hard is only `shape`, single_ok only true (as stage 1's)")


def read_test_prompts(path: Path, expected_sha256: str) -> list[dict[str, Any]]:
    """The sealed test set, refused unless its bytes are the frozen hash's (plan §3, §7). Its format is the one the
    sealed file was written in (owner, 2026-11-30): version 0, a `split` name and the `prompts` list."""
    try:
        data = path.read_bytes()
    except OSError as exc:  # a mistyped path at the final test: refused, never a traceback (build delta 3, TF1)
        raise FileRefused(f"{path.name}: the sealed test prompts can't be read ({type(exc).__name__})") from exc
    if hashlib.sha256(data).hexdigest() != expected_sha256:
        raise FileRefused(f"{path.name}'s SHA-256 isn't the freeze manifest's prompts_test")
    raw = read_yaml_mapping(path)
    exact_keys(raw, {"version", "split", "prompts"}, path.name)
    version(raw, 0, path.name)
    if not isinstance(raw["split"], str) or not raw["split"]:
        raise FileRefused(f"{path.name}: split must be non-empty text")
    prompts = raw["prompts"]
    if not isinstance(prompts, list) or not prompts:
        raise FileRefused(f"{path.name}: prompts must be a non-empty list")
    for n, p in enumerate(prompts):
        _check_test_prompt(p, n)
    ids = [p["id"] for p in prompts]
    if len(set(ids)) != len(ids) or len({p["text"] for p in prompts}) != len(prompts):
        raise FileRefused(f"{path.name}: prompt ids and texts must be unique")
    stage1 = {p["id"] for split in protocol.SPLITS for p in protocol.load_prompts(split)}
    if shared := sorted(set(ids) & stage1):
        raise FileRefused(f"{path.name}: ids {shared[:3]} are stage 1's too; a test id must name one prompt (WB5)")
    return prompts
