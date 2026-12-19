# Fold status check: Trust boundary (O229)

Lens: Trust boundary. Tree 78200112 (detached), fold diff 9736d741..78200112, pymaxim 1.3.5. Read: IG §2, §5, §6,
§9; IP F9, §9; `status_pass.md` §3 to §5; `status_trust_boundary.md`; `fold_status.md` (as hints only); O229, O232;
`src/simcore/core/topology.py`, `grid.py`, `adapters/sem/bridge.py`; `world_model.md` §5; `boundaries.md` `record.kinds`;
`checklists.md:700-712`; `phase1/agents-audit:docs/design/reviews/agents_audit/audit.md` §1, §3, §5; pymaxim 1.3.5
`utils/http.py`, `utils/net.py`, `models/language/anthropic_backend.py`, `openai_backend.py`, `maxim_peer_backend.py`;
anthropic 2.16.0 `_base_client.py`, `_utils/_httpx.py`. Ran one loopback probe (below).

| Item | Severity | Status | Evidence |
|---|---|---|---|
| TB-1 | BLOCKER (owner, O229) | **fixed** | IG §6 "Where taint lives" now reads: "Taint is saved with the save as versioned state, in two parts: each NPC's set, and each world string's carried set (its guest author, or its NPC author's taint, stamped when the intent applies), keyed by its region and removed with it." IG §9: "the saved consent and taint state, both parts (§6)". Re-run: Monday G declines `third_party`; A (taint {G}) imagines a label on r; the intent applies, so r carries {G}; the save holds r and {G}. Tuesday, single-player, Claude opted in: B perceives r, and by §6's second bullet ("perceiving it transfers that taint") B's taint gains G. G has no `third_party` consent, so B is ineligible and the prompt stays local. The leak is closed. Topology cases, read in code: no rename exists (`topology.py` has only `Destroy`, `Paint`, `NameRegion`; `record.kinds` has no rename); no merge exists (one owner per cell, a row never merges); a split (part of r destroyed or painted over) keeps r's row, id and name, so the key holds; ids are never reused and names are unique under `entity_key` (`grid.py:61`, `:400`, `:430`; `world_model.md` §5), so a key by id or by name is stable. A second label on r by another author is impossible today: `Paint` and `NameRegion` make a new row and refuse a taken name. Destruction and purge are new finding TF-1. The gate covers both parts in so many words. |
| TB-2 | SHOULD-FIX | **deferred** | Not in `audit.md`: its part 7 row lists "taint from guest strings" (checklist 708-712) and names neither TB-2 nor the generator's call; §5 has no taint item. The deferral is recorded in the tree instead: `status_pass.md` §5 (1), "The other §3 findings are carried as named open items, each to fold before the agent-line part that builds its contract: ... taint (TB-2)", under O229 (1), "both designs are accepted with ... the rest of the pass's §3". Reason: the owner's ruling. Trigger: the part that builds taint, which is part 7. Risk: part 7's brief, if written from `audit.md`, will miss it; the audit session should add TB-2 to part 7's row. |
| OD-I10 | (open item) | **fixed** | IG §2: "Every provider entry that takes `strict_address_check` sets it (IP F9); `anthropic` relies on `NO_PROXY=*` alone." At 1.3.5: the flag is `HTTPEndpoint.strict_address_check` (`utils/http.py:226-231`, "never route through an env proxy", #1782); read per provider by `provider_strict_address_check` (`:1066`), used by `openai_backend.py:329` and `maxim_peer_backend.py:494`, `:709`, `:895`; `anthropic_backend.py:240` builds `Anthropic(api_key=..., timeout=...)` with no `http_client`, so it cannot take the flag. `net.py:96-108` gives `"any"` for `https://`, so IG §7's first-hop limit stands. Behaviour probe (below): with `NO_PROXY=*` and an env `HTTPS_PROXY`, the Anthropic client mounts no proxy and dials directly. IP §9's OD-I10 row reads "answered at 1.3.5 ... except `anthropic`'s strict flag". `docs/roadmap.md:238` still says "in no release": stale, left to part 7 by `fold_status.md` only, which records nothing. |

**Probe.** `fold_trust_boundary/probe_proxy.py` in the session scratchpad: a silent loopback listener as the proxy,
`HTTPS_PROXY=http://127.0.0.1:<listener>`, the client built as `anthropic_backend.py:240` builds it, with
`base_url=https://127.0.0.1:9` (closed) and `max_retries=0`. Run as `env -i PATH=/usr/bin:/bin HOME=<scratch>
<worktree>/.venv/bin/python -I probe_proxy.py <mode>`:
- `NO_PROXY=*` and `no_proxy=*`: env proxies `{}`, 0 mounts, `ConnectError [Errno 61] Connection refused` (direct),
  listener saw no connection.
- `NO_PROXY=*` alone: the same.
- control, no `NO_PROXY`: 1 mount, `ReadTimeout`, listener saw `CONNECT 127.0.0.1:9 HTTP/1.1`.

So the anthropic path bypasses an env proxy under `NO_PROXY=*`, and the control shows the probe can tell.

## New findings (text this fold changed)

### TF-1. SHOULD-FIX: IG §6 "Where taint lives", "removed with it"

No region is ever removed. `grid.py:61`: "Ids are given in naming order from 1 and never reused (no region is
removed)". `Destroy` turns cells to air and leaves the row; a burnt-out `fire_solid` object keeps its row
(`state`); `bridge.py:71` admits any name in `frames.latest.region_names`. So "removed with it" names an event that
never happens, and a carried set is permanent.

