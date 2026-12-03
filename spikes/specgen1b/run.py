"""Stage 1b's entry points (checklist W16; plan §4, §5, §8): the B arms, the A3 rerun and C2, each writing one run
file per (model, arm) under ``--out-dir`` through the frozen ``runcell``. Run by hand on the machine that reaches the
server, from ``spikes/``:

    python -m specgen1b.run b-arms   --iteration 1 --model S --pack specgen1b/packs/pack_01.yaml ...
    python -m specgen1b.run b-arms   --test <sealed file> --model R --pack <frozen pack> ...
    python -m specgen1b.run a3-rerun --model S ...                  (the dev pool; --test <file> at the test)
    python -m specgen1b.run c2 --provider anthropic --hosted-model claude-fable-5-2 \
        --pack <frozen pack> --test <sealed file> --out-dir <dir>   (O109's cap; the key in ANTHROPIC_API_KEY)
    python -m specgen1b.run c2 ... --probe-iteration 4 --limit 5 --spend-cap-usd 5 --out-dir <dir>   (a probe, O110)

the local ones each with ``--endpoint <url> --weights-sha256 <measured> --out-dir <dir> [--machine <label>]``. A test
run of a B arm or C2 refuses any pack but the frozen one (O107), and C2 any model but the instrument's (O109). The
endpoint is held in memory only, never written (its address is private). Every run refuses a tree that isn't the
frozen one (``freeze.check``), so nothing runs before the freeze. A stopped run resumes: a restart skips every sample
its file holds, after checking the file is this run's (``records.done``).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import anthropic
import generate  # stage 1's, read-only
import protocol  # stage 1's, read-only

from specgen1b import HERE, freeze, hosted, serve
from specgen1b.arms import A3_RERUN, ARMS, B_ARMS
from specgen1b.instrument import Instrument, load_instrument
from specgen1b.pack import Pack, read_pack
from specgen1b.provenance import provenance
from specgen1b.records import read_run
from specgen1b.runcell import Sampler, a3_sampler, b_arm_sampler, choose_prompts, header, run_cell
from specgen1b.strict import FileRefused


def _model(arms_yaml: Mapping[str, Any], model: str, weights: str) -> dict[str, Any]:
    return {"id": model, **arms_yaml["engine"]["models"][model], "weights_sha256": weights, "weights_measured": True}


C2_LEDGERS = HERE / "runs"  # the final test's C2 ledger, committed beside the runs (O110)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        return _run(args)
    except (
        freeze.FreezeRefused,
        FileRefused,
        generate.RunRefused,
        protocol.FrozenMismatch,
        hosted.HostedNotBuilt,
        hosted.SpendCapReached,
        hosted.HostedReplyRefused,
    ) as exc:
        print(f"run: refused: {exc}", file=sys.stderr)
        return 2
    except anthropic.APIError as exc:  # after the client's own retries: the run stops, and a restart resumes it
        print(
            f"run: stopped by the API (the call stays reserved in the ledger; a restart resumes): {exc}",
            file=sys.stderr,
        )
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
    c2.add_argument("--provider", required=True, choices=hosted.PROVIDERS)
    c2.add_argument("--hosted-model", required=True, help="the instrument's final_test c2_model (O109)")
    c2.add_argument("--spend-cap-usd", type=float, help="a probe's cap, at most hosted.PROBE_CAP_MAX_USD (O110)")
    c2.add_argument("--pack", required=True)
    c2.add_argument("--out-dir", required=True)
    c2.add_argument("--machine", default="unnamed", help="a label for the machine, never its host name")
    c2.add_argument("--limit", type=int, help="a probe's first N slice prompts; never at the final test")
    where = c2.add_mutually_exclusive_group(required=True)
    where.add_argument("--test", help="the sealed test prompts' file, at the final test only")
    where.add_argument("--probe-iteration", type=int, help="a probe on iteration k's slice; the scorer reads none")
    return ap.parse_args(argv)


def _run_c2(args: argparse.Namespace) -> int:
    """C2 (brief §6; O109, O110): B2's pack, here the frozen one, on the hosted model; its ledger beside its file. The
    final test writes a run file the scorer reads; a probe on tuning prompts writes a file of its own that no scorer
    reads, since C2 is pre-registered on the test set only (plan §5). Everything that can refuse does so before a test
    prompt is read."""
    inst, arms_yaml, prov = load_instrument(), protocol.load_arms(), provenance()
    test = Path(args.test) if args.test else None
    cap = _c2_cap(args, inst, test=test is not None)
    pack = frozen_pack(Path(args.pack), inst, test=test is not None)
    out = _c2_out(args, pack, test=test is not None)
    spend = hosted.Spend.open(_c2_ledger(out, pack, args.hosted_model, test=test is not None), cap, args.hosted_model)
    chat, runtime = serve.hosted(serve.client(args.provider), args.hosted_model, spend)
    host = c2_host(out, args, pack, cap, resumable=test is not None)
    chosen, source = _c2_prompts(args, inst, prov, test)
    sampler = b_arm_sampler(chat, pack, ARMS["C2"], inst, arms_yaml)
    if test is None:
        probe = {"model": args.hosted_model, "pack_sha256": pack.sha256, "iteration": args.probe_iteration, **host}
        written = _c2_probe(out, chosen, sampler, probe)
    else:
        head = header(prov, run={"what": "c2", "split": "test", "iteration": None}, pack=pack, arm="C2",
                      model={"id": args.hosted_model, "provider": args.provider}, runtime=runtime, machine=args.machine,
                      prompt_source=source, schema=pack.schema(ARMS["C2"]), inst=inst, arms_yaml=arms_yaml)  # fmt: skip
        written = run_cell({**head, **host}, out, chosen, sampler, inst=inst)
    print(f"run: {written} samples written; C2 has spent ${spend.spent_usd:.2f} of ${spend.cap_usd:.2f}")
    return 0


def _c2_cap(args: argparse.Namespace, inst: Instrument, *, test: bool) -> float:
    """The run's cap: the final test's is the instrument's (O109); a probe names its own, at most O110's."""
    if args.hosted_model != inst.final_test["c2_model"]:
        raise generate.RunRefused(f"C2 runs {inst.final_test['c2_model']} (O109), not {args.hosted_model}")
    if test:
        if args.limit is not None or args.spend_cap_usd is not None:
            raise generate.RunRefused("the final test's C2 runs every test prompt under the instrument's cap (O109);"
                                      " --limit and --spend-cap-usd are a probe's")  # fmt: skip
        return float(inst.final_test["c2_spend_cap_usd"])
    if args.spend_cap_usd is None or not 0 < args.spend_cap_usd <= hosted.PROBE_CAP_MAX_USD:
        raise generate.RunRefused(f"a probe names its cap, above 0 and at most ${hosted.PROBE_CAP_MAX_USD:.0f} (O110)")
    if args.limit is not None and args.limit < 1:
        raise generate.RunRefused(f"a probe's --limit is a number of prompts from 1, not {args.limit}")
    return float(args.spend_cap_usd)


def _c2_ledger(out: Path, pack: Pack, model: str, *, test: bool) -> Path:
    """The final test's ledger is one place in the tree for its pack and model, wherever its run file is written, so
    O109's cap holds across reruns in any directory (O110; delta 1, SF-2); a probe's is beside its file."""
    if not test:
        return out.with_suffix(".spend.jsonl")
    C2_LEDGERS.mkdir(parents=True, exist_ok=True)
    return C2_LEDGERS / f"c2-test-{pack.sha256[:16]}-{model}.spend.jsonl"


def _c2_out(args: argparse.Namespace, pack: Pack, *, test: bool) -> Path:
    if test:
        return Path(args.out_dir) / f"p{pack.number:02d}-test-{args.hosted_model}-C2.jsonl"
    out = Path(args.out_dir) / f"c2-probe-p{pack.number:02d}-k{args.probe_iteration:02d}.jsonl"
    if out.exists():
        raise generate.RunRefused(f"{out.name} exists: a probe runs once into a new file")
    return out


def _c2_prompts(
    args: argparse.Namespace, inst: Instrument, prov: Mapping[str, Any], test: Path | None
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """The sealed test prompts, or a probe's first ``--limit`` of iteration k's slice (plan §4)."""
    what, k = ("c2", None) if test else ("b-arms", args.probe_iteration)
    try:
        chosen, source = choose_prompts(what, iteration=k, test=test, inst=inst,
                                        prompts_test_sha256=prov["frozen"]["stage1b"][freeze.PROMPTS_TEST])  # fmt: skip
    except ValueError as exc:  # an iteration with no slice
        raise generate.RunRefused(f"C2 has no prompts for that run: {exc}") from exc
    return (chosen if test or args.limit is None else chosen[: args.limit]), source


def _c2_probe(out: Path, chosen: Sequence[Mapping[str, Any]], sampler: Sampler, head: Mapping[str, Any]) -> int:
    """A probe's file: its own header, then each prompt's attempts as the loop records them. Not a run file."""
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w") as f:
        f.write(json.dumps({"kind": "c2-probe", "version": 1, **head, "prompt_ids": [p["id"] for p in chosen]}) + "\n")
        for prompt in chosen:
            f.write(json.dumps({"prompt_id": prompt["id"], "attempts": sampler(prompt)}) + "\n")
            f.flush()
    return len(chosen)


def c2_host(out: Path, args: argparse.Namespace, pack: Pack, cap: float, *, resumable: bool) -> dict[str, Any]:
    """C2's header fields in place of llama.cpp's engine and A3's decoding (brief §6: the provider, model and date),
    with the pack it ran and what the API was sent. A resumed run keeps the date it started on, so its header still
    matches its file (``records.done``); a torn last line is cut first, as ``run_cell`` would."""
    started = _start_date(out) if resumable else None
    engine = {
        "provider": args.provider,
        "api": "messages",
        "date": started or serve.today(),
        "sdk": anthropic.__version__,
    }
    decoding = {
        "max_output_tokens": hosted.MAX_TOKENS,
        "effort": hosted.EFFORT,
        "thinking": "adaptive, always on (O109)",
        "sampling": "the provider's; it takes no seed or temperature (O109)",
        "schema_sent_digest": hosted.sent_schema_digest(pack.schema(ARMS["C2"])),
        "full_schema": "every reply is held to the arm's schema on this side (O110)",
        "client_retries": hosted.MAX_RETRIES,
        "spend_cap_usd": cap,
    }
    return {"engine": engine, "decoding": decoding}


def _start_date(out: Path) -> str | None:
    """The date a C2 test run's file started on, or None for a new run."""
    generate.repair_tail(out)
    if not out.exists() or out.stat().st_size == 0:
        return None
    engine = read_run(out)[0].get("engine")
    date = engine.get("date") if isinstance(engine, dict) else None
    if not (isinstance(date, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", date)):
        raise FileRefused(f"{out.name}: its header names no start date, so it isn't a C2 run to resume")
    return date


if __name__ == "__main__":
    sys.exit(main())
