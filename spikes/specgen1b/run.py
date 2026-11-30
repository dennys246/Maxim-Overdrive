"""Stage 1b's entry points (checklist W16; plan §4, §5, §8): the B arms, the A3 rerun and C2, each writing one run
file per (model, arm) under ``--out-dir``. Run by hand on the machine that reaches the server, from ``spikes/``:

    python -m specgen1b.run b-arms   --iteration 1 --model S --pack specgen1b/packs/pack_01.yaml ...
    python -m specgen1b.run b-arms   --test <sealed file> --model R --pack <frozen pack> ...
    python -m specgen1b.run a3-rerun --split dev --model S ...
    python -m specgen1b.run c2 ...   (refuses: plan §9)

each with ``--endpoint <url> --weights-sha256 <measured> --out-dir <dir> [--machine <label>]``. The endpoint is held in
memory only, never written (its address is private). Every run refuses a tree that isn't the frozen one
(``freeze.check``), so nothing runs before the freeze. A stopped run resumes: a restart skips every sample its file
holds, after checking the file is this run's (``records.done``).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any

import generate  # stage 1's, read-only
import protocol  # stage 1's, read-only

from simcore.core.digest import digest
from specgen1b import HERE, freeze, loop, prompts, serve
from specgen1b.arms import A3_PACK, A3_RERUN, ARMS, B_ARMS, Arm
from specgen1b.instrument import Instrument, load_instrument
from specgen1b.pack import Pack, read_pack
from specgen1b.records import SampleKey, done, sample_record
from specgen1b.strict import FileRefused

Sampler = Callable[[Mapping[str, Any]], list[dict[str, Any]]]  # a prompt -> its attempts


def spike_tree(base: Path = HERE) -> str:
    """One digest of stage 1b's code and data (every file at the root and in packs/, by name)."""
    h = hashlib.sha256()
    for path in sorted([*base.glob("*.py"), *base.glob("*.yaml"), *(base / "packs").glob("*.yaml")]):
        h.update(path.relative_to(base).as_posix().encode() + b"\0" + path.read_bytes() + b"\0")
    return h.hexdigest()


def provenance(base: Path = HERE) -> dict[str, Any]:
    """What ran, for the header: refused unless stage 1's and stage 1b's frozen files are the frozen ones and src is
    committed (stage 1's ``engine_tree``)."""
    frozen = {"stage1": protocol.check_frozen(), "stage1b": freeze.check(base)}
    tree = protocol.engine_tree()
    lock = f"py{sys.version_info.major}.{sys.version_info.minor}.txt"
    data = protocol.ROOT / "data"
    return {
        "frozen": frozen,
        "simcore_commit": protocol.git(protocol.ROOT, "rev-parse", "HEAD"),
        "src_tree": tree,
        "spike_tree": {"stage1": protocol.spike_tree(), "stage1b": spike_tree(base)},
        "lockfile": {"name": lock, "sha256": protocol.sha256_file(protocol.ROOT / "constraints" / lock)},
        "data_sha256": {p: protocol.sha256_file(data / p) for p in ("materials/core.yaml", "world/actions.yaml")},
    }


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
            "retries": inst.retries,
            "retry_seed": arms_yaml["sampling"]["retry_seed"],
        },
        "schema_digest": None if schema is None else digest(dict(schema)),
    }


def run_cell(
    head: Mapping[str, Any], out: Path, chosen: Sequence[Mapping[str, Any]], sample: Sampler, *, seed: int
) -> int:
    """Every chosen prompt's sample at ``seed``, appended to ``out`` after its header; returns the samples written."""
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


def a3_sampler(server: generate.Server, arms_yaml: Mapping[str, Any], seed: int) -> Sampler:
    """Stage 1's A3, exactly: its own ``generate.run_sample``, protocol and arms.yaml (brief §6)."""

    def sample(prompt: Mapping[str, Any]) -> list[dict[str, Any]]:
        return generate.run_sample(server, arms_yaml, A3_RERUN, prompt, seed)

    return sample


