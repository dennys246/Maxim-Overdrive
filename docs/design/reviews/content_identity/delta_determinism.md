# Content identity, delta round: Determinism and replay

**Scope.** The fold's diff only, `git diff d34b0e1..92c2a0e` on `phase1/content-identity-review` (`ip_and_licensing.md`
§6, `boundaries.md` §6.2–§6.3, `checklists.md` "Content identity" and step 7's note, `6c_intent_log.md` step 3, the
roadmap, O137, lesson 60, the README's fold table). Statuses are read from the tree at 92c2a0e, not from the fold
table. Surrounding text read to check claims: `sim_core.md` §9, `subcell_solids.md` §2.1, `tile_and_client.md` §2.1,
`boundaries.md` §6.2 (ordering key, `join`), and the code `simcore/core/fields.py` (writers of `region_id` and
`regions`), `tick_digest.py` (`SCHEME`), `imagination.py` (`_offset`, `SPEC_KEYS`), `scene.py` (`Box`, `Cylinder`,
`primitives_from_data`), `digest.py`. Ran read-only Python against the worktree's `.venv` (below).

## Round-1 findings: status

| Id | Status | Reason, read from the tree |
|---|---|---|
| D1 | deferred | The scheme half is fixed: item 4 puts the store "under a new scheme name". Where the members sit in `sim_core.md` §9's ordered list, their row form and their rehash key are not stated in the tree; only the README's fold table says "§9, amended by the content store step". That is a mechanism of the step that builds the store, and §9 is its one owner, so it is deferred. **Trigger:** the content store step, which amends §9's member list (order, rows, key) in the same change. See DD3 for the missing link. |
| D2 | fixed | Item 4: store, references and provenance are checkpointed and saved, and "at a restore it is checkpoint state". Checklist: they are `Checkpoint` members "restored equal"; step 9's reader resolves a record's `body_key` to a body in the save, which closes the hand-edited save case. The provenance record's digest row order falls under D1's deferral. |
| D3 | fixed | §6.3's undefined "restored state's digest" is gone (back to main's text). Item 4 says only "covered by whatever identifies that state", and 6c's brief and checklist bind 6c's own restore-identity ruling to cover every checkpoint member, with a planted-member test. No undefined value is handed to 6c any more. Remainder, outside this fold's files and not content identity's: §6.3's tier table says tier 1 replays from "scene, header, log", which is not enough for a segment after a restore (the checkpoint's bytes are needed, and have no serialised form until step 9). It belongs to 6c's header ruling; the README should record it as an open item with that trigger. |
| D4 | fixed | Item 4: the store joins the tick digest "under a new scheme name, so older logs are refused by name"; the checklist tests that the new scheme refuses a log recorded under the old one. The `sim_core.md` §12 misuse is gone from the checklist. |
| D5 | fixed | Item 4: "set by Topology in the batch that names the region and rolls back with it"; declared writers Topology, construction and the loader, which match `fields.py`'s writers of `region_id` and `regions` (`TOPOLOGY`, `CONSTRUCTION`, `LOADER`). Checklist: "a rolled-back tick leaves no row or record". `judge` is no longer named. |
| D6 | fixed | Item 3: a change to the hashed keys at any level, "a shared primitive key from a scene format change included", is a spec format bump; the checklist's test derives the hashed set from every level's accepted keys, so a key added to a part schema alone fails. |
| D7 | fixed | 6c's header no longer names a spec format version (O137 ruling 2; `boundaries.md` §6.3 and 6c's brief agree). Spec v1's step adds it with an `intent_log` bump that reads absent as v0; a version mismatch is then a content mismatch under §6.3 and refused, which is consistent with the store's own "refused by name" rule. The hashed version no longer needs a synthetic `version: 0` key: the `v<N>:` prefix carries it. |
| D8 | fixed | The frame collision is gone: every form is translated to its parts' joint lower corner, so no frame enters the hash, and item 1 now says same id means same content to the micrometre, not same place. Residual wording ambiguity on a scene region's wrapping: DD4. |
| D9 | fixed | Whole micrometres, nearest, ties to even, so `0.1+0.2` and `0.3` give one id. But the fold's claim that float noise "never" changes an id overreaches, and the checklist now holds it as a test: DD1. |

