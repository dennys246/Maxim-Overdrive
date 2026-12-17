"""Stage 1c's R&D runner (brief §7, §9; plan step 5): one pipeline on one draw, written as a ``specgen1c-run`` file.

- **A draw** is batch k of a step (``draws.batch_ids``, at the instrument's sample seed) or the evolution panel
  (``draws.load_panel``, each prompt at the panel's seeds; step ``panel``). Both pipelines of a step run the same
  batch, so they are paired by prompt (brief §7).
- **The header** holds the pipeline block (``pipelines.block``: mechanisms derived from the setting the calls run with,
  O181), the dev prompt file's SHA-256, and the provenance: stage 1b's (its frozen checks, the engine tree, the lock
  and data), stage 1c's spike tree, the SHA-256 of every file a loader parsed for the run (review F1:
  ``formats.yaml`` included), the instrument, the draw, the model with its measured weights, and the server's build.
- **Samples are appended one line at a time**, flushed, so a run that stops keeps what it made. ``--resume`` reads the
  file back with ``records.read_run``, refuses a header that differs from the one this run would write, and runs the
  samples it lacks.
- **At the end** it prints the run's calls by role, tokens and wall time, and its list refusals by code (O164).

Run on the mini, against a freshly started server checked to be the pipeline's engine serving its model:
``python -m specgen1c.runset --pipeline <name> (--step <P|T1|...> --batch <k> | --panel) --endpoint <url>
--weights-sha256 <measured> [--out <dir>] [--resume]``. Exit 0: done; 2: refused (the run, the server's
configuration or a local file); 3: the server failed mid-run (the file keeps every sample made before it).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import protocol  # stage 1's, read-only
from specgen1b import prompts, provenance
from specgen1b.instrument import INSTRUMENT as INSTRUMENT_1B
from specgen1b.strict import FileRefused

from specgen1c import HERE, draws, host, instrument, pipelines, records
from specgen1c.calls import CallFailed
from specgen1c.engine import ENGINE_YAML, ServerRefused, check_server, engine
from specgen1c.parts import FORMATS
from specgen1c.records import SampleKey

RUNS = HERE / "runs"
R_AND_D = ("P", "T1", "T2", "T3", "T4")  # the steps a batch belongs to; the final test has its own runner (step 6)
Write = Callable[[str], None]


@dataclass(frozen=True)
class Draw:
    """What a run samples: (prompt row, base seed) pairs, in order, and how they were drawn."""

    step: str
    rows: tuple[tuple[Mapping[str, Any], int], ...]
    record: Mapping[str, Any]  # the provenance's ``draw``


def draw(step: str | None, k: int | None, *, panel: bool) -> Draw:
    """Batch k of a step at the instrument's sample seed, or the panel at its seeds."""
    inst, pool = instrument.load_instrument(), prompts.tuning_pool()
    by_id = {p["id"]: p for p in pool}
    ids = draws.load_panel()
    if panel:
        if step is not None or k is not None:
            raise FileRefused("a panel run names no step and no batch: its samples are step 'panel'")
        rows = tuple((by_id[pid], s) for pid in ids for s in inst.panel_seeds)
        return Draw("panel", rows, {"panel": list(ids), "seeds": list(inst.panel_seeds)})
    if step not in R_AND_D or k is None:
        raise FileRefused(f"a batch run names an R&D step, one of {list(R_AND_D)}, and its batch k")
    try:
        batch = draws.batch_ids(k, inst, pool, ids)
    except ValueError as exc:
        raise FileRefused(str(exc)) from exc
    return Draw(step, tuple((by_id[pid], inst.sample_seed) for pid in batch), {"batch": k, "prompts": batch})


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parsed_files(e: pipelines.Entry) -> dict[str, str]:
    """Every file a loader parses for this run, by name, and its SHA-256 (review F1). The text files are the
    pipeline's own (``records.text_hashes``)."""
    paths = [
        pipelines.PIPELINES, instrument.INSTRUMENT, draws.PANEL, ENGINE_YAML, FORMATS, pipelines.PACKS[e.pack],
        INSTRUMENT_1B, protocol.HERE / "arms.yaml", protocol.HERE / protocol.SPLITS["dev"],
    ]  # fmt: skip
    return {p.name: _sha256(p) for p in paths}


def run_provenance(
    e: pipelines.Entry, d: Draw, *, weights_sha256: str, server: str
) -> dict[str, Any]:  # fmt: skip
    """What the run ran on (brief §9: each step has a frozen instrument and provenance headers)."""
    base = provenance.provenance()
    base["spike_tree"] = {**base["spike_tree"], "stage1c": provenance.spike_tree(HERE)}
    model = protocol.load_arms()["engine"]["models"][e.model]
    return {
        **base,
        "pipeline_name": e.name,
        "engine_name": e.engine,
        "files": parsed_files(e),
        "instrument_sha256": instrument.load_instrument().sha256,
        "draw": dict(d.record),
        "model": {"id": e.model, "file": model["file"], "weights_sha256": weights_sha256},
        "server": server,
    }


