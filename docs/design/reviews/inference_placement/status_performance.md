# Status pass, Performance lens (O205)

Performance lens. Base e48e5176, pymaxim 1.3.5 (anthropic 2.16.0; the `openai` SDK isn't in the lock). Read:
IP §2.2, §2.5, §6.3; IG §3, §4; `docs/plans/checklists.md` (the lane's model); `docs/standards_backlog/B5-performance-budgets.md`;
`docs/roadmap.md` OD-A14; `docs/known_gaps/npc-inference.md`; lesson 30; `research/llm_spike.md`; and in the venv,
`maxim/utils/http.py`, `maxim/models/language/{openai,anthropic,maxim_peer}_backend.py` and `anthropic/_base_client.py`.
Ran: one probe, `<scratchpad>/performance/probe_sdk_retries.py`. It builds the Anthropic client the way
`_AnthropicBackend._ensure_client` does (`Anthropic(api_key=..., timeout=T)`, no `max_retries`), with `base_url` on a
local socket that accepts and never answers, and T = 0.5 s. No network request.

Probe output:

```
client.max_retries = 2
raised APITimeoutError
connections = 3, elapsed = 2.86 s, timeout per attempt = 0.5 s
attempt starts (s): [0.02, 1.0, 2.35]
```

## Statuses

| Finding | Severity | Status | Evidence |
|---|---|---|---|
| D-6 transport timeout vs `call_ceiling_s` | NIT (contract) | **open** (part) | The field and a load-checked relation now exist. IG §3 `open` carries "`transport_timeout_s` from the `health` block". IG §4 "Tunables": "with its range checked at load. The rules: … (1 + the retries the transport can't switch off) × `transport_timeout_s` at or below `call_ceiling_s`." The "too long" half still fails when run against 1.3.5, as N-P1 shows: the relation leaves out the backoff between attempts, and the retry count is stated for no transport. D-6's "too short" half (the timeout against the decode time of `response_reserve`) is in no rule: a grep of IG and IP for `response_reserve` finds only the spend rows (IG §8). |
| S-3 (round 1, open part) declared `max_in_flight` vs the server's real parallelism | SHOULD-FIX | **deferred** | `docs/plans/checklists.md`, "The lane's model", under "**Deferred from the delta round (mechanism; trigger: writing that test in this step, unless Phase 4 is named)**": "a probe of each server's real parallelism against its declared `max_in_flight` (performance S-3, Phase 4)." Named home, reason (mechanism) and trigger (Phase 4). The contract half was fixed earlier: IP §2.2 `context_per_slot`, `server` and the group-owned `max_in_flight`. B5 has no real-concurrency row. Its "slot wait" row (Phase 4) is the meter that reads zero in S-3's own failure scenario, so the checklist probe is the only home. That is enough for a deferral. |
| S-5 (round 1, open part) prompt layout | SHOULD-FIX | **deferred** | `docs/roadmap.md` OD-A14 (Tier A, Phase 3): "asking B1 to render stable text in `system` and volatile text in `user` so prompt caches hit (Maxim's `docs/lessons/sim-n-ctx-config-drift.md`)". Home: OD-A14. Reason: the render is Maxim's. Trigger: OD-A14 is in the subset Phase 4's first NPC waits on (roadmap, "Tier A": "OD-A14 to OD-A18"). The upstream drafts don't carry it: a grep of `docs/maxim_upstream/` for "volatile" or "stable text" finds nothing. The roadmap row is the record. |
| D-8 (performance side) O50 gap's numbers | NIT | **fixed** (numbers); reply-length half **open** | IP §6.3: "the spike measured a median of 1.29 s on a quiet M2 (`research/llm_spike.md`)" and "the vertical slice measured 0.23 s warm on a quiet Mac mini, and 8 s warm (48 s cold) … 125–142 (`lessons_maxim_in_games.md` 30 …)". Lesson 30 is in the tree and holds 0.23 s, 8 s, 48 s and 125–142. The gap is listed in `docs/known_gaps/npc-inference.md`. D-8's second half is not folded: §6.3 never says the 1.29 s is a short-reply figure (the spike's "1 in flight" row, 23.8 tok/s), and nothing marks the non-streamed `openai_compatible` figure *to measure*. Minor: §6.3 calls the spike's machine "quiet", but the spike measured it at load 6.7 and says "near the quiet baseline". The Executor reader owns D-8's status. |
| D-5 collateral cost per kill | SHOULD-FIX (mechanism) | **deferred** (confirmed) | B5: "at `phase1/agents`, … collateral attempts per kill …". Checklist, same deferred list: "collateral cost per kill and a ceiling rule from the reply tail (performance D-5)", trigger "writing that test in this step" (`phase1/agents`). |

## New finding (contract, on text the fold added)

**N-P1. SHOULD-FIX, contract. `inference_gateway.md::§4` ("Tunables", the transport-timeout rule): the relation
leaves out the backoff between retries, and no transport's count of retries it can't switch off is written. So the
load check can pass a configuration where the host's kill always comes first.**

What 1.3.5 does, read and run:
- **Anthropic.** Maxim's own loop can be switched off (`max_retries` and `capacity_max_retries`, from the provider
  config, `anthropic_backend.py:175-188`). The SDK's can't: `Anthropic(api_key=api_key, timeout=self._get_timeout())`
  (`:240`) passes no `max_retries`, so the SDK default applies (`anthropic/_constants.py:11`, `DEFAULT_MAX_RETRIES = 2`).
  The SDK retries timeouts and connection errors (`_should_retry_exception`). It sleeps
  `min(0.5 × 2^n, 8.0)` s, with jitter, between tries (`_constants.py:14-15`; `_base_client.py:935`). The probe shows
  three attempts and 2.86 s at T = 0.5 s: 1.5 s of timeouts plus 1.36 s of backoff.
- **`openai_compatible`.** `max_retries` can be switched off (`openai_backend.py:286-289`, default 2). The 4
  "gateway retries" on 502, 503 and 504 are hard-coded (`max_gateway_retries = 4`, `:442`), with backoffs of 5, 10,
  15 and 20 s (`:513`), 50 s of fixed sleep. Every one of those calls also runs the `openai` SDK's own retries: the
  client is built with no `max_retries` (`:320-356`). The `openai` package isn't in the lock, so its default count
  can't be read at 1.3.5 (the probe couldn't run it). The retries nest. If each SDK call times out twice and then
  gets a 503, one call spends about 10 × T plus 50 s of sleep.
- **`maxim_peer`.** No transport retry: `utils/http.py::request` and `post` hold no retry loop.
- **Per attempt, not per call.** The timeout is per socket operation, not per attempt (`TimeoutPolicy`: "`read_s`
  bounds each socket read and each write … not the whole body"). Under `stream=False` one read usually covers the
  whole generation, so per attempt holds in practice, but only for a server that doesn't drip.

**Failure scenario.** An Anthropic placement has `transport_timeout_s` = 20 and `call_ceiling_s` = 60. The load check
passes: (1 + 2) × 20 = 60. A provider stall makes all three tries time out at 20 s each. The SDK's two backoffs
(about 0.4 to 1.5 s together) push the transport's own `APITimeoutError` past 60 s. So the host kill fires first, every
time. The slow call ends `call_timeout`, but under O53 the kill also ends every other attempt on that gateway as
`failed(unreachable)` collateral (IP §2.5). That is the outcome D-6 asked the rule to prevent. "The retries the
transport can't switch off" is 2 for Anthropic, 0 for the peer, and for `openai_compatible` it depends on the error
class (SDK retries times 4 gateway retries, with sleeps). The rule names none of these numbers, so a loader can't check it
as written.

What would close it, by kind (not a fix): a per-transport statement of the attempt count and the sleeps between
attempts, written as contract, with the relation summing timeouts and sleeps. Or a transport precondition that the
gateway can set each count to zero, with OD-I9 (which already asks for configurable SDK and gateway retry budgets) as
the dependency.

## Notes for the O205 named open item "Maxim citations re-read at the locked pymaxim"

These are outside my findings, read and not run. I give them so the owner of that item can check them.
- **F4** cites `_OpenAIBackend`'s 4 gateway retries at `:391`. At 1.3.5 they are at `openai_backend.py:442`. The
  substance holds.
- **F5** ("no transport frees a slot early on cancel") looks stale at 1.3.5. `utils/http.py` (#1902, "Abandoned calls")
  makes a read under a bound cancel event wait in 0.25 s slices and raise `_CancelledRead` once the event is set.
  That applies to "every endpoint client and every address-checked client", so `maxim_peer`, and `openai_compatible`
  with a `base_url`. The backends' retry loops also stop on `is_cancelled()` (`openai_backend.py:456`). The Anthropic
  client is built without an `http_client`, so it looks unwrapped. If F5 is stale, IP §2.5's "Cancel … the slot is
  held until the `reply` or a kill" undercounts what a gateway could free. A reader should run it before anyone relies
  on it.
- `DEFAULT_POOL_PER_ENDPOINT = 10` is at `utils/http.py:68` at 1.3.5 (IP §2.2 cites `:67`). The value holds.
- The `openai` SDK isn't in `constraints/py3.12.txt`. So `openai_compatible`, the transport for every local model
  (IP §2.2, "Local models are loopback servers … reached through `openai_compatible`"), can't be built in the locked
  environment as it stands. That is a lock question for `phase1/agents`, not a design status.
