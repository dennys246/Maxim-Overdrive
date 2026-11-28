"""Stage 2 of the person re-identification probe: the online layers (protocol §3, §5, §6; amendments §10).

L-online-ideal is our leader clustering with frozen first prototypes and no cache, on embeddings Maxim's own
``_sensor_embed`` makes (so no mirror is involved). L-shipped is Maxim's ``SensorEncoder.encode_sensors`` on a
fresh ``EntorhinalCortex`` per (seed, threshold), configured explicitly for every mechanism. Run with the probe's
Maxim venv:

    <maxim-clone>/.venv/bin/python -E -s -W error spikes/person_reid_probe/stage2.py <out_dir> [--only KIND]
        [--limit N] [--seeds N] [--shipped-grid protocol|fine] [--list-only]

``--seeds`` and ``--limit`` exist for timing; a reported run uses all 50 seeds. Every run writes the plan listing
(``stage2_cells.json``, cellfile.py's format) that the readers check the cell files against; ``--list-only``
writes it and runs nothing. Cell files are written and checked on resume through cellfile.py.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import importlib
import itertools
import json
import sys
import time
from dataclasses import asdict, dataclass, fields, replace
from pathlib import Path

import cellfile
import numpy as np
import population as popmod
import stage1

GRID = stage1.GRID
FINE = stage1.FINE
SEEDS_SELECT = stage1.SEEDS_SELECT
SEEDS_REPORT = stage1.SEEDS_REPORT
EXTENDED = (*GRID, 0.996, 0.997, 0.998, 0.999)  # A4: L-shipped's grid, and a selection both layers get
K, PER, PLACES, DIM, GAIN = 5, 3, 4, 384, 3.0
RATES = (
    "false_match",
    "twin_false_match",
    "miss",
    "miss_strict",
    "merge",
    "merge_nontwin",
    "split",
    "clusters_per_person",
    "tie_rate",
    "none_rate",
)

IMPLEMENTATION_NOTES = (
    "L-online-ideal: each frame in stream order is compared (cosine) with every prototype so far; the best at or "
    "over the threshold (first on a tie, as Maxim's scan) takes it, else the frame founds a prototype. Prototypes "
    "are the founding frame's embedding, frozen. Embeddings come from Maxim's _sensor_embed with the cell's ranges "
    "and gain; an all-zero embedding (a gained reading at rest) is None, as Maxim's encoder returns.",
    "L-shipped: a fresh EntorhinalCortex and SensorEncoder per (seed, threshold), with pattern_threshold, "
    "min_delta, gain_modalities and frozen_centroid_modalities set explicitly; one agent_id; no ATL, NAc or "
    "persistence. Node ids are uuid4, so labels are the order of first appearance.",
    "Gate firing rate: the share of calls Maxim's min_delta gate bypassed, read from Maxim itself (a bypassed call "
    "leaves last_encode_margin None, #786), at the first threshold of the shipped grid (the gate runs before the "
    "scan, so it doesn't depend on the threshold).",
    "Encounters (§6): an encounter's cluster is the label at least 2 of its 3 frames share, None frames not "
    "voting; otherwise unresolved. tie_rate is the share of encounters unresolved; none_rate the share of frames "
    "that returned None.",
    "Miss (§6, A7): returns are a person's encounters 1 to K-1. Against the first resolved encounter r, a later "
    "return misses when its cluster differs; returns before r miss and r itself doesn't; with none resolved, all "
    "K-1 miss. miss_strict also counts r > 0 as a miss, a labelled diagnostic.",
    "False-match (§6): a pair of different people falsely matches when any resolved encounter of one shares a "
    "cluster with any of the other's. Twin pairs are reported apart (twin_false_match). Online merge is "
    "clusters shared, so it is transitive, unlike Stage 1's direct match.",
    "Merge (A1): merge_nontwin is the share of people outside a twin pair who share a cluster with anyone; merge "
    "counts everyone. game_bar is computed at every P; the bar is P = 20's, and P = 100 is reported against it.",
    "Order (§4): each person K times, no back-to-back repeats, drawn by choosing among the people with encounters "
    "left (weighted by how many), excluding the last; a dead end restarts the draw.",
    "A-world (§3): the person's sensors plus E environment sensors env_0.., each on (0, 1), in one call. 4 "
    "places per seed, each with a uniform value per env sensor; a place per encounter (drawn, or fixed per "
    "person); per-frame Gaussian jitter of SD 0.02, clipped to (0, 1).",
    "Inputs: 'normalized' passes values pre-normalized to [0, 1] with every range (0, 1); 'physical' passes "
    "physical values with the declared ranges. Embeddings are equal either way; only the cache differs.",
    "Floor control (§6): features are redrawn per encounter (K independent populations), so slots carry no "
    "identity. Its null deals the encounters' clusters to people at random, 100 permutations per seed, for both "
    "layers. It is checked at each threshold of the centre's protocol-selected pair (control_floor.json): median "
    "false-match and median miss each within the null's 2.5th-97.5th percentile, and median miss at least 0.5. "
    "The centre must have finished first; the run refuses to start a control otherwise.",
    "Seeds come from a SHA-256 of the cell's description and the seed number (not the cell's index, §5), so they "
    "don't depend on the cell's position. The cross contains exact copies of the centre's settings; the centre "
    "Stage 3 reads against is the cell of kind 'centre'.",
    "A5 (§5): a5:person-gained is the centre with gain on for the A-person arm. Gain with a threshold other than "
    "0.85 contradicts Maxim's recorded finding (A4 is wrong for N = 6, A5 combines it with a moved threshold), "
    "and every A-world row away from 0.85 is the same combination; both are labelled so in the results.",
    "Each cell is written to cells/<index>_<kind>.csv only when it finishes, so a run can stop and resume; "
    "timing.jsonl gets one line per cell run. --shard k/n splits the cells across parallel processes on one "
    "output directory (the centre runs alone first, since the controls read its pairs); a cell's numbers don't "
    "depend on which process or order ran it, since its seeds come from its own description.",
    "Positive control (A3), with twins 0% (a twin is a second near-identical person, a crowding effect; "
    "finding:positive-twins runs the same cell with twins 20% and is reported, not checked): at sigma_w = 0, "
    "L-online-ideal and A-person's L-shipped (frozen, min_delta 0) must miss nothing on every reported seed at "
    "the protocol and extended pairs each layer selected on the centre (owner, A3; control_positive.json, "
    "'check_at_centre_pairs'); a failure voids the run. The pairs selected on the control's own seeds are "
    "reported, not checked, since at sigma_w = 0 they are nearly self-fulfilling. Misses at other thresholds are "
    "listed as a finding: online, a person founded inside another's cluster can move when a closer prototype "
    "appears later.",
    "Grids (A4): L-shipped runs EXTENDED (§5's grid plus 0.996-0.999); L-online-ideal runs all 114. Both layers "
    "get the protocol and extended selections, so rows 3 and 4 compare like with like; the ideal also gets the "
    "fine one.",
    "A-world's centre (A6) is frozen, physical units, min_delta 0.05, gained, E = 6; its one-at-a-time sweeps move "
    "from it. The mechanism cross is unchanged.",
)


@dataclass(frozen=True)
class Cell:
    kind: str
    arm: str = "person"
    n: int = 6
    ranges: str = "tight"
    sigma_w: float = 0.1
    p: int = 20
    stress: bool = False
    twins: bool = True
    names: str = "a"
    centroid: str = "running"
    min_delta: float = 0.05
    units: str = "normalized"
    e: int = 6
    place: str = "drawn"
    identity: bool = True
    gain_on: bool | None = None  # None: the arm's shipped default (world gained, person not)

    def seed_for(self, seed: int) -> list[int]:
        return [int.from_bytes(hashlib.sha256(repr(self).encode()).digest()[:8], "big"), seed]

    @property
    def gain(self) -> bool:
        return self.arm == "world" if self.gain_on is None else self.gain_on


CENTRE = Cell("centre")
# A6 (owner, 2026-11-25): A-world's centre is the route as Maxim ships it.
WORLD_CENTRE = Cell("centre:world", "world", centroid="frozen", units="physical")
# The cell file's format has one owner, cellfile.py; Cell and the centres are held to it here.
if tuple(f.name for f in fields(Cell)) != ("kind", *cellfile.SETTINGS):
    raise SystemExit("stage2: Cell's fields and cellfile.SETTINGS differ")
if {CENTRE.arm: CENTRE.kind, WORLD_CENTRE.arm: WORLD_CENTRE.kind} != cellfile.CENTRE_KINDS:
    raise SystemExit("stage2: the centres' kinds and cellfile.CENTRE_KINDS differ")
# The mechanism cross's levels, in Stage 2's product order; Stage 3 crosses the same levels.
MECHANISMS = {
    "centroid": ("running", "frozen"), "min_delta": (0.05, 0.0), "units": ("physical", "normalized"),
    "ranges": ("tight", "loose"), "sigma_w": (0.1, 0.4),
}  # fmt: skip


def cells() -> list[Cell]:
    out = [CENTRE, replace(CENTRE, kind="control:floor", identity=False)]
    positive = replace(CENTRE, kind="control:positive", sigma_w=0.0, centroid="frozen", min_delta=0.0, twins=False)
    out.append(positive)
    out.append(WORLD_CENTRE)
    for arm, cen, md, un, rg, sw, p in itertools.product(("person", "world"), *MECHANISMS.values(), (20, 100)):
        out.append(Cell("cross", arm, ranges=rg, sigma_w=sw, p=p, centroid=cen, min_delta=md, units=un))
    for arm in ("person", "world"):
        c = CENTRE if arm == "person" else WORLD_CENTRE
        sweeps = [("n", 4), ("n", 10), ("p", 5), ("p", 500), ("stress", True), ("twins", False)]
        sweeps += [("names", nm) for nm in "bcde"]
        if arm == "world":
            sweeps += [("e", 0), ("e", 20), ("place", "fixed")]
        out += [replace(c, kind=f"oat:{f}={v}", **{f: v}) for f, v in sweeps]
    out += [Cell("shipped", "world", centroid="frozen", min_delta=0.05, units="physical", e=e) for e in (0, 6, 20)]
    out.append(replace(CENTRE, kind="a5:person-gained", gain_on=True))
    out.append(replace(positive, kind="finding:positive-twins", twins=True))  # A3: reported, not a control
    # Owner, 2026-11-26 (§10): the #1810 vendor case, one place for everyone; "fixed" is a place per person.
    out.append(replace(WORLD_CENTRE, kind="oat:place=shared", place="shared"))
    return out


def encounter_order(rng: np.random.Generator, p: int, k: int) -> list[int]:
    while True:
        left, order = np.full(p, k), []
        while left.sum():
            w = left.astype(float)
            if order:
                w[order[-1]] = 0.0
            if not w.sum():
                break
            order.append(int(rng.choice(p, p=w / w.sum())))
            left[order[-1]] -= 1
        if not left.sum():
            return order


@dataclass
class Stream:
    """One seed's frames in stream order: who, which of their encounters, and the call's sensor dict."""

    person: np.ndarray  # (F,)
    enc: np.ndarray  # (F,) the person's encounter index
    calls: list[dict[str, float]]
    ranges: dict[str, tuple[float, float]]
    twin_of: np.ndarray


def _frames(rng: np.random.Generator, cell: Cell, sensors: tuple[str, ...], ref: popmod.Reference):
    if cell.identity:
        pop = popmod.draw_population(rng, cell.p, cell.twins, ref)
        return pop.twin_of, popmod.frames(rng, pop, sensors, sigma_w=cell.sigma_w, stress=cell.stress, ref=ref)
    per = []
    for _ in range(K):
        pop = popmod.draw_population(rng, cell.p, False, ref)
        per.append(popmod.frames(rng, pop, sensors, sigma_w=cell.sigma_w, stress=False, ref=ref, k=1)[:, 0])
    return np.full(cell.p, -1), np.stack(per, axis=1)


def _environment(rng: np.random.Generator, cell: Cell, order: list[int]) -> np.ndarray:
    """(encounters, PER, E) environment values per frame, in stream order."""
    places = rng.random((PLACES, cell.e))
    fixed = rng.integers(PLACES, size=cell.p)
    if cell.place not in ("drawn", "fixed", "shared"):
        raise SystemExit(f"stage2: unknown place rule {cell.place!r}")
    if cell.place == "shared":
        where = [0] * len(order)
    else:
        where = [fixed[q] if cell.place == "fixed" else rng.integers(PLACES) for q in order]
    jitter = rng.normal(0.0, 0.02, (len(order), PER, cell.e))
    return np.clip(places[where][:, None, :] + jitter, 0.0, 1.0)


def build_stream(cell: Cell, seed: int, ref: popmod.Reference) -> Stream:
    rng = np.random.default_rng(cell.seed_for(seed))
    sensors = popmod.sensors_of(popmod.FEATURES[: cell.n])
    twin_of, fr = _frames(rng, cell, sensors, ref)
    order = encounter_order(rng, cell.p, K)
    declared = ref.tight if cell.ranges == "tight" else popmod.LOOSE
    keys = [s if cell.names == "a" else f"{s}_{cell.names}" for s in sensors]
    env = _environment(rng, cell, order) if cell.arm == "world" else None
    seen = np.zeros(cell.p, dtype=int)
    person, enc, calls = [], [], []
    lo = np.array([declared[s][0] for s in sensors])
    span = np.array([declared[s][1] for s in sensors]) - lo
    for i, q in enumerate(order):
        k = seen[q]
        seen[q] += 1
        for f in range(PER):
            x = fr[q, k, f]
            x = np.clip((x - lo) / span, 0.0, 1.0) if cell.units == "normalized" else x
            call = dict(zip(keys, map(float, x), strict=True))
            if env is not None:
                call.update({f"env_{j}": float(v) for j, v in enumerate(env[i, f])})
            person.append(q)
            enc.append(k)
            calls.append(call)
    if cell.units == "normalized":
        ranges = {k: (0.0, 1.0) for k in calls[0]}
    else:
        ranges = {k: declared[s] for k, s in zip(keys, sensors, strict=True)}
        ranges.update({f"env_{j}": (0.0, 1.0) for j in range(cell.e if env is not None else 0)})
    return Stream(np.array(person), np.array(enc), calls, ranges, twin_of)


def ideal_labels(stream: Stream, cell: Cell, thresholds: tuple[float, ...]) -> np.ndarray:
    """(T, F) labels from leader clustering with frozen first prototypes; -1 for a None embedding."""
    embed = importlib.import_module("maxim.similarity.encoder")._sensor_embed  # noqa: SLF001 - the function under test
    e = np.array(
        [embed(c, ranges=stream.ranges, dim=DIM, gain_exponent=GAIN if cell.gain else None) for c in stream.calls]
    )
    norm = np.linalg.norm(e, axis=1)
    valid = norm > 0
    u = np.where(valid[:, None], e / np.where(valid, norm, 1.0)[:, None], 0.0)
    sim = u @ u.T
    out = np.full((len(thresholds), len(e)), -1)
    for ti, t in enumerate(thresholds):
        protos: list[int] = []
        for f in np.where(valid)[0]:
            if protos:
                s = sim[f, protos]
                j = int(np.argmax(s))
                if s[j] >= t:
                    out[ti, f] = j
                    continue
            out[ti, f] = len(protos)
            protos.append(int(f))
    return out


def shipped_labels(stream: Stream, cell: Cell, t: float) -> tuple[np.ndarray, float]:
    """Labels per frame (-1 for None) and the share of calls Maxim's min_delta gate bypassed."""
    ec_mod = importlib.import_module("maxim.similarity.ec")
    enc_mod = importlib.import_module("maxim.similarity.encoder")
    modality = cell.arm
    frozen = frozenset({modality}) if cell.centroid == "frozen" else frozenset()
    ec = ec_mod.EntorhinalCortex(ec_mod.ECConfig(frozen_centroid_modalities=frozen, persistence_path=None))
    gain = frozenset({modality}) if cell.gain else frozenset()
    config = enc_mod.SensorEncoderConfig(
        pattern_threshold=t, min_delta=cell.min_delta, gain_modalities=gain, gain_exponent=GAIN
    )
    encoder = enc_mod.SensorEncoder(ec=ec, config=config)
    ids: dict[str, int] = {}
    out = np.full(len(stream.calls), -1)
    gated = 0
    for f, call in enumerate(stream.calls):
        node = encoder.encode_sensors(agent_id="observer", sensors=call, modality=modality, ranges=stream.ranges)
        # Maxim leaves no margin for a call its min_delta gate bypassed (#786); every later call scans or is gated.
        gated += f > 0 and encoder.last_encode_margin(agent_id="observer", modality=modality) is None
        if node is not None:
            out[f] = ids.setdefault(node, len(ids))
    return out, gated / max(len(stream.calls) - 1, 1)


