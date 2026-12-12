# Content identity, round 1: Determinism and replay

**Scope.** Commit c6ceb28 on `phase1/content-identity-review` against base 27a36da (`git diff 27a36da..c6ceb28`).
Read: `docs/code_review.md` (Design reviews; the Determinism and replay lens), CLAUDE.md (Determinism, Replays are
first-class), the brief `docs/plans/next_steps/content_identity_review.md`, `docs/plans/next_steps/6c_intent_log.md`,
the diff (`ip_and_licensing.md` §6, `boundaries.md` §6.2–§6.3, `checklists.md` "Content identity", the review README,
the roadmap), `sim_core.md` §6, §7, §9, §12, §14, `subcell_solids.md` §2.1 and §11.2, and the code:
`simcore/core/digest.py`, `tick_digest.py`, `checkpoint.py`, `simulation.py` (`restore`, `checkpoint`),
`imagination.py`, `scene.py`, `fields.py`, `topology.py`. Ran read-only Python against the worktree's `.venv` (below).

**Checked and sound.** SpecId over the typed stage-1 form is deterministic: `parse` types every coordinate as a
float, so `1` and `1.0` in a raw payload give one canonical text (verified: two `parse` calls, one with ints at origin
(0,0,0), one with floats at origin (5,0,0), give equal `canonical` text of their primitives' fields without `name`;
the typed form keeps `kind` as a field, and `canonical` refuses a raw `Box`, so the contract's "typed form" needs a
mapping step, which `dataclasses.asdict` gives). `repr` floats are platform-independent in CPython, and -0.0 folds to
0.0. Deriving the actor and tick from the `imagine` record reproduces the live values, since replay reads the same
records. Two placements of one object in one tick are ordered by the ordering key (`actor_id`, `seq`), names are
unique per world (`judge` refuses `name_taken` by Maxim's rule), and region ids follow naming order, so the live run
and the replay name the same regions with the same ids in the same order.

## Findings

### D1 SHOULD-FIX: "digested per tick as registry tables" has no owner and no mechanism

`ip_and_licensing.md::§6 item 3` (and item 5, which rests on it); `sim_core.md::§9`.

**Defect.** Item 3 says the store is "digested per tick as registry tables (`sim_core.md` §6)", and item 5 relies on
that for the restored segment. But the tick digest's member list is `sim_core.md` §9's, a closed, ordered list
(members 1–6), and the diff doesn't touch it. In code, `tick_digest.StateDigest.rest` hashes the digested cell fields
and three record members (`sources`, `source_exposure`, `regions`); registry tables have no digest path at all (the
fuel tables in `fields.py` are `reserved=True`, no storage, no writer, and §9 doesn't list them). So nothing says
where the store's member sits in the order, what its rows are (`SpecId` text? content?), what key rehashes it, or
whether it is a new member or a column of member 4 (`regions`).

**Failure scenario.** Step 7 adds the `SpecId` as a fifth column of the `regions` rows; another reading adds a
`spec_store` member after `regions`. The two give different tick digests for the same state, and both satisfy §6 as
written. Meanwhile item 5 tells 6c that a restored state's digest "covers" the store, a claim no section that owns
the digest makes, so 6c builds its header on it.

### D2 SHOULD-FIX: provenance is neither digested nor checkpointed, yet item 5 says the restored digest covers it

`ip_and_licensing.md::§6 items 4 and 5`; `checklists.md::Content identity` (step 7).

**Defect.** Item 3 makes the store digested state; item 4 says nothing of provenance's digest or its key, yet item 5
says the restored state's digest "covers them" (both). Item 4's "in v0 every field follows from the scene or the
`imagine` record" holds only for a replay from construction: after a restore, the `imagine` record of a
pre-checkpoint region lives in an earlier segment, or in a save from another session, so the segment can't derive it.
`checkpoint.Checkpoint` holds regions as `(name, id, footprint, solid)` only, and the step 7 checklist never asks
that the checkpoint and `restore` carry the store and the provenance records (only step 9's save does). Nor is a
provenance record's key stated (per region id? per name?), which a digest's row order would need.

**Failure scenario.** Live run: actor 3 imagines `crate2` at tick 40; a checkpoint is taken at tick 100; the session
restores it. With no provenance in the checkpoint, the restored world either has no record for `crate2` or derives one
as authored at tick 0 (`Checkpoint.world` builds a world that isn't authored, so neither path is defined). The member
digests still match, so `restore` adopts it, and every tick after compares equal while the provenance, the one thing
item 4 exists for, is wrong. With a hand-edited or buggy save naming actor 7, nothing refuses it.

### D3 SHOULD-FIX: "the restored state's digest" is undefined, and a digest isn't the state

`boundaries.md::§6.3` (the root-id bullet); `ip_and_licensing.md::§6 item 5`; the README's "Why no header slot".

**Defect.** The tick digest of tick t−1 combines every member, including the per-tick `records` and `pilots`
(`tick_digest.PER_TICK`), and a checkpoint deliberately carries only the other members' digests
(`Simulation.checkpoint` filters `PER_TICK`). So a restore can't recompute the live run's tick digest of t−1 from the
checkpoint, and no code or section combines members 1–4 into one "state digest". The value the segment names is
undefined. Separately, naming a digest identifies the starting state but doesn't supply it: §6.3's tier table says
tier 1 replays from "scene, header, log", which is not enough for a segment after a restore. It also needs the
checkpoint, which has no serialised form until step 9 (O113). The README calls the slot "sufficient". It is
sufficient only to refuse the wrong state, not to replay.

**Failure scenario.** 6c writes the live tick digest of t−1 into the segment header. The replay reader restores from
the checkpoint, can't rebuild the `records` member of t−1, and so can't compare. The checklist's 6c test ("replaying
it from another state is refused") gets written against whatever 6c improvises (say, `combine(t, version, members)`
without the per-tick members), and step 9's save then has to match that improvised value, which no design owns.

### D4 SHOULD-FIX: step 7's digest break reuses scheme `sha256/raw-1`, so one scheme name gives two digests

`ip_and_licensing.md::§6 item 3`; README "Why step 7 builds the store"; `sim_core.md::§12`;
`checklists.md::Content identity` (step 7).

**Defect.** Adding the store to the tick digest changes every tick's digest, tick 0 included (construction names
regions). The text records it "under `sim_core.md` §12" and regenerates goldens. But §12 is "which digests 5a breaks",
5a's own list. Its only general rule is that goldens change on a recorded change, and the record it means is §6.3's
header. A 6c log's header is unchanged by step 7: no content digest moves, and the spec format version doesn't. The
only header item that moves is the engine SHA, an environment item, which downgrades a replay to an outcome-class check
instead of refusing it. `digest.py`'s own principle is that a change of how a digest is made "is a new prefix that a
reader refuses by name, never a hash that silently stops matching". Step 7 under an unchanged `sha256/raw-1` breaks it.

**Failure scenario.** A bug report logged between 6c and step 7 is replayed after step 7. The header's content
matches, and every `tick_digest` line mismatches from tick 0. The reader reports a determinism failure (or, on the
engine-SHA environment mismatch, quietly downgrades), and nobody can tell a member-set change from real drift. The
committed 6c golden fails the same way, and "regenerate in a commit that names it" replaces the evidence instead of
refusing it by version. Proposed fix (unverified): step 7 bumps the tick digest scheme (the header already carries
it), so a `raw-1` log is refused by name and the old golden stays committed with a refusal test, per CLAUDE.md's
"Every format is versioned".

### D5 SHOULD-FIX: the store's writer is named as `imagination.judge`, which writes nothing

`ip_and_licensing.md::§6 item 3` ("set once, when construction or `imagination.judge` names it").

**Defect.** `judge` is a pure judgement. Its docstring says "It writes nothing, so it serves both stage 2 … and
`validate`", and the code confirms it. The region is named by `topology.NameRegion`, which `imagination.requests` hands
to the record's batch and `Topology` applies inside the tick's window. Item 3 names no declared writer for the store
(the field registry's writer column, `sim_core.md` §6), and the text points step 7 at the wrong site.

**Failure scenario.** Step 7 records `SpecId` → content where item 3 says, at `judge` in stage 2, outside the window's
commit and rollback. A later record in the same tick aborts the window (`Topology` refuses, or physics raises). The
tick rolls back and is retried at rest (`sim_core.md` §10, `StateDigest.rest` after a rollback), but the store keeps
an entry for a region that was never named. The retried tick's digest differs from an uninterrupted run's, "one entry
per region at most" breaks, and the same `validate` call on the spec generator's scratch grid would also write store
entries. The writer must be `Topology` and construction, declared, inside the window.

### D6 SHOULD-FIX: part-level keys are shared with the scene, so a scene change moves `SpecId` without a spec bump

`ip_and_licensing.md::§6 items 1 and 6`; `checklists.md::Content identity` (step 7, "derived from `SPEC_KEYS`").

**Defect.** The hashed content is "every key the spec reader accepts", but `SPEC_KEYS` is the top level only
(`{"name", "primitives"}`). The part-level keys (`kind`, `min_m`, `material`, …) are `scene.PRIMITIVE`'s, and
`primitives_from_data` is shared by scene files and specs ("Shared by scene files and imagined specs"). Item 6 ties
a key change to a spec format bump, but a scene-format change to a primitive's keys changes the spec reader's accepted
part keys and the hashed content with no spec change at all. The checklist's test reads `SPEC_KEYS` and can't see it.

**Failure scenario.** `subcell_solids.md` §11.2 adds `role: inert` to scene primitives at S1. If that lands in the
shared primitive schema, every imagined spec's typed parts gain `role` (or its default), every `SpecId` changes, and
the header's spec format version doesn't. A pre-S1 log replays with no refusal, and its digest (the store being
digested, D1) mismatches at the first `imagine` tick. That reads as nondeterminism.

### D7 SHOULD-FIX: the header's spec format version has no source in v0, and its refusal rule conflicts with §11.2's migration

`boundaries.md::§6.3` ("Every version: … spec format"); `ip_and_licensing.md::§6 item 1`;
`6c_intent_log.md::step 3`; `checklists.md::Content identity` (6c).

**Defect.** No spec `Format` exists in code. `Format(` is declared in `limits.py`, `materials.py`, `scene.py`,
`chemistry.py`, `fuel_catalogue.py` and `protocol/tiers.py`, never for specs. `SPEC_KEYS` has no `version`, and the
named v0 exception in `schema.py` that `subcell_solids.md` §11.2 describes isn't built. So 6c's slot has no value to
read except a literal. Item 1's "migrated to the spec format's current version first, so `version` is hashed" is
false while the current version is v0, which has no `version` key. Step 7 (well before S1) must then choose whether
to hash a synthetic `version: 0`, and two readings give two ids. The 6c checklist test refuses any log "recorded under
another" spec version as a content mismatch, but §11.2 defines v0 to migrate to v1. Either every pre-S1 log is refused
after S1 even though its specs migrate, or the comparison accepts readable versions, and then the replay re-derives
`SpecId`s over the v1 form, which differ from the live run's v0-form ids. Nothing says which.

**Failure scenario.** 6c writes `spec_format: 0` as a constant. S1 declares the spec `Format` at 1 with the v0
exception. If the header comparator holds the reader's current version, 6c's golden and every bug report is refused.
If it holds "a version this reader reads", the replay migrates each logged spec, hashes `version: 1` and `role`, and
the store member's digest mismatches the logged digests from the first `imagine` tick on.

### D8 SHOULD-FIX: a scene region's `SpecId` input is undefined, and the frame isn't in the hash

`ip_and_licensing.md::§6 item 1` ("a scene region's named primitives in world coordinates").

**Defect.** Item 1 defines the content through "the spec reader" and "the spec format's current version", but a scene
region is one named scene primitive (`scene.py`: `Paint(region=p.name)`, and `Topology` refuses a repeated region
name). It isn't a spec, so no spec version applies, and nothing says whether its hashed form is wrapped as
`{primitives: [...]}`, carries the scene format's version, or is the bare part. The hash also carries no frame tag. An
imagined object's parts are relative to `origin_m`, a scene region's are in world coordinates, and equal numbers hash
equally.

**Failure scenario.** A scene's `crate` is a wood box (0,0,0)–(1,1,1) m in world coordinates. An actor imagines a
wood box (0,0,0)–(1,1,1) m relative to origin (5,0,0). Under the `{primitives}` wrapping both get one `SpecId` and
share one store entry whose content (names stripped) doesn't say which frame it was in, so a reader that re-places
from the store puts one of them in the wrong place, and section 4's re-upload check matches unrelated objects.
Without a fixed wrapping, step 7 and step 9's loader (which "recomputes every `SpecId`") can choose differently, and
the load is refused as a mismatch.

### D9 NIT: `repr` floats split ids below the micrometre quantum

`ip_and_licensing.md::§6 item 1`; `subcell_solids.md::§2.1`.

**Defect.** Deterministic, but not stable in the sense item 1 implies ("same authored content"). Verified:
`parse` of a box with `min_m` x = `0.1+0.2` and one with `0.3` give different canonical texts
(`0.30000000000000004` vs `0.3`), while §2.1's quantum `rint(v·10⁶)` makes both 300000 µm, the same geometry to the
world. **Failure scenario:** an LLM regenerates a known object with float noise in the last place, and section 4's
hash match misses it. Whether v1 hashes the quantized form is §11.2's to decide, not this review's.

## Summary

| Id | Severity | Label |
|---|---|---|
| D1 | SHOULD-FIX | store "digested as registry tables": §9 not amended, no member, row or key defined |
| D2 | SHOULD-FIX | provenance neither digested nor checkpointed, and its key unstated; item 5's "covers both" is false |
| D3 | SHOULD-FIX | "restored state's digest" undefined (per-tick members aren't in a checkpoint); a digest doesn't supply the state |
| D4 | SHOULD-FIX | step 7's break keeps `sha256/raw-1`: same scheme, two digests; §12 is 5a's list |
| D5 | SHOULD-FIX | store writer named as `judge`, which writes nothing; must be Topology/construction inside the window |
| D6 | SHOULD-FIX | part keys are shared with the scene; a scene change moves `SpecId` with no spec bump |
| D7 | SHOULD-FIX | spec format version has no source in v0; refusing other versions conflicts with v0→v1 migration |
| D8 | SHOULD-FIX | scene region's hashed form undefined; no frame tag, so world and relative parts collide |
| D9 | NIT | `repr` floats split ids below the µm quantum |

No BLOCKER. Each SHOULD-FIX is a contract gap that 6c or step 7 would otherwise fill by improvising. D3 and D7 touch
what 6c's header carries, so they need settling before 6c freezes it.
