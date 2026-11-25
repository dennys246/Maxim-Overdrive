"""Stage 1 of the person re-identification probe: offline geometry, fully crossed (protocol §5, frozen at c9b3070).

Run with the probe's own Maxim venv:

    <maxim-clone>/.venv/bin/python -E -s spikes/person_reid_probe/stage1.py <out_dir> [limit]

(-E -s, not -I: isolated mode drops the script's directory from the path, and this script imports its sibling.)

Two offline layers (§3):
- L-features: pairwise verification in normalized feature space, similarity 1 - d / sqrt(n_sensors);
- L-encoding: pairwise verification by cosine on Maxim's ``_sensor_embed`` (ungained).

Implementation choices the protocol leaves open are listed in ``IMPLEMENTATION_NOTES`` and printed into the output, so
they're on record before any result is read. The numpy embedding mirrors Maxim's ``_sensor_embed`` and is checked
against it, to 1e-9, on every cell's first seed; a mismatch aborts the run.
"""

from __future__ import annotations

import csv
import hashlib
import importlib
import itertools
import json
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import population as popmod
from scipy.stats import rankdata

IMPLEMENTATION_NOTES = (
    "DEVIATION (code review C1): §3 selects each layer's threshold pair on §5's grid. That grid steps by 0.05 "
    "below 0.95 and by 0.01 above, so a layer whose optimum lies low (L-features) is selected more coarsely "
    "than one whose optimum lies high (L-encoding). Both layers are therefore also selected on a common fine "
    "grid (0.500 to 0.995 in 0.005 steps). §7's rows 1 and 2 are read on the fine selection, and every cell "
    "where the protocol grid's selection would give a different reading is flagged (reading_flip).",
    "Frames (code review C3): an encounter pair is scored by §6's majority rule. For encounters a and b, each "
    "of b's 3 frames takes its best similarity to a's frames, and the pair's score is the median of those "
    "three: b matches a at a threshold when at least 2 of its 3 frames do. The mean-of-frames scores are "
    "written too, labelled diagnostic.",
    "False-match (code review C2) is per pair of people, as §6 says: a pair of different people falsely "
    "matches when any encounter of one matches any encounter of the other, in either direction. Twin pairs are"
    " reported separately; the encounter-pair rate is also written, labelled secondary.",
    "Miss: a return encounter of a person is missed when its score against the person's first encounter is "
    "under the threshold. Offline, every first encounter is resolved.",
    "Per-person merge (code review C7) is reported at P = 20, the game bar's population, as the mean over 5 "
    "random subsets of 20 from the seed's 100 people, and at P = 100. A twin counts as another person for "
    "merge, since mistaking a twin is a recognition error a player would see.",
    "Verdicts (code review C8): a selected pair is scored by its worse member, max over both thresholds of "
    "max(median false-match, median miss). meets_band: both thresholds have median false-match and median miss"
    " at or under 0.20; meets_well: the same at 0.10; game_bar: both thresholds have median P = 20 merge at or"
    " under 0.10 and median miss at or under 0.20.",
    "The positive control (code review C9) is asserted: at sigma_w = 0 without stress, every miss must be 0 on"
    " both layers, or the run aborts.",
    "Population (code review C4, C5, C11): correlations are applied within each sex, so the population-level r"
    " differs (written to reference.json). Noise SD is the between-person SD across both sexes (pitch's is "
    "about 44 Hz, against 20-25 Hz within a sex). Hue noise is added to each component, which is then put back"
    " on the unit circle. A twin's hue offset is applied the same way, and twins share clothing. The tight hue"
    " range is (-1, 1).",
    "Seeds (code review C10) come from a SHA-256 of the cell's description, so they don't depend on the cell's"
    " position.",
    "L-features' similarity is 1 - d / sqrt(n_sensors), d Euclidean in [0, 1]-normalized space.",
    "Stage 1 uses P = 100 (the protocol gives no P for the offline stage).",
    "The N = 6 ablations and 20 distinct random 6-feature subsets (none equal to the first six) run over "
    "ranges x sigma_w, at twins 20%, no stress and name set a. Name sets: a is the bare sensor names; b to e "
    "append _b to _e.",
)

GRID = (0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 0.96, 0.97, 0.98, 0.99)
FINE = tuple(round(0.5 + 0.005 * i, 3) for i in range(100))
SEEDS_SELECT = range(25)
SEEDS_REPORT = range(25, 50)
DIM = 384
P = 100
K = 5
RATES = ("false_match", "twin_false_match", "encounter_false_match", "miss", "merge_p20", "merge_p100")