def encounter_clusters(labels: np.ndarray, stream: Stream, p: int) -> tuple[np.ndarray, int]:
    """(p, K) cluster per encounter (-1 unresolved) and the number of unresolved encounters."""
    out = np.full((p, K), -1)
    lab = labels.reshape(-1, PER)
    who, k = stream.person[::PER], stream.enc[::PER]
    unresolved = 0
    for i in range(len(lab)):
        votes = lab[i][lab[i] >= 0]
        vals, counts = np.unique(votes, return_counts=True)
        if len(counts) and counts.max() >= 2:
            out[who[i], k[i]] = vals[np.argmax(counts)]
        else:
            unresolved += 1
    return out, unresolved


def _miss(ec: np.ndarray, *, strict: bool) -> float:
    """§6 (A7): returns before the first resolved encounter r miss, r itself doesn't; strict also counts r > 0."""
    total = 0
    for row in ec:
        resolved = np.where(row >= 0)[0]
        if not len(resolved):
            total += K - 1
            continue
        r = int(resolved[0])
        before = r if strict else max(r - 1, 0)
        total += before + int(np.sum(row[r + 1 :] != row[r]))
    return total / (len(ec) * (K - 1))


def _share(ec: np.ndarray) -> np.ndarray:
    """(p, p) whether two people share any resolved cluster, diagonal False."""
    p = len(ec)
    n_cl = int(ec.max()) + 1 if (ec >= 0).any() else 1
    member = np.zeros((p, n_cl), dtype=bool)
    for q in range(p):
        member[q, ec[q][ec[q] >= 0]] = True
    share = (member.astype(int) @ member.T.astype(int)) > 0
    np.fill_diagonal(share, False)
    return share


