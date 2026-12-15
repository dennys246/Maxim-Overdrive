# K1: cell regions slide in whole steps (`phase1/kinematics-k1`)

`kinematics.md` (D38, merged with #89) designs two steps; K1 is the first: a named solid box translates along one axis
in whole 0.2 m steps, and every cell's state moves with it verbatim (§1.2, §2–§6). Its mechanism tests are
`checklists.md` "Kinematics, K1 and K2", K1's list, moved there by the closed paper rounds under B33. **Start when step
5b's code has merged** (§7.1: bodies to collide with, vocabulary v1 to follow); if it hasn't, stop and tell the owner.
6.0b and the content store may run beside you; whichever merges second merges `main` and adapts. Slice 2's door waits on
you (§9), and your scene bump rewrites its scenes: tell the slice 2 session before you push. Follow
[`rules.md`](rules.md).

**Your one job:** an actor in reach can `shift` a movable region, the world refuses every shift it can't apply before
any write, and the move is a permutation of the swept box, bit-identical on replay.

## What depends on the 5b design's open questions (planning_3 question 2)

You start after 5b's code, so read the answers in the tree. **Its Q1 (scope), widened:** `sim_core.md` §9 and §14,
`boundaries.md` §6.3 and `client_rendering.md` §4.1, which §10 has you edit, are as 5b left them; edit them in place.
Not widened: 5b's code moved them out of `bodies.md`; if it didn't, stop and ask. **Its Q4 (the bodies tables'
carrier):** if 5b bumped the protocol, or step 7 merged first, a `pose_um` on the wire takes the next protocol
version after theirs.

## Scope

1. **The movable region** (§2): the scene's `movable` block with its caps and refusals, the track (§2.3), the pose in
   µm and where it lives (§2.4). Measure §2.2's caps (16 regions, 8 m³) against B5 before freezing them.
2. **The act, `shift`** (§3): parameters (`steps` or `to`), stage 2 deciding every refusal before any write (§3.2,
   with reach before identity), the swept box (§3.3), its rank among the kinds (§3.4).
3. **What a move does** (§4): Topology permutes the swept box, writing `temperature` and existing cells' `integrity`
   only by permutation; the displaced air as a known gap with numbers (§4.2); caches and cost (§4.3).
4. **Bars** (§5), each by kind, and §6's formats: the scene version bump (every repository scene rewritten), the action
   limits' bump with `shift_max_m`, the next vocabulary version and the log's record, the new refusal codes, the signed
   `pose_um` in the tick digest's region member, the frame's `pose_um` (carrier and version decided here, with the
   snapshot's owner, `client_rendering.md` §4.1). If the carrier is on the wire, that is a protocol bump end to end:
   both decoders (`client/addons/engine/net/`), new wire fixtures with the old version's kept and refused by version,
   and step 7 then takes the version after yours. If it isn't, say so at §4.1 and change no wire.
5. **§10's revisions in their owner sections, in place.** The `kinematics` law joins the tuple (`sim_core.md` §5).
6. **K1's checklist list,** every item, including the open round-1 findings it names.
7. **What K1 breaks** (§6): the action-limits digest, the law tuple, the scene and vocabulary versions; the replay
   golden is re-recorded on CI's Linux image (O152 (4)) and each break named.

**Version collisions to expect:** 6.0b also bumps the scene, the budget step and 5b bump `actions.yaml`, 5b and the
SEM 5a half may bump the vocabulary and the log, and 5b or step 7 the protocol. Take the next version after whatever
merged first; never reuse a number.

**Not yours:** K2 (poses of any distance, rotation; after S1); locks (§1.3); slice 2's use of the door (slice 2's
own session); the S1 revisions §10 marks "at S1".

## Files you may touch

`src/simcore/core/` (a new `kinematics.py` law and `topology.py`, `scene.py`, `grid.py`, `fields.py`, `intents.py`,
`applier.py`, `imagination.py`, `limits.py`, `refusals.py`, `tick_digest.py`, `frames.py`, `physics.py`,
`simulation.py`), `src/simcore/adapters/loaders.py`, `src/simcore/adapters/sem/` (§10's adapter and modulator refusing
undeclared kinds), and if the pose goes on the wire `src/simcore/protocol/`, `client/addons/engine/net/`,
`client/tests/`, `client/tests/fixtures/wire/` and `scripts/wire_fixtures.py`; `data/world/actions.yaml`, every
repository scene (`tests/fixtures/`, `spikes/slice/`, `spikes/slice2/`; the old-version goldens under
`tests/fixtures/formats/` stay committed and refused), `scripts/lint_gates.py`,
`scripts/gate_rows.py`, `pyproject.toml` (the laws-independent contract), `tests/`, `docs/generated/`, the sections
`kinematics.md` §10 lists (in place), `docs/known_gaps/` (the displaced air), `docs/plans/checklists.md` (K1's
list, as state), `docs/roadmap.md` (the K1 row and this step's), and `docs/design/reviews/kinematics_k1/`.

## Review

Executor, Architecture, Wire integrity, Physics and resolution, Determinism and replay, Trust boundary (a new act).
One round, one delta, then stop ([`rules.md`](rules.md)).

## Ids

For each id you need, ask the owner for it, as `rules.md` ("Records") says, until planning_3 question 9 is ruled; if it
is ruled as recommended, take the next free id at writing time, checked against `main` and every open branch.

## Exit test

```bash
set -e
test -f src/simcore/core/kinematics.py
PYTHONPATH=src .venv/bin/python -c 'from simcore.core.refusals import RefusalCode as R; [getattr(R, n.upper()) for n in ("not_movable","out_of_travel","over_max_step","moved_this_tick")]'
grep -qE '^ *shift' data/world/actions.yaml
.venv/bin/pytest -q tests/test_replay.py tests/test_cross_tier.py tests/test_laws.py tests/test_ownership.py
test -f tests/test_kinematics.py; git cat-file -e origin/main:tests/test_kinematics.py 2>/dev/null && exit 1   # new
.venv/bin/pytest -q tests/test_kinematics.py
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

The permutation bar is proved red by a plant that resamples one cell. Then `prepush: PASS <sha>` and every CI job read
as `rules.md` says (six jobs since O169).
