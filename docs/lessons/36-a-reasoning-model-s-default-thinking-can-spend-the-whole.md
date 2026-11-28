---
version: 1
id: 36
slug: a-reasoning-model-s-default-thinking-can-spend-the-whole
title: 'A reasoning model''s default thinking can spend the whole reply budget: switch it off in the chat template, and prove the switch with a control'
date: '2026-11-22'
section: Working with Maxim
amended: []
---
**A generator that thinks before it answers can run out of tokens before it writes a single field.** *Evidence:* on
the owner's Mac mini, before the spec generator spike's freeze (`docs/design/reviews/specgen_spike/freeze_delta2.md`):
- **Without the switch,** llama-server (build 10621) with the model's own template, Qwen3.5 4B (Q8_0) put all 4,096
  reply tokens into reasoning (11,926 characters) and returned an empty answer, so the scorer would class every
  reply `truncated`. The JSON-schema grammar didn't prevent it: with the grammar on, the reasoning still took all
  4,096 tokens (12,136 characters). The grammar constrains the answer, and the answer never started.
- **With the switch,** `chat_template_kwargs: {enable_thinking: false}`, all 19 probe replies (12 under A2, 6 under A0
  and one same-seed repeat) had no reasoning, and every grammar-constrained reply parsed, at about 40 tokens/s (about
  5 s per spec).
- **Gemma 4 31B** also thought by default, but within the budget: 3,170 and 3,655 tokens of reasoning, four to five
  minutes a call at 12 tokens/s, before it answered. With the switch it didn't reason at all.
- **Qwen3.5 27B,** the reference model, matched S: without the switch it spent all 4,096 tokens reasoning (11,093
  and 11,601 characters) for about 520 s per call and answered nothing; with it, all 19 replies parsed at about
  8 tokens/s.

A silent "no thinking" proves nothing until the same call without the switch shows thinking.

*Consequence:* any game call to a local model (imagination, an NPC's voice) pins the template's thinking switch in
its frozen settings, and verifies it once per model and engine build with a control call. A default flip costs the
whole reply budget: the reference model took about 8.6 minutes a call, against lesson 30's
latency bound of seconds. The spike records the switch in `spikes/specgen/arms.yaml` and its engine build there too.

**Maxim has the same gap (run on pymaxim 1.3.4, 2026-11-22).** Pointed at the same llama-server serving S, Maxim's
`_OpenAIBackend` returned empty content after 12.5 s: 512 of 512 tokens, stop reason `length`. Nothing in the backend
can switch a template's thinking off, so a reasoning model behind a Maxim lane answers nothing (OD-I12, a question to
its deferred self-hosted-servers plan). The first attempt found a second defect: without `allow_local_endpoints`, the
backend blocks the loopback URL, and because its refusal checks the provider's name rather than its type, a provider
keyed `local` of type `openai` falls back to the OpenAI client's default endpoint. The test prompt went to
api.openai.com (refused 401). A blocked local endpoint can fail open to the cloud (OD-I11). For a local-first game (O58),
any gateway built on Maxim's backends must refuse there, not fall back. Running Maxim found both; reading its plans
found neither.