def _false_match(share: np.ndarray, twin_of: np.ndarray) -> tuple[float, float]:
    i, j = np.triu_indices(len(share), 1)
    twin = twin_of[i] == j
    return float(share[i, j][~twin].mean()), float(share[i, j][twin].mean()) if twin.any() else float("nan")


def rates(labels: np.ndarray, stream: Stream, p: int) -> dict[str, float]:
    ec, unresolved = encounter_clusters(labels, stream, p)
    share = _share(ec)
    fm, twin_fm = _false_match(share, stream.twin_of)
    single = stream.twin_of < 0
    per_person = np.array([len(np.unique(row[row >= 0])) for row in ec])
    return {
        "false_match": fm,
        "twin_false_match": twin_fm,
        "miss": _miss(ec, strict=False),
        "miss_strict": _miss(ec, strict=True),
        "merge": float(share.any(1).mean()),
        "merge_nontwin": float(share.any(1)[single].mean()) if single.any() else float("nan"),
        "split": float((per_person > 1).mean()),
        "clusters_per_person": float(per_person.mean()),
        "tie_rate": unresolved / (p * K),
        "none_rate": float((labels < 0).mean()),
    }


def permuted_null(labels: np.ndarray, stream: Stream, p: int, rng: np.random.Generator, n: int = 100):
    """The floor control's null (§6): false-match and miss with the encounters' clusters dealt to people at random."""
    ec, _ = encounter_clusters(labels, stream, p)
    flat = ec.ravel()
    out = []
    for _ in range(n):
        dealt = flat[rng.permutation(len(flat))].reshape(p, K)
        out.append((_false_match(_share(dealt), stream.twin_of)[0], _miss(dealt, strict=False)))
    return out


