"""What a stage 1b run writes, and which prompts it samples (plan §4, §7; build round 1, A1; delta 1, AD1, WD5).

Frozen with the instrument: the header the scorer groups runs by, the choice of each run's prompts (iteration k's
slice, the dev pool, the sealed test file), and the loop that writes one sample per prompt. ``run`` keeps only the
argument parsing and the server it reaches, which may change after the freeze (C2's client, plan §9).
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

import generate  # stage 1's, read-only
import protocol  # stage 1's, read-only

from simcore.core.digest import digest
from specgen1b import loop, prompts
from specgen1b.arms import A3_PACK, A3_RERUN, Arm
from specgen1b.instrument import Instrument
from specgen1b.pack import Pack
from specgen1b.records import SampleKey, done, sample_record

Sampler = Callable[[Mapping[str, Any]], list[dict[str, Any]]]  # a prompt -> its attempts


def header(
    prov: Mapping[str, Any],
    *,
    run: Mapping[str, Any],
    pack: Pack | None,
    arm: str,
    model: Mapping[str, Any],
    runtime: str,
    machine: str,
    prompt_source: Mapping[str, Any],
    schema: Mapping[str, Any] | None,
    inst: Instrument,
    arms_yaml: Mapping[str, Any],
) -> dict[str, Any]:
    half = protocol.TRUTH_DX_M / 2
    return {
        "kind": "header",
        "format": "specgen1b-run",
        "version": 1,
        "run": dict(run),
        "pack": {
            "number": None if pack is None else pack.number,
            "sha256": None if pack is None else pack.sha256,
            "key": A3_PACK if pack is None else pack.sha256,
        },
        "arm": arm,
        "model": dict(model),
        "engine": {"llama_cpp": arms_yaml["engine"]["llama_cpp"], "server_flags": arms_yaml["engine"]["server_flags"]},
        "runtime": runtime,
        "machine": machine,
        **prov,
        "subcell_solids": inst.subcell_solids,
        "scene": {"extent_m": list(protocol.SCENE_EXTENT_M), "truth_dx_m": protocol.TRUTH_DX_M},
        "offsets_m": [list(protocol.OFFSET_M), [c + half for c in protocol.OFFSET_M]],
        "prompts": dict(prompt_source),
        "decoding": {
            **generate.sampling(arms_yaml),
            "max_output_tokens": arms_yaml["sampling"]["max_output_tokens"],
            "thinking": arms_yaml["sampling"]["thinking"],
            "retries": int(arms_yaml["arms"]["A3"]["retries"]) if pack is None else inst.retries,
            "retry_seed": arms_yaml["sampling"]["retry_seed"],
        },
        "schema_digest": None if schema is None else digest(dict(schema)),
    }


def run_cell(
    head: Mapping[str, Any], out: Path, chosen: Sequence[Mapping[str, Any]], sample: Sampler, *, inst: Instrument
) -> int:
    """Every chosen prompt's sample at the instrument's sample seed, appended to ``out`` after its header; returns the
    samples written. The seed is the frozen instrument's, never the caller's (build delta 2, SA1)."""
    seed = inst.seeds["sample"]
    generate.repair_tail(out)
    already = done(out, head)
    out.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with out.open("a", encoding="utf-8") as f:
        if out.stat().st_size == 0:
            f.write(json.dumps(head) + "\n")
        for prompt in chosen:
            if (prompt["id"], seed) in already:
                continue
            attempts = sample(prompt)
            scored = loop.scored(attempts) if head["arm"] != A3_RERUN else len(attempts) - 1  # stage 1 scores its last
            key = SampleKey(head["pack"]["key"], head["model"]["id"], head["arm"], prompt["id"], seed)
            f.write(json.dumps(sample_record(key, prompt, attempts, scored)) + "\n")
            f.flush()
            written += 1
    return written


def b_arm_sampler(chat: loop.Chat, pack: Pack, a: Arm, inst: Instrument, arms_yaml: Mapping[str, Any]) -> Sampler:
    def sample(prompt: Mapping[str, Any]) -> list[dict[str, Any]]:
        return loop.run_sample(
            chat,
            pack=pack,
            arm=a,
            prompt_text=prompt["text"],
            seed=inst.seeds["sample"],
            inst=inst,
            arms_yaml=arms_yaml,
        )

    return sample


def a3_sampler(server: generate.Server, arms_yaml: Mapping[str, Any], inst: Instrument) -> Sampler:
    """Stage 1's A3, exactly: its own ``generate.run_sample``, protocol and arms.yaml (brief §6)."""

    def sample(prompt: Mapping[str, Any]) -> list[dict[str, Any]]:
        return generate.run_sample(server, arms_yaml, A3_RERUN, prompt, inst.seeds["sample"])

    return sample


def choose_prompts(
    what: str, *, iteration: int | None, test: Path | None, inst: Instrument, prompts_test_sha256: str
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The run's prompts and the header's record of them; ``runset`` holds every run file to the same choice."""
    if test is not None:
        chosen = prompts.read_test_prompts(test, prompts_test_sha256)
        return chosen, {"source": "test", "sha256": prompts_test_sha256, "ids": [p["id"] for p in chosen]}
    pool = prompts.tuning_pool()
    ids = prompts.run_ids(what, iteration, inst, pool)
    chosen = [p for p in pool if p["id"] in set(ids)]
    dev_sha = protocol.sha256_file(protocol.HERE / protocol.SPLITS["dev"])
    return chosen, {"source": "dev" if what == "a3-rerun" else "slice", "sha256": dev_sha, "ids": ids}
