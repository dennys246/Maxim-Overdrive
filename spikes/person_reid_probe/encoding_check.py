"""The A-world encoding check: does A-world's own vector pass Stage 1's offline verification? (a labelled diagnostic)

Stage 2 reads row 3 when L-online-ideal fails on its fine selection, against Stage 1's L-encoding of the person's
features alone, ungained. For A-world that comparison isn't like with like: the online layers saw the person's
sensors plus E environment sensors, gained, in one call. This check scores the vector A-world actually encodes with
Stage 1's offline rules, so a row 3 can be read beside it: if that vector fails Stage 1's verification too, the
online layers were handed a vector offline verification can't separate either; if it passes, the loss is our online
clusterer's. Pairwise verification is not the EC's rule (it picks a best match), so "fails offline" is a statement
about this rule (review, bio S1). It changes no §7 row and no recorded reading (owner, 2026-11-26). Run with the
probe's Maxim venv:

    <maxim-venv>/bin/python -E -s -W error spikes/person_reid_probe/encoding_check.py <out>
        [--stage3 <name>=<triggers.json> ...] [--shard k/n] [--only <plan>_<index>,...]

Its cells are every A-world cell of Stage 2's plan (stage2.cells()) and of each named Stage 3 plan (stage3.plan of
the triggers file's levels), at their plan indices. Each seed's stream is rebuilt by stage2.build_stream from the
cell's own seeds; read_encoding_check.py ties it to the run by replaying L-online-ideal's rates (checkfile.py). The
formats are checkfile.py's.
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.metadata
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import checkfile
import numpy as np
import population as popmod
import stage1
import stage2
import stage3

CODE_FILES = (*stage2.CODE_FILES, "checkfile.py", "encoding_check.py")
MAXIM_FILES = ("similarity/encoder.py", "similarity/ec.py")
CHECK_THRESHOLD = 0.85  # seed 0's labels must equal L-online-ideal's here
CURVES = ("false_match", "twin_false_match", "miss", "merge_p20_nontwin")
if stage1.K != stage2.K:  # stage1._rates reads encounters in blocks of stage1.K (review, executor N2)
    raise SystemExit("encoding_check: Stage 1 and Stage 2 differ in encounters per person")
A_WORLD_NOTES = tuple(n for n in stage2.IMPLEMENTATION_NOTES if n.startswith(("A-world (§3)", "A-world's centre")))
if len(A_WORLD_NOTES) != 2:  # the labels the output must carry (review, bio S2 and delta D1)
    raise SystemExit("encoding_check: Stage 2's two A-world notes weren't found; its notes were reworded")
NOTES = (
    "A labelled diagnostic beside the Stage 2 and 3 readings; it changes no §7 row (owner, 2026-11-26).",
    *A_WORLD_NOTES,
    "The environment is the probe's: four places a seed, each a uniform value per env sensor, and with place "
    "'drawn' every env sensor changes between encounters at once; it is not a measured scene (review, bio S2).",
    "Vectors: each frame's call as the cell's online layers made it (stage2.build_stream), embedded by Maxim's "
    "_sensor_embed with the cell's gain (gain_exponent 3.0 where gained), the call L-online-ideal makes. Seed 0's "
    "labels at 0.85 must equal L-online-ideal's (stage2.ideal_labels), or the run aborts; that guards this file's "
    "copy of the embedding and clustering. replay (checkfile.py) ties the streams to the run's recorded cells.",
    "Layers: encoding is the gained embedding (the cell's own); encoding_ungained the same call embedded without "
    "gain (Stage 1's numpy mirror of _sensor_embed, checked against Maxim's to 1e-9 on seed 0); features the call "
    "in normalized feature space (Stage 1's L-features similarity, environment included). Together with the e=0 "
    "cells (no environment) and the place levels they separate gain, the embedding and the environment "
    "(review, bio S3).",
    "Scoring is Stage 1's, unchanged: frames put back in person-major order, an encounter pair scored by the "
    "median of b's 3 frames against a's first frame, false-match per pair of people (any encounter, either "
    "direction, twins apart), miss of a return against the person's first encounter, merge a direct match. "
    "Selection on seeds 0-24, rates on 25-49, verdicts on the fine and protocol selections.",
    "Merge is over the cell's whole population (one subset, every person), as Stage 2 computes game_bar at every "
    "P. The field keeps Stage 1's name, merge_p20_nontwin, and holds the cell's own P.",
    "An all-zero embedding (a gained reading at rest, which Maxim returns as None) aborts the run: offline it "
    "would miss as a first frame where online it only fails to vote (review, executor N3).",
    "Cells that differ only in checkfile.NOT_IN_VECTOR are the same condition on other seeds, replicates, and "
    "are counted per condition (review, bio S4).",
)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def code_version() -> dict[str, str]:
    here = Path(__file__).resolve().parent
    return {name: _sha256(here / name) for name in CODE_FILES}


def maxim_version() -> dict[str, str]:
    """Maxim's version and the hashes of the modules under test (an editable install names no commit)."""
    root = Path(importlib.import_module("maxim").__file__).parent  # type: ignore[arg-type]
    return {"pymaxim": importlib.metadata.version("pymaxim"), **{f: _sha256(root / f) for f in MAXIM_FILES}}


