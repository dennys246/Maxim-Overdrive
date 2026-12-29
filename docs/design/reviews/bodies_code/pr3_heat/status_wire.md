# Step 5b PR (3b): Wire integrity status check on the fold (O25)

Read: the tree at the fold, `fold2.diff`, `round1_wire.md`, `fold.md`'s last table, `code_review.md`. Nothing run
except greps. Statuses are this reader's.

| Finding | My status | Author's | Evidence (tree text) |
|---|---|---|---|
| W-1 BLOCKER, `tissue.yaml` not in the header | **fixed** | fixed | `boundaries.md` §6.3: "Content digests of ... the body archetypes, item types, spawns, tissue reservoir (`bodies.md` §8.2) and navigation constants"; "**Every version:** ... the body instance, the tissue reservoir; ... refused on mismatch." The header now identifies and versions it. The refusal test I offered isn't in the checklist (line below). |
| W-2, join tick's first step | **fixed** | fixed (Q-C) | `bodies.md` §8.2: "At `join` the applier writes the exchanges' initials; tissue, at step 3 of the join tick, solves the steady skin profile for them." O277 C1: "on a body's join tick solves the steady profile (... amendment 6, Q-C: no saved flag, no archetype initial; the applier writes only the exchanges' initials)". §3.1 no longer lists "an initial `tissue.skin`". `boundaries.md` §6.4: "the exchanges' archetype initials". Checklist: "a checkpoint taken on the join tick restores bit-identical (Wire W-2)". One reading, no unsaved state. |
| W-3, the initial's shape | **fixed** | fixed | §8.2: "an initial per archetype in J per m² of each point's area". One scalar per archetype, one byte reading per point. Whether one J/m² can equal warmth's per-point steady value is a test question (line below). |
| W-4, overwrite or add; lump or spread | **fixed in part; rest deferred** | fixed in part | Add: §8.2 "J per writer step (a second write before landing adds)". Spread: checklist PR (3b): "Deferred here by the delta round: whether a landed exchange enters at tissue's first substep or spread over the step, stated with the partitioned scheme's term (Physics N6)". Written, named, trigger PR (3b)'s tissue code. I accept it as a mechanism: only tissue's own integration depends on it. |
| W-5, "one writer" | **fixed in part; rest open** | fixed | Fixed: law bullet "one writing law and one reader that resets it"; exchanges bullet "written by its law, the applier at `join` and a restore". Open: that list leaves out the target law's reset, which is a write, and no text says how tissue, which "names no need", declares writes to fields that needs register. `sim_core.md` §6's writers column ("laws in cadence and tuple order, `Topology`, construction (and the save's loader), or an input appender ... This column is the writers' one owner") still names neither the applier nor a reset-by-registration writer. No deferral is written in the tree. Not a BLOCKER: the code-primary tuple and the byte-compared `fields.md` give one reading once built, and `test_a_law_reads_and_writes_only_what_it_declares` catches a mismatch. Fix cost: one clause in §8.2 ("and the target law, which resets it, by registration"), or a checklist row. |
| W-6, old `v2/` golden | **fixed** | fixed | Checklist PR (3b): "the current `v2/` golden kept, renamed, as a refusal fixture beside `alley-raw2.log` (Wire W-6)". `bodies.md` §12: "5b's commit names each break (`sim_core.md` §12)." |
| W-7, archetype v1 | **deferred** | deferred | Checklist PR (3b): "a v1 archetype file refused, not migrated, and where the thermal fields sit in its schema settled before it changes (Wire W-7)". Trigger: the archetype format's change in 3b. |
| W-8, member 8 naming, collation, `<f8` | **open** | deferred | Checklist PR (3b): "every digested `body_points` field is `<f8`, a non-`<f8` field refused at registration, each member-8 array named for its field and ordered by field name in code-point order (ARCH-15, Wire W-8)". The `<f8` refusal and naming are deferred correctly. But the collation I asked for was §8.2's exchange sum ("sums a field's exchanges in sorted key order"), which still names no key or collation. The fold put code-point order on member 8's field order instead, which contradicts §9 (BLOCKER below). |
| W-9, 6.0b's raw-4 on 3b | **rejected (not 3b's)** | no change | The finding said it was "6.0b's contract to state, not 3b's defect." The author's reason, "6.0b settled the order (3b first, raw-4 after)", is not in this tree: no `raw-4` text outside the reviews, and O219 and `fire_solid.md` §5.4 don't place the fuel members relative to members 8 and 9. That's for 6.0b's branch to show. Nothing for 3b to fold. |

## BLOCKER (new, came with this fold)

**WS-1: member 8's field order has two readings: registry order (`sim_core.md` §9) and code-point order (the checklist).**

- **Where:** `docs/plans/checklists.md`, "Deferred from PR (3a)'s review round", PR (3b) item: "each member-8 array
  named for its field and ordered by field name in code-point order (ARCH-15, Wire W-8)". That contradicts
  `sim_core.md` §9, which owns the digest: "8. each digested `body_points` field in registry order, an `<f8` array".
- **The two orders differ.** Registry order is need order by name, then each need's fields in its file's order:
  stores, each effector and its `.sum`, the period, then plant inputs (`registry.py::_need_fields`). Today's code
  follows it (`body/digest_rows.py::members` iterates `state.needs.fields`).
  - Within warmth, file order puts `core`, `skin_blood_flow`, `sweat_rate`, `metabolic_rate`.
  - Code-point order puts `warmth.core`, `warmth.metabolic_rate`, … first.
  - The registry's place for `warmth.skin` and `tissue.skin` against the need fields differs again.
- **Failure scenario:** the builder writes the checklist's test and makes member 8 follow code-point order. Every
  tick digest with a need then differs from what §9 specifies, and the re-recorded `v2/` golden is recorded under
  that order. A second implementation, or a later reader holding to §9, computes different bytes for the same state,
  and the golden passes only against the deviant code. If the builder follows §9 instead, the checklist's test goes
  red or gets edited to pass.
- **Fix (unverified):** delete "and ordered by field name in code-point order" from that checklist item, since §9's
  registry order stands. Put the collation where W-8 asked for it, on §8.2's exchange sum: "in code-point order of
  the registered field name", or the same words as a checklist test citing §8.2. Folding it is a one-clause edit
  either way.

## For the build checklist

- W-1: a test that edits one key of `data/world/tissue.yaml` and sees a recorded log refused on `content` before any
  tick, and the reservoir's `Format` named with its version.
- W-3: the data test "holds each archetype's initial exchange to warmth's steady value". Each point's area times one
  J/m² matches only if warmth's steady exchange per m² is the same at every point (perfusion and evaporation shared
  by area). Otherwise the test has to be stated per point, or the initial is wrong at join.
- W-5: tissue's declared writes include every exchange field registered into `tissue.skin`, with its place in the
  writers column. A plant: drop the reset from tissue's declared writes and the declared-writes test goes red.
- W-8: §9's member 8 entry says "named for it", as member 1 does (the name is hashed into the tick digest). The code
  already does this.
