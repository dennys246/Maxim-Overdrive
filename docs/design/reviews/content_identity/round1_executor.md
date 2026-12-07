# Content identity, round 1: Executor

Scope: commit c6ceb28 on `phase1/content-identity-review` against base 27a36da (origin/main). Read: the brief
(`docs/plans/next_steps/content_identity_review.md`), `rules.md`, `docs/code_review.md` ("Design reviews" and the
Executor row), the whole diff, and in the tree `src/simcore/core/imagination.py`, `digest.py`, `scene.py`,
`grid.py` (paint, naming), `topology.py`, `tick_digest.py`, `checkpoint.py`, `schema.py` (formats), the spike's
`spikes/specgen/geometry.py::spec_id`, `boundaries.md` §4.4, §5.4, §6.2, §6.3, `client_rendering.md` §4.1,
`subcell_solids.md` §11.2, `generation_harness.md` §8, `sim_core.md` §6, §7, §9, §12, §14, `sem_stimuli.md`'s
section list, §1, §6.4, §7.4, the 6c and 6a briefs, `checklists.md` "Step 7", "Step 9" and "Content identity", and
the roadmap's rows 5a, 6c, 7 and 9.

## Checks run

- **Exit test**, step by step at c6ceb28: the status-line grep passes; `ip_and_licensing.md` is 1,580 words, main's
  is 1,580 (passes); the `*bio*` and `*trust*` reports don't exist yet, so `ls` fails (expected at round 1; the
  test can't pass until those lenses' reports are committed); `git diff --quiet origin/main -- src tests data`
  exits 0; `scripts/lint_standards.py` prints `PASS (0 finding(s))`.
- **Budgets:** `boundaries.md` 10,750 words, main 10,750 (not grown). The README's two word claims are true.
- **Ran:** `parse` on a spec with integer coordinates gives `Box(min_m=(0.0, 0.0, 0.0), …, name='p', kind='box')`,
  floats, so the checklist's "`1` and `1.0` give one id" holds for the typed form; `digest(a.primitives)` raises
  `TypeError: c14n-1 has no form for a Box` (E3).
- **True at this commit:** `imagination.SPEC_KEYS == {"name", "primitives"}`, read through `checks.known_keys`;
  `imagination.judge` is stage 2 and `imagination.spec.place` no longer exists (the §1/§3 rename is right);
  `Imagine` holds primitives relative to `origin_m`; the `imagine` record logs the typed spec, `actor_id` and
  `apply_tick` (`boundaries.md` §6.2); `sha256/c14n-1` is `digest.py`'s scheme; the header digests the scene
  (§6.3); regions persist after destruction (`sim_core.md` §7); `client_rendering.md` §4.1's `welcome` already
  lists "the region map with each region's spec id"; `boundaries.md` §4.4 is the physical-channels percept rule.

Every §6 item has a v0 decision and an owner in the README's table. Two building steps are not named (E2, E6) and
one is out of order (E6).

## Findings

### E1. BLOCKER: 6c's one new header slot has nothing in the tree to read, and 6c may not touch its owner

`docs/plans/next_steps/6c_intent_log.md::Scope 3`, `ip_and_licensing.md::§6 item 5`, `checklists.md::Content identity (6c)`

The review rules exactly one new slot into 6c's header: "the spec format's version". There is no spec format in the
code. `schema.py` declares no spec `Format` (the formats are action limits, world limits, material table, scene,
chemistry, recipe and rig profile), the imagined spec carries no `version` key (`SPEC_KEYS` is `name` and
`primitives`), and the "named exception in `schema.py`" for unversioned v0 that `subcell_solids.md` §11.2 defines is
not built. `generation_harness.md` §8 puts the one `SpecId` implementation in `simcore.core.imagination`, and this
diff removes `imagination.py` from 6c's files. The checklist's 6c test, "a log recorded under another [spec version]
is refused", has no second version to record under.