@dataclass(frozen=True)
class Cell:
    features: tuple[str, ...]
    ranges: str
    sigma_w: float
    twins: bool
    stress: bool
    names: str
    kind: str

    def seed_for(self, seed: int) -> list[int]:
        digest = hashlib.sha256(repr(self).encode()).digest()
        return [int.from_bytes(digest[:8], "big"), seed]


def _subsets() -> list[tuple[str, ...]]:
    rng = np.random.default_rng(6)
    seen: set[tuple[str, ...]] = {popmod.FEATURES[:6]}
    out: list[tuple[str, ...]] = []
    while len(out) < 20:
        pick = tuple(popmod.FEATURES[j] for j in sorted(rng.choice(len(popmod.FEATURES), 6, replace=False)))
        if pick not in seen:
            seen.add(pick)
            out.append(pick)
    return out


def cells() -> list[Cell]:
    out = [
        Cell(popmod.FEATURES[:n], r, s, t, st, nm, "main")
        for n, r, s, t, st, nm in itertools.product(
            (4, 6, 10), ("tight", "loose"), (0.0, 0.05, 0.1, 0.2, 0.4), (False, True), (False, True), "abcde"
        )
    ]
    six = popmod.FEATURES[:6]
    subsets = _subsets()
    for r, s in itertools.product(("tight", "loose"), (0.0, 0.05, 0.1, 0.2, 0.4)):
        out += [Cell(tuple(f for f in six if f != drop), r, s, True, False, "a", f"ablate:{drop}") for drop in six]
        out += [Cell(sub, r, s, True, False, "a", f"subset:{i}") for i, sub in enumerate(subsets)]
    return out


class Embedder:
    """Maxim's ``_sensor_embed`` (ungained), mirrored in numpy and checked against Maxim's own function."""

    def __init__(self, sensors: tuple[str, ...], names: str) -> None:
        self._enc = importlib.import_module("maxim.similarity.encoder")
        self.keys = tuple(s if names == "a" else f"{s}_{names}" for s in sensors)
        order = sorted(range(len(self.keys)), key=lambda i: self.keys[i])
        self._order = np.array(order)
        # The mirror is built from Maxim's own bases, a private function the probe exists to check against.
        basis = self._enc._stable_basis  # noqa: SLF001 - see above
        self._low = np.array([basis(self.keys[i], DIM, salt="low") for i in order])
        self._high = np.array([basis(self.keys[i], DIM, salt="high") for i in order])

    def normalize(self, x: np.ndarray, ranges: dict[str, tuple[float, float]], sensors: tuple[str, ...]) -> np.ndarray:
        lo = np.array([ranges[s][0] for s in sensors])
        hi = np.array([ranges[s][1] for s in sensors])
        return np.clip((x - lo) / (hi - lo), 0.0, 1.0)

    def embed(self, v: np.ndarray) -> np.ndarray:
        """v: (..., n_sensors) normalized values, in the sensors' given order."""
        w = v[..., self._order]
        return np.einsum("...s,sd->...d", 1.0 - w, self._low) + np.einsum("...s,sd->...d", w, self._high)

    def check(self, x: np.ndarray, ranges: dict[str, tuple[float, float]], sensors: tuple[str, ...]) -> float:
        """Largest |numpy - Maxim| over a few frames, Maxim given physical values and declared ranges."""
        mine = self.embed(self.normalize(x, ranges, sensors))
        worst = 0.0
        declared = {k: ranges[s] for k, s in zip(self.keys, sensors, strict=True)}
        for row, ref in zip(x, mine, strict=True):
            theirs = self._enc._sensor_embed(  # noqa: SLF001 - checked against Maxim's own function
                dict(zip(self.keys, map(float, row), strict=True)), declared, DIM
            )
            worst = max(worst, float(np.max(np.abs(np.array(theirs) - ref))))
        return worst


def _cos(a: np.ndarray) -> np.ndarray:
    u = a / np.linalg.norm(a, axis=1, keepdims=True)
    return u @ u.T


def _feature_sim(v: np.ndarray) -> np.ndarray:
    sq = (v**2).sum(1)
    d2 = np.maximum(sq[:, None] + sq[None, :] - 2.0 * v @ v.T, 0.0)
    return 1.0 - np.sqrt(d2) / np.sqrt(v.shape[1])