@dataclass
class SeedResult:
    ideal: dict[float, dict[str, float]]
    shipped: dict[float, dict[str, float]]
    gate: float
    seconds_ideal: float
    seconds_shipped: float
    null: dict[str, dict[float, list[tuple[float, float]]]] | None


def run_seed(cell: Cell, seed: int, ref: popmod.Reference, shipped_grid: tuple[float, ...]) -> SeedResult:
    stream = build_stream(cell, seed, ref)
    t0 = time.perf_counter()
    ideal_grid = (*GRID, *FINE)
    lab = ideal_labels(stream, cell, ideal_grid)
    ideal = {t: rates(lab[i], stream, cell.p) for i, t in enumerate(ideal_grid)}
    t1 = time.perf_counter()
    runs = {t: shipped_labels(stream, cell, t) for t in shipped_grid}
    shipped = {t: rates(labels, stream, cell.p) for t, (labels, _) in runs.items()}
    t2 = time.perf_counter()
    null = None
    if not cell.identity:
        rng = np.random.default_rng(cell.seed_for(seed + 1000))
        null = {
            "ideal": {t: permuted_null(lab[i], stream, cell.p, rng) for i, t in enumerate(GRID)},
            "shipped": {t: permuted_null(runs[t][0], stream, cell.p, rng) for t in GRID},
        }
    return SeedResult(ideal, shipped, runs[shipped_grid[0]][1], t1 - t0, t2 - t1, null)