Failure scenario: 6c, needing a value, writes `SPEC_FORMAT_VERSION = 0` as a constant in its new host log module (the
only place its file list allows). 6.0b or the S0 build later declares the spec `Format` at v1 in `imagination.py`.
Two constants now name the spec version; the header keeps reading 6c's 0, so a log recorded after v1 lands is
stamped v0 and the "refused as a content mismatch" check passes on a mismatch it never sees. The brief's purpose
(slots 6c builds "without a migration later", O114's reason) is defeated by the one slot it adds. 6c needs the value,
the module that owns it and the file permission named; whether v0 is the number 0 or "absent" is also unstated.

### E2. SHOULD-FIX: "migrated to the current version, so `version` is hashed" is false until spec v1 exists, and the v1 step is unnamed

`ip_and_licensing.md::§6 item 1`, `checklists.md::Content identity ("The step that builds spec v1")`

At step 7 the current spec version is v0, which has no `version` key, so nothing called `version` is hashed. The
neighbouring owners say otherwise: `subcell_solids.md` §11.2 says `SpecId` "hashes the migrated v1 form, so
`version` and `role` join the hash", and `generation_harness.md` §8 says the one implementation is "the digest of
the migrated v1 form" while the v0 function "stays frozen for stage 1 only". The checklist assigns the v0-to-v1
equivalence test to "the step that builds spec v1" without naming it; the brief requires every item to have a
building step (6c, 7, 9 or a later one, named).

Failure scenario: step 7 builds `SpecId` over v0 (as §6 item 1's "current version" allows), ships ids in `welcome`
and the tick digest; the harness and scorer, following §8, call it expecting `role` in the hash and get v0 ids,
which §8 says are never compared with v1 ids. Or step 7 reads §11.2 and builds spec v1 itself, a format change
outside any brief. Either way the step guesses which document wins.

### E3. SHOULD-FIX: the hashed document's shape is not stated, so two implementations give two ids

`ip_and_licensing.md::§6 item 1`

"A `sha256/c14n-1` digest of a spec's typed form after stage 1" cannot be computed as written: the typed form is
`Box` and `Cylinder` dataclasses, which `digest` refuses (ran, above). An implementer must pick a mapping: which
field names (`kind` is a dataclass field; is it hashed?), whether `name: None` is dropped or kept as `null` once
names are stripped, list order of parts (authored order, presumably). For an authored region it is worse: a scene
region is not a spec but exactly one named primitive (`grid.paint` refuses a second paint with a taken name, so
"a scene region's named primitives", plural, is inaccurate), and how it is wrapped into a spec document (with
`version`? with `primitives: [p]` or v1 `parts`?) decides its id.

Failure scenario: step 7's `SpecId` hashes `{"primitives": [{"kind": …, "min_m": …}]}`; the IP gate in Phase 6,
following the spike's `geometry.spec_id`, hashes the raw spec mapping. The same object gets two ids, so the
re-upload-by-hash check of §4 misses every match. Ids cross the wire and saves, so this is contract, not mechanism.

### E4. SHOULD-FIX: "a bump re-derives every id without a migration" contradicts "a stored id is recomputed on load and a mismatch refused"

`ip_and_licensing.md::§6 items 2 and 3`, `checklists.md::Content identity (Step 9)`

Step 9's save holds the store (`SpecId` → content) and provenance. After a spec format bump, loading an older save
recomputes each stored id under the new version, which differs by design, so the load is refused. The text doesn't
say which version the stored content is in, or whether recompute-on-load uses the save's spec version or the
reader's.

Failure scenario: a save written at spec v1 is loaded after v2 adds a hashed key. Every region's recomputed id
differs from the stored one; the loader refuses the save, so every save dies at each spec bump, which is the
migration §6 item 2 says isn't needed. Step 9 has to pick a rule the contract doesn't give.

### E5. SHOULD-FIX: the store's write path isn't buildable from the text

`ip_and_licensing.md::§6 item 3`, `checklists.md::Content identity (Step 7, the store)`

"Set once, when construction or `imagination.judge` names it." `judge` names nothing: it returns `Judged(name,
placed, footprint, mass)`, and `requests` yields a `topology.NameRegion` that `Topology` applies. `Judged` holds only
the placed (world-coordinate) primitives, not the relative ones or the origin that §6 item 1 hashes, and
`NameRegion` carries no spec. The store is world state "digested per tick as registry tables (`sim_core.md` §6)",
but the members are `sim_core.md` §9's list, its one owner, which this diff doesn't amend or name for step 7; the
field registry needs a declared writer (Topology? construction?) and `Checkpoint` must hold it (6a's checkpoint
holds members 1 to 4).

Failure scenario: step 7 computes the id in the applier from `Imagine` and writes it into the region table from
outside `Topology`, which `tests/test_ownership.py::test_only_topology_edits_the_world` refuses; or it adds the id to
§9's `regions` row instead of a new member, and the digest break recorded under §12 names the wrong member. Each
choice is a contract (writer, member) the step has to invent.

### E6. SHOULD-FIX: the percept-leak test is scheduled before anything exists to leak, and cites the wrong section

`checklists.md::Content identity (The SEM 5a half)`, `ip_and_licensing.md::§6 item 7`, README table row 7

The roadmap's row 5a puts the SEM 5a half's trigger at "6c merged, before `phase1/agents`", and row 7's trigger is
6c and 5b, with 5b after the half. So the half runs before step 7 creates any `SpecId` or provenance record. A scan
asserting "no SEM row, entity field or bound frame carries a spec id or a provenance field" passes vacuously then
and is never rerun when step 7 adds them: a test that cannot fail at the step that writes it. Separately, the
checklist and README cite "`sem_stimuli.md` §9's never-perceivable list"; §9 is "What Maxim must change". The
never-perceivable rule is §7.4 ("`perceivable` defaults false; material ids and table constants never are").

Failure scenario: step 7 adds `spec_id` to the region table and a later SEM change copies region metadata into an
`Entity`; the half's scan, written against a world with no spec ids, still passes.

### E7. SHOULD-FIX: the restored-segment digest pre-empts 6c's own owner ruling

`docs/plans/next_steps/6c_intent_log.md::First, a contract question` versus `::Scope 3`; `ip_and_licensing.md::§6 item 5`

6c's brief still lists "the log's root id and segment" among the header entries whose fate (carried, reserved, or
left for a bump) the owner rules before code. This diff writes "a restored segment's starting digest" into 6c's
scope and checklist as built, and §6 item 5's reason for having no store or provenance slot ("a restored segment
starts from the restored state's digest, which covers them") depends on it being carried.

Failure scenario: 6c asks the owner as its brief says, the owner rules segments reserved until step 9's save, and
6c's scope and checklist now contradict the ruling. Either 6c builds against the ruling, or the no-slot decision
loses its justification for restored logs and nobody re-reviews it.

### E8. SHOULD-FIX: step 7 won't find its content-identity work

`checklists.md::Step 7, phase1/protocol`, `docs/roadmap.md::row 7`

Row 7 sends its builder to "`checklists.md`'s 'Step 7'". That section has no pointer to the new "Content identity"
section, which assigns step 7 four groups of tests and a digest break. Step 7 is `phase1/protocol`; the store,
`SpecId`, provenance, a new digested member and a golden regeneration are core-state work it would not expect.

Failure scenario: the planning session briefs step 7 from its own section; the store is skipped, `welcome` ships
with spec ids computed ad hoc in the protocol layer (or nulls), and the first time anyone reads "Content identity"
is step 9, which then has nothing to save.

### E9. SHOULD-FIX: the key-coupling test covers only top-level keys, and as phrased can't fail

`checklists.md::Content identity (Step 7, SpecId)`, `ip_and_licensing.md::§6 item 6`

"The hashed key set is derived from `SPEC_KEYS`, so a key added to one and not the other fails a test." If the
hashed set is computed from `SPEC_KEYS`, the two cannot diverge, so the test as worded asserts nothing. And
`SPEC_KEYS` holds only the top-level keys: part keys live in `scene.BOX` and `scene.CYLINDER` (shared with scenes),
and v1's `role` is a part key.

Failure scenario: spec v1 adds `role` to structural parts; the projection that builds the hashed document
(E3) lists fields by hand and omits it. Two specs differing only in `role` share an id, and the coupling test still
passes because `SPEC_KEYS` didn't change. The test needs to plant a key at each level and see the id move.

### E10. NIT: "one object at two origins has one id" holds only for imagined objects

`checklists.md::Content identity (Step 7, SpecId)`

§6 item 1 gives identical scene objects in two places two ids. The test should say "an imagined object", or a
builder writes it over scene regions and finds it red.

### E11. NIT: a budget trim changed a rule's meaning

`boundaries.md::§6.3 (The rig)`

"while it still feeds anything until the truth constants absorb it" became "until the truth constants absorb it":
the condition that the rig is recorded only while something still reads it is gone. No decision of this review
touches the rig; the brief allows §6.3 edits "only where a decision changes them".

Failure scenario: 6c, reading the trimmed line, records the rig unconditionally as a content slot, and a rig change
(a rendering tier, D20) refuses a replay as a content mismatch.

## Summary

1 BLOCKER (E1), 8 SHOULD-FIX (E2 to E9), 2 NIT (E10, E11). No fix above was verified by running a build; the checks
in "Checks run" are what was run.