def header(e: pipelines.Entry, s: pipelines.Setting, d: Draw, prov: Mapping[str, Any]) -> dict[str, Any]:
    prompt_set = _sha256(protocol.HERE / protocol.SPLITS["dev"])
    return records.header_record(step=d.step, pipe=pipelines.block(e, s), prompt_set=prompt_set, provenance=prov)


def _key(head: Mapping[str, Any], row: Mapping[str, Any], seed: int) -> SampleKey:
    return SampleKey(head["step"], head["pipeline"]["digest"], head["prompt_set"], row["id"], seed)


def _resumed(path: Path, head: Mapping[str, Any]) -> set[SampleKey]:
    """The keys a file already holds, refused unless its header is the one this run writes."""
    old, samples = records.read_run(path)
    if json.dumps(old, sort_keys=True) != json.dumps(head, sort_keys=True):
        raise FileRefused(f"{path.name} is another run's (its header differs): resume only the run that wrote it")
    return {SampleKey(**s["key"]) for s in samples}


def run(
    s: pipelines.Setting, head: Mapping[str, Any], d: Draw, path: Path, *, resume: bool
) -> list[dict[str, Any]]:  # fmt: skip
    """Every sample of the draw the file lacks, appended one line at a time; returns the samples made now."""
    done = _resumed(path, head) if resume else set()
    if not resume:
        if path.exists():
            raise FileRefused(f"{path} exists: pass --resume to finish it, never overwrite a run")
        path.write_text(json.dumps(head) + "\n", encoding="utf-8")
    made = []
    with path.open("a", encoding="utf-8") as out:
        for row, seed in d.rows:
            key = _key(head, row, seed)
            if key in done:
                continue
            calls, scored = pipelines.run_sample(s, row=row, seed=seed)
            rec = records.sample_record(key, row, calls, scored)
            out.write(json.dumps(rec) + "\n")
            out.flush()
            made.append(rec)
    records.read_run(path)  # the file as written passes its own reader
    return made


def summary(samples: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Calls by role, tokens and wall time, and list refusals by code (O164; a list fault is step 0, plan §3 (8))."""
    calls = [c for s in samples for c in s["calls"]]
    return {
        "samples": len(samples),
        "calls": dict(sorted(Counter(c["role"] for c in calls).items())),
        "prompt_tokens": sum(c["prompt_tokens"] or 0 for c in calls),
        "completion_tokens": sum(c["completion_tokens"] or 0 for c in calls),
        "wall_s": round(sum(c["wall_s"] or 0.0 for c in calls), 1),
        "list_refusals": dict(sorted(Counter(f["code"] for c in calls for f in c["faults"] if f["step"] == 0).items())),
    }


def _out_path(out: Path, d: Draw, e: pipelines.Entry) -> Path:
    tag = "panel" if d.step == "panel" else f"{d.step}-k{d.record['batch']:02d}"
    return out / f"{tag}-{e.name}.jsonl"


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--pipeline", required=True)
    p.add_argument("--step")
    p.add_argument("--batch", type=int)
    p.add_argument("--panel", action="store_true")
    p.add_argument("--endpoint", required=True)
    p.add_argument("--weights-sha256", required=True)
    p.add_argument("--out", type=Path, default=RUNS)
    p.add_argument("--timeout-s", type=float, default=1800.0)
    p.add_argument("--resume", action="store_true")
    return p


def _start(args: argparse.Namespace, clock: host.Clock) -> tuple[pipelines.Setting, dict[str, Any], Draw, Path]:
    """Everything checked before the first call: the pipeline, the draw, the endpoint and the server."""
    if not 0 < args.timeout_s < float("inf"):
        raise FileRefused(f"--timeout-s is a finite number of seconds above 0, not {args.timeout_s}")
    e, d = pipelines.pipeline(args.pipeline), draw(args.step, args.batch, panel=args.panel)
    host.check_endpoint(args.endpoint)
    conn = host.Connection(args.endpoint, timeout_s=args.timeout_s)
    model_file = protocol.load_arms()["engine"]["models"][e.model]["file"]
    server = check_server(conn.props(), engine(e.engine), model_file)
    s = pipelines.setting(e, post=conn.post, clock=clock)
    weights = args.weights_sha256.strip().lower()
    head = header(e, s, d, run_provenance(e, d, weights_sha256=weights, server=server))
    args.out.mkdir(parents=True, exist_ok=True)
    return s, head, d, _out_path(args.out, d, e)


def main(argv: Sequence[str] | None = None, *, clock: host.Clock | None = None, write: Write = print) -> int:
    args = _parser().parse_args(argv)
    try:
        s, head, d, path = _start(args, clock or host.wall_clock)
        made = run(s, head, d, path, resume=args.resume)
    except (FileRefused, ServerRefused, host.EndpointRefused) as exc:
        print(f"runset: refused: {exc}", file=sys.stderr)
        return 2
    except CallFailed as exc:
        print(f"runset: the server failed; the file keeps every sample made before it: {exc}", file=sys.stderr)
        return 3
    except OSError as exc:
        print(f"runset: refused: a local file: {exc}", file=sys.stderr)
        return 2
    write(f"runset: {path.name}: {json.dumps(summary(made))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
