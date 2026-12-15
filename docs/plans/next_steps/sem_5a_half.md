# The SEM stimulus contract's 5a half (`phase1/sem-5a`)

Step 5a's code is done apart from this half (6a, 6b and 6c merged; O113). O113 gave it a step of its own after 6c
and before 5b's code, and O118 left its brief to the third planning session. Its items are `checklists.md`'s "Step
5a", the bullet "The SEM stimulus contract's 5a half", and its contract is `sem_stimuli.md` v5 §5, §7.1 and §11.1.
§11.1 gives 5a "§5's reservations (lanes with their keys, header slots)": this step **reserves** the SEM slots and
fills only those whose source exists; the checklist's "5a fills them" and `intent_log.py`'s slot comment are corrected
to §11.1's word, and O123 (1)'s
"null until the SEM 5a half fills them" is read the same way unless the owner rules otherwise (planning_3 question 3).
**Start** when 6c has merged (it has, #120) and the owner has ruled planning_3 question 3:
- **(b), the recommendation: start now, cut.** `join`, `leave`, the `body_points` container and the agent lifecycle
  records (item 6) leave this step for 5b's code, which defines bodies and `body_key`. Everything else below is yours.
- **(a): start after the 5b design merges,** and take `join`, `leave`, `body_points` and item 6 too, as the 5b design
  states their fields.
If the owner hasn't ruled, stop and ask. Finish before 5b's code and `phase1/agents`. Follow [`rules.md`](rules.md).

**Your one job:** a replay can say which stimulus lane changed, and every SEM slot the header reserves has one stated
meaning: filled where its source exists (the `lanes` slot, from the field registry's lane keys: the empty set in every
shipped world, keyed for real only on item 10's toy row), and otherwise null with the step that fills it named, before
any body or agent writes a lane. Law versions are no SEM slot: they are the world part's `laws` (O123), refused on
change (`replay.py`'s `CONTENT_MISMATCH`), and within SEM they enter only as lane producers.

## First: the contract, then measure

Your first commit is the contract edit (items 2 and 3 in `sem_stimuli.md` §5 and `boundaries.md` §6.3, with the owner's
rulings), read by your review's lenses before any code, as a design that changes a header format is (CLAUDE.md). Then
count the items' lines and tests as `reviews/planning_step6/audit.md` did; past about 1,500 lines (5a's PR 4b measured
2,000 to 2,500 and was cut in three, O113), propose a cut to the owner before code.

**If the 5b design is still open and its Q1 is widened** onto `boundaries.md` §6.3 or `sem_stimuli.md` §11.1, never
edit those sections in parallel with it. Follow the owner's ruling on planning_3 question 3: as recommended, the design
leaves §6.3's SEM-slot and lane text and §11.1 to you, so your contract commit waits on nothing; if instead you adapt
to the design, your contract commit (item 2 needs §6.3) waits for the design to merge, which puts this step on the
critical path: tell the owner when you start.

## Scope

1. **Lane chains reserved** (`sem_stimuli.md` §5; A3-S5, W11, DP3-N2, S-F3, A3-N3): row lanes keyed `(name,
   derivation_version, producers)`, producers the closure over every law's declared reads and writes at any cadence,
   computed from the field registry; an events lane; empty in a world with no NPC. The per-tick bound lane per NPC,
   whose key holds `bindings_digest` and the receipt-vocabulary version, is reserved by name only: bindings ride
   `join` records and are `phase1/agents`' (§11.1), so its key waits for the first step that logs bindings.
2. **Per-lane typing** (6c's delta, Bio-faithful D3): `rows` and `lanes` are each one digest today, so a replay can't
   tell which lane changed. Decide, in `sem_stimuli.md` §5 and `boundaries.md` §6.3 in place, a v1 header with
   per-lane entries or §5's lane keys carried elsewhere in the log; either is an `intent_log` version bump with its
   migration, reading a v0 log's null slots as "no lanes". The 5b design states "intent log v1" (its `bodies.md`
   §6.1, §14): tell its session that its v1 becomes the next after yours (under (a) it has merged: correct
   those numbers in place yourself), and take the next after whatever merged.
3. **Filled-slot policy** (D3's second half): O152 (2) says the SEM slots are reported, never refused; §5 refuses when
   a changed lane is one an NPC bound. State at §5 which governs once slots are filled (the recommendation to put to
   the owner if it isn't plain: reported for unbound lanes, refused for bound ones, §5's rule). Build the reported
   side, with item 10's unbound plants. The refuse-on-bound branch and its plant ("a changed bound lane is refused")
   go to `checklists.md`'s "The agent line's PR" as state: nothing in the log says which lane an NPC bound until
   bindings are logged, and a stand-in would be a second binding contract.
4. **The slots, one meaning each** (DP3-N3, DP-F-S3), stated at §5: filled now, `lanes` (item 1; the empty set in a
   world with no NPC). Null, each with its filling step named: `stimulus_schema_version`, `rows`, `vocabulary` and
   `id_maps` (`phase1/agents`, which owns `schema.py`'s rows, the binding vocabulary and the id maps, §11.1);
   `bound_frame_version` and `receipt_version` (`phase1/agents`, which builds `BoundFrame` and receipts); and the
   `constants` slot, whose seven members are all required (`intent_log._SEM_CONSTANTS`): it stays null as a whole until
   every member has a derived source, unless item 2's bump makes the members nullable one by one. Name each member's
   source step, the irradiance and tissue laws for four (`tissue_temperature`, §11.1) and a named step for
   `event_byte_budget`, `max_cognition_divisor` and `max_emitters`, in one state item in `checklists.md`'s "The SEM
   stimulus laws" (or the section of the step that owns D10). No value is invented to fill a slot, and no SEM `laws`
   slot is added. **6c's BF4:** say at §6.2 which version `receipt_version` will name (the receipt vocabulary's), and
   test the null's meaning now.
5. **`Replay.sem`'s replaying side** (6c's Bio-faithful D2): compare the log's slots with the replaying world's, not
   with `EMPTY_SEM`, and have `Recorder` write the world's slots, not `dict(EMPTY_SEM)`, so an unchanged log on an
   unchanged build reports nothing; a test that a recorded header's slots equal the replaying world's, and a plant that
   reaches `found["sem"]` with the world part equal: item 10's toy row with its `derivation_version` bumped between the
   log and the replaying world, under an unchanged law tuple, is named. Prove it by restoring `EMPTY_SEM` in
   `replay.py`'s comparison and watching it go red (a changed law version can't serve: the world part refuses it first).
6. **The agent lifecycle records** `agent_ready` and `agent_failed` (§4.5; `boundaries.md` §6.1), under (a) only:
   reserved as record kinds whose payload keys on `body_key` as 5b's `join` defines it, which is a vocabulary bump
   (`intent_log.VOCABULARY` counts record kinds): take the next after whatever merged. Under (b) they go with `join`.
7. **The per-tick law slot, the two-rate contact exchange and `radiant_emitters`** (DP-F-N1), as §7.1's seams.
8. **The `forbidden` lists** from `_core_modules()` with `as_packages = false`, held by an equality test (N-S3).
9. **Content identity's BD3:** the name an entity carries reaches a bound agent with no visibility condition. Say at
   its one owner, `boundaries.md` §4.4, that the attribution a name carries is accepted, and tag "an entity name known
   without being perceived" ANALOG there, naming the step that earns it: §4.4's perceiver half (the first NPC body)
   extends to entity names, so a name is known only when its carrier is perceived. Add that as an item, as state, to
   `checklists.md`'s "The SEM stimulus laws" section, where the first body is.
10. **The digest plants on a toy row** (§9; Y7, S-F4, N-F5, A3-S5): a one-quantum toy law change names its first
    differing tick through the lanes; a toy producer two hops upstream bumped alone changes the row's key; an unbound
    row added stays green.

**Not yours:** under (b), `join`, `leave`, `body_points` and item 6; the bound lane's key and its refusal; filling
`BoundFrame`, receipt and constants slots; 6c's BF3 (step 7 closes it on the host recorder's paths, the agent line on
the agent port); the bridge's `TEMPORARY(phase1/agents)` port (`phase1/agents`); any body law; the 5a SEM fold rows
beyond those listed, whose statuses your reviewers set from the tree (checklist "Step 5a", the fold-rows bullet).