def _stage3_specs(specs: list[str]) -> dict[str, Path]:
    out: dict[str, Path] = {}
    for spec in specs:
        name, _, path = spec.partition("=")
        if not name or not path or name == "stage2" or name in out:
            raise SystemExit(f"encoding_check: --stage3 takes one <name>=<triggers.json> per plan, not {spec!r}")
        out[name] = Path(path)
    return out


def plans(stage3_triggers: dict[str, Path]) -> list[tuple[str, int, stage2.Cell]]:
    """(plan, index, cell) for every A-world cell of Stage 2's plan and each named Stage 3 plan."""
    out = [("stage2", i, c) for i, c in enumerate(stage2.cells())]
    for name, path in stage3_triggers.items():
        triggered = json.loads(path.read_text())["triggered"]
        out += [(name, i, c) for i, c in enumerate(stage3.plan(triggered))]
    return [(p, i, c) for p, i, c in out if c.arm == "world"]


def _embeddings(stream: stage2.Stream, cell: stage2.Cell) -> np.ndarray:
    """Unit embeddings per frame in stream order, as stage2.ideal_labels makes them; refused if one is all zero."""
    embed = importlib.import_module("maxim.similarity.encoder")._sensor_embed  # noqa: SLF001 - the function under test
    gain = stage2.GAIN if cell.gain else None
    e = np.array([embed(c, ranges=stream.ranges, dim=stage2.DIM, gain_exponent=gain) for c in stream.calls])
    norm = np.linalg.norm(e, axis=1)
    if not (norm > 0).all():
        raise SystemExit(f"encoding_check: {int((norm == 0).sum())} all-zero embeddings in {cell}")
    return e / norm[:, None]


def _raw(stream: stage2.Stream) -> tuple[list[str], np.ndarray]:
    keys = list(stream.calls[0])
    return keys, np.array([[c[k] for k in keys] for c in stream.calls])


def _normalized(stream: stage2.Stream) -> np.ndarray:
    """The calls in [0, 1] feature space over their declared ranges, keys in the first call's order."""
    keys, x = _raw(stream)
    lo = np.array([stream.ranges[k][0] for k in keys])
    span = np.array([stream.ranges[k][1] for k in keys]) - lo
    return np.clip((x - lo) / span, 0.0, 1.0)


def _ungained(stream: stage2.Stream, check: bool) -> np.ndarray:
    """The calls embedded without gain, by Stage 1's mirror (checked against Maxim's _sensor_embed when asked)."""
    keys, x = _raw(stream)
    emb = stage1.Embedder(tuple(keys), "a")
    if check and emb.check(x[:6], stream.ranges, tuple(keys)) > 1e-9:
        raise SystemExit("encoding_check: Stage 1's embedding mirror differs from Maxim's on an A-world call")
    return stage1._cos(emb.embed(_normalized(stream)))  # noqa: SLF001 - Stage 1's rule


def leader_labels(sim: np.ndarray, t: float) -> np.ndarray:
    """stage2.ideal_labels' rule on its similarity matrix: the best frozen prototype at or over t, else a new one."""
    out = np.full(len(sim), -1)
    protos: list[int] = []
    for f in range(len(sim)):
        if protos:
            s = sim[f, protos]
            j = int(np.argmax(s))
            if s[j] >= t:
                out[f] = j
                continue
        out[f] = len(protos)
        protos.append(f)
    return out


