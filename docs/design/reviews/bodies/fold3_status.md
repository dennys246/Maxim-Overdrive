# Fold 3: finding statuses, read from the tree

**Reader:** one status reader (O175 R1: a status check, not a round), 2026-12-14. **Read at:** `6bbcbfe`
(`phase1/bodies-delta`; fold 3 `ec0c3f9`, O175 `20daf3c`), uncommitted. **Read:** the six `delta1_*.md`, `fold3.md`,
O172–O175; at HEAD `bodies.md`, `boundaries.md`, `sim_core.md`, `client_rendering.md`, `sem_stimuli.md`,
`tile_and_client.md`, `contracts.md`, `checklists.md` (steps 5b, 7, 8, agents), `next_steps/7_protocol.md`,
`next_steps/sem_5a_half.md`; each cut against `git show 0e8a025:<path>`. **Not run:** `lint_standards.py` (this
worktree has no `.venv`). Word counts by `wc -w` match `fold3.md`'s exactly.

Statuses come from the tree, not from `fold3.md`. "bd" `bodies.md`, "bnd" `boundaries.md`, "sc" `sim_core.md`,
"cr" `client_rendering.md`, "sem" `sem_stimuli.md`, "ck" `checklists.md` (line numbers at HEAD). Rows cover every
new delta finding, plus each round-1 finding a delta reader left other than fixed or rejected. Where a finding has
two parts with different statuses, it gets two rows.

## Statuses

