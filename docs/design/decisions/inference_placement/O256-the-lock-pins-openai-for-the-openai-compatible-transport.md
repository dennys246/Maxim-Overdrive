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
`tiktoken>=0.7.0`) in its `llm-openai` extra (`pyproject.toml` at Maxim's `v1.3.5` tag). No workflow or constraints
file under Maxim's `.github` at that tag installs `openai` (searched `openai`, `llm-openai`, `pip install`; its extras
matrix is `console` and `tts`), so as far as its CI shows, Maxim never builds this client against the real SDK.
`pyproject.toml`'s `maxim` extra gains `openai>=1.0.0`, and both lockfiles were compiled into the existing files (uv
0.9.18). The only pin added is `openai==3.74.1`, in both; no pin moved, so numpy 2.5.5 and scipy 1.18.1, the replay
golden's numerical stack, are unchanged, and `openai` brings no new transitive package. **Why not
`pymaxim[llm-openai]`:** it also pulls `tiktoken`, which no pymaxim 1.3.5 module imports. **The cost:** a floor
Maxim raises reaches no resolver here, and the drift job, which installs the newest `openai`, can't see it;
`tests/test_inference_transport.py` holds each locked SDK to pymaxim's own declared floor, so the first lock move onto
such a pymaxim goes red. Adding the SDK opens no cloud fallback: at 1.3.5 `_ensure_client` refuses a blocked
configured `base_url` before the SDK's default (`openai_backend.py:307-315`). Moving the lockfile makes the spec
generator's provenance refuse runs recorded on the old lock (`spikes/specgen1b/provenance.py`, stage 1c's
`runsets.py`, stage 1's `generate.py`) until they are rescored. The known gap
`the-locked-stack-cannot-build-the-local-model-transport` closes.
