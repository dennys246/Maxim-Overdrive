## Architecture: delta round 2 on the fold at 865ebe0a (diff e5e884b..865ebe0a)

Reader: the Architecture reader of delta round 1 (`delta1_architecture.md`), 2026-12-18, not the amendment's author.

**What I read and ran.** I read the whole fold diff `git diff e5e884b 865ebe0a`:
- `fire_solid.md`, `subcell_solids.md`, `sim_core.md` §5.1 and `torch_pilot.md` §3;
- the O217 record and the two generated decision indexes;
- `6_0b_fuel_objects.md`, `6_1_solid.md`, `checklists.md`, `roadmap.md`;
- `amendment.md`'s "Fold of delta round 1".

I treated every status and "Where" there as the author's claim (O25). I also checked the text around the diff:
- `records_layout.md` §3 ("What may change") and §5;
- `boundaries.md` §4.2 and `bodies.md`'s exchange-field rule;
- `sem_stimuli.md` §7.1, `subcell_solids.md` §5.1 and the O215 and O218 records;
- `checklists.md` "Step 5a";
- the code at `core/frames.py` (`Observation`), `adapters/sem/bridge.py` (`region_parts`), `core/fields.py`
  (`fuel_pending`, reserved) and `core/tick_digest.py` (only cell fields are digested, so retiring a reserved table
  moves no digest).

I compared 6.1's exit-test block, and everything after it, with 82452e6. I grepped the design, plan and roadmap trees
for `pending`, "drain" and `contact_exchange`, and listed `src/simcore/core/` against 6.0b's "Files you may touch".

I ran three lints from the worktree's `.venv`, with nothing installed, and each exited 0:
- `scripts/lint_contracts.py`;
- `scripts/lint_records.py` ("PASS (0 finding(s))");
- `scripts/lint_ids.py`.

`wc -w` against e5e884b:

| Document | e5e884b | 865ebe0a |
|---|---|---|
| `fire_solid.md` | 5,904 | 5,889 |
| `subcell_solids.md` | 5,992 | 5,992 |
| `sim_core.md` | 3,756 | 3,756 |
| `torch_pilot.md` | 5,009 | 5,007 |

No design document grew. The plans are 1,604 words (6.0b) and 1,335 words (6.1), both under 2,500. `origin/main`
(251819e3) has no O217 file.

### Status table