def _encounter_scores(frame_sim: np.ndarray, n_enc: int, per: int) -> np.ndarray:
    """score[b, a]: the median over b's frames of each frame's best similarity to a's frames (§6's majority rule)."""
    s = frame_sim.reshape(n_enc, per, n_enc, per).max(axis=3)
    return np.median(s, axis=1)


def _person_scores(enc: np.ndarray, p: int, k: int) -> np.ndarray:
    """The best encounter score between two people, in either direction."""
    blocks = enc.reshape(p, k, p, k).max(axis=(1, 3))
    return np.maximum(blocks, blocks.T)


def _merge(person: np.ndarray, members: np.ndarray, t: np.ndarray) -> np.ndarray:
    sub = person[np.ix_(members, members)].copy()
    np.fill_diagonal(sub, -np.inf)
    return (sub.max(1)[None, :] >= t[:, None]).mean(1)


def _rates(enc: np.ndarray, pop: popmod.Population, rng: np.random.Generator) -> dict[str, np.ndarray]:
    p, k = len(pop.twin_of), K
    t = np.array(GRID + FINE)
    person = _person_scores(enc, p, k)
    i, j = np.triu_indices(p, 1)
    twin = pop.twin_of[i] == j
    within = np.stack([enc[q * k + 1 : q * k + k, q * k] for q in range(p)]).ravel()
    enc_person = np.repeat(np.arange(p), k)
    diff = enc_person[:, None] != enc_person[None, :]
    twin_enc = pop.twin_of[enc_person][:, None] == enc_person[None, :]
    enc_between = np.maximum(enc, enc.T)[np.triu(diff & ~twin_enc, 1)]
    out = {
        "false_match": (person[i, j][~twin][None, :] >= t[:, None]).mean(1),
        "twin_false_match": (person[i, j][twin][None, :] >= t[:, None]).mean(1)
        if twin.any()
        else np.full(len(t), -1.0),
        "encounter_false_match": (enc_between[None, :] >= t[:, None]).mean(1),
        "miss": (within[None, :] < t[:, None]).mean(1),
        "merge_p100": _merge(person, np.arange(p), t),
        "merge_p20": np.mean([_merge(person, rng.choice(p, 20, replace=False), t) for _ in range(5)], axis=0),
    }
    out["auc"], out["dprime"] = _auc_dprime(within, person[i, j][~twin])
    return out


def _auc_dprime(within: np.ndarray, between: np.ndarray) -> tuple[float, float]:
    ranks = rankdata(np.concatenate([within, between]))
    auc = (ranks[: len(within)].sum() - len(within) * (len(within) + 1) / 2) / (len(within) * len(between))
    pooled = np.sqrt((within.var() + between.var()) / 2)
    return float(auc), float((within.mean() - between.mean()) / pooled) if pooled > 0 else float("inf")


def run_seed(cell: Cell, seed: int, ref: popmod.Reference, emb: Embedder) -> dict[str, dict]:
    rng = np.random.default_rng(cell.seed_for(seed))
    sensors = popmod.sensors_of(cell.features)
    ranges = ref.tight if cell.ranges == "tight" else popmod.LOOSE
    pop = popmod.draw_population(rng, P, cell.twins, ref)
    x = popmod.frames(rng, pop, sensors, sigma_w=cell.sigma_w, stress=cell.stress, ref=ref, k=K)
    if seed == 0:
        worst = emb.check(x[:2, 0, 0, :].reshape(-1, len(sensors)), ranges, sensors)
        if worst > 1e-9:
            raise SystemExit(f"stage1: the numpy embedding differs from Maxim's by {worst} in {cell}")
    v = emb.normalize(x, ranges, sensors)
    per = v.shape[2]
    frames_v = v.reshape(P * K * per, -1)
    out = {}
    for layer, frame_sim, mean_sim in (
        ("features", _feature_sim(frames_v), _feature_sim(v.mean(2).reshape(P * K, -1))),
        ("encoding", _cos(emb.embed(frames_v)), _cos(emb.embed(v).mean(2).reshape(P * K, -1))),
    ):
        r = _rates(_encounter_scores(frame_sim, P * K, per), pop, rng)
        diag = _rates(mean_sim, pop, rng)
        r["diag_mean_false_match"], r["diag_mean_miss"] = diag["false_match"], diag["miss"]
        if cell.sigma_w == 0.0 and not cell.stress and r["miss"].max() > 0.0:
            raise SystemExit(f"stage1: the positive control failed ({layer}) in {cell}")
        out[layer] = r
    return out


