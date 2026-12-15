# Step 5b design review, delta round: Executor

**Lens:** Executor: are the folded design's claims about the tree, the documents and the numbers true? **Read:**
`git diff origin/main..HEAD` at `953b0b7` (0cdbbba, O172; 953b0b7, fold 2 and O173), `fold2.md`, O172, O173, and
the sections the diff links to; `src/` at HEAD. **Ran:** `scripts/lint_standards.py --base origin/main`:
`PASS (0 finding(s))`. Word counts (marker lines excluded), origin/main to HEAD: `bodies.md` 5,969 → 5,313,
`boundaries.md` 10,687 → 10,593, `sim_core.md` 3,762 → 3,761, `client_rendering.md` 3,718 → 3,713,
`sem_stimuli.md` 5,882 → 5,875, `tile_and_client.md` 5,185 → 5,182. No design document grew. Budget cuts checked: each removed gate or
correction stands elsewhere (sem's burst gate at `checklists.md` 693; `on_substep` gone from `src/`).

**Counts:** 0 BLOCKER, 6 SHOULD-FIX, 4 NIT. **Stop rule:** none of the new findings is a BLOCKER. Seven are CONTRACT
(DE1–DE5, DE7, DE9) and must still fold, two are MECHANISM (DE6, DE8, each with its trigger), and DE10 is
record hygiene.

## Statuses of round 1's Executor findings

All 19 are set, not only those left open or touched by fold 2: fold 1's folds never had a reviewer status, and
README planned this round to read fold 1 with the rulings. Read from the tree at `953b0b7`.

| Id | Status | Read from the tree |
|---|---|---|
| E1 | fixed | `no_regulation` appended (§6.3), stage 2 (§6.1); NPC receipt `accepted`, as sem §6.2 lists. See DE1 |
| E2 | fixed | §6.3 names 5b the first producer; class strings move in 5b's code |
| E3 | fixed | §5.3: `kindle` keeps `no_igniter` for an empty hand, which matches tile §6.2 line 381. The fix leads to DE1 |
| E4 | fixed | sem §7.1 names the need laws; `boundaries.md` §6.4 and `sim_core.md` §2 name the writers. See DE8 |
| E5 | fixed | `boundaries.md` §6.2: the instance's content is inline in `join`. §6.3: "Body instances and bindings ride `join` lines" |
| E6 | fixed | §3.3 and tile §2.2: gaze is yaw and pitch in mrad, 2 × i16, with no canonicalisation. The 36 B row recounts: 4+1+12+4+4+1+1+1+2+4+2 |
| E7 | fixed | `douse {point_mm}` with `target: null` (§6.1). `boundaries.md` §6.2: target is null for a kind aimed at a point |
| E8 | fixed | §9 no longer names the body modulator |
| E9 | fixed | tile §2.2: "`energy` and `dose` … wait for stores of their own" |
| E10 | fixed (moot) | #133 merged (`f6b2e62`) before #140, so the merge order holds. The text that states it is now false (DE6) |
| N1 | fixed | §6.1: "adds the moves, `kindle` and the body and held kinds" |
| N2 | fixed | §7.3's sentence is gone; the dtypes are in `client_rendering.md` §4.1 |
| N3 | rejected | Reason: the sentence's meaning stands in `bodies.md` §8.1, warmth's owner; nothing is lost |
| N4 | fixed | sem §4.5's "breathes on a default schedule" is gone |
| N5 | fixed | `sim_core.md` §2 has `Bodies`, `Items` and `Needs` rows |
| N6 | fixed | §2: `item_id` starts at 1. `boundaries.md` §6.2: actor ids start at 1, 0 means none |
| N7 | fixed | §5.1 marks the button order as the author's reading |
| N8 | fixed | §11 cites sem §3.1's per-point convection, not tile §2.1 |
| N9 | fixed | the referring sentence left §2 in fold 2's rewrite |

## New findings

### SHOULD-FIX

**DE1. An empty-handed `kindle` and an empty-handed `douse` get different receipts (CONTRACT).**
`sem_stimuli.md::§6.2` (marker and text) and `bodies.md::§5.3`. R3 rules that "the refusals that state the actor's
own condition … reach an NPC as receipt kinds". Sem §6.2 lists exactly four codes. But §5.3 keeps `no_igniter` for
`kindle` in both self-state cases (nothing held, the held item doesn't offer the act). `no_igniter` is not a receipt
kind, so it maps to `accepted`. Under the author's own criterion, `over_item_max` (the held item's maximum) and
`no_regulation` (the body's own declaration) are also self-state, and both map to `accepted`.

*Failure:* an NPC with empty hands sends `kindle` through its body modulator (tile §3.2, DC-S7) and is told
`accepted`. The same NPC sends `douse` and is told `empty_handed`. One condition gets two receipts depending on the
act. Its `regulate` is always `accepted` though no 5b body declares regulation.

*Fix (unverified):* state the rule as a property of the code (it states the actor's body or held item) and list
every code it covers, or record that `no_igniter`, `over_item_max` and `no_regulation` are named exceptions to
R3. Either way the owner may need to say which.

**DE2. O172 R3's "author's reading" fails the check it asked for (CONTRACT).**
`decisions/sem_stimuli/O172…md::R3`. The reading says a code is self-state "only if its outcome depends on nothing
the actor has not already sensed". In 5b no row senses a hold or a charge: `bodies.md` §7.2 lets no perceiver read
`charge`, and the weight at the hand's skin points is only an example of a future row (§7.2, §10). So by that
test, `item_spent` is not self-state, and neither are `hands_full` or `empty_handed`. The owner's list includes all
three.

*Failure:* the reading is meant to classify the next code. A build session applies it, excludes `item_spent`, and
contradicts the ruling. If it applies the ruling instead, the NPC learns its extinguisher's charge from the receipt,
which is a value it cannot otherwise sense. 

*Fix (unverified):* restate the reading as "depends only on the actor's body and its held item, never on a thing
in the world". That test passes all four codes and `act_not_offered`'s held-thing-only check (§5.3 checks the act
against the held item only, which is true as written).

**DE3. A test-only need can't reach the digest or the header as `bodies.md` §8.4 says (CONTRACT).**
`bodies.md::§8.2, §8.4` and `sim_core.md::§9` member 8. Fields are a module-level constant
(`src/simcore/core/fields.py:65`, `FIELDS = (`), and the header's `registry` digest covers that constant
(`intent_log.py:140`). Member 8 digests "each digested `body_points` field, in registry order". Under O172 R2, a
test-only need is "registered into the `NeedRegistry` that test constructs, never into shipped code". So its store
is either not in `FIELDS` (and then member 8 never digests it) or added to a shipped constant from a test.

*Failure:* §8.4's test, "reaches … the header, the tick digest and replay, bit-identical", either fails or is
written against a registry the design doesn't define. Its plant, "removing its file changes the header digest"
(checklist), has nothing to measure. `fold2.md` admits this part of D-S5 is unfolded; the designs carry no open marker.

*Fix (unverified):* state where a registered need's fields enter the field registry and the `registry` digest:
built from the `NeedRegistry` at construction, or declared in code.

**DE4. Per-session masking in the `bodies` message is unspecified (CONTRACT).**
`client_rendering.md::§4.1` (`bodies` row, "built per session") and `bodies.md::§7.2`. The items table has a
`charge` column for every item, but a session may see only its own held item's charge. Fold 2 removed "How a shared
encoding carries per-session rows: **open (review Q4)**". R4 rules the carrier, not the masking.

*Failure:* the 5b branch has to commit golden wire fixtures (R4). It can't choose between omitting the column per
row, sending 0 (which is also "none", §5.1) or using a sentinel without settling a wire contract with no owner. The
Godot decoder written against one choice refuses the other.

*Fix (unverified):* state the masked value or row rule.

**DE5. The digest and checkpoint state pilots as empty while 5b ships pilot rows (CONTRACT).**
`sim_core.md::§9`. Member 6 still reads "`pilots` … no rows yet", and the checkpoint holds "members 1–4's and
7–9's" state. Both lines were edited in fold 2. Tile §2.2 says 5b ships the pilots table, tile §3.2 gives 5b's
`kindle` a pilot lifecycle, and `torch_pilot.md` §1 item 2 says "The pilot is state … saved and digested".

*Failure:* a checkpoint taken during a live 5b kindle drops the pilot. The restored world stops heating the crate
that the live run kept heating, and the tick digests diverge. If the state lives in `sources` instead, the design
doesn't say so.

*Fix (unverified):* say which member holds a 5b kindle's live state, and include member 6 in the checkpoint if it
is pilots.

**DE6. `checklists.md` "Step 5b" contradicts the rulings it builds from (MECHANISM; trigger: the start of 5b's code
step).** Fold 2 didn't touch the checklist, and §13 no longer lists it:
- line 353, "The carrier's goldens follow `reviews/bodies/README.md` Q4", points at a question, not at
  `client_rendering.md` §4.1. The checklist has no test for the `bodies` message's round trip, its Godot decoder,
  `i16`/`i32` or `hello` at protocol 1, all of which O172 R4 requires.
- the §8.2 bullet tests "a need file's every rejection path (… an unknown law name, a coupling that writes an
  effector)". Under R2 a law and a coupling's writes are declared in code, so those become registration checks, not
  file refusals.
- the §8.4 bullet still says "a test-only need from a fixture file".

*Failure:* 5b ships the message with no golden, or tests file refusals that no longer exist.

### NIT

**DE7. Stale status text that fold 2 rewrote (CONTRACT, cheap).** `bodies.md::header` says "O171 (… recorded on PR
#133, not yet merged) … **This branch merges after #133.**" #133 merged at `f6b2e62`, before #140. §5.2 cites "the
lesson on holding, on PR #133", which is lesson 71 on main. `docs/roadmap.md`'s 5b row still says "its open
questions are its §14 and `reviews/bodies/README.md`'s", and §14 now reads "None open".

**DE8. Where the store's writer allowlist lives is ambiguous (MECHANISM; trigger: 5b's ownership scan).** Sem §7.1
lists "load, motion, the applier, `tissue.py`, `irradiance.py`, `contact.py`, the need laws" and says the list lives
in `boundaries.md` §6.4's table. That table has no `load` row and names the body laws only as a class. A scan built
from either source fails on the other.

