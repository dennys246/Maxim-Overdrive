# Content identity, delta round: Trust boundary

Scope: the fold's diff only, `git diff d34b0e1..92c2a0e` on `phase1/content-identity-review` (`ip_and_licensing.md`
§6, `boundaries.md` §6.2–§6.3, `checklists.md` "Content identity" and step 7's pointer, `6c_intent_log.md`,
`roadmap.md`, O137's record, lesson 60, the README's fold table). Surrounding text read only to check the fold's
claims: `tile_and_client.md` §2.1, `generation_harness.md` §5.5 and §8, `checklists.md` steps 5b and 9, the roadmap's
Phase 1 rows, `src/simcore/core/imagination.py` (`parse`, `_offset`, `_placed`), `geometry.whole_micrometres`,
`spikes/specgen/geometry.py::spec_id`. Ran Python against the worktree's `.venv`, read-only (under TD1).

Reviewer: Trust boundary lens. This is the last round: a BLOCKER here goes to the owner. I found none.

## Round-1 findings, status read from the tree at 92c2a0e

| Id | Status | Why |
|---|---|---|
| T1 | fixed | §6 item 4 now says the store, references and records are "derived" only within a log segment and are "checkpoint state" at a restore. That is option two of my fix, and the false claim is gone from §6. Two residues are new text the fold added or kept, raised as TD2: `boundaries.md` §6.2's derived list is still unscoped, and nothing says how far loaded provenance can be trusted. |
| T2 | fixed | Ruling 4: item 2's creator is "the acting body's `body_key` … resolved at apply". `tile_and_client.md` §2.1 makes `body_key` persistent, and the step 9 checklist adds "a saved provenance record's `body_key` resolves to a body in the save". The false premise ("actor ids are a world's own") is gone. One gap remains about where the `body_key` comes from before step 5b, raised as TD3. |
| T3 | fixed | Ruling 5: whole micrometres, translated to the parts' joint lower corner. The 1-ulp, split and origin cases I verified in round 1 now give one id away from a rounding boundary. The new text claims more than the rule delivers near a half micrometre, and leaves the computation undefined: TD1. |
| T4 | fixed | Item 4: "a reader checks counts (at most one row per region) before allocating". The step 9 checklist: "checks row, part and parent counts before allocating (rows at most the region count)". The numbers are mechanism, and step 9's gate-registry row holds them. Referential checks are missing, raised as TD4 (NIT). |
| T5 | fixed | Item 4: "set by Topology in the batch that names the region and rolls back with it". The declared writers are named (Topology, construction, the loader). The checklist adds "a rolled-back tick leaves no row or record". `judge` is no longer named as a writer. |
| T6 | fixed (reader), deferred (registry) | Fixed: the refusal test moved to step 9's save reader, the first real input path ("refuses an unknown origin or licence value"), so it can fail. Deferred by me: the `<!-- contract: -->` marker for both vocabularies, and `ip_marketplace.md` §5's restatement. Reason: neither vocabulary has a reader until that step. Trigger: the content store step, as the README lists. The status of `licensed` in v0 is left ambiguous: TD5 (NIT). |
| T7 | fixed | Item 1: ids are written `v<N>:`, N = 0 until v1, and "comparing ids of two versions is refused". The two frames are unified because a scene region is "its one named primitive in that form". Ids outside the world are handled because no world file stores an id. The spike's ids are bare `sha256/c14n-1:` strings (`spikes/specgen/geometry.py::spec_id`), so text can tell them apart from `v0:` ids. Its docstring still cites "§6 item 1" for a rule that has since changed, which is A4's and W9's sweep (deferred there). |
| T8 | rejected (author's NIT call) | Reason accepted: the harness's verdict files key on (SpecId, name). The README cites `generation_harness.md` §5.2 for this, but the text is in §5.5 "Verdicts" (§5.2 is the run header). Fix the citation when the README is next edited. |
| T9 | deferred | A checklist test in "the step that builds spec v1's `Format`": "an absent `role` and its explicit default give one id". Trigger: that step. |
| T10 | rejected (author's NIT call) | The author accepted it and recorded it. Reason accepted: with whole micrometres, a guess can be confirmed to 1 µm at best, and a guest already receives the geometry at the snapshot's resolution. Confirming that a brute-forced guess is exact gains nothing a copier needs. |
| T11 | fixed | Item 2: "Priority is the earlier by `boundaries.md` §6.2's ordering key". The checklist adds a same-tick test. |

## New findings in the fold's text

### TD1 SHOULD-FIX: the micrometre rule's computation and order are undefined, and "never change an id" is false near a half micrometre

**Anchor:** `ip_and_licensing.md::§6 item 1` ("Lengths and positions are whole micrometres (nearest, ties to even),
translated so the parts' joint lower corner is the origin, so placement, float noise and the split between `origin_m`
and the parts never change an id"); `checklists.md::"Content identity", the content store step's `SpecId` bullet`.

**Defect.** Any rounding rule has a band of float noise around each rounding boundary. The contract promises no
exceptions ("never") and leaves three choices that change ids unstated:

- **What is rounded.** One option is the authored parts, relative to `origin_m` (`Imagine.primitives`). The other is
  the placed parts (`Imagine.placed`, which is `origin + part`, a float addition).
- **The order.** Round first and then translate in integers, or translate in floats and then round.
- **The function.** `round(v * 1e6)` in float64, or the exact rational value of the float. "Ties to even" means little
  in practice: a half micrometre is almost never representable in binary metres. `1.0000025 * 1e6` is
  `1000002.4999999999`, while `2.5e-6 * 1e6` is exactly `2.5`. So the checklist's "a tie at half a micrometre rounds
  to even" names a test whose input mostly doesn't exist, and two correct implementations of the sentence can
  disagree.

**Verified.** I ran `.venv/bin/python -I`, parsing one box through `imagination.parse` with lengths
`L ∈ {0.3000005, 1.0000005, 0.1000025, 2.0000015, 0.7000005}` m, each at origins `{0, 0.1, 0.3, 1.7, 12.3, 123.45}` m. I
tried the same object in two splits (offset in `origin_m`, or in the part), with "round placed, then translate" and
"translate, then round":

- `L = 1.0000005` at origin 1.7 gives 1,000,000 µm. The same authored part at origin 0 gives 1,000,001 µm.
- `L = 0.7000005` at origin 123.45 gives 700,000 µm or 700,001 µm, depending only on the order.
- 11 of the 30 (L, origin) pairs gave different ids across the five variants.

**Failure scenario.** The content store step implements "round the placed parts, then translate". Step 7's
`welcome`, the harness scorer (§8: "the harness, the scorer and the IP gate all call it") or a later tool
re-implements "translate, then round", or calls it on `Imagine.primitives`. An honest second placement of one object
at another origin then gets a new id near a boundary. The store holds two rows, the dedup and the
"one row, two records" invariant miss, and priority splits across two ids. A scorer's id stops matching the world's
id for the same spec. The checklist's "1-ulp change keeps one id" test passes only because its author picks a value
away from a boundary.

This is not an attack route. A copier who wants a fresh id changes 1 µm, which the contract states openly. It is a
contract ambiguity between modules that must agree on the bytes, which is Trust boundary's concern for a value that
crosses into saves, the wire and the harness.

**Proposed fix (unverified), the author's choice:**
- Either refuse at stage 1 any coordinate that isn't a whole micrometre within float noise.
  `geometry.whole_micrometres` already does this for lengths, with a 1e-3 µm allowance. Ties then can't occur, the
  logged typed spec is exact, and "never" is true. The cost is a stage 1 change to 6b's built `parse`, with refusal
  tests.
- Or name the computation in item 1: hash `Imagine.primitives` (authored, origin-free), round each value as one named
  function (for example the exact rational value of the float, half to even), then translate in integers. Narrow
  "never" to "except within float noise of a half micrometre", and drop or redefine the checklist's tie test.

### TD2 SHOULD-FIX: `boundaries.md` §6.2 still says replay recomputes provenance, and loaded provenance's trust is unstated

**Anchor:** `boundaries.md::§6.2 "Derived, never input"` (reworded by the fold: "spec ids, provenance … Replay
recomputes and digest-checks them"); `ip_and_licensing.md::§6 item 4` ("at a restore it is checkpoint state, covered by
whatever identifies that state"); `ip_and_licensing.md::§4` (the table row "proving who made what first").

**Defect.**
- **The derived list is unscoped.** §6.2's line is the one the log contract's readers (6c, then step 9) build against.
  The fold reworded it and kept it unscoped: it still says replay recomputes provenance. After a restore, replay
  can't. Item 4 states the limit, but §6.2 links to §6 without it, and the two texts now disagree.
- **"Covered" is integrity, not authenticity.** Whatever 6c's restore identity is, the host computes it from the state
  it has just loaded. So it proves the segment replays from that state. It doesn't prove the state's provenance is
  true. Round 1's T1 scenario still runs on the folded text: edit a save's records so the creator or tick changes, or
  so an `imagined` record reads `authored`. Every row's id still recomputes, the restore identity is computed from the
  edited state, and nothing refuses. That is acceptable for v0 (§7 already defers signed, cross-world priority to Phase
  8), but the contract never says it. §4 still sells "proving who made what first" with no qualifier, and item 2's
  "priority … within one world" reads as if a loaded world's priority were checked.

**Failure scenario.** Step 9's author reads §6.2 and treats provenance as recomputed, so a save is assumed unable to
carry false provenance, and no test or Known gap records that it can. A later tool, or Phase 8's takedown flow, then
trusts a shared save's "who made it first".

**Proposed fix (unverified):**
- Scope §6.2's line: "spec ids, provenance (within a segment; at a restore, checkpoint state, `ip_and_licensing.md`
  §6 item 4)".
- Add one clause to item 4: a loaded record is the save's claim, unattested until Phase 8's signatures.
- Optionally file a `docs/known_gaps/` entry at step 9.

### TD3 SHOULD-FIX: the creator has no source before step 5b's `join` records, and none for an actor without a body

**Anchor:** `ip_and_licensing.md::§6 item 2` ("creator (the acting body's `body_key` … resolved at apply; none for
authored)"); `roadmap.md::Content identity bullet` and `checklists.md::"Content identity"` (the content store step,
"before step 7", provenance test).

**Defect.**
- **No source before 5b.** `body_key` reaches the log only when step 5b's `join` records carry it (`checklists.md`
  step 5b: "`join` records carry `body_key`"), and it is persisted at step 9. No code holds it today: the one mention
  in `src/` is a comment in `scene.py`. The content store step is ordered only "before step 7", and the roadmap
  orders 5b's code after 6c, not relative to that step. If the content store step runs first, its provenance test has
  no `body_key` to resolve.
- **No body, no creator.** The contract names no creator for an `imagine` whose actor has no body: a host tool, a test
  harness, or a future admin or guest role without a body. "None" is reserved for authored placements.

**Failure scenario.** The third planning session schedules the content store step before 5b's code. Its builder,
facing a provenance field with no source, stores the `actor_id` "for now" (T2's defect, back without a marker) or
writes none. An `imagined` record with no creator then reads like an authored one, and step 9 freezes whichever
choice was made.

**Proposed fix (unverified):**
- State the dependency in item 4 or the roadmap bullet: the content store step comes after the `join` records carry
  `body_key` (5b). Or have it record creators only once they exist, with a marked, scheduled band-aid listed under the
  phase.
- Name the creator for a bodiless actor: refuse `imagine` from one, or give it a closed creator value.

### TD4 NIT: step 9's reader checks counts, not references

**Anchor:** `checklists.md::"Content identity", Step 9`; `ip_and_licensing.md::§6 item 4`.

The save holds rows, references and records separately. The checklist checks counts and that the `body_key`
resolves. It doesn't check:
- that each reference names an existing row and an existing region;
- that no row is orphaned, since item 4 says the world keeps each placed spec once;
- that each record's region exists;
- that row content is read through the spec reader and the primitive constructors. Rows are untrusted geometry once
  W11 makes them `region_geometry`.

Failure scenario: a crafted save points two references at a row index past the end, and the loader raises an
`IndexError` instead of a refusal. Trigger: step 9 (mechanism; one checklist line).

### TD5 NIT: whether `licensed` is refused in v0 is ambiguous

**Anchor:** `ip_and_licensing.md::§6 item 2` ("Origin (`authored`, `imagined`, later `licensed`)"); `checklists.md`
step 9 ("refuses an unknown origin").

"Later" could mean the value is known but unused, or not yet in the vocabulary. A step 9 reader that accepts
`licensed` lets a save mark imagined content as licensed, a value Phase 8's grant check would later trust. One word
fixes it: "`licensed` (Phase 8; refused until then)". Trigger: step 9, or the content store step's contract marker
(T6's deferral).

## Summary

| Id | Severity | Label |
|---|---|---|
| TD1 | SHOULD-FIX | The micrometre rule's computation and order are undefined; "never changes an id" is false near a half micrometre (verified, 11 of 30 cases) |
| TD2 | SHOULD-FIX | `boundaries.md` §6.2's derived list is unscoped, and loaded provenance's trust is unstated |
| TD3 | SHOULD-FIX | The `body_key` creator has no source before 5b's `join` records, and none for a bodiless actor |
| TD4 | NIT | Step 9's reader checks counts, not references |
| TD5 | NIT | Whether `licensed` is refused in v0 is ambiguous |

Round-1 statuses: T1, T2, T3, T4, T5, T7 and T11 fixed. T6 fixed (reader) and deferred (registry, trigger: the
content store step). T9 deferred (trigger: spec v1's step). T8 and T10 rejected as the author's NIT calls, reasons
accepted. T8's README citation should read §5.5.