**Failure scenario.** G writes a sign, region s, then leaves. The owner purges G from every NPC (O54) to unlock a
cloud model, and burns the sign. s's row and its carried {G} remain. The next NPC that perceives s (by name, as an
entity) regains G, so IG §6's "the owner can unlock a cloud model only by erasing what S said" has no reachable path
while s exists, and s always exists. The OPEN divergence ("keeps re-tainting NPCs until the object is removed")
promises a removal that topology lacks, and it still names only a guest's text, not an NPC-authored label carrying
G (the status pass's N-N3 (b) note). It fails closed (over-taint, no leak), hence SHOULD-FIX. Missing: say what ends
a carried set (none today, or a rule tied to a region's cells or its object's state), and widen the OPEN divergence
to say the re-taint is permanent and covers NPC-authored strings.

### TF-2. NIT: IG §6 "Where taint lives", "keyed by its region"

The key gives one carried set per region. §6's first bullet counts "written text in the world" (`npcs_and_sem.md`
§6.6) as a channel, and nothing designs where written text lives. If two authors write on one region, the rule does
not say the sets join. **Scenario:** A (taint {G}) writes on a wall, the owner's NPC writes on it later, and a
builder replaces the set, so the wall carries {} and a reader escapes G. Unreachable today: a label is a region name,
and a region gets one name. Missing: "a region's carried set is the union of every string's on it".

### TF-3. NIT: IG §2, "neither httpx nor urllib mounts a proxy (*verified* with `env -i`)"

The fold dropped "httpx 0.28.1's `get_environment_proxies()`" for "httpx". The locked anthropic 2.16.0 runs on
`httpx2` 2.17.0, and resolves proxies with its own copy, `anthropic/_utils/_httpx.py::get_environment_proxies`
(`hostname == "*"` returns `{}`). The claim holds (probe above), but the verification it cites was of another library,
and the anthropic leg rests on an SDK private helper. The checklist's test line ("`NO_PROXY=*` in the gateway's
environment") checks the environment, not each transport, so an SDK upgrade that drops `*` passes it. Missing: name
the transport's resolver, or require a per-transport no-proxy test.

**Not raised.** IG does not say the carried sets are saved as of the save's tick (the NF-2 pattern: a save between
apply and stamp would hold r with no set). "stamped when the intent applies" ties the stamp to the apply tick, so a
consistent save is the plain reading.

## Stop rule

No new BLOCKER. All three new findings are on text the fold added or changed.
