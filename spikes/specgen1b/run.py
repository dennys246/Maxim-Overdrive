"""Stage 1b's entry points (checklist W16; plan §4, §5, §8): the B arms, the A3 rerun and C2, each writing one run
file per (model, arm) under ``--out-dir`` through the frozen ``runcell``. Run by hand on the machine that reaches the
server, from ``spikes/``:

    python -m specgen1b.run b-arms   --iteration 1 --model S --pack specgen1b/packs/pack_01.yaml ...
    python -m specgen1b.run b-arms   --test <sealed file> --model R --pack <frozen pack> ...
    python -m specgen1b.run a3-rerun --model S ...                  (the dev pool; --test <file> at the test)
    python -m specgen1b.run c2 --provider anthropic --hosted-model claude-fable-5-2 --spend-cap-usd 150 \
        --pack <frozen pack> --test <sealed file> --out-dir <dir>          (O109; the key in ANTHROPIC_API_KEY)
    python -m specgen1b.run c2 ... --probe-iteration 4 --limit 5 --out-dir <dir>   (a probe on tuning prompts)

the local ones each with ``--endpoint <url> --weights-sha256 <measured> --out-dir <dir> [--machine <label>]``. A test
run of a B arm or C2 refuses any pack but the frozen one (O107), and C2 any model but the instrument's (O109). The
endpoint is held in memory only, never written (its address is private). Every run refuses a tree that isn't the
frozen one (``freeze.check``), so nothing runs before the freeze. A stopped run resumes: a restart skips every sample
its file holds, after checking the file is this run's (``records.done``).
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import anthropic
import generate  # stage 1's, read-only
import protocol  # stage 1's, read-only

from specgen1b import freeze, serve
from specgen1b.arms import A3_RERUN, ARMS, B_ARMS
from specgen1b.instrument import Instrument, load_instrument
from specgen1b.pack import Pack, read_pack
from specgen1b.provenance import provenance
from specgen1b.records import read_run
from specgen1b.runcell import Sampler, a3_sampler, b_arm_sampler, choose_prompts, header, run_cell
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
        serve.SpendCapReached,
        serve.HostedReplyRefused,
    ) as exc:
        print(f"run: refused: {exc}", file=sys.stderr)
        return 2
    except anthropic.APIError as exc:  # after the SDK's own retries: the run stops, and a restart resumes it
        print(f"run: stopped by the API: {exc}", file=sys.stderr)
        return 3


def frozen_pack(path: Path, inst: Instrument, *, test: bool) -> Pack:
    """The run's pack; at the final test only the frozen one (O107), refused before any request."""
    pack = read_pack(path, inst)
    if test and pack.sha256 != inst.final_test["pack_sha256"]:
        raise generate.RunRefused(f"the final test runs the frozen pack {inst.final_test['pack_sha256']}, not {path}")
    return pack


def _run(args: argparse.Namespace) -> int:
    if args.command == "c2":
        return _run_c2(args)
    inst, arms_yaml = load_instrument(), protocol.load_arms()
    prov = provenance()
    test = Path(args.test) if getattr(args, "test", None) else None
    pack = frozen_pack(Path(args.pack), inst, test=test is not None) if args.command == "b-arms" else None
    chosen, source = choose_prompts(args.command, iteration=getattr(args, "iteration", None), test=test, inst=inst,
                                    prompts_test_sha256=prov["frozen"]["stage1b"][freeze.PROMPTS_TEST])  # fmt: skip
    weights = generate.check_weights(args.weights_sha256, args.model)
    chat, runtime = serve.local(args.endpoint, arms_yaml, args.model)
    split = "test" if test else ("tuning" if args.command == "b-arms" else "dev")
    run = {"what": args.command, "split": split, "iteration": getattr(args, "iteration", None)}
    common = {"model": _model(arms_yaml, args.model, weights), "runtime": runtime, "machine": args.machine}
    out_dir, written = Path(args.out_dir), 0
    if args.command == "a3-rerun":
        head = header(prov, run=run, pack=None, arm=A3_RERUN, prompt_source=source, schema=arms_yaml["schema"],
                      inst=inst, arms_yaml=arms_yaml, **common)  # fmt: skip
        sampler = a3_sampler(generate.Server(args.endpoint), arms_yaml, inst)
        written += run_cell(head, out_dir / f"a3-{split}-{args.model}-A3.jsonl", chosen, sampler, inst=inst)
    else:
        assert pack is not None  # read first: a wrong pack reads no test prompt and makes no request
        for name in args.arms:
            a = ARMS[name]
            head = header(prov, run=run, pack=pack, arm=name, prompt_source=source, schema=pack.schema(a), inst=inst,
                          arms_yaml=arms_yaml, **common)  # fmt: skip
            stem = f"p{pack.number:02d}-{split}" + (f"-k{args.iteration:02d}" if split == "tuning" else "")
            sampler = b_arm_sampler(chat, pack, a, inst, arms_yaml)
            written += run_cell(head, out_dir / f"{stem}-{args.model}-{name}.jsonl", chosen, sampler, inst=inst)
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
    c2 = sub.add_parser("c2", help="the hosted ceiling diagnostic (brief §6; O109)")
    c2.add_argument("--provider", required=True, choices=serve.PROVIDERS)
    c2.add_argument("--hosted-model", required=True, help="the instrument's final_test c2_model (O109)")
    c2.add_argument("--spend-cap-usd", required=True, type=float, help="O109's cap, for the run and its resumes")
    c2.add_argument("--pack", required=True)
    c2.add_argument("--out-dir", required=True)
    c2.add_argument("--machine", default="unnamed", help="a label for the machine, never its host name")
    c2.add_argument("--limit", type=int, help="a probe's first N slice prompts; never at the final test")
    where = c2.add_mutually_exclusive_group(required=True)
    where.add_argument("--test", help="the sealed test prompts' file, at the final test only")
    where.add_argument("--probe-iteration", type=int, help="a probe on iteration k's slice; the scorer reads none")
    return ap.parse_args(argv)


