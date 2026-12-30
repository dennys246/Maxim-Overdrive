"""Step P's retry chains, read offline (owner, 2026-12-29, "do the preserve and analysis"): what each pipeline's
model did with the checker's feedback, attempt by attempt, so the next pack is written from evidence, not guesses.

Every attempt of every sample is checked again as the scorer checks one (``rescore.scored_object``: stage 1b's
``check_attempt`` under the setting its run's header names), never parsed by hand. It reports, per pipeline:

- **How attempts ended:** each class and step 1-4 fault, and each step-5 rule fault, counted.
- **Repair:** after an attempt with a fault, did the next attempt clear that fault's code? Counted per code, so a
  fault the feedback never clears shows as such.
- **Shrinking:** a chain's first checked object against its last, in primitives and in height: does fixing a fault
  by retry make the object smaller and simpler (pack 5's f44 cabinet at seed 1 ended 22 cm tall with one drawer)?
- **Per prompt:** each prompt's shown object (the scored attempt's), median over its seeds, so a prompt whose
  objects come out small shows.

It decides nothing and makes no model call. Panel runs of pipelines without T2 or T3 only: a round's revision or a
list call is another loop, which this reader doesn't model. Run from ``spikes/``:

    python -m specgen1c.chains <panel run files>
"""

from __future__ import annotations

import argparse
import itertools
import statistics
import sys
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from specgen1b.check import Checked
from specgen1b.strict import FileRefused

from specgen1c import alone, records, rescore


@dataclass(frozen=True)
class Attempt:
    klass: str
    codes: tuple[str, ...]  # its step 1-4 fault's code, then its rule faults' codes, in order
    shape: tuple[int, float] | None  # its checked object's primitives and height (m), when it has one
    m1_pass: bool


@dataclass
class Tally:
    samples: int = 0
    made: int = 0  # samples whose scored attempt passes M1: the objects the panel shows
    endings: Counter[str] = field(default_factory=Counter)
    faults: Counter[str] = field(default_factory=Counter)
    seen_before_retry: Counter[str] = field(default_factory=Counter)
    cleared: Counter[str] = field(default_factory=Counter)
    shrink: list[tuple[int, int, float, float]] = field(default_factory=list)  # first and last primitives, heights
    by_prompt: dict[str, list[tuple[int, float]]] = field(default_factory=lambda: defaultdict(list))


def height(spec: Mapping[str, Any]) -> float:
    """The object's height: its highest top less its lowest bottom, over boxes and cylinders alike."""
    lows, highs = [], []
    for p in spec["primitives"]:
        lo, hi = (p["min_m"][2], p["max_m"][2]) if p["kind"] == "box" else (p["z_m"][0], p["z_m"][1])
        lows.append(lo)
        highs.append(hi)
    return float(max(highs) - min(lows))


def attempt(c: Checked) -> Attempt:
    codes = ((c.fault.code,) if c.fault else ()) + tuple(f.code for f in c.rule_faults)
    spec = c.spec
    if spec is None or not spec["primitives"]:
        return Attempt(c.klass, codes, None, c.m1_pass)
    return Attempt(c.klass, codes, (len(spec["primitives"]), height(spec)), c.m1_pass)


def chain(head: Mapping[str, Any], rec: Mapping[str, Any], name: str) -> list[Attempt]:
    """A sample's attempts, each checked again as its loop checked it."""
    r = rescore.replay_for(head, name)
    if not isinstance(r.setting, alone.Setting):
        raise FileRefused(f"{name}: chains reads pipelines without T2 or T3; this one has a list or round loop")
    out = []
    for n in range(len(rec["calls"])):
        checked = rescore.scored_object(r, rec["calls"], n, {}, rec["key"]["seed"])  # each, as the scorer checks one
        assert checked is not None  # an index always gives a check
        out.append(attempt(checked))
    return out


def add(t: Tally, prompt_id: str, attempts: Sequence[Attempt], scored: int | None) -> None:
    """One sample's chain counted; ``scored`` is the attempt the scorer took as its object (the panel shows it)."""
    t.samples += 1
    shown = None if scored is None else attempts[scored]
    t.made += shown is not None and shown.m1_pass
    for a in attempts:
        t.endings[a.klass] += 1
        t.faults.update(a.codes)
    for a, b in itertools.pairwise(attempts):
        for code in set(a.codes):
            t.seen_before_retry[code] += 1
            t.cleared[code] += code not in b.codes
    shapes = [a.shape for a in attempts if a.shape is not None]
    if len(shapes) >= 2:
        (p0, h0), (p1, h1) = shapes[0], shapes[-1]
        t.shrink.append((p0, p1, h0, h1))
    if shown is not None and shown.m1_pass and shown.shape is not None:
        t.by_prompt[prompt_id].append(shown.shape)


def tally(path: Path) -> tuple[str, Tally]:
    head, samples = records.read_run(path)
    if head["step"] != "panel":
        raise FileRefused(f"{path.name} isn't a panel run; chains reads step P's panel runs")
    t = Tally()
    for rec in samples:
        add(t, rec["key"]["prompt_id"], chain(head, rec, path.name), rec["scored"])
    return head["provenance"]["pipeline_name"], t


def _shrink_lines(t: Tally) -> list[str]:
    if not t.shrink:
        return ["- shrinking: no chain has two checked objects"]
    fewer = sum(b < a for a, b, _, _ in t.shrink)
    lower = sum(h2 < h1 - 1e-9 for _, _, h1, h2 in t.shrink)
    prim = statistics.median(b / a for a, b, _, _ in t.shrink)
    tall = statistics.median(h2 / h1 for _, _, h1, h2 in t.shrink if h1 > 0)
    return [
        f"- shrinking, over {len(t.shrink)} chains with two or more checked objects: {fewer} end with fewer"
        f" primitives, {lower} lower; median last/first: primitives {prim:.2f}, height {tall:.2f}"
    ]


def report(name: str, t: Tally) -> list[str]:
    lines = [f"## {name}", f"- samples {t.samples}, objects (the scored attempt passes M1): {t.made}"]
    lines.append("- attempts ended: " + ", ".join(f"{k} {v}" for k, v in sorted(t.endings.items())))
    lines.append("- faults: " + ", ".join(f"{k} {v}" for k, v in t.faults.most_common()))
    lines.append(
        "- cleared on the next attempt: "
        + ", ".join(f"{k} {t.cleared[k]}/{n}" for k, n in sorted(t.seen_before_retry.items()))
    )
    lines += _shrink_lines(t)
    lines.append("- per prompt, the objects shown, median primitives and height (m):")
    for pid in sorted(t.by_prompt):
        got = t.by_prompt[pid]
        prims = statistics.median(p for p, _ in got)
        h = statistics.median(h for _, h in got)
        lines.append(f"  - {pid}: {len(got)} objects, {prims:g} primitives, {h:.2f} m")
    return lines


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="step P's retry chains, per pipeline")
    ap.add_argument("runs", nargs="+", help="panel run files")
    args = ap.parse_args(sys.argv[1:] if argv is None else argv)
    out: list[str] = []
    try:
        for p in map(Path, args.runs):
            if not p.is_file():
                raise FileRefused(f"{p} isn't a run file")
            out += report(*tally(p))
    except FileRefused as exc:
        print(f"chains: refused: {exc}", file=sys.stderr)
        return 2
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
