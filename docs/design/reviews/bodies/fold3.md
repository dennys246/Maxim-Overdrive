# Fold 3: the delta round's contract findings (the last fold)

The author's account of fold 3, after the six delta reports (`delta1_*.md`) and O174. The rounds stop here (README's
stop rule): every CONTRACT finding is folded below, every MECHANISM finding is a line in `checklists.md` "Step 5b"
citing its report id. It sets no statuses; a reviewer reads them from the tree. Uncommitted when written.

"bd" is `bodies.md`, "bnd" `boundaries.md`, "sc" `sim_core.md`, "cr" `client_rendering.md`, "sem" `sem_stimuli.md`,
"ck" `checklists.md` "Step 5b".

## Contract findings, folded

- **DD-B1, Wire B1 (and round 1's D-B1, Wire S3):** bnd §6.2: the host stamps `actor_id` from its own counter at the
  door, advancing on every stamp, never reading the world; a join's id and apply tick are stamped together, so ids
  rise with `apply_tick`; a refused join consumes its id; the counter is seeded from `last_actor_id` (sc §9 member 7,
  checkpointed) at construction and restore; replay runs no counter. bd §6.2: a join, applied or refused, raises
  `last_actor_id` to its id.
- **DD-B2, Wire S2:** bnd §6.2: `kind_rank` `join` 0, `leave` 1; a tick applies its joins, then its leaves, each in
  `actor_id` order; the join/leave key carries `kind_rank`.
- **D1-C-B1, Wire S5 (cadence):** cr §4.1: `bodies` goes after each `tick` message, the state at its tick, latest
  wins; a fixed binary header (`[u32 0]`, u8 `protocol`, u32 `tick`, u32 `regions_version`, a u32 row count per
  table, 33 B) and the columns; the layout (tables in order, column names and dtypes) goes once in `welcome`. bd
  §7.1: five tables named; in 5b the encoder's callers are its tests, step 7's push loop sends it.
- **DA-B1, DE3, round 1's D-S5 and Wire B2 (open part):** sc §6: `Simulation` (layer 6, admitted by
  `body-protected`) assembles the registry once at construction: `fields.FIELDS`, then each need's and coupling's
  specs in need then coupling order, from a `NeedRegistry` passed as a required keyword (shipped or a test's, never
  a module global). Storage, member 8, the header's `registry` digest, the save and the producer closure read the
  assembled tuple, so a test need changes both digests; `fields.md` is generated from the shipped needs. sc §4's
  signatures gain `needs`. bd §8.2: "a shipped need" is in `core/body/needs/`; a test need is passed by its test.
  The `body-protected` contract isn't in `pyproject.toml` yet (it lands with 5b's `store.py`, sem §7.3); layer 6
  is among its allowed importers there.
- **DA-S2, DD-S4, DD-S3, DD-N1:** sem §4.1 step 3: need laws, then couplings, each in name order; a need law reads
  plant inputs as held at the tick's start. bnd §6.3: each body, need and coupling law's name, version and cadence
  in tick order, in the world part, refused on mismatch. bnd §6.4: couplings in the laws row. bd §2, §8.2 link.
