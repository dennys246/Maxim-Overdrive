# Fold status check, Wire integrity lens (O229)

Lens: Wire integrity. Tree 78200112 (parent 9736d741), pymaxim 1.3.5 (`<worktree>/.venv/.../maxim/`). Read: the fold
diff in full (IP, IG, `npc_inspector.md` §3, O229 to O235, `fold_status.md` as hints only); `status_pass.md` §3 to §5;
`status_wire_integrity.md`; consumers `npcs_and_sem.md` §4.4, §4.8, §6.6; `boundaries.md` §6.1, §6.2, §5.3;
`docs/plans/checklists.md` "The lane's model" (this tree and `phase1/agents-audit` 668c737a); the audit branch's
`audit.md` §1 and §3 and `agents_6_inference_1.md`. Read in Maxim 1.3.5: `models/language/types.py` (subclasses),
every raise site of the two build-time classes (grep), `utils/http.py:688-750` and `_classify_httpx_error`
(`:1372-1376`), `HTTPEndpoint.strict_address_check` (`:226-231`), `utils/net.py::base_url_address_policy`. Nothing
run: every claim here was settled by reading; the F5 timing was measured by the pass and not re-run.

| Item | Severity | Status | Evidence |
|---|---|---|---|
| NW1 = NF-1 | SHOULD-FIX | **fixed** (design); checklist leg fixed on `phase1/agents-audit` only | IP §4.2 now: "Keyed to the log, not the ticks: only the request a thought had in flight when its terminal record (`thought_cancelled` or `thought_failed`) was logged is never looked up. Its earlier requests landed and are read." Re-run: cycle 1 lands at tick 100, so it is read. Cycle 2 is in flight at the tick 130 cancel (or `thought_failed(timeout)`), so it is skipped. Build A and Build B now agree, and the tick-ordered sentence is gone. Consumers: npcs §4.4, §4.8 and §6.6 and boundaries §6.2 only point to IP §4.2 and restate nothing, so they agree. boundaries §6.1 has both record kinds. The checklist: **this tree's line 708-709 still says "a rerun that never looks up a request cancelled before landing"**. The fold's handoff is recorded outside `fold_status.md`: `phase1/agents-audit` `checklists.md:718-720` reads "a rerun that, per request, skips only the request in flight when the terminal record is logged and reads the requests live play landed, cancels and `thought_failed` both (NW1, O229)", and its `fold.md:80` records the relay. That branch is unmerged, so the two agree only once it merges. Residual NIT, not a defect: "in flight" doesn't say whether a reply that has arrived and is held but not landed counts. |
| BF-c | SHOULD-FIX | **fixed** | IG §5: "`BackendDown` or `BackendTimeout` after our `cancel` (IP F5) → `cancelled`", and later "`BackendOverloaded` / `BackendTimeout` otherwise → `failed(overloaded)` / `failed(call_timeout)`". Re-run at 1.3.5: a cancelled read raises `_CancelledRead` (an `httpcore.ReadTimeout`, `http.py:707`, `:741`), which `_classify_httpx_error` turns into `HTTPTimeout` (`:1373-1376`), so the backend raises `BackendTimeout`. That now maps to `cancelled`, kind "—", with no load delay. A cancel set before dialling raises `_CancelledConnect` (`:719-724`), which either row covers. **Is the table closed and non-overlapping?** The exception rows are disjoint: each after-cancel row has an "otherwise" partner, and `BackendOverloaded` after a cancel falls to `failed(overloaded)`. The rows are closed by "any other exception". The one overlap left is older than the fold (empty content with a length stop matches rows 2 and 3, as the pass's leftovers note). **Consumers saying "BackendDown after our cancel" only:** none (grep of `docs/` outside reviews and decisions). IP §2.6's outcome rows are unchanged and still cover every output. |
| F7 / O231 | SHOULD-FIX (the pass's §4.4 item) | **fixed** (the count and the mapping) | IP F7: "nine direct subclasses (`types.py:156-303`)". Checked: `types.py` defines 9 direct subclasses at `:156` to `:303`, and Maxim has no other `BackendError` subclass. IG §5: "`LocalModelUnavailable` and `AutRouterUnavailable` have no row (O231) … `failed(unclassified)`". Raise sites match O231 exactly (`cli.py:244`, `lane_backends.py:1981`, `:2617`, `orchestrator.py:690`, `:693`). Consumers: IP §2.6 places `failed(unclassified)` with the fault row, so they agree. The audit branch's part 6 brief (`:37-38`) tests both classes "to the fold's text", so they agree. But O231's stated consequence is wrong: see NWF-1. |
| NW2 | SHOULD-FIX | **open** | Nothing in the tree names the model the gateway calls: IG §3 `open` is unchanged. Is the deferral recorded? `status_pass.md` §5 (1) (O229) carries it generically: "each to fold before the agent-line part that builds its contract: … the gateway channel and classification (NW2, …)". Only `fold_status.md` §4 names part 6. The audit branch's `audit.md` (§3's part 6 row and its "Starts after" column) doesn't name NW2, and neither does `agents_6_inference_1.md`, which builds "to the text `inference-fold` accepted". So the part that should fire the trigger carries no record of it, and part 6 would build the channel with no source for the model. |

## New findings (contract, in text the fold changed)

**NWF-1. SHOULD-FIX. `decisions/inference_gateway/O231` against `inference_placement.md::§2.4` and `§2.7`.** O231
says an unclassified fault means that "with guests and no other eligible loopback placement the request ends
`unavailable`: the session refuses, never degrading into timeouts". It rejects (C) because "a load outcome would hold
every pinned thought to the liveness ceiling". IP says otherwise:
- §2.7: "A fault outcome starts a **cooldown**".
- §2.4: "if any candidate is ineligible only by a cooldown, the request waits for it, bounded by the liveness ceiling".
- §2.7: "Down for the session comes only from failed starts".

Failure scenario: with a guest present, the loopback placement raises `LocalModelUnavailable` at a call. That is a
fault, so a cooldown starts. Remote placements are ineligible by consent, and loopback only by the cooldown, so the
request waits until its liveness ceiling and ends `thought_failed(timeout)`. Then a probe, another fault, another
cooldown, and so on. This is exactly the timeout degradation O231 says (A) avoids. Part 6 "pins it with a test" (O231).
A test written to the record asserts `unavailable`, and IP's lane fails it, or the builder changes the lane to match
the record. The owner's choice between (A) and (C) rested on that comparison. Impact is low while the raise stays
unreachable in the gateway, but the record states the contract wrongly. This is new text the fold added, and it is
not a BLOCKER.

**NWF-2. NIT. `inference_gateway.md::§5` (the new after-cancel row) against `inference_placement.md::§2.6` (`cancelled`
row, "Log record: `thought_cancelled` (already logged)").** IG §3 sends `cancel` at the liveness ceiling too. At 1.3.5
that reply is now `BackendTimeout`, so it is classified `cancelled`, while the record already logged is
`thought_failed(timeout)`. IP §2.6 says `thought_cancelled`. Failure scenario: a builder logs a missing
`thought_cancelled` when a `cancelled` reply arrives, or asserts that one exists. The thought then has two terminal
records, or the test fails on the ceiling path. The same latent mismatch existed with `BackendDown`, but the fold
made it the common path.

## Consumers of the other changed text

- **The `npc_inspector.md` §3 edit:** "A load opens a child record keyed to the saved header, like the response cache".
  It agrees with §3's own "the save's header records the tick to which each record is complete" and with O230.
- **O230 (NF-2, not this lens's item):** `checklists.md` still says "a branch cache cut at the save point", in this
  tree (`:709`) and on the audit branch (`:720`). A test that cuts by time passes on the pre-O230, write-time cut,
  which is NF-2's race. It is not a new finding (the fold didn't change that text), but the NF-2 reader should see it.
- **IG §2 `strict_address_check` and IP F9:** they match 1.3.5 (`http.py:226-231`; set per provider in
  `openai_backend.py:329` and `maxim_peer_backend.py:801-804`; `anthropic` has none). On `https://` the address
  policy is "any" (`net.py:96-108`), so IG §7's first-hop limit stands. IP §6.3's "First hops only (IG §7)" still
  covers what the removed IG §7 pointer said.
- **IG §1's new `maxim.utils.cancellation` import:** no other design restates IG §1's import cell (boundaries
  §2.2 and §8 name only the module), so nothing contradicts it.
- **IP §0 and §10 removals, IG §6's two-part taint and IG §9:** no other document cites §10 or the count "11 rulings".
  The two taint parts are stated only in IG §6 and §9, and boundaries §5.3 points to IG §9.

Stop rule: no BLOCKER found. NWF-1 and NWF-2 are both in text the fold added.
