# Delta round, Architecture lens: `docs/plans/creator_content_note.md`

Reviewed: `git diff 00f73a9 7a2546f` (the note's rewrite, the roadmap pointer, the new known gap and its index), read
against my round-1 report, the stop rule (`README.md`), `boundaries.md` §6.2, §6.3, §8.2, O123, and
`client_rendering.md` §6.3, §7.5. Statuses are read from the tree at `7a2546f`. Fixes are unverified
unless marked.

## Status of round-1 findings

| Id | Sev | Status | Evidence at `7a2546f` |
|---|---|---|---|
| A1 | BLOCKER | **open (half fixed)** | Mechanisms are fixed: CC6 "Creator tuning is bounded by verification ... the host's loader refuses values outside them", and Q3. Material calibrations, the other half of A1's failure scenario, aren't: CC2 forbids only a "third-party material" (new physical columns), and nothing says whether a creator world may ship its own `content` material file (§8.2's calibrations `fracture_energy_*`, `degrade_*`, combustion tuning). §6.3 hashes that file into the header, but §8.2's cross-tier gate runs only in this repo's CI. §3's "Unchanged: the verification rule" still rests on this. See N1. |
| A2 | SHOULD-FIX | fixed | CC1: "It reverses 'specs, not assets' for look and sound (Q1)". §1 item 2 and §3 name the table, CLAUDE.md's line, the Phase 6 bullet and `imagination.py`'s docstring, to change together. |
| A3 | SHOULD-FIX | fixed | CC1: "Nothing a law or a receptor reads is a creator-declared label". The perceivable-attribute layer is gone. One wording residue is N4. |
| A4 | SHOULD-FIX | **open** | CC1: the binding "is declared, saved world state with an owner section, never perceived". No section is named, and CC1's only owner is a client document (`client_rendering.md`), which can't own saved world state. The failure scenario still stands: nothing says whether the binding is digested, which writer declares it, or whether it rides `join` records (§6.3) or a save section. A contract finding, not deferrable. Fix (unverified): name step 9's save design and step 5b's body contract as owners, and say whether it is in the tick digest. |
| A5 | SHOULD-FIX | fixed | CC2: first-party names stay bare as the implicit namespace, "so the v0 log, its golden and every `SpecId` stay valid". Trigger: "the content-store step, before step 7". Links step 9's "Names, not positions" instead of restating it. A leftover contradiction is N3. |
| A6 | SHOULD-FIX | fixed | CC2: "No third-party material while §8.2 keeps physical columns engine-only". |
| A7 | SHOULD-FIX | fixed | CC3: a record keyed by `SpecId`, "outside the spec reader, so §6 items 1 and 3 stand"; "No freeze waits on it"; owner is the catalogue's design. §3's freeze list now holds only CC2. |
| A8 | SHOULD-FIX | fixed | CC3: "never read by `judge`"; CC7: "never over CC3's tags". Folding this opened a contradiction, N2. |
| A9 | SHOULD-FIX | fixed | CC7, Replay: "Retrieval results are not simulation input: they go to the response cache and the rerun manifest, never the world log (... §6.2, O57)". Owner is now `boundaries.md` §6.2–§6.3. The module citation is gone. |
| A10 | SHOULD-FIX | fixed (contract); mechanism deferred | CC6: "Composition is placed in sim_core §5.1: mechanisms couple only through declared fields; firing order is sorted by id; an objective is an observer ... never a writer"; "one tick per hop" stops loops within a tick. Two mechanism questions are left to a build step: what verification a composition needs (gain through a heat emitter and detector loop) and how an objective's consequence reaches the world. **Deferred** by this reviewer to the mechanism-catalogue design (trigger: slice 2's verdict, per CC6). |
| A11 | SHOULD-FIX | fixed | CC9: per-object permissions "gate intents, never physics"; owner is Phase 9's design. |
| A12 | SHOULD-FIX | fixed | CC9, versions and takedown: pinned by `SpecId`, parent ids, takedown is §7's open question. The sentence the fold added there is N1b. |
| A13 | SHOULD-FIX | fixed | §5: "Searched Maxim `origin/main` `b96c6bc09`". CC7's two Maxim paths exist at that commit (checked); adequacy is Bio-faithful's call. |
| A14 | NIT | fixed | CC9: "Composite and articulated objects are kinematics K2's". |
| A15 | NIT | fixed | CC4 no longer claims a registry bump: "`welcome` has no rule for an added field and §7.5 refuses the unknown". Citation form is N5. |
| A16 | NIT | fixed | CC7: "Its scene or zone owner is `tile_and_client.md` §1.3". |
| A17 | NIT | fixed | Roadmap: "asks the owner its §6's questions"; the note: "the rulings are filed as decisions". |
| A18 | NIT | fixed | 2,498 of 2,500 words (`wc -w`). There is no headroom: any further fold has to cut. |

**Counts:** fixed 15 (A10 with its mechanism half deferred), open 2 (A1, A4), rejected 0.

## New findings in the fold's text

### N1. SHOULD-FIX: A1's calibration half is still unplaced, and §3 asserts the verification rule as unchanged

- **Where:** `creator_content_note.md::CC2` ("No third-party material"), `::CC6`, `::§3` ("Unchanged: the verification
  rule"), `::Q3`.
- **Defect.** The fold bounded mechanism parameters but left material calibrations open. §8.2 says calibrations
  "decide outcome classes" and are held by "the game's gate", which runs in this repo's CI. A creator world's server
  has none.
- **Failure scenario.** A creator world ships a `content` material file that retunes `fracture_energy_*` for
  first-party steel. It is not a "third-party material", so CC2 is silent and CC6 doesn't cover it. The header
  digests the file (§6.3), so replay agrees with itself, but the 0.2 m and 0.1 m grids disagree on whether a wall
  breaches. Two hosts then show different outcome classes for one world, and the note says the verification rule is
  unchanged.
- **Fix (unverified).** One clause in CC2 or CC6: creator calibrations are refused, or held to the mechanisms'
  verified ranges at the host's loader; Q3 then covers both.

### N1b. SHOULD-FIX: a licence grant's digest in the world's identity puts non-simulation data in the header

- **Where:** `::CC9`, "Versions and takedown": "A grant is checked once at the host's gate and its digest joins the
  world's identity, never rechecked live in replay (A12, D6)".
- **Defect.** This is A9's pattern in new text. The world part of the §6.3 header holds what the `Simulation` reads,
  and a mismatch is refused (O123). A grant is licence state the simulation never reads, and CC8 makes it name its
  holder and supports key rotation and revocation.
- **Failure scenario.** The store rotates its signing key, or reissues a grant to a new holder. The grant's digest
  changes, the world part of the header no longer matches, and a committed replay of an unchanged world is refused
  "loudly" for no physical reason.
- **Fix (unverified).** The world's identity carries the content digests of the specs and packs that were loaded.
  Grant checks are recorded as log metadata, or in the rerun manifest, which reports a mismatch and doesn't refuse,
  like dilation (§6.3). This still meets D6's aim that replay never rechecks live.

### N2. SHOULD-FIX: CC7's "allowed categories" can't be checked by a judge that never reads CC3's category

- **Where:** `::CC7`, Context ("allowed categories") and Checked ("never over CC3's tags"), with `::CC3` (category
  lives in the metadata record, "never read by `judge`").
- **Defect.** The A8 fold made category judge-invisible but kept "allowed categories" in the document the judge
  checks against. The only category a spec has is CC3's self-declared one.
- **Failure scenario.** Phase 6's designer implements the allowed-categories refusal. To do it, the judge either
  reads CC3's record, which brings back A8's spoofing and replay-flip, or invents an undefined physical derivation of
  category. In both cases the note gives no rule to follow.
- **Fix (unverified).** Drop "allowed categories" from the judge's document. Keep it as a host-side retrieval filter,
  which is advisory. Or say that any category the judge checks is derived from the physical spec (materials, roles,
  extent), never from CC3.

### N3. NIT: §1 still calls save v0 the next freeze

- **Where:** `::§1` item 1 ("Save v0 (step 9) is the next freeze") versus CC2's trigger ("the content-store step,
  before step 7") and §3 ("Settle before a freeze: CC2, at the content-store step").
- **Scenario.** The planning session reads §1 and schedules namespacing at step 9, which is A5's failure. Fix: "the
  content store's spec rows, before step 7, are the next freeze".

### N4. NIT: "insulation" in the physical spec reads as a creator-set scalar

- **Where:** `::CC1`, the physical spec: "where a law reads it, insulation or coverage".
- **Scenario.** A spec reader gains an `insulation` key that a creator sets directly. That is content setting a
  physical property, which §8.2 refuses. Fix: "insulation and coverage derived from the parts' materials and
  geometry".

### N5. NIT: unqualified citations

- **Where:** `::CC4` ("§7.5 refuses the unknown") and `::CC5` ("§6.3's tier agreement") mean `client_rendering.md`
  (verified: §7.5 "Anything unknown is refused loudly"; §6.3 "Same apart from detail"), while CC2 and CC7 cite
  `boundaries.md` §6.3. A reader resolves CC5's §6.3 to the log header. Fix: name the document.

Also checked and sound: the new known gap (one file, an owner trigger, honest that no gate exists), CC2's structured pair, and CC7's replay rule against §6.2 and §6.3's tier table.
