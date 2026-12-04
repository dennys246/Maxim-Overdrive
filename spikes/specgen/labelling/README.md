# Stage 1's labelling set (plan §5, M6; E11)

- `sheet.jsonl`: the blind sheet `score.py --labelling-dir` wrote, one row per labelling item that passes M1 (218).
- `key/key.jsonl`: its key (model, arm, prompt, seed and set per row id), kept from the owner until the labels were in.
- `labels.jsonl`: the owner's labels, "yes", "partly" or "no" with an optional note, finished on 2026-11-29.
- `label.html`: the page the owner labelled on. It draws each item's authored primitives in 3D, colour by
  `color_rgb`, with M8's "closest fit" question on its 12 items, and saves labels in the browser for export.
- `tools/`: how the page was built and checked, as run (outside the gate's lint, like the rest of the spike).
  - `export.py` writes `items.json` (shapes, materials and colours only; nothing from the key).
  - `build3d.py` writes the page from `items.json` and `three.min.js`.
  - `reference.py` and `compare.py` hold the page's per-part pixel counts (`gpu_counts2.json`, read from the page)
    to a CPU ray cast in which the later part wins a tie, as `imagination.py` gives it the cells; `detect.py`
    counted the painter-order faults in the SVG renders. One edit since the run: `compare.py` imports `reference` and
    `build3d` instead of running them with `runpy`, which the input allowlist bans (boundaries §5.2); its output is
    unchanged (2026-11-29).

**Why a page, not the sheet's SVGs.** `labelling.py::svg` paints the isometric view's parts in centroid order, so 135 of
218 renders showed pixels of the wrong part (found by the owner, 2026-11-28). The SVGs are left out of the tree, and
stage 1b retires the renderer (O100). The
page was checked on all 218 against the CPU ray cast: the worst per-part miss is 0.21%, and the 52 parts lying wholly
inside a later part draw 0 pixels. The labels given on the SVGs before the fault was found, fewer than 10, were
discarded, and all 218 were labelled on the page. The owner ruled to finish all 218 on it under the frozen rubric (no
regeneration, §7), and to redesign the labelling instrument as a new pre-registered round (2026-11-28).

Rebuild, from `spikes/specgen/` in a venv from `constraints/py3.12.txt` (`<tmp>` is any empty directory):

```
python labelling/tools/export.py runs labelling <tmp>/items.json
cp labelling/tools/build3d.py labelling/tools/three.min.js <tmp>/ && (cd <tmp> && python build3d.py label.html)
```

`<tmp>/label.html` then equals the committed page byte for byte (sha256 in
`../../../docs/design/research/specgen_spike/stage1/method.md`). The pixel check runs in the same directory with
`reference.py`, `compare.py` and `gpu_counts2.json` copied beside `items.json` and `build3d.py`: `python compare.py`.
`gpu_counts2.json` was read from the page in a headless browser by a script that wasn't kept, so the check reruns
against that recorded capture; no command here regenerates it.

## Third-party code

| File | What | Source | Licence |
|---|---|---|---|
| `tools/three.min.js`, inlined in `label.html` | three.js r128 | `https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js`, byte-identical (sha256 `9274bbce…2c1ce2`) | MIT, Copyright 2010-2021 three.js authors: the licence text is `tools/three.LICENSE` (from the r128 tag) |
