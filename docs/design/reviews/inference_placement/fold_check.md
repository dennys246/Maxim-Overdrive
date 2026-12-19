# Fold table, short delta check (ed55c2f → the next commit)

This table records the author's claims. The findings come from `check_wire_integrity.md` and `check_other_lenses.md`.
Their statuses for earlier findings stand as written, except concurrency N2 (`status_concurrency.md`): its deferral
is written nowhere in the tree, so it is open. Independent readers set the statuses below (O25), from the tree at
e48e5176, in O205's status pass (2026-12-19; `status_pass.md`, one `status_<lens>.md` per lens). The claim column
was used only to find where to look.

| Finding | Claim (the author's) | Status (status pass, readers' reports `status_*.md`) |
|---|---|---|
| B2/D7 (open): copy includes in-flight replies | IP §4.2: the copy is the cache as it stood at the save's header snapshot, and the occurrence counters are saved | **fixed** for B2's scenario (determinism). New NF-2 (a lane race at the snapshot reopens the collision; BLOCKER, owner's rating, O229) and NF-3, below |
| N-B1 taint's second leg covers only hearing | IG §6: perceived by any channel; an NPC-authored world string carries its author's taint | **fixed**, the rule (trust boundary; bio-faithful concurs). New TB-1 (a world string's taint is not saved; BLOCKER, owner's rating, O229) and TB-2, below |
| N-S1 gateway crash never cools | IP §2.6: a crash during an attempt is a placement fault | **fixed** (concurrency). New C-1 (wedge, protocol and outbox kills never cool), below |
| N-S2 start timeouts under load mark a placement down | IG §4: a start timeout never counts; only an exit before `ready` does | **fixed** (concurrency; bio-faithful concurs). New C-2 (a never-ready gateway is an unregistered gap), below |
| N-N1, C-S3: `single`, wait or end | IP §2.4: one rule for every policy (wait if a candidate is only cooling, else `unavailable`) | **fixed** (determinism): one rule, so the Exp 64 arm waits in every build |
| N-N2 phantom interruptions | IP §6.2: OPEN | **fixed**, registered in IP §6.2 (bio-faithful). The OPEN names no trigger: see the named items |
| N-N3, C-S4: speaker identity across sessions | O55 (owner, 2026-11-21): a persistent guest identity; IG §6 | C-S4 **fixed** (trust boundary, O55). N-N3(a) **open** (NIT): purge provenance stays keyed per session. N-N3(b) **fixed** as a stated limit |
| D-S1 (open): clearing rests on agent provenance | IG §6: OPEN | **fixed** (trust boundary): named as an OPEN in IG §6. No `docs/known_gaps/` record names it |
| D-6 (open): transport timeout relation | IG §4: (1 + unswitchable retries) × `transport_timeout_s` ≤ `call_ceiling_s`, checked at load | **open** in part (performance): the relation omits the SDK backoff and names no retry count (N-P1); the too-short half has no rule |
| D-8 (open): numbers not in this tree | IP §6.3: states the numbers, citing each source | Numbers **fixed** (executor; lesson 30 in tree). The reply-length half **open** (NIT): 1.29 s is a 60-token figure, and "quiet" is wrong |
| S-3 (open): real parallelism | checklist, deferred to Phase 4 | **deferred** (performance): checklist "The lane's model", Phase 4 |
| S-5 (open): prompt layout | roadmap OD-A14: the ask to B1 | **deferred** (performance): roadmap OD-A14, triggered when Phase 4's first NPC waits on it |
| N-3 (open): per-NPC placement-change meter | B5 row | **deferred** (bio-faithful, set by the reader): B5 row at `phase1/agents`. IP §8's B5 list lacks it |
| C-S1 stop reasons not closed | IG §5: a closing row (`ok`) | **fixed** (wire integrity; the 1.3.5 probe shows each transport passes any stop string) |
| C-S2 rerun read point | IP §4.2: keyed to the log's terminal record | **fixed** for its two cases (wire integrity). The fold over-reaches: new NW1/NF-1, below |
| N-b validation at delivery | IP §2.6: `truncated(prefix, reason=validation)` | **fixed** (wire integrity) |
| N-c, N-d ownership of `failed(empty)` and `endpoints.yaml` | IP §2.6 cites §2.7; IP owns two files, IG owns `endpoints.yaml` | **fixed** (architecture) |
| N-e "never `LLMRouter`" | boundaries §8.1: "never calling" | **fixed** (architecture; 1.3.5 probe: any backend import loads the router module) |
| N-f guest-string list | IG §6 points to npcs §6.6 | **fixed** (wire integrity): IG §6 points to npcs §6.6 |
| N-g `open` field sources | IG §3: placement `id`, `transport_timeout_s` from `health` | **fixed** (wire integrity). New NW2 (no field names the model), below |
| N-h branch occurrence indices | as B2 | **fixed** (determinism) |
| D12 (open) registry row | boundaries §5.3: an "inference gates" row | **fixed** (architecture): the boundaries §5.3 row points to IG §9 |
| N4 (round 1, open) outcome and receipt words | IP §2.6: two vocabularies, stated | **fixed** (wire integrity): no field, record or message carries both vocabularies |
| N-i dangling until merge | #29 has merged (B36 resolves). The citation of #25's lesson stands until #25 merges, and IP §6.3 now carries the numbers. | **fixed** (executor): B36 and lesson 30 resolve |
| N-j decision table inside a design doc; checklist growth; OD-A14 `thinking` | OD-A14 and the draft now include `thinking`. The decision-table placement is a question for the owner and for `phase1/docs-contracts`, whose restructure covers every design document's §0. The checklist is a plan, so the design no-grow rule doesn't apply to it. | **fixed** (architecture): IP §0 is a pointer, `lint_contracts` is clean, OD-A14 has `thinking`. Checklist leg **rejected**: O42 exempts the checklist |