## Files you may touch

`src/simcore/core/` (`fields.py`, `physics.py`, `law.py`, `simulation.py`, a new `stimuli/` package only for the lane
keys), `src/simcore/host/` (`intent_log.py`, `recorder.py`, `replay.py`), `scripts/gate_rows.py` and
`scripts/lint_gates.py` (the log reader's rows), `pyproject.toml` (the `forbidden` lists), `tests/`,
`tests/fixtures/formats/` (the header's new version), `tests/fixtures/replay/` (a re-record if the header moves),
`docs/generated/fields.md`, `docs/design/sem_stimuli.md` §4.5, §5, §6.2, §7.1, §11.1 and `boundaries.md` §4.4, §6.1,
§6.3 (in place, under the rule above), `docs/plans/checklists.md` ("Step 5a", as state, moving under (b) `join`,
`leave`, `body_points` and the lifecycle records to "Step 5b"; "The agent line's PR", one item, and "The SEM stimulus
laws", two items, as state), under (a) only the merged 5b design's intent-log and vocabulary version numbers in its
owner sections (`bodies.md` §6.1, §14, or wherever its Q1 moved them), corrected in place, `docs/roadmap.md` (the 5a and
5b rows), and `docs/design/reviews/sem_5a/`.

## Review

Executor, Architecture, Wire integrity, Determinism and replay, and Bio-faithful integration. One round, one delta,
then stop ([`rules.md`](rules.md)).

## Ids

The rulings asked in items 2 and 3 need decision ids, and a lesson if the work teaches one about Maxim's frames: for
each, ask the owner for it, as `rules.md` ("Records") says, until planning_3 question 9 is ruled; if it is ruled as
recommended, take the next free id at writing time, checked against `main` and every open branch.

## Exit test

```bash
set -e
! grep -n 'EMPTY_SEM)' src/simcore/host/replay.py src/simcore/host/recorder.py || exit 1   # both sides are the world's
grep -qn 'receipt_version' docs/design/sem_stimuli.md            # 6c's BF4: which version, stated at its owner
grep -qiE 'known without being (perceived|seen)' docs/design/boundaries.md   # BD3 tagged at §4.4
.venv/bin/pytest -q tests/test_intent_log.py tests/test_replay.py tests/test_tooling_config.py tests/test_fields.py
test -f tests/test_sem_lanes.py; git cat-file -e origin/main:tests/test_sem_lanes.py 2>/dev/null && exit 1   # new
.venv/bin/pytest -q tests/test_sem_lanes.py   # lanes, slots' meanings, the recorder's slots, the toy-row plants
.venv/bin/python scripts/lint_standards.py --base origin/main >/dev/null
```

Each plant in item 10 is proved red by deletion in the commit message. Then `prepush: PASS <sha>`, every CI job read as
`rules.md` says (six jobs since O169), and the replay golden still matches or, if the header moved, is re-recorded on
CI's Linux image (O152 (4), O153 (2)) with its break named, never on a Mac.
