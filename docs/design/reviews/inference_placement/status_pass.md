# O205's status pass on `inference_placement.md` and `inference_gateway.md` (2026-12-19)

**Outcome: no BLOCKER of the round is left open, but acceptance waits on the fold session (owner, 2026-12-19, O229).**
O205's rule would have accepted `inference_placement.md` (IP) and, through O206, `inference_gateway.md` (IG) here.
The owner instead chose one fold-only session first, on NW1, NF-2 and TB-1 (§3), and rated NF-2 and TB-1
BLOCKER-class. That overrides their readers' SHOULD-FIX: each brings back the class of a BLOCKER this pass closes, by
a second route. Once a reader sets those three rows with none open, both designs are accepted, with the named open
items in §4 and the rest of §3. §5 records the owner's answers.

## 1. How it ran

- **Base:** `origin/main` e48e5176, on branch `phase1/inference-status`. Nothing in IP, IG or any other design was
  edited. The only changes are the status column in `fold_check.md`, this file and the eight reader reports.
- **Readers:** eight independent readers, one per lens of the last round: Executor, Architecture, Wire integrity, Trust
  boundary, Concurrency and lanes, Determinism and replay, Performance, Bio-faithful integration. Each was given:
  - the design and its consumers;
  - the findings' own text (`check_wire_integrity.md`, `check_other_lenses.md`, `delta_*.md`);
  - the charter.

  The author's claims in `fold_check.md` were labelled as hints of where to look, never as evidence. Each reader's
  findings are kept verbatim in `status_<lens>.md`.
- **Maxim:** read at the locked pymaxim 1.3.5 (`constraints/`), installed in the session's own venv. The Executor
  reader checked it byte for byte against Maxim's tag `v1.3.5`. Probes ran under `python -I` and `env -i`, with every
  endpoint set to a closed port or to a silent server of the probe's own on loopback. Nothing went beyond loopback.
- **Two readers disagreed on F5.** The coordinator settled it by rerunning the Bio-faithful reader's probe: a
  non-streamed `maxim_peer` call with a cancel event set at 1.0 s raised `BackendTimeout` at 1.07 s, and the server
  never answered. So the Executor reader's "F5 still holds" is wrong at 1.3.5, and F5 is stale (§4.4).

## 2. Statuses

### 2.1 The 25 rows of `fold_check.md`

| Status | Rows |
|---|---|
| fixed | 18: B2/D7, N-B1, N-S1, N-S2, N-N1/C-S3, N-N2, D-S1, C-S1, C-S2, N-b, N-c/N-d, N-e, N-f, N-g, N-h, D12, N4, N-i |
| fixed, with one leg rejected | 1: N-j (checklist growth rejected, since O42 exempts the checklist from the word budget) |
| deferred, with home and trigger written in the tree | 3: S-3 (checklist, Phase 4), S-5 (OD-A14), N-3 (B5 row at `phase1/agents`; set by the reader) |
| split: part fixed, part open | 3: N-N3/C-S4 (N-N3(a) open, NIT), D-6 (open in part, NIT), D-8 (reply-length half open, NIT) |
| open BLOCKER | **0** |

One earlier status changes. Concurrency N2 (a NIT, chunks after a cancel once streaming lands) was "deferred (stands)"
in `check_other_lenses.md`, but no checklist line or OD-A25 row records it, so it is **open**. The other deferrals
the Concurrency reader re-checked (C7, C9, C12, D6, D12) are written in the checklist, with their triggers.

### 2.2 Every BLOCKER of the delta round and the check

