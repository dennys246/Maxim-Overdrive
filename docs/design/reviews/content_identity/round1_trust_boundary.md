# Content identity, round 1: Trust boundary

Scope: commit c6ceb28 on `phase1/content-identity-review` against base 27a36da. Read: `docs/code_review.md` (Trust
boundary lens, "Design reviews"), CLAUDE.md, the brief `docs/plans/next_steps/content_identity_review.md`, the full
diff (`ip_and_licensing.md` §1–§7, `boundaries.md` §6.2–§6.3, the review README, `checklists.md` "Content identity",
`6c_intent_log.md`, `roadmap.md`), and as needed `ip_marketplace.md` §5, `subcell_solids.md` §11.2,
`generation_harness.md` §8 and its verdict file, `client_rendering.md` §4.1, `tile_and_client.md` §2.1 and §3.3,
`sim_core.md` §9, and `src/simcore/core/` `imagination.py`, `digest.py`, `schema.py` (`Real`), `scene.py`, `grid.py`,
`topology.py`. Ran Python against the worktree's `.venv`, read-only (below, under T3).

Reviewer: Trust boundary lens. Every boundary a `SpecId`, a spec, or a provenance or licence value crosses: LLM
output, client, file, save, checkpoint, wire.

## What holds

Checked and not raised:

- **int vs float, -0.0.** Stage 1's typed form holds every coordinate as a Python `float` (`schema.Real` via
  `finite_real`), and `digest.canonical` writes -0.0 as 0.0. Run: `{"min_m":[0,0,0],"max_m":[1,1,1]}` and
  `{"min_m":[0.0,-0.0,0],"max_m":[1.0,1,1],"name":null}` with `kind` omitted gave one digest. Hashing the typed form,
  not the raw payload, is the right choice, and the checklist's `1`/`1.0` test pins it.
- **Unicode in names.** Names are left out of the hash, so a homoglyph name (`crаte`, Cyrillic а) gets the same id as
  `crate` (run). That is what "by content alone" means. Names still pass `_named` (the region rule and
  `identity_key`) before anything is stored.
- **Non-finite numbers and odd types** never reach the digest: stage 1 refuses them, and `canonical` raises a
  `TypeError` on any exact type it doesn't know.
- **The `imagine` record carries no id or provenance field**, and 6c's checklist refuses a record that does, as an
  unknown field. That shuts the LLM's and the client's direct route to forging either.
- **The store's key space is bounded at run time.** Region ids are never reused (`grid.py`: "never reused (no region
  is removed)"), so "a destroyed region's entry stays" plus "one entry per region at most" caps the live store at
  `MAX_REGION_ID` (65,535) entries.
- **Never a percept** (item 7) is right for the Trust boundary too: it keeps the host's metadata off the agent channel.

## Findings

### T1 BLOCKER: "derived, never input" is false for any placement older than the current segment

**Anchor:** `ip_and_licensing.md::§6 items 2, 3, 4, 5`; `boundaries.md::§6.2 "Derived, never input"`; the README's
"Why no header slot for the store".

**Defect.** §6.2 now lists "spec ids and provenance" as values that "replay recomputes", and item 2 says a stored id
is "recomputed on load and a mismatch refused". Only half of what a save holds can be recomputed:

- A store entry's `SpecId` can be recomputed from its content. Item 3 stores the content.
- The **region → `SpecId` binding** can't. The store keeps content without names and without `origin_m`, so nothing
  on load ties region "blade" to entry X rather than entry Y. The cells can't settle it either, since damage carves
  them.
- A **provenance record** (origin, actor, tick, licence) for a placement made before the restored segment can't be
  recomputed at all. The `imagine` record that produced it lives in an earlier segment, and the restored segment
  replays from the checkpoint, not from the root.

The header's "restored state's digest" doesn't close this. The host computes that digest from the state it has just
loaded, so it proves the segment replays from that state, not that the state's provenance is true. The README treats
"covers" as if it meant "verifies".

**Failure scenario.** A save from session 1 holds region `sign` (imagined by actor 4 at tick 900) and region `crate`
(authored). Someone edits the saved provenance: `sign` becomes `authored`, actor none, tick 0, or keeps `imagined`
with another actor and tick 12. Or they point `crate`'s binding at `sign`'s `SpecId`. Then:

1. On load, every store entry's id recomputes and matches.
2. The restored segment names the digest of this edited state, and replay from it passes bit for bit.
3. Nothing refuses. "Who made it first", the one thing provenance exists to answer (§4's table), is now whatever the
   save says.

Once saves are shared, or once Phase 8 trusts provenance for takedowns, this is the forgery route.

**Why BLOCKER.** It is a contract claim in §6.2, the intent-record contract 6c builds against, and step 9's save
freezes on it. The fix is a contract choice, not a mechanism:

- either a save carries the log chain back to the root, and loading re-derives the binding and provenance (§6.2's
  claim then holds, at a cost in save size and load time);
- or provenance and the binding are named as attested state, saved and digested, with §6.2's line narrowed to the
  current segment and the trust they get stated.

Unverified; the author chooses.

### T2 BLOCKER: the provenance record's creator is a session-scoped `actor_id`, but §6 says actor ids are the world's

**Anchor:** `ip_and_licensing.md::§6 item 4` ("Actor ids are a world's own, so priority holds within one world");
`tile_and_client.md::§2.1 Identity`.

**Defect.** `tile_and_client.md` §2.1 says `actor_id` is **session-scoped**, and save v0 maps each body to a
persistent `body_key`. `tile_and_client.md` §3.3 says `actor_id` comes from the session token. Item 4 takes the
creator from the `imagine` record's `actor_id` and rests its priority claim on actor ids being the world's own. They
are not. Across a restore, which opens a new segment and new sessions, the same integer names a different body.

**Failure scenario.** In session 1, guest Alice (actor 3) has an object imagined at tick 900, and the world is saved.
In session 2 the world is restored and Bob joins first, so he gets actor 3. Every saved provenance record that names
actor 3 now points to Bob. If the record stores the raw `actor_id`, Bob inherits Alice's priority. NPCs share the
problem: an agent's `actor_id` is reassigned per session too.

**Why BLOCKER.** It is a false premise in the contract, about a field step 9's save freezes. The contract has to say
which identity the record holds (`body_key`, or a world-scoped creator id) and where the session-to-persistent
mapping happens. That interacts with T1: a derived actor is only as good as the mapping it is derived through.

### T3 SHOULD-FIX: the hash isn't quantized, so "a re-upload is spotted by hash" is defeated at no cost

**Anchor:** `ip_and_licensing.md::§6 item 1`; `ip_and_licensing.md::§4` (the table row "spotting re-uploads by
hash").

**Defect.** The hashed form is the typed floats as given, and primitive coordinates have no micrometre rule (only
scene extents do, `geometry.whole_micrometres`). Item 1 also hashes parts relative to an `origin_m` that the producer
chooses, and hashes primitives in order. So one placed object has unboundedly many ids. **Verified** with the
worktree's `.venv`, parsing through `imagination.parse` and digesting the typed form without names:

- **Moving the split between origin and parts.** A box from (0,0,0) to (1,1,1) at origin (1,1,0), and a box from
  (1,1,0) to (2,2,1) at origin (0,0,0), give `placed` equal and the ids different.
- **One ulp.** `max_m` x of 1.0000000000000002 is accepted by stage 1, voxelizes the same, and changes the id.
- **One micrometre.** 1.000001 is also accepted and also changes the id.

**Failure scenario.** A copier, a guest once `imagine` reaches the wire, or an LLM told to "make one like that"
re-places an existing object with a 1-ulp change. It gets a fresh `SpecId` with empty parents, and its provenance
record is the earliest for "its" id. Exact-hash detection and the store's dedup both miss it, and §4's priority
claim goes to the copier. The checklist's "one object at two origins has one id" test passes only because it keeps
the parts fixed. It doesn't cover the case where the producer chooses the split.

**Proposed fix (unverified).** Either hash a canonical geometric form (whole micrometres, as F13 already rules for
grid lengths, with a refusal or snap at stage 1), or cut the claim to "an exact re-upload only" in §4 and §6.1. The
second is honest at no cost. The first changes stage 1.

### T4 SHOULD-FIX: no reader budget for the spec store or provenance in a save or checkpoint

**Anchor:** `ip_and_licensing.md::§6 item 3`; `boundaries.md::§5.4` (budgets before allocation); the checklist's
"Step 9" bullet.

**Defect.** Item 3 bounds the store by a runtime invariant ("one entry per region at most"), and the checklist tests
that invariant on a live world. The save reader, the store's only untrusted-input path, is given no caps it checks
before allocating. Those caps would be:

- the entry count (at most `MAX_REGION_ID`, and at most the regions the same save declares);
- primitives per entry (1 for an authored region, since `grid.paint` refuses a second primitive with a taken name;
  the imagine budget's `max_primitives` for an imagined one, `Whole(1, 4096)` once per-actor budgets exist);
- provenance records (at most one per region);
- the parents list (empty in v0, so a non-empty list is a refusal, not a length).

**Failure scenario.** A crafted save declares 10⁷ store entries, or one entry of 10⁶ primitives, or a provenance
record with a 10⁶-element parents list. Step 9's reader builds the typed form, and with it the full-grid masks if
it voxelizes to recompute, before any cross-check against the region table runs. The result is memory exhaustion on
load. §5.4's rule exists to prevent exactly this, and the contract doesn't name the numbers that step 9's gate-registry
row would hold.

**Trigger:** step 9, and step 7 if a checkpoint can be loaded from outside the process.

### T5 SHOULD-FIX: the contract names the wrong writer for the store, and says nothing on rollback

**Anchor:** `ip_and_licensing.md::§6 item 3` ("set once, when construction or `imagination.judge` names it").

**Defect.** `judge` names nothing and writes nothing: its docstring says "It writes nothing, so it serves both stage
2 … and `validate`, on any grid at rest". Naming happens in Topology's batch, inside the tick's window, and a tick
can still roll back. The contract doesn't say:

- that the store entry and the provenance record are written in the same batch as the region's name;
- which declared writer writes them (the field registry, `sim_core.md` §5.1);
- that a window rollback restores them.

**Failure scenario.** Step 7 hooks the store write where §6 says, next to `judge`, or in the applier after stage 2
passes. A later failure in the same tick rolls the window back, the region is never named, and the store keeps an
entry and a provenance record for a placement that never happened. That record could be an `imagined` provenance
with an actor and tick, for content that's in no region. `validate` also calls `judge` on grids at rest for the
generator, so a write hooked there would add store entries from offline scoring runs.

**Trigger:** step 7. Mechanism, so it can move to the checklist with the writer named in §6.

### T6 SHOULD-FIX: the closed licence and origin vocabularies have no reader, no refusal code and no registry entry

**Anchor:** `ip_and_licensing.md::§6 item 4`; `checklists.md::"Step 7, provenance"`; `ip_marketplace.md::§5`.

**Defect.** Four problems:

- **The test can't fail.** "Which the reader refuses any other": in v0 every provenance field is derived (item 4),
  so step 7 has no reader. The checklist's step 7 test, "any other licence value is refused", has no input path to
  inject one, and a test with nothing to refuse can't fail. The first reader is step 9's save reader, and the test
  belongs there.
- **`origin` is half-closed.** The contract never says that origin is closed too, or that `licensed` ("later") is
  refused in v0.
- **No refusal code.** Neither vocabulary names one (`refusals.py`).
- **Not registered.** Neither carries a `<!-- contract: -->` marker. `ip_marketplace.md` §5 already restates the
  licence rule ("holds one value today … the reader refuses unknown values"), the restatement B36 and
  `lint_contracts.py` exist to stop.

**Failure scenario.** Step 9's save reader holds `licence` to its one value but reads `origin` as free text. A save
then marks imagined content `origin: licensed`, a value Phase 8's grant check would later trust. Or the licence set
gains a second value in one document and not in the other.

### T7 SHOULD-FIX: a `SpecId` carries no spec version, so "never compared across versions" can't be enforced

**Anchor:** `ip_and_licensing.md::§6 items 1–2`; `subcell_solids.md::§11.2`; `generation_harness.md::§8` and its
verdict file.

**Defect.**

- **Item 1 is false while v0 is current.** It says the spec is "migrated to the spec format's current version first,
  so `version` is hashed". v0 is "an unversioned `{name, primitives}`" (`subcell_solids.md` §11.2), so until spec v1
  lands nothing version-like is hashed.
- **The rule has no handle.** Every id, whichever version it was derived under, is a bare `sha256/c14n-1:<hex>`.
  That includes the spike's frozen v0 function (`generation_harness.md` §8) and step 7's function. Item 2's "ids from
  different spec versions are never compared" therefore has nothing a reader can check.
- **One namespace, two frames.** Imagined ids (relative to an origin) and scene ids (world coordinates) share one
  namespace. A scene box and an imagined box at origin 0 share an id while meaning different things.
- **Ids are persisted outside the world.** A recompute on load saves the world (item 2) but nothing else that stores
  ids: the harness's verdict files are "keyed per spec on the SpecId", and §4's re-upload and takedown lists are hash
  lists.

**Failure scenario.** A takedown or blocklist built from v0 ids silently stops matching after the v1 bump, so blocked
content returns with no error. Or a verdict file written by the spike's v0 function is looked up with step 7's ids;
the shapes match, and a reader can't tell that the comparison is one item 2 forbids.

**Proposed fix (unverified):** put a domain and the spec version in the hashed form, or in the id's text, so a reader
refuses a mismatch by name. That is the same discipline `check_digest` applies to schemes.

### T8 NIT: verdicts that depend on names must never key on `SpecId` alone

**Anchor:** `ip_and_licensing.md::§3` and `§6 item 1`.

Names are out of the id, but §3's lexicon pass reads the name. An IP-gate pass, or a takedown, keyed on the `SpecId`
alone would pass "Mickey's ears" because "hat" passed, or take down every innocently named copy of one geometry. The
harness's verdict file already keys on (SpecId, name); §6 could say so once, as the rule. Trigger: Phase 6's IP gate.

### T9 NIT: optional keys in v1 need one canonical form

**Anchor:** `ip_and_licensing.md::§6 item 1`; `subcell_solids.md::§11.2` (`role?`).

v0 has no optional key in the hash: `name` is excluded and `kind` defaults in the typed form (verified above). v1
adds `role?`. If its typed form keeps "absent" apart from an explicit default, one spec has two ids. Trigger: the
step that builds spec v1. A checklist line, "absent and explicit-default give one id", covers it.

### T10 NIT: a guest can use `welcome`'s spec ids as an oracle

**Anchor:** `client_rendering.md::§4.1` (the region map with each region's spec id).

A guest who gets a region's `SpecId` can confirm a guess at its exact authored geometry and material (floats to the
ulp), well below the snapshot's resolution. With T3's quantization this mostly goes away. Without it, either decide
this is acceptable or say why a guest needs the id. Trigger: step 7, where the region map is built.

### T11 NIT: priority within one tick is undefined

**Anchor:** `ip_and_licensing.md::§6 item 4` ("earliest tick").

Two placements of one `SpecId` can apply in the same tick, and "first" by tick is a tie. §6.2's ordering key
`(apply_tick, kind_rank, apply_us, actor_id, seq)` is a total order and could be named as the priority order. Without
it, a tool reading the provenance picks a winner of its own.

## Summary

| Id | Severity | Label |
|---|---|---|
| T1 | BLOCKER | The region binding and older provenance can't be recomputed after a restore or save, so "derived, never input" is false |
| T2 | BLOCKER | The creator is a session-scoped `actor_id`, not a world identity |
| T3 | SHOULD-FIX | The hash isn't quantized: a 1-ulp change or a new origin split gives a new id (verified) |
| T4 | SHOULD-FIX | No reader budgets for the store or provenance in a save or checkpoint |
| T5 | SHOULD-FIX | The store is written by `judge` (a non-writer), with no batch or rollback rule |
| T6 | SHOULD-FIX | The licence and origin vocabularies have no reader, code or registry entry; step 7's test can't fail |
| T7 | SHOULD-FIX | A `SpecId` carries no spec version or domain; item 1's "version is hashed" is false under v0 |
| T8 | NIT | Name-dependent verdicts key on (SpecId, name) |
| T9 | NIT | v1's optional keys need one canonical form |
| T10 | NIT | `welcome`'s spec ids are a geometry oracle for guests |
| T11 | NIT | Priority within one tick is undefined |