- **DA-S3 (and DE8's ambiguity):** bnd §6.4 owns the store's writers (a new line says so; the construction row
  gains load-time body and item state; the laws row names the body laws, need laws and couplings). sem §7.1 links.
- **Wire B2 (O174):** sem §2.2: `held_type` (the held item's type, 1-based over item types by name, 0 empty) and
  `held_charged` (per offered act, 1 if the charge pays it), site set `body`, cadence `tick`, as step 1 left them,
  so the row precedes any receipt it explains. Leak rule: charge goes out only as that flag, never a level: a hand
  feels a trigger give, not grams left, and the flag is exactly what `item_spent` decides. ANALOG until a
  hand-contact row. bd §1 and §7.2 link; §7.2 lets only these rows read `charge`.
- **DE1, D-BF1, DA-S1, Wire S1 (A-N2):** sem §6.2: layer 6 maps `no_igniter` to `empty_handed` for an empty hand,
  else `act_not_offered`; no new code. `over_item_max` judged by the same test (it depends only on the held item and
  the act's own params, never a target): mapped to `limit`, an existing kind. bd §5.3 links.
- **D-BF3:** sem §6.2: `no_regulation` stays `accepted`, a body feeling no refusal of a pathway it lacks, only the
  absent effect, and the NPC builder offers no `regulate` without agent regulation. bd §6.1 links.
- **D-BF2, DE2:** sem §6.2: self-state kinds, what a body feels of its hand and what it holds, only confirm the
  held-thing rows, even after a `grab`. T11 sweeps a `grab` at each target variant, then each act, as well as single
  receipts. With O174's rows, O172 R3's author's reading ("depends on nothing the actor has not already sensed")
  now holds for all four codes; the record is not edited.
- **DD-S2 (and Wire N1's bytes):** sc §9: a record member writes each row's columns in its table's declared order,
  a vector component by component, a list as its u64 length then its items, a trailing counter as a u64 after the
  last row; member 5 counts `join` and `leave` lines; member 7 names tile §2.2's columns, then motion state.
- **DD-S5:** sc §14: `intent log` v1 since 5b, with `join` and `leave` lines; the second bullet now says v0 logs
  are refused by format version.
- **DE5:** sc §9: member 6 is live from 5b's `kindle`; the checkpoint holds members 1–4 and 6–9.
- **DE4, D1-C-S1, Wire S4:** bd §7.1: a withheld `charge` is −2³¹; 0 means spent, or no consumable, which
  `welcome`'s item list tells apart. A per-row column can't be absent, so a sentinel.
- **D1-C-S2:** cr §4.1 `welcome`: archetype radius, item radius.
- **D1-C-N1 (C-N3):** cr §4.1: "acts by kind name".
- **DE9, D1-C-N2:** cr §4.1: a vector column is named component before unit (`pos_x_mm`); the names and dtypes go
  in `welcome`'s layout. The units mrad and CIELAB hundredths aren't checked against the closed unit vocabulary
  here (see the owner's list).
- **Wire S3:** bnd §6.2: the inline body instance is read through its `Format` at the header's version; bnd §6.3
  adds the body instance to "Every version".
- **DD-N3:** bd §6.2: a refused join is logged, its code derived; an invalid binding table also consumes the id.
- **DA-N1:** bd §6.2 no longer restates `join`'s content.
- **DA-N2, DE7:** bd status names #133 merged and O174; §5.2 cites lesson 71; `roadmap.md`'s 5b row says the
  questions were ruled in O172–O174.
- **DE10 (sentence):** bd §6.1's broken `breathe` sentence rewritten.
- **DE6, Wire N4 (stale lines):** ck: the README Q4 pointer is gone (the `bodies` item cites cr §4.1); §8.2 tests
  registration in code for law names and coupling writes; §8.4's test need is a module, not a fixture file; step
  9's `held_item` is now the item table's `item`.

## Not folded

- **DA-N3, DE10 (records):** O172's `owner_section` omits bnd and sc, and O173's `fire_model` cell names §5.4. These
  are the records' metadata under the owner's rulings; the author doesn't edit them unasked.
- **DA-N4's count, Wire N5:** `contracts.md`'s `receipt.kinds` restates-at 5 stays; the owner's call (below).
- **DD-N4, D1-C-N4:** no action asked.

## Mechanism findings, in `checklists.md` "Step 5b"

- **DD-S1:** the `join` and `leave` line: join lines out of the intent-id set and no `cause`; a first join whose
  first intent has `seq` 0.
- **DE6:** the stale lines fixed (above); the `bodies` item added.
- **DE8:** "Ownership": the writer scan built from bnd §6.4 alone.
- **D1-C-S3, D1-C-N3, Wire S6:** the `bodies` message item: shared fixtures, every refusal in both decoders, check
  order in `grammar.py`, v0 fixtures kept as refusals, `hello` at 0 refused, a parse-cost meter. D1-C-N3's `shape`
  question is moot (the header has no `shape`); its `regions_version` refusal is listed.
- **Wire S5 (loop):** same item, step 7: one pending `bodies` per session under a stall, sent after its `tick`.
- **Wire N1:** "Digest bytes", held by the `v1/` golden.
- **Wire N2:** "Scene v2 items".
- **DD-N2, Wire N3:** "Refusal classes".
- **D-BF4, D-BF5:** "Not 5b's, tracked here", each with its trigger.
- **DA-S2, DD-S4's tests:** "§8.2, couplings", with the first coupling.
- **O174's tests:** "The held-thing rows".

## Budgets

Words by `wc -w`, `origin/main` → now: bd 5,969 → 5,388; bnd 10,739 → 10,645; sc 3,762 → 3,754; cr 3,736 → 3,735;
tile 5,233 → 5,230 (untouched here); sem 5,893 → 5,892; `contracts.md` 666 → 666. Room was made by cutting
history and restatements, not contract: bnd's "What changed from v2" (now a pointer to its reviews); sc §12's list
of 5a's breaks (git history keeps it) and §13's three 5a moves (bnd §6.4 owns writers); sem §0's "Frozen", "How it
arrives", "v1's rows" and "Thermoregulation" bullets, §2.1's producers pointer, §4.5's breathing pointer and
§11.1's finished 5a row; cr §12's finished step-2 row and §10's history. A reviewer should check those cuts.

## Readings for the owner (author's reading, to confirm)

1. **O172 R4's "per-tick"** read as: one `bodies` per `tick` delivery, sent right after it, carrying the state at
   that tick, latest wins (cr §4.1). Not one message per simulation tick, which the client can't parse at 20×
   (D1-C-B1's 1.78 s per wall second).
2. **`over_item_max` maps to `limit`** (sem §6.2): self-state by the same test as `no_igniter`, and `limit`
   already means "asked for more than allowed".
3. **The held-thing rows' units and kind.** `held_type` is categorical and `held_charged` a flag; sem §2.1 says a
   row is "a physical quantity, never a verdict" with a unit from the closed vocabulary. Neither has a unit there
   yet. Either the vocabulary gains an index and a flag unit, or the rows are recorded as ANALOG exceptions to
   §2.1. A decision the rulings don't cover; not invented here.
4. **When the rows are built.** O174 says 5b adds them, but the `StimulusModel` protocol and `frame.py` land with
   `tissue_temperature` (sem §11.1), and receipts with `phase1/agents`. The contract now says the rows precede any
   receipt they explain; the author reads 5b as building their world-side state and tests, and the model no later
   than the receipts. Confirm, or pull the protocol into 5b.
5. **The host counter on restore** (bnd §6.2): a join stamped for a tick past the checkpoint isn't in the resumed
   lineage, so its id is free there. Ids stay unique within a lineage, not across the abandoned branch of a log.
6. **The withheld `charge` sentinel** is −2³¹ (bd §7.1), chosen over an absent column, which a column-major table
   with a row per item can't express per row.
7. **Couplings as code modules** remain the author's reading of D2 (marked in bd §8.2).
8. **`contracts.md`'s `receipt.kinds` at 5** (DA-N4, Wire N5): a four-kind copy elsewhere passes unseen while
   refusal codes share names with receipt kinds. The marker gained exclusions for `grab`, `no_igniter`,
   `over_item_max`, `no_regulation` and `regulate`, which the new §6.2 text names.
