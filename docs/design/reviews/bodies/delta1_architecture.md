# Step 5b design review, delta round 1: Architecture

**Reader:** Architecture lens (`docs/code_review.md`, "Design reviews"). **Diff:** `git diff origin/main..HEAD` at
953b0b7 (0cdbbba, O172; 953b0b7, fold 2 and O173). **Author's account:** `fold2.md`. Statuses are read from the tree,
not from `fold.md` or `fold2.md`. Per the README's stop rule this is the last paper round.

**Counts:** 1 BLOCKER, 3 SHOULD-FIX, 4 NIT (new). Statuses set: 8.

## What I checked

- **Word budgets** (B24), `origin/main` → HEAD, words: `bodies.md` 5,969 → 5,313; `boundaries.md` 10,739 → 10,645;
  `sim_core.md` 3,762 → 3,761; `client_rendering.md` 3,736 → 3,732; `tile_and_client.md` 5,233 → 5,230;
  `sem_stimuli.md` 5,893 → 5,891; `contracts.md` 666 → 666. No existing design grew, with or without marker lines.
- **Lint:** `scripts/lint_standards.py` on this tree: PASS, 0 findings.
- **Every cut** from `boundaries.md`, `sim_core.md`, `client_rendering.md`, `tile_and_client.md` and `sem_stimuli.md`
  against `origin/main`. None was a live contract: the v1-to-v2 summary and the TEMPORARY marker's history are
  history; `on_substep` no longer exists in `src/`; `docs/architecture.md` no longer says "turn-based"; FPH-B1–B3
  live in `checklists.md` (line 417); the event-buffer gates live in `checklists.md` (line 693); OD-I1 is closed
  (roadmap row "Lock 1.3.5"); `client_rendering.md` §5.1's option table became prose with the same verdict.
- **The layer contracts** (`sem_stimuli.md` §7.3's `body-protected`) against where need fields are declared, and
  `sim_core.md` §6 against that.
- **O172 R3's author's reading** against `bodies.md` §5.2, §5.3 and §7.2's check orders and leak rules.
- **The writer lists** in `boundaries.md` §6.4 and `sem_stimuli.md` §7.1, and the couplings against them.

## Status of round 1 findings

Only the findings fold 1 left open, or that fold 2 touched. The rest keep what the round's other readers set.

| Finding | Status | Reason, read from the tree |
|---|---|---|
| A-B1 | fixed | §8.2 now gives effectors a registry-keyed carrier (`regulate`), reads of body-law and other needs' fields, warmth's `perfusion_exchange`; §6.1 says intake kinds are vocabulary bumps; need laws are in sem §7.1's allowlist. The part that waited on Q2 (how stores join the field registry) is not fixed; it is carried by A-B2 and DA-B1 below, not here. |
| A-B2 | open | D2 stands (O172 R2) and §8.2 says need modules declare their fields, but `sim_core.md` §6, the registry's owner, still says "one tuple of `FieldSpec` values in `simcore/core/fields.py`". A-B2 asked that §6 say how stores enter "in place"; it doesn't, and DA-B1 shows the current text can't be built as written. |
| A-B3 | fixed | `boundaries.md` §6.2–§6.4, `sim_core.md` §2, §9, §14, `client_rendering.md` §4.1, `tile_and_client.md` §1.3, §3.3 and `sem_stimuli.md` §4.1, §6.2, §11.1 are edited in place; `bodies.md` §2, §6, §7, §12 link; §13 is a list. Residue: DA-N1. |
| A-S13 | fixed | #133 merged (f6b2e62); O171 and lesson 71 are on this tree. The Status line is now stale (DA-N2). |
| A-N2 | open | Not folded. Judged a defect, now SHOULD-FIX: DA-S1. |
| A-N7 | fixed | The cut sentence's meaning (the core rises beside a fire, falls in the cold) is in `bodies.md` §8.1; nothing depends on it. |
| A-S6 | fixed | Fold 2 touched §6.1: kind classes stated, `douse {point_mm}` stated, tile §3.1 links. |
| A-S11 | fixed | Fold 2 touched §7.2: a self-state receipt is named as the second route a held thing's state reaches an NPC, consistent with O172 R3. |

## New findings

### DA-B1 (BLOCKER, CONTRACT). Need fields can't join the code-primary registry the way `sim_core.md` §6 states it

`sim_core.md::§6`, `§9` (member 8); `bodies.md::§8.2`, `§8.4`, `§12`; `sem_stimuli.md::§7.3` (`body-protected`)

**Defect.** `bodies.md` §8.2: "A need is a registered code module in `core/body/needs/` … it declares its fields
(stores, effectors, plant inputs)". `sim_core.md` §6 (not edited): the registry is "one tuple … in
`simcore/core/fields.py`", and every reader (storage, digest, save, `docs/generated/fields.md`, compared byte for
byte) takes it from there. `body-protected` lets only layer 6, `simcore.core.stimuli` and `simcore.adapters` import
`simcore.core.body`, so `core/fields.py` cannot import the need modules. Two readings remain, and both break a
stated contract:

- `fields.py` lists warmth's `FieldSpec`s itself: a need name outside its module (the §8.2 lint fails), and a new
  need edits a shared list (input 6, O145's "added, never edited").
- Layer 6 assembles the registry at construction from `fields.FIELDS` plus the `NeedRegistry`: then §6's "one
  tuple" is false, and nothing states the assembled order (sim_core §9 member 8 digests "in registry order"), what
  the header's `registry` digest covers (today computed from `fields.FIELDS`, D-S5), or what `fields.md` is
  generated from. §8.4's test-only need, "a module in its test" (which also contradicts "a module in
  `core/body/needs/`"), reaches the digest only under this reading.

**Failure scenario.** 5b's coder follows sim_core §6 and generates `fields.md` and the `registry` digest from
`fields.FIELDS`. The test-only need's stores are digested (member 8 iterates the assembled set) but are not in the
`registry` digest, so a log recorded with the test need replays against a world without it with no header refusal,
failing only at the first digest mismatch; and the writers column, "the writers' one owner", has no row for any need
store. This is D-S5's unfolded part, and it is contract: the header, the digest and the save depend on it.

**Proposed direction (unverified).** sim_core §6 states, in place: the registry is `fields.FIELDS` followed by each
registered need's `FieldSpec`s in need order, assembled once by layer 6 at construction; the `registry` digest and
member 8 run over the assembled registry, so a test need changes the digest; `fields.md` is generated from the
shipped needs. §8.2 drops "in `core/body/needs/`" for test needs.

### DA-S1 (SHOULD-FIX, CONTRACT). `kindle`'s `no_igniter` is self-state but reaches an NPC as `accepted` (A-N2)

`bodies.md::§5.3`, `§6.1`; `sem_stimuli.md::§6.2`; `tile_and_client.md::§6.2`

**Defect.** O172 R3 rules that refusals stating the actor's own condition reach an NPC as receipt kinds. `kindle`
with nothing held, or holding an extinguisher, is refused `no_igniter`: the same self-state condition as
`empty_handed` and `act_not_offered`, checked before any target. `no_igniter` is not in sem §6.2's list, so its
receipt is `accepted`. One condition, two receipts by kind: `douse` while holding a torch says `act_not_offered`;
`kindle` while holding an extinguisher says `accepted`. That is the per-kind special case A-N2 named, and R3 made it
observable to agents.

**Fold 2's reason doesn't hold.** "Unifying leaves an append-only code with no producer": `no_igniter` has no
producer today (`refusals.py`, producer "step 6 (fire)"), and an append-only code may stay unproduced, as `ignite`
stays in vocabulary v0. Fold 1's reason (it edits tile §6.2) is gone: O172 R1 names tile §6.2.

**Failure scenario.** In `phase1/agents`, an NPC with an empty hand calls its kindle tool. Its receipt is
`accepted`; no pilot appears. The agent is credited for an act that cannot happen, OD-A16's credit problem in a new
form, while the same agent calling `douse` empty-handed learns `empty_handed`.

**Proposed direction (unverified).** `kindle` uses §5.3's codes; tile §6.2's variant asserts `empty_handed`;
`no_igniter` stays in the enum with no producer. The same test puts `no_regulation` (the actor's own body declares no
regulation, so `regulate` gets `accepted`, §6.1) in question; that one is a NIT, since no 5b NPC regulates.

### DA-S2 (SHOULD-FIX, CONTRACT). Couplings, now code modules, have no tick place, no header version and no writer slot

`bodies.md::§8.2` ("A coupling"), `§2`; `sem_stimuli.md::§4.1`, `§7.1`; `boundaries.md::§6.3`, `§6.4`

**Defect.** Fold 2 makes a coupling "a registered module naming its law" (the author's reading of D2; O172 R2
rules need stores only, and §8.2 doesn't mark it as a reading, unlike O172's own lines). The reading is sound:
D2 keeps writers in code, so a data-defined coupling would add writers from data. But the contracts a law needs
weren't given to couplings:
- **Tick place:** sem §4.1 step 3 and bodies §2 run "contact, tissue, then the need laws". Couplings write plant
  inputs that need laws read; whether they run before, after or interleaved is unstated, and the answer changes
  results.
- **Header:** boundaries §6.3 records "each body and need law's" version; a coupling law's isn't recorded, so
  a changed coupling replays an old log with no header refusal.
- **Writers:** plant inputs are per-body fields "written only by couplings"; neither sem §7.1's allowlist nor
  boundaries §6.4's table names couplings, so the ownership scan fails on the first coupling or gets an exemption.

**Failure scenario.** The first coupling (dehydration capping `sweat_rate`'s delivery) lands; its author places it
after the need laws, so warmth reads last tick's cap. Its version isn't in the header, and the store's ownership
scan refuses its write.

**Proposed direction (unverified).** Either state all three in their owners, or, since 5b builds no coupling (§8.4),
move couplings to "Doesn't build" with the first coupling's step, keeping only the rule "plant inputs only".

### DA-S3 (SHOULD-FIX, CONTRACT). The body store's writers are two lists that already disagree

`sem_stimuli.md::§7.1` ("The store's writers"); `boundaries.md::§6.4`

sem §7.1 says the allowlist is "in `boundaries.md` §6.4's table" and then lists it: load, motion, the applier,
`tissue.py`, `irradiance.py`, `contact.py`, the need laws. §6.4's table now has its own rows (the applier's body
kinds, the motion step, "the body and need laws (`sem_stimuli.md` §7.1)"), points back to §7.1 for the laws, and has
no row for "load" writing the store. **Scenario:** the ownership scan is built from §6.4's table; the save's loader
(step 9) writing body state is refused, or the scan is built from §7.1's list and the motion step's resting-item
writes (in `Items`, not the store) are conflated with store writes. One of the two must own the list; the other
links. Pre-existing in part, but fold 2's §6.4 rows made the two diverge.

### NITs

- **DA-N1** `bodies.md::§6.2`: restates boundaries §6.2's `join` content ("the inline instance (appearance, initial
  stores, the regulation flag)") and the rejoin rule after linking it. Below the lint's threshold.
