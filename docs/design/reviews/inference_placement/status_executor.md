# Status pass (O205): Executor

Lens: Executor. Base e48e5176. pymaxim 1.3.5 (installed in `<worktree>/.venv`, byte-identical to Maxim tag `v1.3.5`
for the files checked). Read: IP, IG, O205, O206, the `inference_placement` decision log and its 15 records, lesson 30,
`research/llm_spike.md`, `known_gaps/npc-inference.md`, B36, the round reports. Ran: a read-only `git show` of
Maxim `043eab8f` and `v1.3.5` in Maxim's own clone (no fetch), and `<scratchpad>/executor/probe.py` under
`env -i HOME=<scratchpad> NO_PROXY=* no_proxy=*`, `python -I`, every endpoint `http://127.0.0.1:9`.

## 1. Findings

| Finding | Severity | Status | Evidence |
|---|---|---|---|
| D-8a: the O50 gap's numbers are not in this tree | NIT (contract) | fixed | IP §6.3: "the spike measured a median of 1.29 s …"; "the vertical slice measured 0.23 s warm on a quiet Mac mini, and 8 s warm (48 s cold) with other processes loading the machine to 125–142 (`lessons_maxim_in_games.md` 30 …)". Lesson 30 is on this tree (`docs/lessons/30-…`) and states 0.23 s warm (p95 0.27 s), 1.37 s cold, 8 s warm, 48 s cold, load 125–142. `llm_spike.md` row "1 in flight": full reply median 1.29 s. Each number matches its source. The scenario (a pointer to a gap with no numbers) no longer happens. |
| D-8b: "one reply length" (delta_performance D-8, second half) | NIT (contract) | open | §6.3 still gives 1.29 s with no "at a 60-token cap", and calls the M2 "quiet". Its source says "The run was not on a quiet machine"; that cell was "near the quiet baseline" at load 6.7. The non-streamed path is marked to measure in IP §2.2 ("this path is measured at §8"), so only the cap and the word "quiet" remain. |
| N-i: dangling citations until merge | NIT | fixed | B36 resolves: `docs/standards_backlog/B36-one-owner-per-contract.md` (IP and IG "What it owns … B36"). The latency lesson resolves and is the right one: IP §6.3 cites lesson 30, whose title is "A local model's latency is the machine's, not the model's" (`lessons_maxim_in_games.md:46`, `:790`). IP §10's "lessons 29" is lesson 29, the placement lesson, also right. The old collision (the slice's lesson numbered 29) is gone. Merge order is moot: both branches merged. |

No new findings on text the folds changed.

## 2. O205 named open items

### (a) Maxim citations re-read at 1.3.5

IP's §1.3 header and IG's "Sources" pin every line to `043eab8f` ("with line numbers at that revision"). At that
revision the citations held (spot-checked below). At 1.3.5, every code citation but two (`backend_protocol.py:72-84`, `function_router.py:57-58`) sits at another line. "Holds" means
the content is the same and the claim is still true; the line given is 1.3.5's.