def _median(results: list[SeedResult], layer: str, seeds: range, key: str, grid: tuple[float, ...]) -> np.ndarray:
    out = []
    for t in grid:
        vals = np.array([getattr(results[s], layer)[t][key] for s in seeds])
        out.append(float("nan") if np.isnan(vals).all() else float(np.nanmedian(vals)))
    return np.array(out)


def _verdict(med: dict[str, np.ndarray], pair: tuple[int, int]) -> dict[str, bool]:
    a, b = pair

    def both(key: str, bar: float) -> bool:
        return bool(med[key][a] <= bar and med[key][b] <= bar)

    return {
        "meets_band": both("false_match", 0.20) and both("miss", 0.20),
        "meets_well": both("false_match", 0.10) and both("miss", 0.10),
        "game_bar": both("merge_nontwin", 0.10) and both("miss", 0.20),
    }


def _selections(results: list[SeedResult], layer: str, grid: tuple[float, ...]) -> dict[str, tuple[int, int]]:
    fm = _median(results, layer, SEEDS_SELECT, "false_match", grid)
    miss = _median(results, layer, SEEDS_SELECT, "miss", grid)
    out = {"protocol": stage1._select(fm, miss, list(range(len(GRID))))[:2]}  # noqa: SLF001 - Stage 1's rule
    extended = [grid.index(t) for t in EXTENDED if t in grid]  # first occurrence: FINE repeats GRID's values
    if len(extended) > len(GRID):
        out["extended"] = stage1._select(fm, miss, extended)[:2]  # noqa: SLF001 - as above
    if len(grid) > len(EXTENDED):
        out["fine"] = stage1._select(fm, miss, list(range(len(GRID), len(grid))))[:2]  # noqa: SLF001 - as above
    if layer == "shipped":
        lo, mid, hi = (grid.index(t) for t in (0.80, 0.85, 0.90))
        worse = np.maximum(fm, miss)
        out["at_0.85"] = (lo, mid) if max(worse[lo], worse[mid]) <= max(worse[mid], worse[hi]) else (mid, hi)
    return out