| Id | Status | Evidence |
|---|---|---|
| F1 (`pending` elsewhere) | fixed | **Every site from my delta-1 list has changed.** `sim_core.md` §5.1 line 137 now reads "keyed-table rows and the id counter (`fire_solid.md` §1.4 owns their timing)". `torch_pilot.md` §3 lines 98–99 read "(`fire_solid.md` §1.4, O216)". `subcell_solids.md` §3.1 lines 90–91 read "batch insertion (O216)". §3.1 line 113 says the limits are counted "with the batch's requests". §4.3 line 171 reads "in its batch". §8.4 line 349 reads "its batch counted". §11.4 line 463 now digests "the counter" with no `pending`. The checklists "Step 5a" (line 68), 6.1b (lines 277–278) and S1 (line 1021) cite §1.4 and O216 or name the counter. **A grep finds no `` `pending` `` that refers to fuel** in `docs/design/*.md`, `docs/plans/` or `roadmap.md`. The remaining hits are SEM's `pending` receipt, a different term. **The code's `fuel_pending`** (`fields.py` line 95, `tests/test_fields.py` lines 65 and 84, `generated/fields.md` line 18) is retired by 6.0b item 1 (lines 28–29), and 6.0b's files allow `fields.py`, `tests/` and `docs/generated/` (`fields.md`). It is a reserved table, and `tick_digest` hashes only cell fields (line 176), so retiring it moves no digest. |
| F2 (S1–S3 accept strikes on object-only regions) | fixed | **The S1–S3 window now agrees with O215 throughout `subcell_solids.md`.** §2.3's acts row (line 71) refuses an act but `kindle` on an object-only region, `object_only_region` (O215), and drops "accepted". The row's last line (line 75) reads "No row changes a refusal code but O215's, until S3". §4.3 (line 175) applies the "gone" rule "after O215's refusal", so S1's `_check_region` keeps the 6.0b branch ahead of it. §11.3 lists the code (line 447), so the "one set of codes" includes it. The representation rule names the exception (line 453, "O215's aside"). The S0 row (line 485) now cites "6.0b to S3 (O215, §11.3)" in place of the contradicting §2.3. **My delta-1 scenario is closed:** S1's builder now finds the refusal in §2.3, §4.3 and §11.3, so `strike plank` stays refused from S1 to S3. |
| F3 (6.1's exit test) | fixed | `diff` of `6_1_solid.md` from "## Exit test" to the end of the file at 82452e6 against 865ebe0a prints nothing: the block is restored byte for byte. It has a separate fence line, `set -e`, and the `MAXIM_OVERDRIVE_ALL_TIERS=1 … tests/test_solid.py tests/fire/` line is no longer swallowed into a comment. |
| F4 (6.0b's gate) | fixed | **The gate is now stated once and the roadmap links to it.** `6_0b_fuel_objects.md` lines 4–8 let 6.0b start only when "every BLOCKER of that pass and of the amendment's delta rounds [is] set `fixed` or `deferred` by a reviewer, or overruled by the owner in a record (O25; …)", and say "if any hasn't, stop and tell the owner". `roadmap.md`'s 6.0b row (line 132) says "each BLOCKER reviewer-set `fixed` or `deferred` or overruled by the owner (the brief's gate)", pointing to the brief rather than restating a second gate. A ruling alone no longer counts as closing a BLOCKER, and neither does an author's fold claim. |
| F5 (the generated gaps file) | fixed | `fire_solid.md` §3.1 (line 158) now says the gap is recorded "in `docs/known_gaps/`". 6.0b's files (lines 95–96) add "any gap item 2's cost names, and `docs/known_gaps.md` (generated)". |
| F6, with A-N1's NIT (the status line) | fixed | `fire_solid.md` line 3 now reads "O215–O220 amend it; reviewers set the statuses in `reviews/fire_solid/fold.md` (O208) and `amendment.md`". It no longer gives the document a label O208 doesn't give it, and it no longer claims the statuses are set. A-N1's request for a status line pointing at the rulings is still met. |

### The O217 ruling: amended in place is acceptable; no new record is needed

**Ruling: amending O217 in place is acceptable.** Four facts support it:
- **The rule compares with the base.** `records_layout.md` §3's "What may change" says "a decision file never
  changes", measured "compared with the base (§5, RL12)". §5 defines the base as the merge base with a freshly fetched
  `origin/main`.
- **O217 is not on the base.** `git cat-file -e origin/main:docs/design/decisions/fire_model/O217-…` fails ("not in
  'origin/main'"), and `origin/main` has no O21x file in `fire_model/`. On this branch the record is a new file, so the
  rule has no earlier version to protect. `lint_records` agrees (0 findings).
- **No `main` citation is stranded.** Nothing on `main` cites O217, so its outdated wording resolves nowhere.
- **The history is kept.** The record names the first placement, the owner's later "yes, go with skin counted in the
  cells" and the review that caused the change. The O217 rows of delta round 1 in `reviews/fire_solid/` show the first
  version.

**What a new id would have cost.** It would have left an O217 on this branch that never reached `main` and was
superseded before merge, and an `amends` chain that a reader must follow for no gain.

**When this stops holding.** The ruling holds only while O217 is unmerged. Once it merges, any further change is a new
record with `amends: [O217]`. The record's `date` is still 2026-12-18 and the amendment was the same day, so no date
is misstated.

### New findings

**N1. SHOULD-FIX. `sim_core.md::§5.1` ("Laws couple only through fields") now gives fuel contact's
`contact_exchange` a meaning no other owner holds, and two documents contradict it.**

The fold's new text (lines 143–145) reads: "A handed exchange is a declared field per coupling row
(`contact_exchange`), written by one law, read and reset by another, saved, booked by the ledger when it lands; fuel
contact solves both sides together, writing it for the ledger alone (O218)."

1. **O218 doesn't say this.** Its record states the joint solve and never mentions `contact_exchange`. `fire_solid.md`
   §3.2, which owns the scheme, doesn't mention the field either (a grep of `fire_solid.md` for "exchange" finds only
   line 169's prose and §7's module row). So the field's meaning on the fuel path is stated only in `sim_core.md`,
   citing a record that doesn't contain it.
2. **No reader resets it.** "Read and reset by another" has no law to name on the fuel path, and the ledger is not a
   law. The text doesn't say who resets the field or when.
3. **`checklists.md` "Step 5a" (line 65) contradicts it.** It still requires "a test that the solid law resets it at
   its physics step". `subcell_solids.md` §5.1 (line 189) still says §7.1's exchange is one "which the solid law reads
   and resets like `contact_exchange`". `bodies.md` (line 294) cites `sim_core.md` §5.1 for "one writer and one reader
   that resets it".
4. **6.0b's builder can't repair any of these.** Its files allow `sim_core.md` §9 and §14 only, and the checklists'
   "Step 6" and "Content identity" sections only.

*Failure scenario:* the 6.0b builder writes the joint solve in `coupling.py`, and also writes `contact_exchange` "for
the ledger alone", which no law resets. The field is saved and digested (`fields.py`: "saved yes, digested yes"), so
either it accumulates across steps, double-booking the ledger, or the builder adds a reset in `solid.py` to satisfy
the "Step 5a" checklist test, making a second law handle a value the solve already applied. That is the handed flux
O218 rejected, back by another route. Wire N5 raised the same ambiguity, and this fold moved it from §5.1 into a
contradiction across three documents.

*Fix (unverified):* state the field's meaning on the fuel path in one owner, `fire_solid.md` §3.2 with O218 or
`sim_core.md` §5.1, including who resets it. Then make "Step 5a" line 65, `subcell_solids.md` §5.1 and `bodies.md`
link to that owner in this branch.

**N2. SHOULD-FIX. `6_0b_fuel_objects.md::Files you may touch` doesn't let the builder do what item 2 now requires
under the amended O217.**

1. **What the item requires.** Item 2 (lines 42–49) requires "a test per other writer of those cells' energy (heat's
   lateral conduction, deposits, damage) that the cell's field stays the profile's integral". O217 and `fire_solid.md`
   §3.2 (lines 174–176) say each of those writers "updates the profile, not only the mean".
2. **Which modules hold those writers.** `heat.py` (temperature's only law writer, `generated/fields.md`), `deposit.py`
   and `damage/`.
3. **What the list allows.** It names 16 modules in `src/simcore/core/`: `fuel.py`, `fuel_geometry.py`,
   `coupling.py`, `fields.py`, `topology.py`, `scene.py`, `imagination.py`, `applier.py`, `world.py`, `simulation.py`,
   `checkpoint.py`, `tick_digest.py`, `refusals.py`, `limits.py`, `physics.py` and `frames.py`. Neither `heat.py`,
   `deposit.py`, `damage/` nor `stepping.py` is among them.

*Failure scenario:* the builder follows the list literally and can't make heat update the skin profile. They have
two choices:
- stop, which is the right outcome, but the brief's stop clause covers only a cost or determinism miss, not this;
- add a reconciliation in `coupling.py` that rewrites the overlapped cells' temperature after heat has run.

The second is an undeclared second writer of `temperature` that reorders the flow `sim_core.md` §5.1 owns, a band-aid
the review then has to unpick.

*Fix (unverified):* add `heat.py`, `deposit.py` (and `damage/`, if damage writes cell energy) to the list, scoped to
"O217's writer rule". Separately, confirm that heat's own contract (`world_model.md` §3 or `sim_core.md`) links to
`fire_solid.md` §3.2 for the rule rather than leaving a law's duty stated only in another subsystem's design.

**N3. NIT. The O218 record no longer matches its owner section.** The record's title and rule say "one implicit
solve over an object's nodes and the skins it touches". `fire_solid.md` §3.2 (line 181), the record's
`owner_section`, now says "one implicit solve per contact cluster, the connected set of objects and skins joined by
`contact` rows". When two objects share a skin, these are different systems. The section owns the contract, so the
code follows §3.2, but a reader of the decision index sees the narrower rule. The fold amended O217 in place for the
same kind of change, so O218 can be amended the same way before merge, as in the ruling above.

**Checked, no finding:**
- **The new `Frame.object_only` (on `Observation`).** 6.0b's files allow `frames.py` and `sem/bridge.py` for O215.
  `region_parts` reads `frames.latest`, typed as `Observation`, so the bridge can learn object-only regions only from
  that protocol. `boundaries.md` §4.2 owns the rule for `Observation` (immutable samples of a published frame), not a
  member list, so the addition restates nothing.
- **Material cut from `fire_solid.md`.** The cuts are restatements whose owners still hold them. The FDS-fixtures
  licence line is in 6.1 item 5. The "a content change refuses older logs" sentence belongs to `boundaries.md` §6.3.
  The rationale cuts (tiles' cost, `judge`'s gap) state no contract.
- **The deferrals into 6.0b and 6.1.** Each is carried by a numbered item in its plan, and each plan's files allow the
  work:
  - Determinism NF-D3 and NF-D2 go to 6.0b item 2, in `coupling.py`, with a gap allowed;
  - EX-B4/P-B2 and NF-D3 go to 6.1 item 7;
  - P-B3 and NF-D2 go to 6.1 item 4;
  - NF-3, second half, goes to 6.1 item 2.