def _select(med_fm: np.ndarray, med_miss: np.ndarray, idx: list[int]) -> tuple[int, int, float]:
    """The adjacent pair, within the grid positions idx, minimizing its worse member's max(false-match, miss)."""
    worst = np.maximum(med_fm[idx], med_miss[idx])
    pair = np.maximum(worst[:-1], worst[1:])
    best = int(np.argmin(pair))
    return idx[best], idx[best + 1], float(pair[best])


def _verdicts(med: dict[str, np.ndarray], pair: tuple[int, int]) -> dict[str, bool]:
    a, b = pair

    def both(key: str, bar: float) -> bool:
        return bool(med[key][a] <= bar and med[key][b] <= bar)

    return {
        "meets_band": both("false_match", 0.20) and both("miss", 0.20),
        "meets_well": both("false_match", 0.10) and both("miss", 0.10),
        "game_bar": both("merge_p20", 0.10) and both("miss", 0.20),
    }


def summarize(cell: Cell, runs: list[dict[str, dict]]) -> list[dict]:
    thresholds = GRID + FINE
    protocol_idx, fine_idx = list(range(len(GRID))), list(range(len(GRID), len(thresholds)))
    keys = (*RATES, "diag_mean_false_match", "diag_mean_miss")
    rows = []
    for layer in ("features", "encoding"):

        def pct(seeds: range, key: str, q: float, layer: str = layer) -> np.ndarray:
            return np.percentile(np.stack([runs[s][layer][key] for s in seeds]), q, axis=0)

        sel_fm, sel_miss = pct(SEEDS_SELECT, "false_match", 50), pct(SEEDS_SELECT, "miss", 50)
        p_lo, p_hi, _ = _select(sel_fm, sel_miss, protocol_idx)
        f_lo, f_hi, _ = _select(sel_fm, sel_miss, fine_idx)
        med = {key: pct(SEEDS_REPORT, key, 50) for key in RATES}
        v_protocol, v_fine = _verdicts(med, (p_lo, p_hi)), _verdicts(med, (f_lo, f_hi))
        base = {
            "kind": cell.kind,
            "n_features": len(cell.features),
            "features": "+".join(cell.features),
            "ranges": cell.ranges,
            "sigma_w": cell.sigma_w,
            "twins": cell.twins,
            "stress": cell.stress,
            "names": cell.names,
            "layer": layer,
            "auc": round(float(np.median([runs[s][layer]["auc"] for s in SEEDS_REPORT])), 4),
            "dprime": round(float(np.median([runs[s][layer]["dprime"] for s in SEEDS_REPORT])), 3),
            "sel_protocol": f"{thresholds[p_lo]}/{thresholds[p_hi]}",
            "sel_fine": f"{thresholds[f_lo]}/{thresholds[f_hi]}",
            "sel_fine_at_edge": f_lo == fine_idx[0] or f_hi == fine_idx[-1],
            **{f"{k}_protocol": v for k, v in v_protocol.items()},
            **{f"{k}_fine": v for k, v in v_fine.items()},
            "reading_flip": v_protocol != v_fine,
        }
        for i, t in enumerate(thresholds):
            row = {
                **base,
                "grid": "protocol" if i < len(GRID) else "fine",
                "threshold": t,
                "selected": i in (p_lo, p_hi, f_lo, f_hi),
            }
            for key in keys:
                for q, tag in ((50, "med"), (10, "p10"), (90, "p90")):
                    row[f"{key}_{tag}"] = round(float(pct(SEEDS_REPORT, key, q)[i]), 4)
            rows.append(row)
    return rows


def main(out_dir: str, limit: int | None = None) -> int:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    ref = popmod.reference()
    (out / "implementation_notes.json").write_text(json.dumps(IMPLEMENTATION_NOTES, indent=1))
    (out / "reference.json").write_text(json.dumps({"tight": ref.tight, "sd": ref.sd, "r": ref.r}, indent=1))
    all_cells = cells()[:limit] if limit else cells()
    with (out / "stage1.csv").open("w", newline="") as f:
        writer = None
        for n, cell in enumerate(all_cells):
            emb = Embedder(popmod.sensors_of(cell.features), cell.names)
            rows = summarize(cell, [run_seed(cell, s, ref, emb) for s in range(50)])
            if writer is None:
                writer = csv.DictWriter(f, fieldnames=list(rows[0]))
                writer.writeheader()
            writer.writerows(rows)
            f.flush()
            if n % 20 == 0:
                print(f"stage1: cell {n + 1}/{len(all_cells)}", flush=True)
    print(f"stage1: wrote {len(all_cells)} cells")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else None))