def summarize(cell: Cell, results: list[SeedResult], shipped_grid: tuple[float, ...]) -> list[dict]:
    rows = []
    for layer, grid in (("ideal", (*GRID, *FINE)), ("shipped", shipped_grid)):
        med = {k: _median(results, layer, SEEDS_REPORT, k, grid) for k in RATES}
        sels = _selections(results, layer, grid)
        base = {**asdict(cell), "layer": layer, "grid": ",".join(map(str, grid)),
                "gate_rate": float(np.median([r.gate for r in results]))}  # fmt: skip
        for name, pair in sels.items():
            base[f"sel_{name}"] = f"{grid[pair[0]]}/{grid[pair[1]]}"
            base.update({f"{k}_{name}": v for k, v in _verdict(med, pair).items()})
        for i, t in enumerate(grid):
            row = {**base, "threshold": t, "selected": ",".join(n for n, pr in sels.items() if i in pr)}
            for k in RATES:
                vals = [getattr(results[s], layer)[t][k] for s in SEEDS_REPORT]
                for q, tag in ((50, "med"), (10, "p10"), (90, "p90")):
                    v = float(np.nanpercentile(vals, q)) if not np.isnan(vals).all() else float("nan")
                    row[f"{k}_{tag}"] = "" if np.isnan(v) else round(v, 4)
            rows.append(row)
    return rows