**DE9. Wire column names are given by one example (CONTRACT, cheap).** `client_rendering.md::§4.1`: "a column per
vector component (`pos_{x,y,z}_mm`…)". No names are given for `facing` (x, y), `gaze` (yaw, pitch), appearance's
two colours (L, a, b) or `centre_mm`. The decoder and the goldens need exact strings. *Fix (unverified):* one
naming rule.

**DE10. Record and commit claims.** Commit `953b0b7` says tile §6.2 was edited, but the diff doesn't touch it (it
didn't need to, per E3). O172's `tile_and_client` cell names §6.2 and its `sem_stimuli` cell names §3.1; neither
changed for O172. O173's `fire_model` cell names §5.4, which is unedited and says nothing about R4's gap (that lives
in the Known gap and `bodies.md` §10). `bodies.md::§6.1` now reads "`breathe` is out of v1 (O173 R3): no world
effect until the air need (§8.3); and `fallen` no producer", which is a broken sentence.

## The author's stated readings, checked

- **Couplings as code modules (D2):** consistent with D2; nothing contradicts it. Leftover: `boundaries.md` §6.3
  versions "each body and need law" without saying a coupling's law is among them (fold with DE3).
- **The tables in the `bodies` message:** `bodies.md` §7.1 now lists **five**, not four: actor, pilots, appearance
  rows, items and needs. All ride the message (`client_rendering.md` §4.1); `tick` lost the actor and pilots tables and nothing
  still puts them there; appearance keeps §4's send rule, and resync names `bodies`. Byte counts recheck: actor 36 B, items 25 B,
  needs 10 B, appearance 16 B, pilots 30 B.
- **`item_spent`:** the amount is fixed per act (§5.1, "the amount each act spends"), and §5.3 checks it before
  any target, so it depends on no target, which is true. Whether it depends only on what the actor has sensed is
  false (DE2).
- **Sem §6.2's "checked before any target":** true for `grab` (`hands_full` before `out_of_reach`), `drop`
  (`empty_handed` before reach) and the held acts (§5.3's order).
- **`contracts.md`:** `receipt.kinds` restates at 5. The largest reference outside the owner is `bodies.md` §6.3's
  four codes, so 5 is right. The `not: … bodies.md` exclusion is a code span in the block, which is legal under
  `lint_contracts.py`'s rule.