## New findings, in text the fold added

### DD1 SHOULD-FIX: rounding and translation have no stated order, and the "never changes an id" claim is false

`ip_and_licensing.md::§6 item 1` ("Lengths and positions are whole micrometres (nearest, ties to even), translated so
the parts' joint lower corner is the origin, so placement, float noise and the split between `origin_m` and the parts
never change an id"); `checklists.md::Content identity` (the content store step, `SpecId`).

**Defect.** Item 1 doesn't say whether each coordinate is rounded first and the integer lower corner subtracted
(round-first, which is `subcell_solids.md` §2.1's rule: "each coordinate ... is quantized once; everything after is
integer arithmetic"), or the lower corner subtracted in floats and the difference rounded (translate-first). The two
give different ids for the same input, and neither makes the "never" true:

- Same box, authored size 1.0000005 m, at three placements (verified, below): round-first gives a size of 1,000,001 µm
  at offset 0 and 5.0000004 but 1,000,000 µm at offset 0.3; translate-first gives 1,000,001, 1,000,000 and 1,000,001.
  At offset 5.0000004 the two orders disagree with each other.
- Moving the split by one micrometre: parts at 1 µm and 3.5 µm (origin 0) give relative positions [0, 3] under
  round-first; the same object with 1 µm moved into `origin_m` (parts at 0 and 2.5 µm) gives [0, 2]. Ties to even is
  not shift-equivariant under an odd-micrometre shift (rint(2.5) + 1 = 3, rint(3.5) = 4).
- The checklist asks for both "a 1-ulp change ... keeps one id" and "a tie at half a micrometre rounds to even". At a
  tie these contradict: 2.5 µm rounds to 2, its next float up rounds to 3.

This is any quantum's boundary, and replay stays bit-identical (one input, one id). What breaks is the contract's
claim and the tests it orders. The id is a value other modules depend on (`welcome`'s goldens at step 7, the
generation harness's dedupe by hash, `generation_harness.md` §8), so the order is contract, not mechanism.

**Failure scenario.** The content store step writes the checklist's tests as Hypothesis properties over placement and
split, as CLAUDE.md asks for invariants; they go red on the first near-tie example, and the author either picks fixed
values away from ties (a test that can't see the boundary) or loosens the claim in code. Separately, if the spec
generator's pipeline computes ids translate-first while the core computes them round-first (A4 already records that
`generation_harness.md` §8 restates the form), an imagined copy of a known prop at a sub-micrometre offset misses
section 4's hash match in one and hits it in the other.

**Proposed fix (partly verified).** State the order: round each coordinate and radius once by §2.1's q, then subtract
the integer lower corner (integer arithmetic, so the id agrees with the geometry S1's world judges). Replace "never"
with: the id is unchanged by any translation, split or float noise that doesn't move a coordinate across a
half-micrometre boundary, and a value within float error of a half micrometre may round either way, as any quantum's
boundary does. The checklist's 1-ulp and split tests name values away from a tie, and the tie test stays. Verified:
the numbers above (run below). Unverified: whether round-half-up instead of ties-to-even is worth it; it is
shift-equivariant for whole-micrometre shifts in integers, but a shift added in metres is not exact in floats anyway,
so it narrows the band without removing it.

### DD2 SHOULD-FIX: the creator, a `body_key` "resolved at apply", is not derivable from the log within a segment

`ip_and_licensing.md::§6 item 2` ("creator (the acting body's `body_key`, `tile_and_client.md` §2.1, resolved at
apply; none for authored)") against `§6 item 4` ("Within a log segment all of it follows from the scene and the
records").

**Defect.** `tile_and_client.md` §2.1 defines `body_key` only as what "save v0 maps each body to". Nothing in the tree
says when a body gets its key, or that any log record carries it: `boundaries.md` §6.3 says "bodies and bindings ride
`join` records" without naming a key, and `actor_id` is issued by the simulation lane's allocator when a join is
applied. If keys are minted at save time, a body created this session has no key at apply, and replay has nothing to
resolve. And an actor with no body (every actor until step 5b builds bodies; the content store step is scheduled
before step 7, not after 5b) has no creator at all, which item 2 leaves undefined. "None" would make it
indistinguishable from authored; refusing the `imagine` would change outcomes.

**Failure scenario.** A live run mints `body_key` lazily (say, at the first save). Actor 3 imagines `crate2` at tick
40; the live provenance record holds the key minted then. The replay of that segment derives the creator from the
`join` record, which carries no key, so it mints one by a different rule or leaves it empty. The provenance member's
digest mismatches from tick 40 on, and the reader reports a determinism failure for what is a missing input.
Equally, two implementations of the no-body case (None, or refuse) give two different worlds from one log.

**Proposed fix (unverified).** Item 2 states that a body's `body_key` is fixed when the body is created and carried by
the record that creates or binds it (the `join`, per §6.3), so replay reads it; and states what an actor with no body
records as creator (or that it can't imagine), ruled before the content store step. **Trigger if deferred:** step
5b's design (bodies, `join`'s fields) and the content store step, whichever comes first.

### DD3 NIT: item 4 doesn't link `sim_core.md` §9 as the owner of the members' place

`ip_and_licensing.md::§6 item 4` ("They join the tick digest under a new scheme name").

**Defect.** The fold table says the member list is §9's, amended by the content store step, but the tree doesn't say
so; item 4 names the scheme change and nothing else. **Failure scenario:** the content store step writes the rows'
form into §6 instead of §9, giving the digest two owners, or leaves §9's closed list unamended while the code hashes
extra members, and §9 stops describing the bytes. A link ("the members, their order and rows are `sim_core.md` §9's,
amended by the step that builds them") closes it. **Trigger:** the content store step.

### DD4 NIT: "A scene region is its one named primitive in that form" leaves the wrapping open

`ip_and_licensing.md::§6 item 1`.

**Defect.** It can be read as a one-part spec (`{primitives: [p]}`, prefixed `v<N>:` with the spec format's N) or as
the bare primitive. The readings give different ids, and only the first lets an authored crate and an imagined copy
share an id, which section 4's re-upload check relies on. With one implementation in the core the code settles it,
but A4 records a second statement of the form in `generation_harness.md` §8. **Failure scenario:** the core wraps,
the harness's dedupe hashes the bare part, and a scene prop and its imagined copy never match. **Trigger:** the
content store step (its `SpecId` test should include "a scene region and a one-part spec of the same content share an
id"), or A4's sweep.

## What was run

`.venv/bin/python`, read-only, with q(v) = `int(numpy.rint(v * 1e6))`:

- One box of authored size 1.0000005 m at offsets 0, 5.0000004 and 0.3 m: round-first sizes 1000001, 1000001,
  1000000; translate-first 1000001, 1000000, 1000001.
- Parts at 1 and 3.5 µm versus 0 and 2.5 µm: round-first relative positions [0, 3] versus [0, 2].
- `2.5e-6 * 1e6 == 2.5` and `3.5e-6 * 1e6 == 3.5` exactly; rint gives 2 and 4; q(2.5e-6) = 2 and
  q(nextafter(2.5e-6, 1)) = 3.
- `simcore.core.digest.digest({"p": [0, 1000000]})` returns a `sha256/c14n-1:` digest: integer micrometres
  canonicalise without a float form, so the hashed content is free of `repr` noise once quantized.

## Summary

| Id | Severity | Label |
|---|---|---|
| D1 | deferred | members' place, rows and key in §9: the content store step |
| D2–D9 | fixed | as above (D3's tier-table remainder is 6c's, outside this fold) |
| DD1 | SHOULD-FIX | round and translate order unstated; "never changes an id" false at half-micrometre boundaries; two checklist tests conflict |
| DD2 | SHOULD-FIX | `body_key` creator not derivable from the log within a segment; no-body actor undefined |
| DD3 | NIT | item 4 should link §9 as the members' owner |
| DD4 | NIT | a scene region's hashed wrapping open |

No BLOCKER. Neither SHOULD-FIX breaks bit-identical replay of a single implementation today: DD1 breaks the
contract's claim and its tests, and DD2 breaks the claim that provenance is derivable within a segment, which is the
premise of "derived, never logged".