def person_major(stream: stage2.Stream, p: int) -> np.ndarray:
    """The frame order Stage 1 scores in: person, then encounter, then frame within it; checked on its output."""
    k, per = stage2.K, stage2.PER
    order = np.lexsort((np.arange(len(stream.person)) % per, stream.enc, stream.person))
    want_person, want_enc = np.repeat(np.arange(p), k * per), np.tile(np.repeat(np.arange(k), per), p)
    if not (np.array_equal(stream.person[order], want_person) and np.array_equal(stream.enc[order], want_enc)):
        raise SystemExit("encoding_check: the stream isn't every (person, encounter) once, with its frames")
    frames_in_order = (order.reshape(-1, per) - order.reshape(-1, per)[:, :1] == np.arange(per)).all()
    if not frames_in_order:
        raise SystemExit("encoding_check: an encounter's frames aren't consecutive in the stream")
    return order


def check_seed(cell: stage2.Cell, seed: int, ref: popmod.Reference) -> tuple[dict[str, dict], dict[float, dict]]:
    """Stage 1's rates per layer for one seed of the cell's stream, and L-online-ideal's replayed rates."""
    stream = stage2.build_stream(cell, seed, ref)
    u = _embeddings(stream, cell)
    sim = u @ u.T  # in stream order, as stage2.ideal_labels computes it
    if seed == 0:
        theirs = stage2.ideal_labels(stream, cell, (CHECK_THRESHOLD,))[0]
        if not np.array_equal(leader_labels(sim, CHECK_THRESHOLD), theirs):
            raise SystemExit(f"encoding_check: these embeddings don't give L-online-ideal's labels in {cell}")
    replay = {}
    if seed in stage1.SEEDS_REPORT:
        for t in checkfile.REPLAY_THRESHOLDS:
            r = stage2.rates(leader_labels(sim, t), stream, cell.p)
            replay[t] = {k: r[k] for k in checkfile.REPLAY_RATES}
    pm = person_major(stream, cell.p)
    order = np.ix_(pm, pm)
    sims = {"encoding": sim[order], "encoding_ungained": _ungained(stream, seed == 0)[order]}
    sims["features"] = stage1._feature_sim(_normalized(stream))[order]  # noqa: SLF001 - Stage 1's rule
    pop, n_enc = SimpleNamespace(twin_of=stream.twin_of), cell.p * stage2.K
    out = {}
    for layer in checkfile.LAYERS:
        enc = stage1._encounter_scores(sims[layer], n_enc, stage2.PER, exemplar="first")  # noqa: SLF001
        out[layer] = stage1._rates(enc, pop, [np.arange(cell.p)])  # noqa: SLF001 - Stage 1's rule
    return out, replay


def _pct(runs: list[dict[str, dict]], layer: str, seeds: range, key: str, q: float) -> np.ndarray:
    stack = np.stack([runs[s][layer][key] for s in seeds])
    return np.full(stack.shape[1], np.nan) if np.isnan(stack).all() else np.percentile(stack, q, axis=0)


def _curve(values: np.ndarray) -> list[float | None]:
    return [None if np.isnan(v) else round(float(v), 4) for v in values]


def summarize_layer(runs: list[dict[str, dict]], layer: str) -> dict[str, object]:
    """Stage 1's selection and verdicts for one layer, with the report seeds' curves over every threshold."""
    thresholds = stage1.GRID + stage1.FINE
    idx = {"protocol": list(range(len(stage1.GRID))), "fine": list(range(len(stage1.GRID), len(thresholds)))}
    sel_fm = _pct(runs, layer, stage1.SEEDS_SELECT, "false_match", 50)
    sel_miss = _pct(runs, layer, stage1.SEEDS_SELECT, "miss", 50)
    med = {key: _pct(runs, layer, stage1.SEEDS_REPORT, key, 50) for key in CURVES}
    out: dict[str, object] = {}
    for name, positions in idx.items():
        lo, hi, _ = stage1._select(sel_fm, sel_miss, positions)  # noqa: SLF001 - Stage 1's rule
        out[f"sel_{name}"] = [thresholds[lo], thresholds[hi]]
        out[f"verdicts_{name}"] = stage1._verdicts(med, (lo, hi))  # noqa: SLF001 - Stage 1's rule
    report = [runs[s][layer] for s in stage1.SEEDS_REPORT]
    out["auc"] = round(float(np.median([r["auc"] for r in report])), 4)
    out["dprime"] = round(float(np.median([r["dprime"] for r in report])), 3)
    curves = {f"{k}_med": _curve(v) for k, v in med.items()}
    for key in ("false_match", "miss"):
        for q in (10, 90):
            curves[f"{key}_p{q}"] = _curve(_pct(runs, layer, stage1.SEEDS_REPORT, key, q))
    out["curves"] = curves
    return out


