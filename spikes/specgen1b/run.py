"""Stage 1b's entry points (checklist W16; plan §4, §5, §8): the B arms, the A3 rerun and C2, each writing one run
file per (model, arm) under ``--out-dir`` through the frozen ``runcell``. Run by hand on the machine that reaches the
server, from ``spikes/``:

    python -m specgen1b.run b-arms   --iteration 1 --model S --pack specgen1b/packs/pack_01.yaml ...
    python -m specgen1b.run b-arms   --test <sealed file> --model R --pack <frozen pack> ...
    python -m specgen1b.run a3-rerun --model S ...                  (the dev pool; --test <file> at the test)
    python -m specgen1b.run c2 ...   (refuses: plan §9)

each with ``--endpoint <url> --weights-sha256 <measured> --out-dir <dir> [--machine <label>]``. The endpoint is held in
memory only, never written (its address is private). Every run refuses a tree that isn't the frozen one
(``freeze.check``), so nothing runs before the freeze. A stopped run resumes: a restart skips every sample its file
holds, after checking the file is this run's (``records.done``).
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import generate  # stage 1's, read-only
import protocol  # stage 1's, read-only

from specgen1b import freeze, serve
from specgen1b.arms import A3_RERUN, ARMS, B_ARMS
from specgen1b.instrument import load_instrument
from specgen1b.pack import read_pack
from specgen1b.provenance import provenance
from specgen1b.runcell import a3_sampler, b_arm_sampler, choose_prompts, header, run_cell
from specgen1b.strict import FileRefused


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
    test = Path(args.test) if getattr(args, "test", None) else None
    chosen, source = choose_prompts(args.command, iteration=getattr(args, "iteration", None), test=test, inst=inst,
                                    prompts_test_sha256=prov["frozen"]["stage1b"][freeze.PROMPTS_TEST])  # fmt: skip
    weights = generate.check_weights(args.weights_sha256, args.model)
    chat, runtime = serve.local(args.endpoint, arms_yaml, args.model)
    split = "test" if test else ("tuning" if args.command == "b-arms" else "dev")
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
