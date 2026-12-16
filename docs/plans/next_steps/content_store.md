# The content store: spec ids, references and provenance (`phase1/content-store`)

O137 (3) makes the content store a core step of its own, after step 5b's code and before step 7, which sends the
ids; its contract is `ip_and_licensing.md` §6, reviewed by the content-identity review (#117), and its tests are
`checklists.md`'s "Content identity", the content store step's bullets. **Start when 5b's code has merged** (5b
fixes each body's `body_key` and carries it on its `join` record, §6 item 2). 6.0b and K1 may run beside you
(planning_3 question 6); whichever merges second merges `main` and adapts, and names its digest break. Follow
[`rules.md`](rules.md).

**Your one job:** every placed object has a computed `SpecId`, a stored row, a reference from its region and a
provenance record, all checkpointed and digested, and none of it is ever a percept.

## Scope

1. **`SpecId`** (§6 item 1): `v<N>:` plus a `sha256/c14n-1` digest over every key the spec reader accepts, names
   excepted, quantized once by `subcell_solids.md` §2.1's one function, shared with the scene and stage 1, then
   translated in integers to the parts' joint lower corner. N is the current spec version: 0 until 6.0b lands, 1 after
   (if 6.0b merged first, build at v1 and test a v0 spec's migrated id). The checklist's `SpecId` tests, with values
   away from half-micrometre ties, and the hashed key set derived from the readers' accepted keys. Content identity's W2
   and T9 (the rod's axis under the quantum, a v0 spec's id written `v1:`, and an absent `role` and its explicit default
   giving one id) belong to whichever of you and 6.0b merges second, the first tree holding both `SpecId` and spec v1:
   if 6.0b merged first they are yours; if you merge first, build at v0 and leave them to 6.0b, saying so in your review
   README (6.0b keeps the header's spec version either way).
2. **The store and references** (§6 item 4): one row per distinct spec, in item 1's quantized, nameless form; a
   reference per region with its own name; set by Topology in the naming batch and rolled back with it; damage and
   material edits never change it. Declared writers in the field registry: Topology, construction, the loader.
   `Checkpoint` members, restored equal.
3. **Provenance** (§6 item 2): one record per placement: origin (`authored` or `imagined`; `licensed` refused in
   v0), creator (the acting body's `body_key` from its `join` record; none for authored), `apply_tick`, parents
   (empty), licence (`first-party/all-rights-reserved`). Priority goes to the earlier by `boundaries.md` §6.2's
   ordering key.
4. **The digest** (`sim_core.md` §9, which owns the members; content identity's D1): the store, references and records
   join the tick digest under a new scheme name, so a log recorded under the old one is refused by name. The replay
   golden is re-recorded on CI's Linux image (O152 (4)) and the break named (`sim_core.md` §12).
5. **Never a percept** (§6 item 6; BD1, BF2): a leak scan finds no spec id or provenance field on any SEM row,
   entity, sensor, receipt, outcome or `Observation` member, and planting one turns it red; the registry flags them
   not perceivable (`sem_stimuli.md` §7.4).
6. **The vocabularies' contract marker** (content identity's T6): the origin and licence values registered with
   `scripts/lint_contracts.py` at §6's owner. **W6's remainder:** the members' order and the `NameRegion` field,
   stated in §9.

**Not yours:** the wire (step 7: `welcome`'s region map and `regions` carry the ids); the save (step 9); offline
props' origin (H4) and `content/poc/`'s licence value (O151), which come with their first placement.

## Files you may touch

`src/simcore/core/` (a new store module, and `fields.py`, `topology.py`, `scene.py`, `imagination.py`, `checkpoint.py`,
`tick_digest.py`, `simulation.py`, `refusals.py` if a code is new), `scripts/lint_contracts.py`, `tests/`,
`tests/fixtures/replay/` (the re-record), `docs/generated/` (`fields.md`, `refusals.md`), `docs/design/sim_core.md`
§9, `ip_and_licensing.md` §6 and `docs/design/contracts.md` (in place), `docs/plans/checklists.md` ("Content
identity", as state), `docs/roadmap.md` (the Phase 1 bullet and this step's row), and
`docs/design/reviews/content_store/`.

## Review

Executor, Architecture, Wire integrity, Determinism and replay, Trust boundary (the hashed keys come from untrusted
specs) and Bio-faithful integration (never a percept). One round, one delta, then stop ([`rules.md`](rules.md)).

## Ids

For each id you need, ask the owner for it, as `rules.md` ("Records") says, until planning_3 question 9 is ruled; if it
is ruled as recommended, take the next free id at writing time, checked against `main` and every open branch.

## Exit test

```bash
set -e
grep -rqn 'SpecId' src/simcore/core/
git merge-base --is-ancestor origin/main HEAD   # compare SCHEME with the base this branch is built on
[ "$(grep -m1 '^SCHEME' src/simcore/core/tick_digest.py)" != "$(git show origin/main:src/simcore/core/tick_digest.py | grep -m1 '^SCHEME')" ]
.venv/bin/pytest -q tests/test_checkpoint.py tests/test_tick_digest.py tests/test_replay.py tests/test_fields.py
test -f tests/test_content_store.py; git cat-file -e origin/main:tests/test_content_store.py 2>/dev/null && exit 1   # new
.venv/bin/pytest -q tests/test_content_store.py   # `SpecId` (W2, T9 if 6.0b merged first), provenance, the leak scan, by name
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

The leak scan and the rollback test are each proved red by a plant, named in the commit. Then `prepush: PASS <sha>`
and every CI job read as `rules.md` says (six jobs since O169).
