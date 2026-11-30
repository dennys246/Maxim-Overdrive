"""Stage 1b's run records (brief §7, W10; plan §7): one JSON-lines file per (run, model, arm), a versioned header
line, then one sample per line with its key. The file is the truth and is never regenerated.

A sample's key is (pack, model, arm, prompt, seed), where pack is the pack's SHA-256, or ``stage1-a3`` for the A3
rerun, so runs from different iterations never collide (W10). The header records what the run was: the pack, the
frozen files (stage 1's and stage 1b's), the ``subcell_solids.md`` revision step 5 previews and the values it copies
(delta 1, D4), the engine, the model and its weights, the code and data that ran, and the prompts.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from specgen1b.strict import FileRefused, exact_keys, read_jsonl

FORMAT, VERSION = "specgen1b-run", 1
HEADER_KEYS = {
    "kind",
    "format",
    "version",
    "run",
    "pack",
    "arm",
    "model",
    "engine",
    "runtime",
    "machine",
    "frozen",
    "subcell_solids",
    "simcore_commit",
    "src_tree",
    "spike_tree",
    "lockfile",
    "data_sha256",
    "scene",
    "offsets_m",
    "prompts",
    "decoding",
    "schema_digest",
}
RUN_KEYS = {"what", "split", "iteration"}
SAMPLE_KEYS = {"kind", "version", "key", "prompt", "attempts", "scored"}
KEY_KEYS = {"pack", "model", "arm", "prompt_id", "seed"}
PROMPT_KEYS = {"stratum", "family", "seen"}
# What any attempt holds, stage 1's (the A3 rerun) and stage 1b's alike; stage 1b's carry more.
ATTEMPT_KEYS = {"raw", "finish", "context_overflow", "prompt_tokens", "completion_tokens", "wall_s"}
WHATS = {"b-arms": ("tuning", "test"), "a3-rerun": ("dev", "test"), "c2": ("test",)}
# What a resumed run must share with the file it continues (as stage 1's HEADER_KEYS_THAT_MUST_MATCH).
MUST_MATCH = sorted(HEADER_KEYS - {"machine"})


@dataclass(frozen=True, order=True)
class SampleKey:
    pack: str
    model: str
    arm: str
    prompt_id: str
    seed: int

    def record(self) -> dict[str, Any]:
        return {"pack": self.pack, "model": self.model, "arm": self.arm, "prompt_id": self.prompt_id, "seed": self.seed}


def sample_record(
    key: SampleKey, prompt: Mapping[str, Any], attempts: Sequence[Mapping[str, Any]], scored: int
) -> dict[str, Any]:
    return {
        "kind": "sample",
        "version": VERSION,
        "key": key.record(),
        "prompt": {"stratum": prompt["stratum"], "family": prompt.get("family"), "seen": prompt.get("seen")},
        "attempts": list(attempts),
        "scored": scored,
    }


def _check_header(head: Mapping[str, Any], name: str) -> None:
    if head.get("kind") != "header" or head.get("format") != FORMAT:
        raise FileRefused(f"{name}: the first line isn't a {FORMAT} header")
    if type(head.get("version")) is not int or head["version"] != VERSION:
        raise FileRefused(f"{name}: run format version {head.get('version')!r} is not {VERSION}")
    exact_keys(head, HEADER_KEYS, f"{name}: header")
    exact_keys(head["run"], RUN_KEYS, f"{name}: header run")
    run = head["run"]
    if (
        not isinstance(run["what"], str)
        or not isinstance(run["split"], str)
        or run["split"] not in WHATS.get(run["what"], ())
    ):
        raise FileRefused(f"{name}: a {run['what']!r} run has no split {run['split']!r}")
    if not (run["iteration"] is None or _whole(run["iteration"])) or (run["split"] == "tuning") != _whole(
        run["iteration"]
    ):
        raise FileRefused(f"{name}: a tuning run, and only one, names its iteration (a whole number)")
    pack, model = head["pack"], head["model"]
    if not (isinstance(pack, dict) and isinstance(pack.get("key"), str) and isinstance(model, dict)):
        raise FileRefused(f"{name}: the header's pack and model must be mappings, the pack naming its key")
    if not (isinstance(model.get("id"), str) and isinstance(head["arm"], str)):
        raise FileRefused(f"{name}: the header's model id and arm are text")
    if not (head["schema_digest"] is None or isinstance(head["schema_digest"], str)):
        raise FileRefused(f"{name}: the schema digest is text or null")
    _check_tree_fields(head, name)


def _texts(value: object, keys: Sequence[str]) -> bool:
    return isinstance(value, dict) and all(isinstance(value.get(k), str) for k in keys)


def _check_tree_fields(head: Mapping[str, Any], name: str) -> None:
    """What scoring compares and reads beyond the run itself is typed (delta 1, TD2): a refusal, never a crash."""
    data = head["data_sha256"]
    ids = head["prompts"].get("ids") if isinstance(head["prompts"], dict) else None
    if not (
        isinstance(head["src_tree"], str)
        and _texts(head["spike_tree"], ("stage1", "stage1b"))
        and _texts(head["lockfile"], ("name", "sha256"))
        and isinstance(data, dict)
        and all(isinstance(v, str) for v in data.values())
        and isinstance(ids, list)
        and all(isinstance(i, str) for i in ids)
    ):
        raise FileRefused(f"{name}: src_tree, spike_tree, lockfile, data_sha256 and the prompts' ids must be typed")


def _sample_key(rec: Mapping[str, Any], name: str, n: int) -> SampleKey:
    exact_keys(rec, SAMPLE_KEYS, f"{name} line {n}")
    if rec["kind"] != "sample" or rec["version"] != VERSION:
        raise FileRefused(f"{name} line {n}: not a version {VERSION} sample")
    exact_keys(rec["key"], KEY_KEYS, f"{name} line {n}: key")
    exact_keys(rec["prompt"], PROMPT_KEYS, f"{name} line {n}: prompt")
    attempts, scored = rec["attempts"], rec["scored"]
    if not (isinstance(attempts, list) and attempts and _whole(scored) and 0 <= scored < len(attempts)):
        raise FileRefused(f"{name} line {n}: attempts and the scored index don't agree")
    for i, a in enumerate(attempts):
        _check_attempt(a, f"{name} line {n} attempt {i}")
    key = rec["key"]
    if not (all(isinstance(key[k], str) for k in ("pack", "model", "arm", "prompt_id")) and _whole(key["seed"])):
        raise FileRefused(f"{name} line {n}: a key is four texts and a whole-number seed")
    prompt = rec["prompt"]
    if not (
        isinstance(prompt["stratum"], str) and _text_or_none(prompt["family"]) and prompt["seen"] in (True, False, None)
    ):
        raise FileRefused(
            f"{name} line {n}: the prompt's stratum, family and seen are text, text or null, a flag or null"
        )
    return SampleKey(**key)


def _whole(v: object) -> bool:
    return type(v) is int


def _text_or_none(v: object) -> bool:
    return v is None or isinstance(v, str)


def _count(v: object) -> bool:
    return v is None or _whole(v)


def _check_attempt(a: object, where: str) -> None:
    """What re-derivation and cost read from an attempt: its raw text, how it finished, and its counts."""
    if not isinstance(a, dict) or not set(a) >= ATTEMPT_KEYS:
        raise FileRefused(f"{where}: an attempt is a mapping holding {sorted(ATTEMPT_KEYS)}")
    if not (isinstance(a["raw"], str) and _text_or_none(a["finish"]) and type(a["context_overflow"]) is bool):
        raise FileRefused(f"{where}: raw is text, finish text or null, context_overflow a flag")
    wall = a["wall_s"]
    if not (_count(a["prompt_tokens"]) and _count(a["completion_tokens"])):
        raise FileRefused(f"{where}: token counts are whole numbers or null")
    if not (wall is None or (isinstance(wall, (int, float)) and not isinstance(wall, bool) and math.isfinite(wall))):
        raise FileRefused(f"{where}: wall_s is a finite number or null")


def read_run(path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """A run file's header and samples, refused unless every line is this format's and every sample is the header's
    run (its pack, model and arm) and appears once."""
    rows = read_jsonl(path)
    if not rows:
        raise FileRefused(f"{path.name} is empty")
    head, samples = rows[0], rows[1:]
    _check_header(head, path.name)
    seen: set[SampleKey] = set()
    for n, rec in enumerate(samples, start=2):
        key = _sample_key(rec, path.name, n)
        if (key.pack, key.model, key.arm) != (head["pack"]["key"], head["model"]["id"], head["arm"]):
            raise FileRefused(f"{path.name} line {n}: a sample of another run")
        if key in seen:
            raise FileRefused(f"{path.name} line {n}: {key} appears twice")
        seen.add(key)
    return head, samples


def done(path: Path, head: Mapping[str, Any]) -> set[tuple[str, int]]:
    """The (prompt, seed) pairs ``path`` already holds, after checking it is this run's file."""
    if not path.exists() or path.stat().st_size == 0:
        return set()
    old, samples = read_run(path)
    for k in MUST_MATCH:
        if old.get(k) != head.get(k):
            raise FileRefused(f"{path.name} belongs to another run: its {k} differs")
    return {(s["key"]["prompt_id"], s["key"]["seed"]) for s in samples}
