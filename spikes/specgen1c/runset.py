"""Stage 1c's R&D runner (brief §7, §9; plan step 5): one pipeline on one draw, written as a ``specgen1c-run`` file.

- **A draw** is batch b of a step (``draws.batch``, at its pass's base seed; O187) or the evolution panel
  (``draws.load_panel``, each prompt at the panel's seeds; step ``panel``). Both pipelines of a step run the same
  batch, so they are paired by prompt (brief §7).
- **The header** holds the pipeline block (``pipelines.block``: mechanisms derived from the setting the calls run with,
  O181), the dev prompt file's SHA-256, and the provenance: stage 1b's (its frozen checks, the engine tree, the lock
  and data), stage 1c's spike tree, the SHA-256 of every file a loader parsed for the run (review F1:
  ``formats.yaml`` included), the instrument, the draw, the model with its measured weights, and the server's build.
- **Samples are appended one line at a time**, flushed, so a run that stops keeps what it made. ``--resume`` reads the
  file back with ``records.read_run``, refuses a header that differs from the one this run would write, and runs the
  samples it lacks.
- **At the end** it prints the whole file's calls by role, tokens and wall time, and its list refusals by code: the
  run's part of O164, whose per-step count is the scorer's (plan step 5).

Run on the mini, against a freshly started server checked to be the pipeline's engine serving its model:
``python -m specgen1c.runset --pipeline <name> --step <P|T1|...> (--batch <b> | --panel) --endpoint <url>
--weights-sha256 <measured> [--out <dir>] [--resume]``. Exit 0: done; 2: refused (the run, the server's
configuration or a local file); 3: the server failed mid-run (the file keeps every sample made before it).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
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

from specgen1c import HERE, closed, draws, host, instrument, pipelines, records
from specgen1c.calls import CallFailed
from specgen1c.engine import ENGINE_YAML, ServerRefused, check_server, engine
from specgen1c.parts import FORMATS
from specgen1c.records import SampleKey

RUNS = HERE / "runs"
R_AND_D = draws.R_AND_D  # the steps a batch belongs to; the final test has its own runner (step 6)
Write = Callable[[str], None]


@dataclass(frozen=True)
class Draw:
    """What a run samples: (prompt row, base seed) pairs, in order, and how they were drawn."""

    step: str
    rows: tuple[tuple[Mapping[str, Any], int], ...]
    record: Mapping[str, Any]  # the provenance's ``draw``


def draw(step: str | None, b: int | None, *, panel: bool) -> Draw:
    """Batch b of a step at its pass's base seed, or the panel at its seeds for the step whose arms it shows
    (its samples' step is ``panel``; the draw records ``for_step``, the panel page's stage order, O187)."""
    inst, pool = instrument.load_instrument(), prompts.tuning_pool()
    by_id = {p["id"]: p for p in pool}
    ids = draws.load_panel()
    if panel:
        if step not in R_AND_D or b is not None:
            raise FileRefused(f"a panel run names the R&D step whose arms it shows, one of {list(R_AND_D)}, no batch")
        rows = tuple((by_id[pid], s) for pid in ids for s in inst.panel_seeds)
        return Draw("panel", rows, {"panel": list(ids), "seeds": list(inst.panel_seeds), "for_step": step})
    if step not in R_AND_D or b is None:
        raise FileRefused(f"a batch run names an R&D step, one of {list(R_AND_D)}, and its batch b")
    try:
        batch = draws.batch(step, b, inst, pool, ids)
    except ValueError as exc:
        raise FileRefused(str(exc)) from exc
    rows = tuple((by_id[pid], batch.seed) for pid in batch.ids)
    return Draw(step, rows, {"batch": b, "pass": batch.pass_, "prompts": batch.ids})


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def parsed_files(e: pipelines.Entry) -> dict[str, str]:
    """Every file a loader parses for this run, by its path from the repository root, and its SHA-256 (review F1;
    a bare name would let stage 1b's and stage 1c's ``instrument.yaml`` overwrite each other, round 1 AW-1). The text
    files are the pipeline's own (``records.text_hashes``)."""
    paths = [
        pipelines.PIPELINES, instrument.INSTRUMENT, draws.PANEL, ENGINE_YAML, FORMATS, pipelines.PACKS[e.pack],
        INSTRUMENT_1B, protocol.HERE / "arms.yaml", protocol.HERE / protocol.SPLITS["dev"],
    ]  # fmt: skip
    return {p.relative_to(protocol.ROOT).as_posix(): _sha256(p) for p in paths}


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


def _same_header(old: object, head: Mapping[str, Any], name: str) -> None:
    if json.dumps(old, sort_keys=True) != json.dumps(head, sort_keys=True):
        raise FileRefused(f"{name} is another run's (its header differs): resume only the run that wrote it")


