---
version: 1
id: 89
slug: a-backend-s-missing-sdk-shows-only-when-its-client-is-built
title: A Maxim backend's missing SDK shows only when its client is built, so an embedder's lock must be tested by building one
date: '2026-12-21'
section: Working with Maxim
amended: []
---
**A Maxim backend whose SDK is missing imports cleanly and fails only when its client is first built, so an
embedder proves its lock holds a transport by building the client, not by importing the backend.** *Evidence:* on
pymaxim 1.3.5 with `openai` uninstalled, `maxim.models.language.openai_backend` imports and `_OpenAIBackend(...)`
constructs; the first `_ensure_client()` raises `OptionalDependencyError` (`utils/optional_deps.py:180`, "required
dependency 'openai' is not installed"). Overdrive's lock had held no `openai` since the inference designs chose
`openai_compatible` for every local model, and no gate noticed: O205's status pass found it by running the backend
(O229 (3)). *Consequence:* `tests/test_inference_transport.py` builds the client through the router against a closed loopback
port, and the lock carries each transport's SDK itself (O256, O257). Maxim's own CI installs no `openai` at v1.3.5
(O256), so this test may be the only place its `openai_compatible` client is built against the real SDK.
