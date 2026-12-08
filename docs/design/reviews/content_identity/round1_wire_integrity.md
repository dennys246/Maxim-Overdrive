# Content identity, round 1: Wire integrity

Scope: commit c6ceb28 on `phase1/content-identity-review` against base 27a36da (`git diff 27a36da..c6ceb28`). Read:
`docs/code_review.md` (Design reviews, Wire integrity), the brief `docs/plans/next_steps/content_identity_review.md`,
`docs/plans/next_steps/6c_intent_log.md`, the diff, `boundaries.md` §2–§6.4 (stale-name scan), `client_rendering.md`
§4.1, `tile_and_client.md` §2.1 and §3.3, `sim_core.md` §6, §9, §12–§14, `subcell_solids.md` §3.1, §11.2, §11.4, §12,
§13, `generation_harness.md` §2, §7, §8, `docs/roadmap.md` (Phase 1 bullets, rows 5a, 6, 6c, 7, 9),
`docs/plans/checklists.md` (Step 7, Step 9, Content identity), and in code `simcore/core/imagination.py`, `intents.py`,
`checkpoint.py`, `tick_digest.py`, `simulation.py` (`restore`, `_state_members`), `scene.py`, `grid.py` (`paint`),
`topology.py`, `schema.py`'s declared `Format`s, and `spikes/specgen/geometry.py::spec_id`. Ran: `grep` for `Format(`
across `src/` (no spec format is declared), word counts of `ip_and_licensing.md` and `boundaries.md` at both commits
(1,580 and 10,750 at both: the README's budget claim holds).

## The contract table

| Contract | Producer (before → after) | Consumer (before → after) | What the consumer gets |
|---|---|---|---|
| `intent_log` header: spec format version | none → none in code (6c told to write it) | 6c's replay reader; later every log reader | a slot with no source value (W1), and no stated rule for a mismatch (W2) |
| header: a restored segment's starting digest | none → "the restored state's digest" (§6.3) | 6c's replay reader | a value no function computes and §9 doesn't define (W3) |
| `SpecId` | spike `spec_id` (raw dict, v0) → §6 item 1 (typed, migrated) | step 7's store, `welcome`, generation harness §8, IP gate | a rule that presumes a versioned spec format that doesn't exist before S1 (W7) |
| region → `SpecId`, provenance | none → world state, digested and checkpointed (§6 item 3, 4) | §9 tick digest, `Checkpoint`, `welcome`, step 9's save | no named digest member, no checkpoint field, no request field (W6) |
| provenance creator actor | none → the `imagine` record's `actor_id` | per-tick digest, step 9's save | a session-scoped id persisted across sessions (W4) |
| stored `SpecId` on load | none → recompute and refuse a mismatch (§6 item 2) | step 9's loader | refusal of every save written before a spec format bump (W5) |
| `welcome` region map spec id | `client_rendering.md` §4.1 (already listed) → unchanged | the Godot client | a string, owned by §6 item 1; protocol v0's shape is ready |
| `imagine` record fields | 6b's `LogRecord(params=Imagine)` → unchanged (no `SpecId` field) | 6c's writer and reader | as built; 6c's checklist test for an extra field is consistent with `intents.py` |
| `generation_harness.md` U7, U11 references | `ip_and_licensing.md` item 4, §6.2 → renumbered | the harness's build | pointers to the wrong item and to nothing (W8) |

## Findings

### W1 BLOCKER: the 6c header's spec format version has no producer at 6c

Anchor: `docs/plans/next_steps/6c_intent_log.md::Scope 3` and `::Files you may touch`; `boundaries.md::§6.3 Every
version`; `ip_and_licensing.md::§6 item 5`.

Defect. 6c is told to write "the spec format's version" into the v0 header, and the checklist's 6c test refuses a log
recorded under another. No spec format or spec version exists in code: `imagination.py` reads `SPEC_KEYS =
{name, primitives}` with no `version` key, and `grep Format( src/` finds the scene, limits, materials, chemistry,
recipe and rig formats, no spec. The `Format` that would carry the version, "spec v0 as the one named format read
without a version key" in `schema.py`, is a `subcell_solids.md` §12 row that is not marked S0-applied, so it belongs to
S1 or later, and the roadmap schedules no S1. The same commit removes `imagination.py` from 6c's file list, and
`schema.py` was never on it. So 6c can only write a literal in its new host log module.

Failure scenario. 6c writes `spec_format: 0` from a constant in `simcore/host`. S1 later declares the spec `Format` at
version 1 in `imagination.py`. Nothing ties the log writer's literal to it, so logs written after S1 still say 0 while
their `imagine` params are v1 typed specs; a reader trusting the header reads v1 records as v0 (refused or
misparsed), and the header never refused anything it was meant to. Two owners of one version number, and the second
one is a host literal.

Proposed fix (unverified): name the producer and its step. Either 6c declares the spec `Format` v0 (the named
unversioned exception) beside `SPEC_KEYS`, with `imagination.py` and `schema.py` back on its file list, and the header
reads `SPEC.version` from it; or the slot is reserved (named, no value) until the step that declares the format.

### W2 SHOULD-FIX: the slot's meaning on a mismatch contradicts `subcell_solids.md` §11.2's migration

Anchor: `docs/plans/checklists.md::Content identity, 6c`; `subcell_solids.md::§11.2`; `boundaries.md::§6.3 A content
mismatch`.

Defect. The checklist makes a spec-version mismatch a content mismatch, refused. `subcell_solids.md` §11.2 says v0
specs stay readable by migrating to v1. The `imagine` record's `params` is the typed v0 `Imagine`, so the header
version is what tells a reader which form the records are in, which is a reason to migrate, not to refuse. The same
number also fixes which form `SpecId` hashes (§6 item 1), a second meaning. The design doesn't say which one the
slot is.

Failure scenario. S1 lands v1. Every 6c-era log, the first replay golden included, is refused by the header check
rather than read through the v0 → v1 migration, so the golden must be regenerated even though no world byte changed,
and every bug-report log from before S1 is unreadable. Under CLAUDE.md's format rule a break needs a migration or a
bump; this one gets neither, only a refusal the design didn't intend.

Proposed fix (unverified): state the slot as "the spec format version this log's `imagine` records are written in";
the reader migrates a known older version and refuses an unknown one, and `SpecId`s are recomputed under the current
version (W5 is the same question for saves).

### W3 SHOULD-FIX: "the restored state's digest" is undefined, and its slot may be ruled reserved

Anchor: `boundaries.md::§6.3 The log's root id and the segment number`; `ip_and_licensing.md::§6 item 5`;
`6c_intent_log.md::First, a contract question` and `::Scope 3`.

Defect. No digest of a state exists to name. A `Checkpoint` carries members 1–4's digests (`checkpoint.py`,
`members`), not a combined value; the per-tick digest (`sim_core.md` §9, `tick_digest.combine`) also hashes the
per-tick members `records` and `pilots` (`tick_digest.PER_TICK`), which `Simulation._state_members` drops from a
checkpoint. So the live log's last `tick_digest` line before a save is not reproducible from the checkpoint, and §9
defines no "state digest". Separately, 6c's own first step asks the owner whether the root id and segment are carried
or only reserved in v0; §6 item 5's argument for no store slot ("a restored segment starts from the restored state's
digest, which covers them") holds only if that slot is carried. Scope 3 lists the starting digest as required while
the owner question may reserve its parent.