- **DA-N2** `bodies.md::Status`, `§5.2`: fold 2 rewrote the Status line and kept "O171 (recorded on PR #133, not yet
  merged) … This branch merges after #133"; #133 merged (f6b2e62). §5.2 still cites "the lesson on holding, on PR
  #133"; it is lesson 71.
- **DA-N3** `decisions/sem_stimuli/O172-…md`: R1's list of widened sections omits `boundaries.md` §6.2, which fold 2
  edits most (ranks, nullable `target`, `join` lines), and the record's `owner_section` names neither `boundaries.md`
  nor `sim_core.md`. R1's general clause covers the edits; the explicit list invites a reader to call them
  unauthorised.
- **DA-N4** `O172` R3, the author's reading: "self-state only if its outcome depends on nothing the actor has not
  already sensed". `act_not_offered` meets the held-thing condition (§5.3 checks it against the held item only), but
  `item_spent` fails the stated test (§7.2: no perceiver reads `charge`) and so does `hands_full` while no hand-weight
  row exists. The operative test is sem §6.2's ("the actor's own state, checked before any target"), which all four
  meet; the reading should be dropped or reworded so the record doesn't contradict its own list. Also
  `contracts.md`: `receipt.kinds` restates-at 3 → 5 is justified by the receipt kinds sharing names with refusal
  codes, but it means a four-member copy of the receipt vocabulary now passes unseen.