def cut_tail(path: Path, head: Mapping[str, Any]) -> int:
    """Drops bytes after a run file's last newline, in place, and returns how many: a line cut off mid-write (a full
    disk, an interrupt) was never a sample, and the reader would refuse the whole file for it (review TD-7). It runs
    only on this run's own file, its header checked first, and shortens the file with ``os.truncate``, so every
    complete line stays on disk even if the process dies here (delta 1, N1). A header cut off itself is refused:
    there is nothing to resume, and the file is the operator's to remove (N2)."""
    data = path.read_bytes()
    first = data.find(b"\n")
    if first < 0:
        raise FileRefused(f"{path.name}: its header was cut off mid-write; nothing to resume: remove it, on purpose")
    try:
        old = json.loads(data[:first])
    except ValueError as exc:
        raise FileRefused(f"{path.name}: its header isn't JSON: {exc}") from exc
    _same_header(old, head, path.name)
    keep = data.rfind(b"\n") + 1
    if keep != len(data):
        os.truncate(path, keep)
    return len(data) - keep


def _resumed(path: Path, head: Mapping[str, Any], rows: Mapping[SampleKey, Mapping[str, Any]]) -> set[SampleKey]:
    """The keys a file already holds, refused unless its header is the one this run writes and every sample is one
    of this draw's, with the prompt block the draw's row gives (review TD-1, delta 1 N5: the reader alone would keep a
    sample of another prompt or seed, or an edited one)."""
    old, samples = records.read_run(path)
    _same_header(old, head, path.name)
    for rec in samples:
        key = SampleKey(**rec["key"])
        if key not in rows or rec["prompt"] != records.prompt_record(rows[key]):
            raise FileRefused(f"{path.name} holds a sample outside its draw, {key}: it isn't this run's to resume")
    return {SampleKey(**rec["key"]) for rec in samples}


def run(
    s: pipelines.Setting, head: Mapping[str, Any], d: Draw, path: Path, *, resume: bool
) -> list[dict[str, Any]]:  # fmt: skip
    """Every sample of the draw the file lacks, appended one line at a time; returns every sample the file holds, so
    a resumed run's summary is the whole run's (round 1 Exec SF3)."""
    rows = {_key(head, row, seed): row for row, seed in d.rows}
    if resume and (cut := cut_tail(path, head)):
        print(f"runset: {path.name}: dropped a last line cut off mid-write ({cut} bytes)", file=sys.stderr)
    done = _resumed(path, head, rows) if resume else set()
    if not resume:
        if path.exists():
            raise FileRefused(f"{path} exists: pass --resume to finish it, never overwrite a run")
        path.write_text(json.dumps(head) + "\n", encoding="utf-8")
    with path.open("a", encoding="utf-8") as out:
        for row, seed in d.rows:
            key = _key(head, row, seed)
            if key in done:
                continue
            calls, scored = pipelines.run_sample(s, row=row, seed=seed)
            line = json.dumps(records.sample_record(key, row, calls, scored))
            checked(json.loads(line), head)  # refused before it is written, never after the batch (round 1 Exec SF2)
            out.write(line + "\n")
            out.flush()
    return records.read_run(path)[1]  # the file as written passes its own reader; every sample in it


def checked(rec: Mapping[str, Any], head: Mapping[str, Any]) -> None:
    """A sample as the reader will hold it: its own checks, and the calls its pipeline's mechanisms make."""
    records.check_sample(rec, "the sample made")
    records.check_mechanisms_ran(rec["calls"], head["pipeline"]["mechanisms"], "the sample made")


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
    tag = "panel" if d.step == "panel" else f"{d.step}-b{d.record['batch']:02d}"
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


def _check_step(e: pipelines.Entry, step: str, *, panel: bool) -> None:
    """A pipeline's panel run shows at the step it enters at, and its batches run from that step on (O189 (3))."""
    if panel and step != e.step:
        raise FileRefused(f"{e.name} enters at step {e.step}: its panel run shows there, not at {step} (O189 (3))")
    if not panel and R_AND_D.index(step) < R_AND_D.index(e.step):
        raise FileRefused(f"{e.name} enters at step {e.step}: it runs no batch of the earlier step {step} (O189 (3))")


def _start(args: argparse.Namespace, clock: host.Clock) -> tuple[pipelines.Setting, dict[str, Any], Draw, Path]:
    """Everything checked before the first call: the pipeline, the draw, the endpoint and the server."""
    if not 0 < args.timeout_s < float("inf"):
        raise FileRefused(f"--timeout-s is a finite number of seconds above 0, not {args.timeout_s}")
    e, d = pipelines.pipeline(args.pipeline), draw(args.step, args.batch, panel=args.panel)
    _check_step(e, args.step, panel=args.panel)
    if not args.panel:
        closed.check_open(args.step)  # O189 (1): no batch after a step's labels closed
    host.check_endpoint(args.endpoint)
    conn = host.Connection(args.endpoint, timeout_s=args.timeout_s)
    model_file = protocol.load_arms()["engine"]["models"][e.model]["file"]
    server = check_server(conn.props(), engine(e.engine), model_file)
    s = pipelines.setting(e, post=conn.post, clock=clock)
    weights = args.weights_sha256.strip().lower()
    if not records.SHA256_HEX.fullmatch(weights):
        raise FileRefused("--weights-sha256 is the measured weights' SHA-256, 64 hex digits (review TD-5)")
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
    write(f"runset: {path.name}: {json.dumps(summary(made))}")  # the whole file's, a resumed run included
    return 0


if __name__ == "__main__":
    sys.exit(main())