| Citation (043eab8f) | At 1.3.5 |
|---|---|
| `runtime/worker_pool.py:72` (`Origin`: LOCAL/CLOUD/PEER) | moved, `:77`; holds |
| `mesh/__init__.py` (networked modules deleted 2026-04-12) | holds |
| `router.py:285-316` (`last_used_*`) | moved, `:361-396`; holds |
| `router.py:77` (env var read) | moved, `:80`; holds |
| `router.py:201` (`CostTracker`) | moved, `:248`; holds |
| `router.py:192` (llama.cpp not thread-safe) | moved, `:238`; holds |
| `anthropic_backend.py:473-480` (F1, collect into one `LLMResponse`) | moved, `:476-483`; holds |
| `openai_backend.py:547-559` (F1) | moved, `:601-613`; holds |
| `maxim_peer_backend.py:987` (F1) | moved, `:1005`; holds |
| `anthropic_backend.py:377`, `:384-409` (F2 empty content) | moved, `:380`, `:387-412`; holds (missing key or client returns empty at `:337`; IP's `:377` was already the shutdown return, not the missing-key one) |
| `openai_backend.py:358-360`, `:505` (F2) | moved, `:409-411`, `:559`; holds |
| `:230` (missing SDK raises) | moved, `anthropic_backend.py:233`, `openai_backend.py:299`; holds |
| `openai_backend.py:547-627`, `:442` (F3 stream raises into retry) | moved, `:601-681`, `:497`; holds |
| `utils/http.py::TimeoutPolicy` (F4 per read) | holds (`:160`, "not the whole body") |
| `openai_backend.py:391` (4 gateway retries) | moved, `:442`; holds |
| `openai_backend.py:450` (SDK retries) | moved, `:505`; holds |
| `maxim_peer_backend.py:566`, `:937` (F5 cancel checks) | moved, `:575`, `:955`; holds |
| `backend_protocol.py:72-84` (F6 no seed or deadline) | same lines; holds |
| `types.py:146-270` (F7 "seven subclasses") | moved, `:156-303`; **wrong**: 8 subclasses at 043eab8f (`LocalModelUnavailable` included), 9 at 1.3.5 (`AutRouterUnavailable` added). "None is a refusal" holds. IG §5 sends the two extra ones to `failed(unclassified)`. |
| `anthropic_backend.py:416-422`, `:546-571` (F8) | moved, `:419-430`, `:549-575`; holds (`cache_write` is logged; `LLMResponse` has no write field, probe) |
| `utils/http.py:839-843` (proxy mounts) | moved, `:1018-1022`; holds |
| `utils/http.py:228` (`strict_address_check`) | moved, `:231`; holds |
| `utils/http.py:875-881` | moved, `:1054-1060`; holds |
| `utils/http.py:67` (pool of 10) | moved, `:68`; holds |
| `utils/http.py:1029-1031` (request id, protocol version) | moved, `:1264-1266`; holds |
| `runtime/lane_models.py:412` (`detect_tiers`) | moved, `:429`; holds |
| `function_router.py:57-58` (empty fallback = never degrade) | same lines; holds (`agent_inference` `fallback=()` at `:78`) |
| `prompt_budgeter.py:73` | moved, `:92`; holds |
| `openai_backend.py:542`, `anthropic_backend.py:467`, `maxim_peer_backend.py:958` (stop reasons) | moved, `:596`, `:470`, `:976`; holds (probe) |
| `utils/net.py:94-106` (no connect check for https) | moved, `:96-108`; holds |
| `anthropic_backend.py:464` (echoes configured model) | moved, `:467`; holds |
| `types.py::resolved_entry_key` | holds (`:350`) |
| `maxim_peer_backend.py:791-802` (literal `api_key`) | moved, `:806-818`; holds |
| "no callers" of `submit_function`, `get_backend_for_function` | holds (grep of the package: definitions only) |
| peer backend's call-time `llm_worker` import | holds (`:592`) |
| `docs/agents/llm-routing.md:73` | moved, `:82`; holds |
| `llm_path_fast_failover.md:43`, `:769`, `:771`; `llm_routing.md:686`; `hybrid_arbitration.md:97-98` | unchanged; hold |
| `overdrive_refactor_candidates.md:268-270` | holds (`:270` still "iterator") |
| `DECISIONS.md:1150-1192`, `:1188` | the lines hold, but **the decision was amended**: see below |

**Behaviour, probed at 1.3.5** (output quoted):
- Stop reasons: `anthropic stop_reason for None: 'None'`, `openai … 'None'`, `peer … ''`. IG §5 holds.
- NO_PROXY: `urllib getproxies: {'no': '*'}`, `httpx get_environment_proxies: {}`. IG §2 holds.
- `__init__` imports: `router module imported by importing the backends: True` (230 modules). Importing any backend
  imports `LLMRouter`'s module. IG §1's "never `LLMRouter`'s methods" and boundaries §8.1's "never calling" are
  consistent with that; a rule "never imported" would be false.
- F2: `anthropic no key -> ''`, no raise. Peer to a closed port: `raised BackendDown`, a `BackendError`.
- `openai_compatible raised OptionalDependencyError … 'openai' is not installed`. The lock (`constraints/py3.12.txt`)
  has `anthropic==2.16.0` and no `openai`. IP §2.2 routes every local model through `openai_compatible`, so the
  Phase 4 build needs a lock change (a decision under O32/O33), not only code.

**Two Maxim facts that changed since 043eab8f and are stale in the tree:**
1. **OD-I10 is answered at the locked 1.3.5.** `DECISIONS.md` at `v1.3.5`: "Amended 2026-11-22 (D16 …; #1782).
   `NO_PROXY` is honoured on the backend call path … A provider entry's `strict_address_check` refuses every env
   proxy for that backend's calls and probes." The code ships: `utils/http.py:1066`
   `provider_strict_address_check`, used by `openai_backend.py:329` and `maxim_peer_backend.py:801`. The Anthropic
   backend does not use it: it builds `Anthropic(api_key=…, timeout=…)` with no checked client (`:240`). IP §1.3 F9
   and §9 still pose OD-I10 as a question. Roadmap `:238` says "#1782 is open (milestone 1.3.5), in no release".
   Both are stale at the lock, except for the Anthropic half.
2. **Cancel in the OpenAI retry loop.** `openai_backend.py` now checks `is_cancelled()` between retries (#1902) and
   cuts backoffs short. F5's conclusion still holds: no transport aborts an in-flight `stream=False` request.

### (b) Known gap `npc-inference`

`docs/known_gaps/npc-inference.md` holds one line, "NPC inference (no streaming yet, load versus failure, first hops,
spend): `docs/design/inference_placement.md` §6.3", with `gate: 'none: …'` and `closes_at: 'unscheduled: …'`. It has
no numbers of its own. The numbers are in IP §6.3, and only for O50's cost. The other three gaps (load versus
failure, first hops, spend) have none. No gate guards it: `grep -rn npc-inference tests scripts` finds nothing, and
no inference code exists in `src/` for a strict xfail to target (`phase1/agents` is unbuilt). Two conflicts with the
gaps' owner, `known_gaps/_header.md`: "A gap is added as a record, never in a design document", but the record defers
its body to a design section. And "Each names the step that closes it", but this one is unscheduled. The record
names no trigger: neither `phase1/agents` for a gate nor OD-A25 or OD-I9 for closing it.

