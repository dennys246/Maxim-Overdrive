---
version: 1
id: B63
slug: the-spikes-python-sits-outside-mypy
title: The spikes' Python sits outside mypy (slice 2's build review, 2026-12-14)
date: '2026-12-14'
rule: Lint, format and type-check clean
lands_with: 'the first spike code that moves into src/ (each spike is deleted or rebuilt through its step), or a spike that outlives its verdict'
status: open
---
`[tool.mypy] files` is `src`, `tests` and `scripts`, so the gate type-checks neither `spikes/slice` nor `spikes/slice2` (slice 2's build review, round 1, Wire integrity's note on the commit messages). Run strict on `spikes/slice2/slice2_server` on 2026-12-14 it reports 31 errors in 8 files, most inherited from slice 1's copy. Slice 2's commits dc9f7a4 and 8a34f1c said "mypy clean": that was the gate's mypy, which never reads the spike. Ruff does lint the spikes. The check: mypy's `files` takes `spikes/*/` once a spike's code is meant to last, with its errors fixed in the same branch.