| Finding | Status | Evidence |
|---|---|---|
| DE1 | fixed | sem §6.2 maps `no_igniter`, `over_item_max`; keeps `no_regulation` with a reason; bd §5.3, §6.1 link |
| DE2 | fixed | Note a |
| DE3 | fixed | Note b |
| DE4 | fixed | bd §7.1: withheld `charge` −2³¹; 0 is spent or no consumable; ck 359 |
| DE5 | fixed | sc §9: member 6 "live from 5b's `kindle`"; the checkpoint holds members 1–4 and 6–9 |
| DE6 | fixed | ck: no Q4 pointer; registration in code (375); test need a module (382); no `held_item`; ck 362 |
| DE7 | fixed | bd status "#133 merged", O174; §5.2 "lesson 71"; roadmap 5b row "ruled in O172–O174" |
| DE8 | deferred | ck 386–387: the scan built from bnd §6.4 alone. Trigger: 5b's code |
| DE9 | fixed | cr §4.1: component before unit (`pos_x_mm`); names and dtypes in `welcome`'s layout |
| DE10 (sentence) | fixed | bd §6.1's `breathe` sentence rewritten |
| DE10 (records, commit) | rejected | Owner, O175 R5: O172, O173 metadata not edited; a commit message can't change |
| DA-B1 | fixed | Note b; sem §7.3 admits layer 6's `Simulation`; bd §8.2 "A shipped need" |
| DA-S1 | fixed | As DE1 |
| DA-S2 | fixed | Note c |
| DA-S3 | fixed | bnd §6.4 owns the store's writers; construction row gains load-time state; sem §7.1 links |
| DA-N1 | fixed | bd §6.2 no longer restates `join`'s content |
| DA-N2 | fixed | As DE7 |
| DA-N3 | rejected | Owner, O175 R5 |
| DA-N4 (reading) | fixed | Note a |
| DA-N4 (restates-at 5) | rejected | Owner, O175 R5: "`receipt.kinds` restates-at stays 5" |
| A-B2 (r1) | fixed | Note b |
| A-N2 (r1) | fixed | As DE1 |
| DD-B1 | fixed | Note d |
| DD-B2 | fixed | bnd §6.2: `kind_rank` join 0, leave 1, in the key |
| DD-S1 | deferred | ck 302–303 (no intent-id, no `cause`; first join with `seq` 0). Trigger: 5b's code |
| DD-S2 | fixed | Note e |
| DD-S3 | fixed | bnd §6.3: name, version and cadence, world part, refused on mismatch |
| DD-S4 | fixed | sem §4.1 step 3, bd §2: couplings last; plant inputs held from tick start; ck 379–381 |
| DD-S5 | fixed | sc §14: "`intent log` v1 since 5b"; v0 logs refused by format version |
| DD-N1 | fixed | As DD-S3 |
| DD-N2 | deferred | ck 388–389. Trigger: 5b's code |
| DD-N3 | fixed | bd §6.2: "logged, its code derived"; a bad binding table consumes the id |
| DD-N4 | fixed | Nothing asked; bnd's pointer now says history is "kept in their reviews and folds" |
| D-B1 (r1) | fixed | Note d |
| D-S5 (r1) | fixed | Note b |
| Wire B1 | fixed | Note d |
| Wire B2 | fixed | O174 (b): sem §2.2 rows; O175 R4 and ck 693: no receipt kind before the rows, planted |
| Wire S1 | fixed | As DE1 |
| Wire S2 | fixed | As DD-B2 |
| Wire S3 | fixed | bnd §6.2: instance "read through its `Format`, at the header's version"; §6.3 lists it |
| Wire S4 | fixed | As DE4 |
| Wire S5 (cadence) | fixed | cr §4.1: after each `tick`, latest wins (O175 R2); bd §7.1: 5b's callers are tests |
| Wire S5 (loop) | open | Note f; new defect N2 |
| Wire S6 | deferred | ck 367–368 (v0 fixtures kept as refusals; `hello` at 0). `shape` part moot. Trigger: 5b's code |
| Wire N1 | fixed | sc §9 states row and trailer bytes; ck 392–393 holds them by the `v1/` golden |
| Wire N2 | deferred | ck 390–391. Trigger: 5b's code |
| Wire N3 | deferred | As DD-N2 |
| Wire N4 | fixed | As DE6 |
| Wire N5 | rejected | As DA-N4 (restates-at) |
| Wire B2 (r1) | fixed | sc §6's assembled order, then sc §9 member 8 "in registry order" |
| Wire S3 (r1) | fixed | Note d |
| Wire S9 (r1) | deferred | ck 560–562 (step 8, held acts' first caller); NPC callers `phase1/agents` (bd §6.1) |
| D1-C-B1 | fixed | Note g |
| D1-C-S1 | fixed | As DE4 |
| D1-C-S2 | fixed | cr §4.1 `welcome`: archetype radius, item radius |
| D1-C-S3 | deferred | ck 362–369 (fixtures, refusals in both decoders, `grammar.py` order, meter). Trigger: 5b's code |
| D1-C-N1 | fixed | cr §4.1 `welcome`: "acts by kind name" |
| D1-C-N2 (names) | fixed | As DE9 |
| D1-C-N2 (units) | open | mrad, CIELAB hundredths in no stated unit list; O175 R3 added only `index`, `flag`. N3 |
| D1-C-N3 | deferred | `shape` moot (no JSON header); the `regions_version` refusal is ck 366. Trigger: 5b's code |
| D1-C-N4 | fixed | Nothing asked; no contract lost (agreed) |
| C-N3 (r1) | fixed | As D1-C-N1 |
| C-S4 (r1) | open | Trigger (step 8 or slice 3) only in bd §1, §8.2; no checklist line carries it |
| C-N4 (r1) | open | Trigger only in bd §4; ck step 8 has no line, as its reader said |
| D-BF1 | fixed | As DE1; bd §10: self-state refusals "map to" receipt kinds |
| D-BF2 | fixed | sem §6.2 "only confirm the held-thing rows … even after a `grab`"; T11 sweeps after a grab |
| D-BF3 | fixed | sem §6.2: `no_regulation` stays `accepted`, felt-absence reason; no `regulate` tool offered |
| D-BF4 | deferred | ck 394–395. Trigger: the first body declaring agent regulation (M20, OD-C12) |
| D-BF5 | deferred | ck 395–396. Trigger: `phase1/agents`' design |
| BF-B1 (r1, lesson 62) | open | Lesson 62 still lists "cold raising hunger" as a coupling; no checklist trigger |
| BF-S1 (r1) | open | Note h |

**Notes.**
- **a.** sem §2.2 adds `held_type` and `held_charged` (O174, O175 R3); sem §6.2: self-state kinds only confirm them.
  O172 R3's reading ("depends on nothing the actor has not already sensed") now holds for all four codes. Delivery
  before any receipt kind: ck 693 (O175 R4).
- **b.** sc §6: `Simulation` assembles the registry from a required `needs` keyword (engine specs, then need and
  coupling specs); storage, member 8, the `registry` digest and the save read the assembled tuple; "a test need
  changes both digests"; `fields.md` from shipped needs. sc §4's signatures gain `needs`. ck 382–385 tests it.
- **c.** Tick place: sem §4.1 step 3. Header: bnd §6.3 "each body, need and coupling law's name, version and
  cadence". Writers: bnd §6.4's laws row. bd §8.2 links all three.
- **d.** bnd §6.2: the host stamps from its own counter, advancing on every stamp and never reading the world; id and
  apply tick are stamped together; it is seeded from `last_actor_id` at construction and restore. ck 298–305, with
  a plant (stamp from the world's counter).
- **e.** sc §9: columns in declared order, vectors by component, a list as its u64 length then items, a trailing u64
  counter; member 5 includes `join` and `leave` lines; member 7 names tile §2.2's columns.
- **f.** The stall test is ck 369–370, inside **Step 5b's** section, headed "Step 7:". Step 7's checklist (467–557)
  has no `bodies` line, and its brief says "the bodies and pilots tables are not yours". No step's own checklist
  carries it.
- **g.** cr §4.1: one `bodies` per `tick` delivery (O175 R2); a fixed 33 B binary header (4+1+4+4+5×4, checked)
  replaces the 7,648 B JSON one that cost 4.45 ms to parse; the layout is sent once in `welcome`.
- **h.** Its reader deferred it on condition that `phase3/vital-drift-upstream` (OD-C20) merges. It hasn't: OD-C20
  is on neither `origin/main` (`df3624e`) nor this tree, so nothing here stops slice 3 binding a rising need.

**Counts:** 50 fixed, 11 deferred, 4 rejected, 6 open, over 71 rows (split findings count once per row).

## Cuts

Fold 3's cuts are compared with `0e8a025` (main before this branch).
- **bnd "What changed from v2":** history. Every bullet summarised a section that still states it (O6 in §7, the
  window in §4.1, layers in §2.2, the record in §6, tools in §5.3–§5.4, `phase1/gates` in §11.1). No contract lost.
- **sc §12, 5a's breaks and holds:** history. 5a's PRs and 6a–6c merged. The one rule in the list, sorted-key
  accumulation, is owned by sc §7 (line 199). No contract lost.
- **sc §13, 5a's three moves:** history. Both `TEMPORARY(phase1/sim-clock)` markers are gone from `src/`; the writers
  are in bnd §6.4's table; the admin material edit producing topology requests is still in sc §5.1 (line 138). No
  contract lost.
- **sem §0 bullets:** summaries. "How it arrives" survives in §4.1 step 4 and §4.6 (cognition rate until a pain path).
  "v1's rows" are §2.2's. "Thermoregulation" is §3.1's. "Frozen, the contract" listed sections that each state their
  own status. No contract lost, though "Replaceable, the laws" now has no counterpart bullet (cosmetic).
- **sem §2.1's producers pointer:** §5 (line 271) owns lane keys and producers. **sem §4.5's breathing pointer:** bd
  §8.3 owns it. No contract lost.
- **sem §11.1's 5a row: contract lost** (N1 below). The SEM 5a half is unbuilt, and its row was its scope.
- **cr §10 history and §12's step-2 row:** step 2 shipped (`client/` exists); §10's pointer was history. No contract
  lost.

**Verdict:** one cut removed contract (sem §11.1's 5a row); the rest removed only history or restatements.

## New defects

**N1. BLOCKER. `sem_stimuli.md::§11.1`: fold 3 deleted the 5a row as "finished", but the SEM 5a half is unbuilt, and
three documents cite that row as its scope.** The row read "5a (sim-clock) | §5's reservations (lanes with their
keys, header slots), §7.1's seams, recursive `_core_modules` with every module and `__init__` classified".
`next_steps/sem_5a_half.md` (lines 5–8) quotes it as its contract ("§11.1 gives 5a '§5's reservations …'"). `ck` 213
names "`sem_stimuli.md` v5 §5, §7.1, §11.1", and `long_term_features.md` 54 says "5a carries the contract's
reservations (`sem_stimuli.md` §11.1)". The same brief (lines 30–34) also says the 5b design leaves §11.1 to the
SEM 5a session, and that it must "never edit those sections in parallel". *Failure:* the `phase1/sem-5a` session
opens §11.1 and finds no 5a row. It either treats its reservations as dropped, or restores the row on its branch and
conflicts with this one at merge. The work allocation of an open step is contract: other modules' briefs depend on
it. *Fix:* restore the row verbatim (about 25 words; sem is at 5,892 of 5,893, so restoring it needs a cut of
equal size elsewhere).

**N2. SHOULD-FIX. `bodies.md::§7.1` against `next_steps/7_protocol.md` ("What depends on …") and `checklists.md`
"Step 7".** bd §7.1 says "step 7's push loop sends it", and the stall bound (Wire S5's loop) is a test headed
"Step 7:" inside Step 5b's section (ck 369–370). Step 7's brief tells its session "the bodies and pilots tables are
not yours", and its checklist has no `bodies` line. *Failure:* step 7 builds the `tick` push and never sends
`bodies`, or sends it unbounded under a stall, because nothing in its own brief or checklist says otherwise. The
`bodies` message then has no shipped caller after both steps. *Fix:* a line in ck "Step 7" (and the brief) that
carries the send after each `tick`, latest wins, one pending per session.

**N3. SHOULD-FIX. The closed unit vocabulary has no owner section listing its members.** sem §2.1 now says units come
"from a closed vocabulary the field registry shares (O175 adds `index`, `flag`)". `client_objects.md` §3.2 (line 85)
lists "the closed unit vocabulary step 7's registry lists: `id`, `celsius`, `m`, `ratio`". bd §5.1 and §8.2 require
item consumables and need stores to take units "from the closed unit vocabulary", and ck 345–346 requires the loader
to refuse "a unit outside the vocabulary". Nothing lists the full set: `celsius` is in both lists, `index` and `flag`
in one, and gaze's mrad, CIELAB hundredths and the extinguisher's agent mass in neither. *Failure:* 5b's item loader
is written against `client_objects.md`'s four units and refuses the extinguisher's consumable (a mass unit), or
`held_type` fails a registry check for `index`. *Fix:* one owner section holding the vocabulary, linked from the
other places (the one-owner rule).

**N4. SHOULD-FIX. `sem_stimuli.md::§2.2`: `held_charged` has no fixed width.** It is "per offered act in order
(`bodies.md` §5.1)" under site set `body`. An item offers one to three acts (bd §5.1), and an empty hand offers none.
So the row's value count changes with what is held, and the text doesn't say what an empty hand or an item with no
consumable reports. A row's identity is name, unit, site set and cadence (§2.1), and the frame and binding expect a
fixed shape per row. *Failure:* `phase1/agents` binds `held_charged` to one Maxim sensor. When an NPC swaps a
one-act torch for a two-act item, the bound value reads a different act's charge, or the codec refuses the frame.
*Fix:* a fixed width (the maximum of three, 0 past the item's acts) or one row per act slot.

**N5. NIT. `sem_stimuli.md::§6.2`.** The list still reads "stage 1's `malformed`, `limit`", but `over_item_max` is a
stage-2 refusal (bd §5.1: the item maximum is intersected at stage 2) and now maps to `limit` (O175 R5). *Failure:*
a reader builds the mapping as "stage-1 refusals only map to `limit`" and sends `over_item_max` to `accepted`. *Fix:*
drop "stage 1's" or name `over_item_max` there.

**N6. NIT. `bodies.md::§2` restates `sem_stimuli.md::§4.1`'s step 3.** Fold 3 added the coupling clause to both: "the
need laws in need order, then couplings" and "need laws, then couplings (each in name order …)". The wording differs
("need order" against "name order"; bd §2 defines need order as by name, so they agree today). *Failure:* a later
edit to one, a third coupling rule say, leaves the other stale. The one-owner rule asks bd §2 to link only.

**N7. NIT. `bodies.md::§13` is stale.** It lists sc §2, §9 and §14, but fold 3 also edited sc §4 (signatures) and
§6 (the registry's contract), and sem §2.1 and §2.2 (the held-thing rows). *Failure:* a parallel session (the SEM
5a half's brief, lines 30–34, keys its no-parallel-edit rule to what 5b edits) checks §13, misses sc §6 and edits it
in parallel.

**N8. NIT. `sem_stimuli.md::§2.2`: `held_type` is "`index` over item types by name"**, while bd §7.1's `item` column is
"1-based into `welcome`'s item list", whose order isn't stated. Two indexings of the same item types may differ. A
content change that adds a type sorting earlier also renumbers every later type's `held_type` for a bound NPC.
*Failure:* a lived NPC's learned association with value 3 ("torch") silently means another item after a content
update. The header refuses the old log, but nothing refuses the NPC's memory. The owner may accept this as ANALOG.