def _misses(results: list[SeedResult]) -> dict:
    return {
        f"{s}:{layer}": {str(t): rs["miss"] for t, rs in getattr(results[s], layer).items() if rs["miss"] > 0}
        for s in range(len(results))
        for layer in ("ideal", "shipped")
    }


def _positive(results: list[SeedResult], centre: dict[str, dict[str, list[float]]], shipped_grid) -> dict:
    """A3: at sigma_w = 0 each layer misses nothing, on every reported seed, at the pairs it selected on the centre
    (the void condition). The pairs selected on this cell's own seeds are reported beside it, not checked."""

    def worst(layer: str, ts: list[float]) -> float:
        return max(getattr(results[s], layer)[t]["miss"] for s in SEEDS_REPORT for t in ts)

    check = {
        f"{layer}:{name}:{'/'.join(map(str, ts))}": {"max_miss": worst(layer, ts), "passes": worst(layer, ts) == 0.0}
        for layer, sels in centre.items()
        for name, ts in sels.items()
    }
    own = {
        f"{layer}:{name}:{grid[a]}/{grid[b]}": worst(layer, [grid[a], grid[b]])
        for layer, grid in (("ideal", (*GRID, *FINE)), ("shipped", shipped_grid))
        for name, (a, b) in _selections(results, layer, grid).items()
    }
    return {"check_at_centre_pairs": check, "own_pairs_max_miss": own, "misses_at_any_threshold": _misses(results)}


def _floor(results: list[SeedResult], centre: dict[str, dict[str, list[float]]]) -> dict:
    """§6's floor check per layer at the centre's protocol pair: median false-match and median miss each inside the
    permutation null's 2.5th-97.5th percentile, and median miss at least 0.5."""
    out = {}
    for layer, sels in centre.items():
        for t in sels["protocol"]:
            got = {}
            for m, key in enumerate(("false_match", "miss")):
                med = float(np.median([getattr(results[s], layer)[t][key] for s in SEEDS_REPORT]))
                null = [np.median([results[s].null[layer][t][j][m] for s in SEEDS_REPORT]) for j in range(100)]
                lo, hi = np.percentile(null, [2.5, 97.5]).tolist()
                got[key] = {"median": med, "null_2.5": lo, "null_97.5": hi, "inside": bool(lo <= med <= hi)}
            ok = got["false_match"]["inside"] and got["miss"]["inside"] and got["miss"]["median"] >= 0.5
            out[f"{layer}:{t}"] = {**got, "passes": bool(ok)}
    return out


def _centre_pairs(cell_dir: Path) -> dict[str, dict[str, list[float]]]:
    """Each layer's protocol and extended pairs, as the centre's file records them."""
    with (cell_dir / cellfile.file_name(0, CENTRE.kind)).open() as f:
        rows = list(csv.DictReader(f))
    return {
        layer: {
            name: sorted(
                float(r["threshold"]) for r in rows if r["layer"] == layer and name in r["selected"].split(",")
            )
            for name in ("protocol", "extended")
        }
        for layer in ("ideal", "shipped")
    }


def _controls(cell: Cell, results: list[SeedResult], out: Path, shipped_grid: tuple[float, ...]) -> None:
    if cell.kind.startswith("control:"):
        centre = _centre_pairs(out / "cells")
        positive = cell.kind == "control:positive"
        body = _positive(results, centre, shipped_grid) if positive else _floor(results, centre)
        (out / f"{cell.kind.replace(':', '_')}.json").write_text(json.dumps(body, indent=1))
    if cell.kind == "finding:positive-twins":
        (out / "finding_positive_twins.json").write_text(json.dumps(_misses(results), indent=1))


