# Status pass, Wire integrity lens (O205)

Lens: Wire integrity. Base e48e5176. pymaxim 1.3.5 (the venv's `maxim/`). Read: IP (`inference_placement.md`) and IG
(`inference_gateway.md`) in full; `tile_and_client.md` §3.3; `sem_stimuli.md` §6.2; `npcs_and_sem.md` §4.4, §4.8,
§6.6; `boundaries.md` §5.3, §6.1, §6.2, §7.1, §8.1; `npc_inspector.md` §2; `docs/plans/checklists.md` ("The lane's
model"); the findings' text in `check_wire_integrity.md` and round 1 `wire_integrity.md`. Ran: one probe
(`<scratchpad>/wire/probe_stop.py`, `python -I`, no network) that feeds fake responses to the three transports'
parse functions at 1.3.5.

Probe output (finish or stop reason in, `stop_reason` out):

```
openai None -> 'None' | 'stop' -> 'stop' | 'tool_calls' -> 'tool_calls' | 'length' -> 'length' (empty content)
anthropic None -> 'None' | 'stop_sequence' -> 'stop_sequence' | 'max_tokens' -> 'max_tokens' (empty content)
peer None -> '' | 'stop' -> 'stop' | 'length' -> 'length'
```

So every transport passes an arbitrary provider string through, and `None` becomes `"None"` (openai, anthropic) or
`""` (peer), as IG §5 says.

## 1. Statuses

| Finding | Severity | Status | Evidence |
|---|---|---|---|
| C-S1 (IG §5 not closed over stop reasons) | SHOULD-FIX | fixed | IG §5 now has the row "content with any other stop reason (`stop_sequence`, `tool_use`, `pause_turn`, `tool_calls`, …) → `ok`". The finding's scenario (content plus `stop_sequence` falls through to a builder's choice) now has one answer: `ok`, never a placement fault. The probe shows the transports at 1.3.5 pass any string through (`openai_backend.py:596`, `anthropic_backend.py:470`, `maxim_peer_backend.py:976`), so an open-ended closing row is the right shape. Residual, older than the fold: the rows are closed but not disjoint. Empty content with a length stop matches both row 2 ("empty content with a non-`absent` stop reason that is not a refusal → `ok`") and row 3 (`truncated(length)`). The probe shows `max_tokens` with empty content is a value the anthropic parser returns. This text predates the fold, so it is noted here, not raised as a new finding. |
| C-S2 (IP §4.2 rerun read point) | SHOULD-FIX | fixed, with a new defect (NW1) | IP §4.2: "The rule is keyed to the log: a request whose thought has a terminal record (`thought_cancelled` or `thought_failed`) is never looked up, whatever the ticks." Case (a), a cancel in the landing tick: the thought has a terminal record, so no lookup and no loud miss. Case (b), floor-holding with no `reply_landed`: the same record decides, with no landing tick needed. Both scenarios no longer happen. The rule over-reaches for multi-segment thoughts, and the checklist still states the old rule (NW1). |
| N-b (validation at delivery) | NIT | fixed | IP §2.6, "Delivery under O50": `think` resumes with "`complete(text)` for `ok` whose speech validated whole; `truncated(prefix, reason=validation)` when the speech fails validation partway". npcs §6.6: "A chunk the guest-text gate refuses mid-stream ends the reply as `truncated(prefix, reason=validation)`". Producer and consumer now agree, and "Text beyond the delivered speech never reaches cognition" holds for the validation case. npcs still says "chunk" and "mid-stream", streaming-era wording, but both name the same reason. |
| N-f (guest-string list, one owner) | NIT | fixed | IG §6: "whatever passes `engine.text.player_text` (`npcs_and_sem.md` §6.6 owns that list)". The restated list is gone. boundaries §5.3's guest-text row points to npcs §6.6 too. The owner states a rule ("every guest-supplied string that can reach a prompt") with examples, and taint's first leg is keyed to the same gate, so the gate and taint cannot drift apart. |
| N-g (IG §3 `open` field sources) | NIT | fixed, with a new defect (NW2) | IG §3, `open`: "the placement's `id` (whose endpoint and credential references the gateway looks up in `endpoints.yaml`), `transport`, `egress`, `cleartext`, and `transport_timeout_s` from the `health` block". IP §2.2 defines `id`. IG §4 "Tunables" puts every value of that section in `health` and names `transport_timeout_s` in its load rule. Both sources the finding asked for are named. The row now reads as a closed field list, and it has no model (NW2). |
| N4 (round 1: `refused`, `cancelled`) | NIT | fixed | IP §2.6: "Outcome names are lane-internal; receipt kinds (`sem_stimuli.md` §6.2 for agents, `tile_and_client.md` §3.3 on the wire) are a separate vocabulary." I checked where each word lives (§4 below). No field, log record kind or message carries both vocabularies. |

## 2. New findings (contract, on text the fold changed)

**NW1. SHOULD-FIX. `inference_placement.md::§4.2` (rerun mode) and `docs/plans/checklists.md` ("The lane's model").**
A thought can span several requests. npcs §6.6: the header holds "each segment's modelled landing tick", and on
resume `think` returns "another `Pending` (the next PFC cycle, counted)". The fold's sentence skips every request of
a thought that has a terminal record, "whatever the ticks". The sentence just before it skips only those that ended
"before its landing tick". The checklist test says "a rerun that never looks up a request cancelled before landing".
- Failure scenario: an NPC's thought lands cycle 1 at tick 100. `think` resumes and asks for cycle 2. At tick 130 the
  NPC is addressed by name, and the host logs `thought_cancelled`. A `thought_failed(timeout)` on cycle 2 does the
  same. Live play read cycle 1's reply, and its unsaid remainder shaped the next context (npcs §4.3).
- Build A follows the "whatever the ticks" sentence. Its rerun never reads cycle 1, so the agent's state diverges
  from the recording with no loud miss.
- Build B follows the tick-ordered sentence and the checklist. It reads cycle 1, which is correct.
- What is missing: the rule keyed per request. For example, skip a request whose thought's terminal record is logged
  before that request's landing is resumed. The checklist should name `thought_failed` as well as cancels.

**NW2. SHOULD-FIX. `inference_gateway.md::§3` (`open`) vs `inference_placement.md::§2.2` (`model`).** The fold made
`open`'s field list explicit, and no field carries the model.
- The canonical request holds "never the model or placement" (IP §4.2).
- `endpoints.yaml` is described only as endpoint and credential references (IG §3, §8).
- Maxim needs a model per call: `openai_backend.py:413` reads `model_override`, the provider entry's `model`, or
  `LLMConfig.model`, whose default is `"mistral-7b-instruct-v0.2"` (`config.py:817`).
- Failure scenario: build A adds `model` to `endpoints.yaml`. Two files now declare the model, and they can disagree:
  provenance host-stamps the declared model from `placements.yaml` (IP §4.1) while the gateway calls another.
- Build B leaves it out, and the gateway silently calls the config default.
- What is missing: one named source for the model the gateway calls. Either `open` carries it, or one file owns it
  and the other refuses it.

## 3. Consumers of changed contracts

| Contract | Consumers read | Result |
|---|---|---|
| Delivery and `truncated` reasons (IP §2.6) | npcs §6.6 `cancelled(prefix)` / `truncated(prefix)` bullet; boundaries §6.1 `thought_failed` row; npc_inspector §2 ("closed reasons") | Agree. |
| Rerun read point (IP §4.2) | npcs §4.4 (held replies), §4.8 (pointer), §6.6 (`reply_landed`); boundaries §6.2 ("never the response cache"); checklists | npcs and boundaries agree. The checklist disagrees (NW1). |
| Classification (IG §5) | IP §2.6 Kind column; checklist deferral "per-transport stop reasons, refusal values … (wire S-4, executor E-N6, Phase 4)" | Agree. Every IG §5 output is an IP §2.6 outcome. |
| Guest-string channels | IG §6, boundaries §5.3 guest-text row, generation_harness T7 | All point to npcs §6.6. |
| `open` and `health` (IG §3, §4) | IP §2.2 file table and placement fields | Agree, except for the model (NW2). |
| Gate registry (IG §9) | boundaries §5.3 now has "**The inference gates** \| `inference_gateway.md` §9 \| … listed there" | Resolves. D12 is another lens's row. |
| `LLMRouter` wording | boundaries §7.1 ("never its router") and §8.1 ("never calling `LLMRouter`"); IG §1 ("never `LLMRouter`'s methods") | Consistent: both say the router is never called. |

## 4. O205 named open items assigned to this lens

**N4.** The tree settles it.
- The lane's outcomes (`cancelled`, `failed(refused)`) live in `engine.inference_wire`'s classification values (IG
  §1, §3 `reply`) and in provenance's host-stamped outcome (IP §4.1). Neither crosses `AgentPort` (IP §2.6), and
  neither reaches the client: `inference_status` carries only spend, down, proxy and disclosure (IG §8).
- The `thought_failed` reason `refused` is a reason value inside its own log record kind (boundaries §6.1).
- The wire receipt `intent_result` carries `applied`, `refused`, `stale` and `cancelled` in its own message and field
  (`tile_and_client.md` §3.3), under the registered contract `intent_result.outcomes`. The log has no `intent_result`
  record (boundaries §6.1 `record.kinds`).
- The agent's receipt kinds (`sem_stimuli.md` §6.2, `receipt.kinds`) contain neither word. Round 1's collision was
  with npcs §6.4's receipt kinds, which sem_stimuli §6.2 has since replaced.
- The agent's `cancelled(prefix)` Reply means the same thing as the lane's `cancelled`.
- Nothing puts both vocabularies in one field, record or message. The only remaining risk is a human reading the
  inspector, which keeps a `refusal` record kind apart from thought failures (npc_inspector §2).

**Maxim citations, for this lens's rows.** IG §5 cites `openai_backend.py:542`, `anthropic_backend.py:467` and
`maxim_peer_backend.py:958` (043eab8f). At 1.3.5 the same expressions are at `:596`, `:470` and `:976`, and they
behave as cited (probe above). The line numbers are stale. The claims hold.