| BLOCKER | Raised in | Status | Settled by |
|---|---|---|---|
| Determinism BLOCKER 1 (failover after delivered speech) | `delta_determinism.md` | fixed | `delta_determinism.md` |
| Determinism B1 (in-flight cancel, the rerun misses) | `delta_determinism.md` | fixed | `check_other_lenses.md` |
| Determinism B2 / D7 (branch copy and requests in flight at the save) | `delta_determinism.md` | **fixed** for its scenario | `status_determinism.md` |
| Wire B-1 (delivery under O50) | `delta_wire_integrity.md` | fixed | `check_wire_integrity.md` |
| Bio-faithful B-1 (a pinned function under load) | `delta_bio_faithful.md` | fixed | `check_other_lenses.md` |
| Trust D-B1 (taint travels only through speech) | `delta_trust_boundary.md` | **fixed** (the rule) | `status_trust_boundary.md` |
| N-B1 (taint's transitive leg covers only hearing) | `check_other_lenses.md` | **fixed** (the rule) | `status_trust_boundary.md`, with Bio-faithful concurring |

**B2, re-run.** The parent saves with request 41 in flight. Its reply arrives after the save and is cached as `(h, 4)`.
IP §4.2 now excludes from the child's copy every entry written after the save's header snapshot. So the child
re-dispatches, writes `(h, 4)` in its own segment's cache, and its tier-2 rerun reads one defined text. NF-2 and NF-3
remain, below.

**N-B1, re-run.**
1. Guest G declines `third_party` and tells NPC A something.
2. A writes it onto a board.
3. G leaves, and single-player play continues with Claude opted in.
4. NPC B reads the board. By IG §6 ("a string an NPC authors into the world carries its author's taint ... perceiving
   it transfers that taint"), B is now tainted and can't be placed on `third_party`.

The rule fails to survive a save and load (TB-1, below).

## 3. New findings (contract, on text the folds changed)

No reader raised a new BLOCKER; the owner rated two of these BLOCKER-class (O229). All are open. Each has its scenario in the named
report.

| Id | Report | Severity | The defect, in one line |
|---|---|---|---|
| NW1 = NF-1 | wire integrity, determinism (found independently) | SHOULD-FIX | IP §4.2's "a request whose thought has a terminal record is never looked up, whatever the ticks" also skips the earlier cycles of a multi-cycle thought that live play delivered (npcs §6.6: one request per PFC cycle). A rerun then silently diverges at tier 2. The sentence before it and the checklist test say "before landing". |
| NF-2 | determinism | **BLOCKER** (the owner's rating, O229; the reader's was SHOULD-FIX) | Nothing makes the cache write and the `held_reply` hold one instant relative to the save's snapshot. Write, then snapshot, then hold gives a child copy with the entry but no held reply, so the child re-dispatches and collides. |
| NF-3 | determinism | NIT | What is saved for a request in flight (its canonical request, its index) is unstated, so a re-created request can take index 5 instead of 4. |
| TB-1 | trust boundary | **BLOCKER** (the owner's rating, O229; the reader's was SHOULD-FIX) | "Taint is saved" is defined per NPC, and nothing saves the taint a world string carries. After a save and load, B reads the board with empty taint, and the N-B1 leak returns. |
| TB-2 | trust boundary | SHOULD-FIX | The imagine generator's own model call (O57) is not tied to the authoring NPC's taint, so G's words can go to `third_party` before anyone perceives the label. |
| NW2 | wire integrity | SHOULD-FIX | No `open` field and no file names the model the gateway calls. At 1.3.5, the backend falls back to `LLMConfig.model`, whose default is `mistral-7b-instruct-v0.2`, and if a build declares the model twice, the provenance's "declared model" can differ from the model actually called. |
| C-1 | concurrency | SHOULD-FIX | Ping-ceiling, protocol-error and full-outbox kills are all host collateral. A gateway that wedges on every call to A is retried on A forever, and B is never used: N-S1 by another route. |
| C-2 | concurrency | SHOULD-FIX (registration) | Since a start timeout never counts, a gateway that never reaches `ready` for a reason other than load never goes down and never cools. Under `pinned` or `single`, every thought ends at the liveness ceiling. No Known gap names this. |
| N-P1 | performance | SHOULD-FIX | IG §4's `(1 + unswitchable retries) × transport_timeout_s ≤ call_ceiling_s` omits the SDK's backoff and names no retry count. At 1.3.5 Anthropic retries 2 times (a probe made 3 connections in 2.86 s at T = 0.5 s), so T = 20 with a 60 s ceiling passes the check, and the host's kill always fires first. |
| BF-c | bio-faithful | SHOULD-FIX (on IG §5, which the folds did not change) | At 1.3.5 (#1902), a cancelled non-streamed call raises `BackendTimeout`, not `BackendDown` (reproduced above). IG §5 maps that to `failed(call_timeout)`, a load outcome, so each cancelled thought starts a load delay on a healthy placement. |

Leftovers the readers named that are not findings:
- A gateway that exits before `ready` still counts, so an out-of-memory death under memory load can still mark a
  placement down (Bio-faithful on N-S2).
- The probe "is re-issued until one ends in `ok` or a fault" has no bound of its own (Concurrency).
- IG §5's rows overlap for empty content with a length stop (Wire).
- IG §9 still says "each of these is a row" against one pointer row (Architecture).

## 4. O205's named open items, as the tree holds them

1. **N4 (`refused`, `cancelled` against `tile_and_client.md` §3.3): fixed.** No field, log record or message carries
   both vocabularies:
   - the lane's outcomes never cross `AgentPort` or reach the client;
   - `refused` appears in the log only as a `thought_failed` reason;
   - the receipt kinds (`sem_stimuli.md` §6.2) hold neither word.
2. **IP §6.2's OPEN divergences (and IG's, for O206).** There are eight: five in IP §6.2 and three in IG §6. All are
   OPEN by heading. None names a closing trigger, Phase 3 item or red gate, and npcs §12.2's red gate waits for code.
   Phase 3 items that bear on them exist (OD-A14 on phantom interruptions, OD-A25 on observed latency), but none is
   linked as a closer. N-N2's divergence also doesn't name what it diverges from: Maxim's own failure path at 1.3.5
   (`llm_worker.py:1332-1342`) is a degraded `fallback` proposal, requeued on a bounded budget. Mapping a failure to
   `cancelled(prefix)` is the game's choice.
3. **Known gap `npc-inference`: no gate, as O205 says, and more.**
   - The record is a one-line pointer to IP §6.3, with `gate: none` and `closes_at: unscheduled`.
   - Only O50's gap has numbers. Load versus failure, first hops and spend have none.
   - It breaks `known_gaps/_header.md` twice: the gap text lives in a design document, and no closing step is named.
   - Nothing in `tests/` or `scripts/` guards it, and no inference code exists yet for a strict red gate to target.
   - C-2 and D-S1's cost (a paraphrase that survives a purge) are not registered there.
4. **Maxim citations at the locked 1.3.5.** Every code line number in IP and IG is pinned to 043eab8f. At 1.3.5 every
   one has moved, except `backend_protocol.py:72-84` and `function_router.py:57-58` (`status_executor.md` has the
   table). The content holds, with these exceptions:
   - **F5 is stale.** Since #1902, a cancel ends a non-streamed `maxim_peer` read (and an `openai_compatible` read
     with a `base_url`) within about 0.25 s. IP §2.5's slot rule stays safe, but OD-A23's question needs re-reading,
     and BF-c follows from it.
   - **F7 is wrong.** There are nine `BackendError` subclasses, not seven: `LocalModelUnavailable` and
     `AutRouterUnavailable` are new. Neither is a refusal, and IG §5 sends both to `failed(unclassified)`, a fault.
     The coordinator's audit raised the same two.
   - **F2 cites `anthropic_backend.py:377`,** which is the shutdown return. The claim still holds.
   - **OD-I10 is answered in 1.3.5.** Maxim D16 (#1782) honours `NO_PROXY`, and `strict_address_check` ships, though
     not on the Anthropic backend. IP F9 and §9 still ask the question, and the roadmap says "in no release".
   - **`openai` is not in the lock,** so `openai_compatible`, the transport for every local model in IP §2.2, raises
     `OptionalDependencyError` in the locked environment. That is a lock decision under O32 and O33, needed before
     `phase1/agents`.
5. **§0's "11 rulings".**
   - **The count:** 11 matches O46–O55 plus the record with no id, all dated 2026-11-21. The log now holds 15 records
     (adding O58, O158, O205, O206).
   - **The record with no id** holds three rulings (`owner_lan` addresses and cleartext, load failures waiting on the
     same placement, cache pairing). Its `owner_section` is `unknown`. Counted by ruling, the 2026-11-21 set is 13.
   - **O50's owner section** names "IG §3, §6.3", but IG has no §6.3.
   - **Ownership:** IP's log holds rulings whose owner sections are in IG (O47, O49, O51, O53–O55, O58) and IG's own
     acceptance (O206). IG has no log.

## 5. The owner's answers (O229, 2026-12-19, relayed by the coordinating session)

The owner answered the pass's four questions with "Agreed with your recommendations". The author is not running,
and none of the statuses above needed the author's answer.

1. **Acceptance waits on one fold-only session** on NW1, NF-2 and TB-1: contract sentences only, no design change.
   A reader, not the author, then sets their rows. The other §3 findings are carried as named open items, each to
   fold before the agent-line part that builds its contract: the cache (NF-3), taint (TB-2), and the gateway channel
   and classification (NW2, C-1, C-2, N-P1, BF-c).
2. **NF-2 and TB-1 are BLOCKER-class.** This is the owner's rating; their readers rated them SHOULD-FIX.
3. **`openai` not being in the lock** (§4.4) is a known gap now
   (`docs/known_gaps/the-locked-stack-cannot-build-the-local-model-transport.md`). The lock change is a step of its
   own, before the agent line's parts 6 and 7.
4. **Records hygiene goes into the fold session** (§4.5):
   - IG gets its own decision log;
   - the record with no id gets ids and owner sections;
   - O50's citation of IG §6.3 is fixed.
