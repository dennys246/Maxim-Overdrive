# Stage 1c step 2: the exit test, run on the mini (2026-12-12)

Plan step 2's exit test is the replay check and S-3 (O165c). Both ran on the mini at `engine-1`: llama-server
build 10621 (c1d0e7a00), `--jinja -ngl 999 -c 16384 --parallel 1`, bound to 127.0.0.1 rather than the tailnet
address `engine.yaml` records (the host changes where it listens, not what it generates). The model is
`Qwen3.5-4B-Q8_0.gguf`. Its SHA-256, measured on the mini before each run, is
`10cc391b403021dd11c614679d2fd92f611c3681d29e29651b717316965d61e1`, the run header's.

## The replay check: identical

Code: `9d862bf` (gate `prepush: PASS 9d862bf7e63b`), from the gate's worktree on the mini and its `.venv`. The server
was started fresh for the run, and the replay was the first thing it served.

```
python -m specgen1c.replay --endpoint http://127.0.0.1:<port> --weights-sha256 <measured> \
  --run specgen1b/runs/k04/p04-tuning-k04-S-B3.jsonl
replay: 20 samples of p04-tuning-k04-S-B3.jsonl at engine-1 (b10621-c1d0e7a00): identical
exit 0
```

That covers 20 samples, 74 calls, from 22:41:08Z to 22:53:42Z. Every attempt matched on the reply, finish, overflow,
reasoning length and token counts, and on the seed, verdict, faults and feedback stage 1b's loop made of them. Stage
1c's client sends what stage 1b sent and gets back what it got, so the bar for T1 to T3 is set.

## S-3: cells merge, so they are spaced

The question (prompt review round 1, S-3): do a grid row's cell characters merge into tokens that hide cells? The
probe below tokenizes rows with the served model's own tokenizer (`/tokenize`, with pieces). Each row is a label and
its cells, as `grids.grid` writes them. It counts the rows in which any token covers two or more cells: every pair of
the 17 cell characters, runs of each (2 to 30), and 300 seeded random rows.

| Form | Pairs (289) | Runs (102) | Random (300) | Distinct merged pieces |
|---|---|---|---|---|
| Unspaced (`0011..a`) | 37 | 42 | 237 | 80 |
| One space between cells (`0 0 1 1 . . a`) | 0 | 0 | 0 | 0 |

Unspaced, digits stay one per token. Dots merge up to 24 cells in one token (`........................`), and so do
`a` to `f` and dot-letter pairs (`ab`, `bbbb`, `.ef`, `ade`). A model counting a width would have to split them.
Spaced, every cell is its own token. `grids.grid` now puts one space between cells, and the legend says so. The view
tests hold each cell to one character with one space between (red with the spaces removed: 5).

The probe, as run (the spaced run builds `text` with `" ".join(cells)` and counts non-space characters as cells):

```python
"""S-3 (plan step 2): do a grid row's cell characters merge into tokens that hide cells? Tokenizes rows with the
served model's own tokenizer (llama-server /tokenize, with pieces) and counts tokens spanning more than one cell."""
import json, random, sys, urllib.request
from collections import Counter

URL = sys.argv[1].rstrip("/")
SYMBOLS, EMPTY = "0123456789abcdef", "."
CELLS = SYMBOLS + EMPTY

def tokenize(text):
    req = urllib.request.Request(URL + "/tokenize", json.dumps({"content": text, "with_pieces": True}).encode(),
                                 {"Content-Type": "application/json"})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(req, timeout=60) as r:
        return [t["piece"] for t in json.loads(r.read())["tokens"]]

def rows():
    for a in CELLS:
        for b in CELLS:
            yield "pair", a + b
    for c in CELLS:
        for n in (2, 3, 4, 8, 16, 30):
            yield "run", c * n
    rng = random.Random(0)
    for _ in range(300):
        n = rng.randint(1, 30)
        yield "random", "".join(rng.choice(rng.choice([EMPTY * 4, SYMBOLS[:4], CELLS])) for _ in range(n))

merged, total, examples = Counter(), Counter(), {}
for kind, cells in rows():
    text = " 20 " + cells  # a row as grids.grid writes it: label, space, cells
    pieces = tokenize(text)
    if "".join(p if isinstance(p, str) else "" for p in pieces) != text:
        print("pieces don't rebuild the text:", repr(text), pieces); sys.exit(2)
    pos, start = 0, len(" 20 ")
    total[kind] += 1
    hit = False
    for p in pieces:
        lo, hi = pos, pos + len(p)
        pos = hi
        inside = max(0, min(hi, len(text)) - max(lo, start))
        if inside > 1:
            hit = True
            examples.setdefault(p.strip(" ") or p, (kind, text))
    merged[kind] += hit
print(json.dumps({"rows": dict(total), "rows_with_a_token_over_2_or_more_cells": dict(merged)}))
for piece, (kind, text) in sorted(examples.items())[:40]:
    print(f"{piece!r:>14} in {kind}: {text!r}")
print("distinct merged pieces:", len(examples))
```