def _replayed(replays: list[dict[float, dict]]) -> dict[str, dict[str, float]]:
    """Percentiles over the report seeds, computed and rounded as stage2.summarize writes a cell file's: the median
    and the 10th and 90th, so a drift that leaves a coarse median alone (P = 5) still shows (review, executor D1)."""
    out = {}
    for t in checkfile.REPLAY_THRESHOLDS:
        row = {}
        for k in checkfile.REPLAY_RATES:
            vals = [replays[s][t][k] for s in stage1.SEEDS_REPORT]
            row |= {f"{k}_{tag}": round(float(np.nanpercentile(vals, q)), 4) for q, tag in checkfile.REPLAY_PERCENTILES}
        out[str(t)] = row
    return out


def run_cell(path: Path, head: dict[str, object], cell: stage2.Cell, *, ref: popmod.Reference) -> bool:
    """Compute and write one cell, or check the finished file holds this cell from this code; True if it ran."""
    if path.exists():
        done = checkfile.read(path)
        if {k: done.get(k) for k in head} != head:
            raise SystemExit(f"encoding_check: {path} holds another cell or other code; move it aside to rerun")
        return False
    results = [check_seed(cell, s, ref) for s in (*stage1.SEEDS_SELECT, *stage1.SEEDS_REPORT)]
    runs = [r for r, _ in results]
    body = {**head, "replay": _replayed([rp for _, rp in results])}
    body["layers"] = {layer: summarize_layer(runs, layer) for layer in checkfile.LAYERS}
    checkfile.write(path, body)
    return True


def _todo(cells: list[tuple[str, int, stage2.Cell]], only: str | None) -> list[tuple[str, int, stage2.Cell]]:
    if only is None:
        return cells
    wanted = only.split(",")
    named = {f"{p}_{i}": (p, i, c) for p, i, c in cells}
    if any(w not in named for w in wanted):
        raise SystemExit(f"encoding_check: --only names cells that aren't A-world cells of the plans: {wanted}")
    return [named[w] for w in wanted]


def _meta(out: Path, stage3_triggers: dict[str, Path]) -> dict[str, object]:
    """check.json: written by the first process, and refused if a later one (another shard) differs."""
    meta: dict[str, object] = {"notes": list(NOTES), "code": code_version(), "maxim": maxim_version()}
    meta["stage3"] = {n: {"path": str(p), "sha256": _sha256(p)} for n, p in stage3_triggers.items()}
    path = out / "check.json"
    try:
        checkfile.create(path, meta)  # exclusive: of two shards starting together, one writes (review, executor D2)
    except FileExistsError:
        if checkfile.read(path) != {"version": checkfile.VERSION, **meta}:
            raise SystemExit(f"encoding_check: {path} is another run's (code, Maxim or plans differ)") from None
    return meta


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--stage3", action="append", default=[], help="<name>=<triggers.json>: a Stage 3 plan's levels")
    ap.add_argument("--shard", default="0/1", help="k/n: every n-th cell from the k-th (parallel runs)")
    ap.add_argument("--only", default=None, help="comma-separated <plan>_<index> cells to run alone (a smoke run)")
    args = ap.parse_args(argv)
    out, stage3_triggers = Path(args.out), _stage3_specs(args.stage3)
    (out / "cells").mkdir(parents=True, exist_ok=True)
    meta = _meta(out, stage3_triggers)
    k, n_shards = (int(x) for x in args.shard.split("/"))
    todo, ref = _todo(plans(stage3_triggers), args.only)[k::n_shards], popmod.reference()
    for n, (plan, index, cell) in enumerate(todo):
        head = {"version": checkfile.VERSION, "plan": plan, "index": index, "kind": cell.kind}
        head |= {"settings": stage2.cell_settings(cell), "code": meta["code"], "maxim": meta["maxim"]}
        head["plans"] = meta["stage3"]  # the plans this cell's index was read in (review, executor D2)
        head["thresholds"] = list(stage1.GRID + stage1.FINE)
        ran = run_cell(out / "cells" / checkfile.file_name(plan, index), head, cell, ref=ref)
        print(f"encoding_check: {n + 1}/{len(todo)} {plan} {index} {cell.kind} {'ran' if ran else 'done'}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