Failure scenario. 6c computes the segment's starting digest as `combine(tick, topology_version, checkpoint.members)`
(scheme `sha256/raw-1`, no records member); a later validator compares it with the previous segment's final
`tick_digest` line, which includes records, and every restored replay is refused. Or the owner reserves the segment
slot in v0, and a restored segment pins nothing, so from step 7 a store or provenance difference in the restored state
isn't caught at the header, only at the first tick digest, if the store is a member at all (W6).

Proposed fix (unverified): define the value in `sim_core.md` §9 (for example, `combine` over the carried members at the
checkpoint's tick, under its own scheme tag), and make carrying the segment and its starting digest a precondition
of item 5 that 6c's owner question can't reserve away.

### W4 BLOCKER: provenance's creator actor is a session-scoped id, persisted

Anchor: `ip_and_licensing.md::§6 item 4` ("creator actor ... Actor ids are a world's own"); `tile_and_client.md::§2.1
Identity`; `checklists.md::Content identity, Step 7 provenance` and `::Step 9`.

Defect. Item 4 sets the creator to the `imagine` record's `actor_id` and says actor ids are a world's own.
`tile_and_client.md` §2.1, the owner, says `actor_id` is session-scoped, and save v0 maps bodies to a persistent
`body_key`. Step 9's checklist ("Names, not positions") remaps index columns by name lists, and provenance's actor
column is in neither list. The record is world state, digested per tick and saved (item 3, Step 9's test).

Failure scenario. In session 1, actor 3 imagines a crate; provenance stores `actor 3`. The world is saved and loaded
into session 2, where actor 3 is a different body (or a guest). The crate is now credited to whoever holds id 3,
priority "within one world" (item 4, §7) is wrong, and a takedown or attribution keyed on it hits the wrong player.
Save v0 freezes the column, so fixing it costs a save migration, the exact cost O118's review exists to avoid.

Proposed fix (unverified): store the persistent identity the save already defines (`body_key`, or a player key once
one exists), or state that the column is remapped by name at load like the other index columns, and correct the
"world's own" sentence.

### W5 SHOULD-FIX: recompute-and-refuse on load contradicts re-derivation on a format bump

Anchor: `ip_and_licensing.md::§6 item 2`; `checklists.md::Content identity, Step 9` and `::The step that builds spec
v1`.

Defect. Item 2 says a stored id is recomputed on load and a mismatch refused, and also that a spec format bump
re-derives every id without a migration. Item 1 hashes the spec migrated to the *current* version, so after a bump
the recomputed id differs from every id stored before it by construction.

Failure scenario. Step 9 ships save v0 with the store's ids, written under spec v0. S1 lands v1. Loading any older
save recomputes each id under v1, finds every one different, and refuses the save. The checklist's two tests (Step
9's refuse-a-mismatch, spec v1's "a v0 spec's id is its migrated v1 form's") each pass alone and together refuse
every pre-S1 save.

Proposed fix (unverified): either the save holds content only and ids are always derived (nothing to mismatch), or the
comparison is made under the spec version the save records. Which is a design choice; it is the same question as W2.

### W6 SHOULD-FIX: step 7's store reaches the digest, the checkpoint and Topology through no named contract

Anchor: `ip_and_licensing.md::§6 item 3`; `sim_core.md::§9 Members`; `checkpoint.py::take`;
`topology.py::NameRegion`; `checklists.md::Content identity, Step 7`; `roadmap.md::row 7`.

Defect. Item 3 makes the store world state "saved, checkpointed and digested per tick as registry tables", built at
step 7. Three consumers are not named:
- **The digest.** `sim_core.md` §9's member list is closed (members 1–6). Neither a new member nor a new column in
  member 4 (`regions`) is specified, nor its place in the order. `subcell_solids.md` §11.4 shows the precedent: it
  names its members and their place.
- **The checkpoint.** `Checkpoint.regions` is `RegionEntry(id, footprint, solid)`; 6a's `Simulation.restore` rebuilds
  regions from it. No step 7 test says a checkpoint carries the region's `SpecId` and provenance.
- **The writer.** Item 3 says the id is set "when construction or `imagination.judge` names it", but `judge` writes
  nothing; `Topology` applies `NameRegion` and `Paint(region=...)`, whose fields carry no `SpecId` today. The request
  contract change and the field registry's writer column aren't named.

Also, roadmap row 7 says its work is "checklists.md's Step 7"; the content-identity tests live in another section that
row 7 and row 9 don't point to, and this branch's file list can't change those rows.

Failure scenario. Step 7 adds a `spec_id` to the grid's region table and `welcome`, and digests it in member 4, but
`RegionEntry` isn't extended. `Simulation.restore` from a checkpoint rebuilds regions without ids; its member check
then refuses every checkpoint (if the id is digested) or, if it isn't, replay from a checkpoint passes with every
`SpecId` lost and `welcome` after a restore sends none. A step-7 session reading only "Step 7" never sees the
content-identity tests.

Proposed fix (unverified): name the digest member and its order (an owner edit to `sim_core.md` §9 at step 7), add
"a checkpoint round-trips the store and provenance" to step 7's tests, name the request field, and add a one-line
pointer from the checklist's "Step 7" and "Step 9" sections to "Content identity".

### W7 SHOULD-FIX: `SpecId`'s form is undefined before S1, and for authored regions

Anchor: `ip_and_licensing.md::§6 item 1`; `generation_harness.md::§8`; `subcell_solids.md::§11.2`.

Defect. Item 1 hashes "a spec's typed form after stage 1, migrated to the spec format's current version first, so
`version` is hashed". At step 7, unless S1 has landed (unscheduled), there is no versioned form, no migration and no
`version` key: the typed form is `Imagine(name, origin_m, primitives)` with `Box`/`Cylinder` dataclasses. For a scene
region (one named primitive, `grid.paint` refuses a repeated name) there is no spec at all: scene primitives are read
by `SCENE`, not by a spec reader, so "the keys the spec reader accepts" doesn't apply, and S1 adds `role: inert` to
scene primitives without saying whether it is hashed. `generation_harness.md` §8 requires one implementation shared by
the harness, scorer and IP gate.

Failure scenario. Step 7 hashes imagined objects from `asdict(Imagine.primitives)` and scene regions from the
SCENE-read dict (with `kind`, without `role`); the two forms differ for the same box, so an imagined crate never
matches its authored twin's content, and the harness's own function (built to §8's v1 form) disagrees with the
world's. `welcome` goldens freeze ids from whichever form step 7 picked, and S1 changes them all.

Proposed fix (unverified): state the hashed form for v0 (and for a scene region as a one-part spec) in item 1, or
make step 7 wait for the spec `Format` (W1's producer).

### W8 SHOULD-FIX: `generation_harness.md` points at renumbered or vanished items

Anchor: `generation_harness.md::§7 U7` ("`ip_and_licensing.md` item 4") and `::§7 U11` ("Offline-batch provenance
is `ip_and_licensing.md` §6.2's to define, before any shipped prop").

Defect. Item 4 is now provenance, not region identity on the wire (that is item 3 and `client_rendering.md` §4.1).
Item 2 is now "Derived, never input" and defines no offline-batch provenance. Item 4's derivation ("every field
follows from the scene or the `imagine` record") has no case for a shipped pre-generated prop, which
`generation_harness.md` §2 says enters through the imagination path when its scene is built: no record, origin
neither plainly `authored` nor `imagined`, and its generation inputs (job digest, model) not derivable at all.

Failure scenario. The harness build follows U11 to §6.2, finds nothing, and either invents a provenance record outside
§6 (a second owner) or ships props whose provenance claims `authored`, losing the generation chain the IP gate and a
takedown need.

Proposed fix (unverified): fix both pointers, and either give shipped props a provenance case in item 4 or record
the hole as deferred with U11's trigger.

### W9 NIT: stale `place` and `imagination.spec` names survive in dependent files

Anchor: `boundaries.md::§5.3` gate table ("`place` as stage 2"), `::§4.1` ("`imagination.place`, marked for PR 4b"),
`::§2–§3` (`imagination.spec`, `place` as the writer; history, possibly intended); `sim_core.md::§13`
("`imagination.place` as the intent's stage 2"); `generation_harness.md::§2, §5, §7` (U1, U1c, U2: `place`,
`simcore.core.imagination.place`); `docs/plans/long_term_features.md` ("the spec `place` accepts");
`spikes/specgen/geometry.py::spec_id` (docstring cites "§6 item 1" for a rule item 1 no longer states).

Defect and scenario. `place` no longer exists (6b: `parse`, `judge`, `validate`). A reader following the §5.3 gate
table or §13 looks for a function that isn't there; ip_and_licensing §3's gate now sits at `imagination.judge`, and the
table still says `place`. The spike's docstring is frozen code (§8: stage 1 only), so it needs a "rule as of
2026-11-17" note at most. `boundaries.md` outside §6.2–§6.3 is outside this branch's file list; these go to whichever
branch next owns those sections.

### W10 NIT: "no message carries a `SpecId` a reader trusts" is false for two readers it names elsewhere

Anchor: `ip_and_licensing.md::§6 item 2`; `client_rendering.md::§4.1 welcome`; `generation_harness.md::§7 verdict
file`.

`welcome` carries each region's `SpecId` without the content, so the client trusts it and cannot recompute it; the
harness verdict file is keyed on `SpecId`. Neither is a defect in itself; the sentence should be scoped to the world's
own readers (save, log, checkpoint) so a later reviewer doesn't read it as forbidding `welcome`'s field.

### W11 NIT: two world tables will hold a region's authored primitives from S1

Anchor: `ip_and_licensing.md::§6 item 3`; `subcell_solids.md::§3.1 region_geometry`.

From S1, `region_geometry` (keyed `region_id`, `primitive`, µm) and the spec store (`SpecId` → content, metres) both
hold each region's authored primitives, both digested and saved. Nothing says which is the truth or that they agree;
a µm rounding in one and metres in the other is the obvious way they drift. Neither section names the other.

## Freeze readiness

- **`intent_log` v0 (6c):** not ready. The spec version slot has no producer (W1) and no mismatch rule (W2); the
  segment's starting digest has no definition and may be reserved (W3). The "no `imagine` field" ruling matches 6b's
  `LogRecord` as built.
- **Protocol v0 (step 7):** the shape is ready (`welcome` already lists the spec id); the values it freezes in goldens
  depend on W7.
- **Save v0 (step 9):** not ready: the creator column is session-scoped (W4), and recompute-and-refuse refuses every
  save across a spec bump (W5); the store's checkpoint path is unnamed (W6).

## Counts

2 BLOCKER (W1, W4), 6 SHOULD-FIX (W2, W3, W5, W6, W7, W8), 3 NIT (W9, W10, W11).