def _run_c2(args: argparse.Namespace) -> int:
    """C2 (brief §6; O109): B2's pack, here the frozen one, on the hosted model; its ledger beside its file. The final
    test writes a run file the scorer reads; a probe on tuning prompts writes a file of its own that no scorer reads,
    since C2 is pre-registered on the test set only (plan §5)."""
    inst, arms_yaml, prov = load_instrument(), protocol.load_arms(), provenance()
    test = Path(args.test) if args.test else None
    if args.hosted_model != inst.final_test["c2_model"]:
        raise generate.RunRefused(f"C2 runs {inst.final_test['c2_model']} (O109), not {args.hosted_model}")
    if test is not None and args.limit is not None:
        raise generate.RunRefused("the final test's C2 runs every test prompt; --limit is for a probe")
    pack = frozen_pack(Path(args.pack), inst, test=test is not None)
    what, k = ("c2", None) if test else ("b-arms", args.probe_iteration)  # a probe samples iteration k's slice
    chosen, source = choose_prompts(what, iteration=k, test=test, inst=inst,
                                    prompts_test_sha256=prov["frozen"]["stage1b"][freeze.PROMPTS_TEST])  # fmt: skip
    stem = f"p{pack.number:02d}-test" if test else f"c2-probe-p{pack.number:02d}-k{k:02d}"
    out = Path(args.out_dir) / (f"{stem}-{args.hosted_model}-C2.jsonl" if test else f"{stem}.jsonl")
    if test is None and out.exists():
        raise generate.RunRefused(f"{out.name} exists: a probe runs once into a new file")
    spend = serve.Spend.open(out.with_suffix(".spend.jsonl"), args.spend_cap_usd, args.hosted_model)
    chat, runtime = serve.hosted(args.provider, args.hosted_model, spend)
    sampler = b_arm_sampler(chat, pack, ARMS["C2"], inst, arms_yaml)
    if test is None:
        written = _c2_probe(out, chosen[: args.limit], sampler, args, inst)
    else:
        head = header(prov, run={"what": "c2", "split": "test", "iteration": None}, pack=pack, arm="C2",
                      model={"id": args.hosted_model, "provider": args.provider}, runtime=runtime, machine=args.machine,
                      prompt_source=source, schema=pack.schema(ARMS["C2"]), inst=inst, arms_yaml=arms_yaml)  # fmt: skip
        head.update(c2_host(out, args, inst, resumable=True))
        written = run_cell(head, out, chosen, sampler, inst=inst)
    print(f"run: {written} samples written; C2 has spent ${spend.spent_usd:.2f} of ${spend.cap_usd:.2f}")
    return 0


def _c2_probe(out: Path, chosen: Sequence[Mapping[str, Any]], sampler: Sampler, args: argparse.Namespace,
              inst: Instrument) -> int:  # fmt: skip
    """A probe's file: its own header, then each prompt's attempts as the loop records them. Not a run file."""
    out.parent.mkdir(parents=True, exist_ok=True)
    head = {"kind": "c2-probe", "version": 1, "model": args.hosted_model, **c2_host(out, args, inst, resumable=False)}
    with out.open("w") as f:
        f.write(json.dumps({**head, "prompt_ids": [p["id"] for p in chosen]}) + "\n")
        for prompt in chosen:
            f.write(json.dumps({"prompt_id": prompt["id"], "attempts": sampler(prompt)}) + "\n")
            f.flush()
    return len(chosen)


def c2_host(out: Path, args: argparse.Namespace, inst: Instrument, *, resumable: bool) -> dict[str, Any]:
    """C2's header in place of llama.cpp's engine and A3's decoding (brief §6: the provider, model and date). A resumed
    run keeps the date it started on, so its header still matches its file (``records.done``)."""
    resumed = resumable and out.exists() and out.stat().st_size > 0
    started = read_run(out)[0]["engine"]["date"] if resumed else serve.today()
    engine = {"provider": args.provider, "api": "messages", "date": started, "sdk": anthropic.__version__}
    decoding = {
        "max_output_tokens": serve.C2_MAX_TOKENS,
        "effort": serve.C2_EFFORT,
        "thinking": "adaptive, always on (O109)",
        "sampling": "the provider's; it takes no seed or temperature (O109)",
        "schema_sent": "anthropic.transform_schema of the arm's schema (serve.hosted_request)",
        "retries": inst.retries,
        "spend_cap_usd": args.spend_cap_usd,
    }
    return {"engine": engine, "decoding": decoding}


if __name__ == "__main__":
    sys.exit(main())