def choose_prompts(
    args: argparse.Namespace, inst: Instrument, prompts_test_sha256: str
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The run's prompts and the header's record of them."""
    if getattr(args, "test", None):
        path = Path(args.test)
        chosen = prompts.read_test_prompts(path, prompts_test_sha256)
        return chosen, {"source": "test", "sha256": prompts_test_sha256, "ids": [p["id"] for p in chosen]}
    pool = prompts.tuning_pool()
    ids = [p["id"] for p in pool] if args.command == "a3-rerun" else prompts.slice_ids(args.iteration, inst, pool)
    chosen = [p for p in pool if p["id"] in set(ids)]
    dev_sha = protocol.sha256_file(protocol.HERE / protocol.SPLITS["dev"])
    return chosen, {"source": "dev" if args.command == "a3-rerun" else "slice", "sha256": dev_sha, "ids": ids}


def _model(arms_yaml: Mapping[str, Any], model: str, weights: str) -> dict[str, Any]:
    return {"id": model, **arms_yaml["engine"]["models"][model], "weights_sha256": weights, "weights_measured": True}


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        return _run(args)
    except (
        freeze.FreezeRefused,
        FileRefused,
        generate.RunRefused,
        protocol.FrozenMismatch,
        serve.HostedNotBuilt,
    ) as exc:
        print(f"run: refused: {exc}", file=sys.stderr)
        return 2


def _run(args: argparse.Namespace) -> int:
    if args.command == "c2":
        serve.hosted(args.provider, args.hosted_model, args.spend_cap_usd)
    inst, arms_yaml = load_instrument(), protocol.load_arms()
    prov = provenance()
    chosen, source = choose_prompts(args, inst, prov["frozen"]["stage1b"][freeze.PROMPTS_TEST])
    weights = generate.check_weights(args.weights_sha256, args.model)
    chat, runtime = serve.local(args.endpoint, arms_yaml, args.model)
    split = "test" if getattr(args, "test", None) else ("tuning" if args.command == "b-arms" else "dev")
    run = {"what": args.command, "split": split, "iteration": getattr(args, "iteration", None)}
    common = {"model": _model(arms_yaml, args.model, weights), "runtime": runtime, "machine": args.machine}
    out_dir, seed, written = Path(args.out_dir), inst.seeds["sample"], 0
    if args.command == "a3-rerun":
        head = header(prov, run=run, pack=None, arm=A3_RERUN, prompt_source=source, schema=arms_yaml["schema"],
                      inst=inst, arms_yaml=arms_yaml, **common)  # fmt: skip
        sampler = a3_sampler(generate.Server(args.endpoint), arms_yaml, seed)
        written += run_cell(head, out_dir / f"a3-{split}-{args.model}-A3.jsonl", chosen, sampler, seed=seed)
    else:
        pack = read_pack(Path(args.pack), inst)
        for name in args.arms:
            a = ARMS[name]
            head = header(prov, run=run, pack=pack, arm=name, prompt_source=source, schema=pack.schema(a), inst=inst,
                          arms_yaml=arms_yaml, **common)  # fmt: skip
            stem = f"p{pack.number:02d}-{split}" + (f"-k{args.iteration:02d}" if split == "tuning" else "")
            sampler = b_arm_sampler(chat, pack, a, inst, arms_yaml)
            written += run_cell(head, out_dir / f"{stem}-{args.model}-{name}.jsonl", chosen, sampler, seed=seed)
    print(f"run: {written} samples written")
    return 0


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description="stage 1b's runs")
    sub = ap.add_subparsers(dest="command", required=True)
    for name in ("b-arms", "a3-rerun"):
        p = sub.add_parser(name)
        p.add_argument("--endpoint", required=True, help="the llama-server URL; never written to any file")
        p.add_argument("--model", required=True, choices=("S", "R"))
        p.add_argument("--weights-sha256", required=True, help="measured on the server's machine")
        p.add_argument("--out-dir", required=True)
        p.add_argument("--machine", default="unnamed", help="a label for the machine, never its host name")
    b = sub.choices["b-arms"]
    b.add_argument("--pack", required=True)
    b.add_argument("--arms", nargs="+", choices=B_ARMS, default=list(B_ARMS))
    where = b.add_mutually_exclusive_group(required=True)
    where.add_argument("--iteration", type=int, help="tuning iteration k, from 1 (plan §4)")
    where.add_argument("--test", help="the sealed test prompts' file, at the final test only")
    sub.choices["a3-rerun"].add_argument("--test", help="the sealed test prompts' file; without it, the dev pool")
    c2 = sub.add_parser("c2", help="the hosted ceiling diagnostic: refuses until the owner sets it up (plan §9)")
    c2.add_argument("--provider")
    c2.add_argument("--hosted-model")
    c2.add_argument("--spend-cap-usd", type=float)
    return ap.parse_args(argv)


if __name__ == "__main__":
    sys.exit(main())
