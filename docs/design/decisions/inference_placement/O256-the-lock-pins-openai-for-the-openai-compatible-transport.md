---
version: 1
id: O256
slug: the-lock-pins-openai-for-the-openai-compatible-transport
title: "The lock pins `openai` 3.74.1 for the `openai_compatible` transport, named in the `maxim` extra (author, 2026-12-21)."
date: '2026-12-21'
who: author
owner_section:
- log: inference_placement
  path: docs/design/inference_placement.md
  cell: "§2.2"
---
**The lock pins `openai` 3.74.1 for the `openai_compatible` transport, named in the `maxim` extra (author,
2026-12-21).** The step O229 (3) made, in `phase1/openai-lock`. pymaxim 1.3.5 declares `openai>=1.0.0` (with
`tiktoken>=0.7.0`) in its `llm-openai` extra (`pyproject.toml` at Maxim's `v1.3.5` tag); its CI installs `openai`
unpinned (`.github/constraints/` pins neither). `pyproject.toml`'s `maxim` extra gains `openai>=1.0.0`, Maxim's
floor, and both lockfiles were compiled into the existing files (`uv pip compile … -o constraints/py<v>.txt`, uv
0.9.18). The only pin added is `openai==3.74.1`, in both; no pin moved, so numpy 2.5.5 and scipy 1.18.1, the replay
golden's numerical stack, are unchanged, and `openai` needs no new transitive package (anyio, httpx2, jiter,
pydantic, sniffio and typing-extensions were already locked). **Why not `pymaxim[llm-openai]`:** it also pulls
`tiktoken`, which no module of pymaxim 1.3.5 imports (`git grep tiktoken v1.3.5 -- src` finds only the extras map in
`utils/optional_deps.py`). The cost: Overdrive's floor no longer follows Maxim's if Maxim raises it; the drift job
shows that as a failed build of the transport. The known gap `the-locked-stack-cannot-build-the-local-model-transport`
closes: `tests/test_inference_transport.py` builds the client, and fails with `OptionalDependencyError` once `openai`
is uninstalled.
