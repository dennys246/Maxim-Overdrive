# Content identity, round 1: Architecture

Scope: commit c6ceb28 on `phase1/content-identity-review` against base 27a36da (`git diff 27a36da..c6ceb28`). Read:
the brief (`docs/plans/next_steps/content_identity_review.md`), `rules.md`, `docs/code_review.md` ("Design
reviews"), CLAUDE.md's contract and layering rules; the diff to `ip_and_licensing.md`, `boundaries.md` §6.2–§6.3,
`checklists.md`, `6c_intent_log.md`, `roadmap.md` and `reviews/content_identity/README.md`; around it,
`sim_core.md` §5.1, §6, §7, §9, §12, `subcell_solids.md` §11.2, §11.4, §12, `generation_harness.md` §7 (U11) and §8,
`sem_stimuli.md` §7.4 and §9's heading, `boundaries.md` §4.4, `client_rendering.md` §4.1, the roadmap's rows 5a, 5b,
6, 7, 9, checklist "Step 7", and the code in `simcore/core/imagination.py`, `topology.py`, `scene.py`,
`grid.py::paint`, `schema.py` and every `Format(` in `src/simcore`.

Counts: 1 BLOCKER, 9 SHOULD-FIX, 3 NIT.

## A1 BLOCKER: the spec store is both core world state and host metadata

**Anchor:** `ip_and_licensing.md::§6 item 3` against `§6 item 7`.

**Defect.** Item 3 says the store and each region's `SpecId` are "world state, saved, checkpointed and digested per
tick as registry tables (`sim_core.md` §6)". Item 7 says "A `SpecId` and a provenance record are host metadata."
These are different layers (`boundaries.md` §2: core is below host, and the core imports nothing above it). Core
state lives in the field registry, is written inside the window by a declared writer and enters the per-tick
digest and the checkpoint; host metadata can be none of those, because the core cannot read it. The contract
section names both, so the layer of the one new piece of state this review introduces is undecided.

Item 7's guarantee also rests on the wrong mechanism. If the store is registry state (item 3), "never a percept"
is the registry's `perceivable` flag, which defaults false and which `sem_stimuli.md` §7.4's completeness check
already enforces (`boundaries.md` §4.4: the membrane reads the world only through frames and the registry). Calling
it host metadata implies the guard is that the membrane never sees host state, which is not true of registry
tables.

**Failure scenario.** Step 7's author reads item 7 and puts the store in `simcore/host` beside sessions. Then the
per-tick digest (`sim_core.md` §9, built in core) cannot include it, the checkpoint (core) cannot restore it, item
5's claim that "a restored segment starts from the restored state's digest, which covers them" is false, and
step 9's save gets the store from somewhere other than the checkpoint it serializes (O113). The reverse reading
(core) leaves the SEM half's leak scan aimed at "host metadata" and not at the registry flag that is the real
guard.

**Fix direction (unverified):** state one layer; if core, item 7 points at the registry's `perceivable` flag.

## A2 SHOULD-FIX: the store has no declared writer path and no digest member

**Anchor:** `ip_and_licensing.md::§6 item 3`; `sim_core.md::§5.1`, `§6`, `§9`.

**Defect.** Item 3 says a region's `SpecId` is "set once, when construction or `imagination.judge` names it".
Under `sim_core.md` §5.1, `judge` writes nothing: stage 2 yields requests (`imagination.requests` yields a
`topology.NameRegion`), and `Topology` applies them inside the window, holding its token. None of the three request
kinds in `topology.py` (`Destroy`, `Paint`, `NameRegion`) carries a spec id, and item 3 doesn't say the store's
rows are topology requests (§5.1's "keyed-table rows") or name the store's writer column in the registry (§6:
"This column is the writers' one owner"). The digest member's place and bytes are equally unstated: `sim_core.md`
§9 enumerates members 1–6 and says the checkpoint "holds members 1–4's state and digests"; neither is listed as a
revision. `subcell_solids.md` §12 shows the established pattern for new digested tables: a revision row naming
`sim_core.md` §9 and §12 and the members' place in order. Whether the region's `SpecId` is a new table or a column
in member 4 (`regions`) is also open.

**Failure scenario.** Step 7 writes the store from `judge` or the applier, outside Topology's batch. A record whose
stage 2 is later rolled back (§5.1's batch rollback) leaves a store entry and a provenance row for a region that
was never named, and the next tick's digest covers a phantom. Or two steps (step 7 and S1, which also adds
members, `subcell_solids.md` §11.4) each append a member without an owner for the order, and the order differs by
merge sequence.

## A3 SHOULD-FIX: provenance's state class is unstated, and item 5 assumes it

**Anchor:** `ip_and_licensing.md::§6 item 4`, `item 5`.

**Defect.** Item 4 says every provenance field "follows from the scene or the `imagine` record, so the log carries
none", and that step 7 builds it and step 9 saves it. It never says provenance is checkpointed or digested. Item 5
then relies on it: "a restored segment starts from the restored state's digest, which covers them as digested
tables". Derivability from the log holds only within one segment: after a restore, the `imagine` records that
produced earlier placements are in a previous segment, so provenance must be state, carried by the checkpoint.

**Failure scenario.** Step 7 builds provenance as a derived view recomputed from the current segment's records.
After a restore at tick 5,000, every object imagined before the checkpoint reads as having no provenance (or as
`authored`, tick 0), and nothing refuses it because the digest never covered provenance.

## A4 SHOULD-FIX: `SpecId`'s hashed form is stated in three documents, now differently

**Anchor:** `ip_and_licensing.md::§6 item 1`; `subcell_solids.md::§11.2` ("`SpecId` ... hashes the migrated v1
form, so `version` and `role` join the hash"); `generation_harness.md::§8` ("§6.1's digest of the migrated v1
form, with `version` and `role` in it").

**Defect.** §6's preface claims ownership of `SpecId`, but two other designs restate its definition, pinned to v1,
while item 1 now says "migrated to the spec format's current version". That is the restatement CLAUDE.md's "One
owner per contract" forbids (B36), and the two copies already disagree at the first bump after v1. The brief's
touch list excludes both documents, so the author can't fix them on this branch; that limitation is not recorded
in the README's decisions or as a revision row.

**Failure scenario.** Spec v2 lands; its author edits ip §6 (the owner) and leaves subcell §11.2 and the harness's
§8 saying "v1". The harness, which per §8 calls the one implementation, is reviewed against the stale text and a
reviewer files a "drift" finding against correct code, or the scorer pins a v1-only migration.

## A5 SHOULD-FIX: the version semantics of `SpecId` contradict themselves

**Anchor:** `ip_and_licensing.md::§6 item 1`, `item 2`; `checklists.md::Content identity` (the spec v1 bullet and
the 6c bullet).

**Defect.** Item 1 makes every id the digest of the spec migrated to the current version, so at any one code
revision there is only one kind of id. Item 2 then says "ids from different spec versions are never compared
(`generation_harness.md` §8)", and the checklist asks for a test that "no id from v0 is compared with one from v1".
Under item 1 no code path produces a v0 id except the spike's frozen stage-1 function, which is what the harness's
§8 actually means. Separately, item 2's "A spec format bump re-derives every id without a migration" omits the
consequence the 6c checklist bullet creates: the header names the spec format's version and a log recorded under
another is refused, so every spec bump refuses every older log and regenerates every replay golden, even when no
cell changes. That is a legitimate choice under O114 ("any content change refuses older logs by design"), but the
contract states the opposite impression.

**Failure scenario.** The spec v1 step writes the checklist's "never compared" test, finds no v0 ids to keep apart,
and either writes a test that cannot fail or keeps a second, v0 hashing path alive in core to have something to
compare, which is a second `SpecId` implementation against the harness's "one implementation".

## A6 SHOULD-FIX: item 5 restates the log's contract that `boundaries.md` owns

**Anchor:** `ip_and_licensing.md::§6 item 5` (and `item 2`'s first sentence); `boundaries.md::§6.2`, `§6.3`.

**Defect.** §6's own preface says "the log is `boundaries.md` §6.2–§6.3's". Item 5 then states what the header
holds and does not hold, that a restored segment names its starting digest, and that the header names the spec
format's version; item 2 restates §6.2's derived list. These are the log's contract, now written in two designs.
The 6c brief also says 6c records its header ruling "into §6.3 in place".

**Failure scenario.** 6c's owner ruling (for instance, whether stage 2's budget is a header member, which the
roadmap's 6b row says 6c must ask) moves §6.3's slot list. Item 5 is not in 6c's touch list, so ip §6 keeps the old
description of the header, and the next reader sees two answers.

## A7 SHOULD-FIX: the header's "spec format version" has nothing to name it at 6c

**Anchor:** `6c_intent_log.md::Scope item 3` and "Files you may touch"; `boundaries.md::§6.3` ("Every version");
`subcell_solids.md::§12` (the `schema.py` row).

**Defect.** No spec `Format` exists: `grep 'Format(' src/simcore` finds the rig profile, action and world limits,
material table, scene, chemistry and recipe formats, none for specs (verified at c6ceb28). `SPEC_KEYS` is a
frozenset in `imagination.py` with no version. `subcell_solids.md` §12 assigns "spec v0 as the one named format
read without a version key" to `schema.py` at S1, which comes after 6c. The fold also removes `imagination.py` from
6c's touch list. So 6c must put in the header a version for a format with no versioned definition, from a module
it may not edit.

**Failure scenario.** 6c defines a `SPEC_FORMAT_VERSION = 0` constant in its new host log module so the header
can name it. S1 later defines the spec `Format` in `schema.py` with its own version, and there are two owners of
one version; or the two disagree on what v0 is called, and every 6c-era log is refused at S1 for a reason no
content change caused.

## A8 SHOULD-FIX: step 7 is a protocol step, and its own row doesn't reach the work

**Anchor:** `ip_and_licensing.md::§6 item 3` ("Step 7 builds it"); `roadmap.md::row 7` ("The rest is
`checklists.md`'s 'Step 7'"); `checklists.md::Step 7, phase1/protocol`.

**Defect.** Step 7 is `phase1/protocol`: frames, decoders, handshake, `welcome`. The store is new core state with a
writer, a digest break and a checkpoint change (A1–A3). Step 7's own checklist already shows the precedent of moving
core work out of it ("Region ids' exhausted-u16 refusal belongs to step 5a's Topology ...; this step ships ... in
fixtures and decoders only"). The assignment's reason (the README: `welcome` is the first reader) argues for step 7
consuming the store, not building it. And the routing is incomplete: roadmap row 7 and checklist "Step 7" are
unchanged and don't point at the new "Content identity" section, which is the only place the step-7 tests are
listed. The relative order of step 7, S1 and 6.0b (spec v1, more digest members) is unstated, although all three
break the per-tick digest and S1/6.0b change the hashed form.

**Failure scenario.** A step-7 session briefed from its row and its checklist section builds `welcome`'s "region
map with each region's spec id" (`client_rendering.md` §4.1) with no store behind it: it computes ids on the fly
in the protocol layer from region footprints, or ships the field empty, and the core store is never built.

## A9 SHOULD-FIX: the never-percept test runs before the thing it guards exists

**Anchor:** `checklists.md::Content identity` ("The SEM 5a half" bullet); `roadmap.md::rows 5a, 5b, 7`.

**Defect.** The SEM 5a half's trigger is "6c merged, before `phase1/agents`"; 5b's code follows the half; step 7's
trigger is "6c and 5b". So the half lands before step 7 creates any spec id or provenance field. A scan asserting
that no SEM row "carries a spec id or a provenance field" then runs over fields that don't exist and cannot go red,
which the testing standard calls a BLOCKER-class test. The bullet also cites "`sem_stimuli.md` §9's
never-perceivable list"; `sem_stimuli.md` §9 is "What Maxim must change", and the mechanism is §7.4's `perceivable`
flag (the "never-perceivable list (§9)" in `subcell_solids.md` §12 is subcell's own §9).

**Failure scenario.** The half ships a green scan; step 7 later registers the store with `perceivable` left at a
non-default by mistake, and no test in step 7's list re-runs the scan against the new fields.

## A10 SHOULD-FIX: renumbering orphaned the offline-provenance contract

**Anchor:** `generation_harness.md::§7`, row U11 ("Offline-batch provenance is `ip_and_licensing.md` §6.2's to
define, before any shipped prop"); `ip_and_licensing.md::§6 item 2`, `item 4`.

**Defect.** Old §6.2 was provenance; new §6.2 is "Derived, never input", and provenance is §6.4. The inbound
anchor now points at the wrong item. Worse, new item 4 defines origins `authored`, `imagined` and later `licensed`,
with "creator actor (none for authored)": a prop the offline harness generates and ships in a scene
(`generation_harness.md` §1, "possibly pre-generated props for shipped scenes") becomes `authored` with no record
that an LLM produced it. U11 hands that question to ip §6 and §6 no longer answers it or says it is out of v0.

**Failure scenario.** Step 8 ships the alley with a generated dumpster. Its provenance reads `authored`, tick 0,
first-party; the IP gate's later audit (Phase 6), which needs to find every LLM-originated object, can't
distinguish it from hand-authored content.

## A11 NIT: a scene region's "spec" is undefined, and the text's plural is wrong

**Anchor:** `ip_and_licensing.md::§6 item 1` ("a scene region's named primitives in world coordinates").

**Defect.** A scene region is exactly one named primitive: `Scene.build` paints one `Paint(region=p.name)` per
primitive and `MaterialGrid.paint` refuses a second region of the same name (`NAME_TAKEN`). The scene format has no
spec, and `subcell_solids.md` §11.2 (the spec format's owner) does not say how a scene primitive becomes one (which
version, whether it migrates, whether S1's `role: inert` joins). With one implementation in core this is a
mechanism detail, but the hashed input of a contract value should be stated by its owner.

**Failure scenario.** Step 7 hashes a scene region as `{primitives: [...]}` unversioned while imagined specs hash
the migrated form with `version`, so a hand-authored box and an identical imagined box at the same coordinates,
which item 1 implies could share an id, never do.

## A12 NIT: "set once" is silent on the admin material edit

**Anchor:** `ip_and_licensing.md::§6 item 3`.

**Defect.** "Damage never changes it" covers damage. The admin material edit (`boundaries.md` §6.1, a Topology
requester under `sim_core.md` §5.1) changes a region's cells' material without renaming it, so the region's
`SpecId` then names content the region no longer has. Item 1's "same authored content" may make that intended; the
text doesn't say.

**Failure scenario.** A takedown review (§7) looks up a region by `SpecId` and the store's content, finds a wooden
crate, and the world holds a steel one after an admin edit.

## A13 NIT: step 7's digest break is filed under 5a's list

**Anchor:** `ip_and_licensing.md::§6 item 3`; `checklists.md::Content identity` (store bullet); `sim_core.md::§12`.

**Defect.** `sim_core.md` §12 is "which digests 5a breaks"; step 7 is not 5a. Recording a later step's break there
grows an existing design document (which must not grow) and mixes owners; S1 records its breaks "at S1" through a
revision row instead (`subcell_solids.md` §11.4, §12). Unverified fix: name the break in the step's commit and the
golden's regeneration commit, as `boundaries.md` §6.3 already requires.

## Checked and found sound

- Not logging `SpecId` or provenance in the `imagine` record, and listing them in `boundaries.md` §6.2's derived
  values, is consistent with that list's existing reason (receipts, refusal reasons).
- No header slot for the store is consistent with O114's reason (no header migration later), given A3 is fixed:
  the scene's digest covers construction and a restored segment's starting digest covers the rest.
- `ip_and_licensing.md` and `boundaries.md` word counts equal main's (1,580 and 10,750, measured with `wc -w`).
- Step 9's place after step 7 matches the roadmap's triggers (9 after 8, 8 after 7).
- The content-identity bullet in the roadmap and the 6c brief's start condition agree with O118.