### (c) §0's "11 rulings" against the log

§0: "This document's decisions (11 rulings) are kept as records … in `decisions/inference_placement.md`". That path
resolves. The 11 match the original §0 table (at `5c054f6`) one for one: O46–O55 (10 records) and the row with no id
(`an-owner-lan-endpoint-must-have-a-private-link-local-or.md`), all dated 2026-11-21. What doesn't match:
- **The log holds 15 records, not 11.** It adds O58 (2026-11-22, IG §6), O158 (2026-12-11, `owner_section: []`),
  O205 and O206 (2026-12-18, headers). §0's heading "(owner, 2026-11-21)" covers none of them.
- **The record with no id holds three rulings:** the `owner_lan` address and `cleartext` rule (IG §7), "Load
  failures wait on the same placement (§2.7)", and "Cache pairing covers only the shared prefix (§4.2)". Its
  `owner_section` is `unknown`. Counted as rulings, the 2026-11-21 set is 13. All three still hold in the text: IG §7
  ("refuses an endpoint whose address is not private, link-local or CGNAT"; "`http://` needs `cleartext: true`"),
  IP §2.6's table ("yes, same placement under `pinned` (§2.7)"), and IP §4.2 ("Pairing … only over their shared
  prefix").
- **O50's owner section is wrong in part.** It names `inference_gateway.md`, cell "IG §3, §6.3". IG has no §6.3; the
  O50 Known gap is IP §6.3, which the ruling's own text cites ("(§6.3)").