def cell_settings(cell: Cell) -> dict[str, str]:
    return {k: cellfile.as_text(v) for k, v in asdict(cell).items() if k != "kind"}


def run_cell(out: Path, index: int, cell: Cell, *, grid: tuple[float, ...], seeds: int, ref: popmod.Reference) -> bool:
    """Run one cell into out/cells, or skip it if its finished file holds this cell; True if it ran."""
    path = out / "cells" / cellfile.file_name(index, cell.kind)
    if path.exists():  # resume: a cell's file is written whole, only after the cell finishes
        cellfile.check_finished(path, cell.kind, cell_settings(cell), ",".join(map(str, grid)))
        return False
    start = time.perf_counter()
    results = [run_seed(cell, s, ref, grid) for s in range(seeds)]
    timing = {
        "wall_s": round(time.perf_counter() - start, 2), "seeds": seeds, "shipped_thresholds": len(grid),
        "ideal_s": round(sum(r.seconds_ideal for r in results), 2),
        "shipped_s": round(sum(r.seconds_shipped for r in results), 2), "code": code_version(),
    }  # fmt: skip
    with (out / "timing.jsonl").open("a") as f:
        f.write(json.dumps({"index": index, **asdict(cell), **timing}) + "\n")
    if seeds == 50:
        cellfile.write_cell(path, summarize(cell, results, grid))
        _controls(cell, results, out, grid)
    print(f"cell {index} {cell.kind} {timing['wall_s']} s", flush=True)
    return True


CODE_FILES = ("cellfile.py", "population.py", "stage1.py", "stage2.py", "stage3.py")


def _hash_code() -> dict[str, str]:
    here = Path(__file__).resolve().parent
    return {name: hashlib.sha256((here / name).read_bytes()).hexdigest() for name in CODE_FILES}


# Hashed once, at import: the code a process runs, not the files on disk when a cell ends (review, determinism SF-B).
_CODE_VERSION = _hash_code()


def code_version() -> dict[str, str]:
    """The sha256 of each probe module this process imported, recorded with each cell's timing."""
    return dict(_CODE_VERSION)


def write_listing(out: Path) -> None:
    entries = [cellfile.listing_entry(i, c.kind, asdict(c)) for i, c in enumerate(cells())]
    cellfile.write_listing(out / "stage2_cells.json", entries, stage=2)


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--only", default=None, help="run only cells whose kind starts with this")
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--seeds", type=int, default=50)
    ap.add_argument("--shipped-grid", choices=("protocol", "extended", "fine"), default="extended")
    ap.add_argument("--shard", default="0/1", help="k/n: run every n-th selected cell from the k-th (parallel runs)")
    ap.add_argument("--list-only", action="store_true", help="write the plan listing and run nothing")
    args = ap.parse_args(argv)
    k, n_shards = (int(x) for x in args.shard.split("/"))
    out = Path(args.out)
    (out / "cells").mkdir(parents=True, exist_ok=True)
    ref = popmod.reference()
    grid = {"protocol": GRID, "extended": EXTENDED, "fine": (*GRID, *FINE)}[args.shipped_grid]
    todo = [(i, c) for i, c in enumerate(cells()) if args.only is None or c.kind.startswith(args.only)][: args.limit]
    todo = todo[k::n_shards]
    write_listing(out)
    if args.list_only:
        return 0
    (out / "implementation_notes.json").write_text(json.dumps(IMPLEMENTATION_NOTES, indent=1))
    centre_file = out / "cells" / cellfile.file_name(0, CENTRE.kind)
    if any(c.kind.startswith("control:") for _, c in todo) and not centre_file.exists() and (not todo or todo[0][0]):
        raise SystemExit("stage2: the controls are read at the centre's pairs; run the centre (cell 0) first")
    for n, (index, cell) in enumerate(todo):
        ran = run_cell(out, index, cell, grid=grid, seeds=args.seeds, ref=ref)
        print(f"stage2: cell {n + 1}/{len(todo)} {cell.kind} {'ran' if ran else 'done already'}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
