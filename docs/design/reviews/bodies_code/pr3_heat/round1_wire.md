# Step 5b PR (3b), body heat: Wire integrity, first reading

Scope: the branch's whole diff against main (`branch.diff`, 30 files: the design text, O274–O279, the fold record,
the checklist, and the code split of a need's step into `plant` and `control`), read against `tree_head/`. Round 1
had no Wire reader, so every finding here is new. Each one says whether its text came **before the fold** or **with
the fold** (from `fold.diff`). Nothing was run. Every fix offered is **unverified**.

## Findings

### W-1 BLOCKER: `data/world/tissue.yaml` is not a named, versioned format, and the log header doesn't identify it

- **Where:** `boundaries.md` §6.3, first and third bullets (the header's content list and "Every version");
  `bodies.md` §8.2, warmth's paragraph; O277 C4.
- **Came in:** before the fold. O277 C4 made the reservoir world data. The fold only added its keys (T_a, h_c) to
  §8.2.
- **Defect:** §6.3 owns what a header identifies: the scene, the registry (need and coupling files included), the
  truth constants, the material files, the action limits, the archetypes, the item types, the spawns and the
  navigation constants. `tissue.yaml` fits none of these. It isn't a need file, since tissue is a body law. It isn't
  `SimConfig`. It isn't a material file. No design names its `Format` or its version. In the code, the header's
  `content` comes from `inputs.build`, which adds only the documents it is handed (material table, chemistry, world
  limits, action limits, recipes, archetypes, item types, type index). Nothing adds a new world file to it
  automatically.
- **Failure scenario:** someone edits h_c from 3.4 to 4.0 in `tissue.yaml` after a session was recorded. The replay
  passes every header check, then fails at tick 1 with a digest mismatch that names no input. The bug report (the
  log) also doesn't record which reservoir it ran against, so it can't be reproduced from the log plus the data
  files. That breaks "replays are first-class" and "every format is versioned". The same holds for any later world
  file that the body laws read.
- **Fix (unverified):** name `tissue.yaml` in §6.3's content list as a world data file, read by its own `Format`
  (name and version 0 or 1), with a content entry by logical name. Add one checklist line: the header names it, and a
  test edits one key and sees replay refused with `content`.

### W-2 SHOULD-FIX: "tissue's first step on a body" is not placed in the tick, so the join tick's digest has two readings, one of which needs state that isn't saved

- **Where:** `bodies.md` §8.2, warmth's paragraph ("At `join` the applier writes the archetype's initials; tissue's
  first step on a body solves the steady skin profile"); O277 C1, amendment 5; `sem_stimuli.md` §4.1, step 3.
- **Came in:** with the fold (amendment 5).
- **Defect:** `join` is applied at step 1 and tissue runs at step 3. §4.1 says when a joiner's *need* period starts
  (prorated, O263 R1). It says nothing about whether tissue steps a body on its join tick.
  - **Reading A:** tissue steps the joiner on its join tick. Then the archetype's initial `tissue.skin` is overwritten
    before step 4's digest. It is never digested, saved or read, so the new archetype field is dead.
  - **Reading B:** tissue first steps the joiner at T+1. Then tick T's member 8 holds the archetype's initial, and
    tissue needs to know at T+1 that this is the body's "first step". If that knowledge is in-memory state (a set of
    new joiners) and not saved state, a checkpoint taken at rest after T restores without it.
- **Failure scenario (B):** a run is checkpointed after the join tick and restored. Tissue then integrates from the
  archetype's scalar initial instead of solving the steady profile, so the restored run diverges from the live run at
  T+1. The checklist's restore plant (drop `warmth.skin` from the checkpoint) doesn't cover this. Under A, the
  archetype carries a field no reader ever sees, and a data test could hold it to nothing.
- **Fix (unverified):** state the tick: tissue steps a joiner in its join tick, so "first" is derived from the
  tick's own join records. Then either drop `tissue.skin`'s initial from the archetype or say it is the solver's
  start only. Add the build test as its trigger: checkpoint at the join tick, restore, and require a bit-identical
  match.

### W-3 SHOULD-FIX: the shape of a per-archetype initial for a per-point field is undefined

- **Where:** `bodies.md` §8.2's exchanges bullet ("an initial per archetype") and §3.1 ("an initial `tissue.skin`");
  the data test "holds each archetype's initial exchange to warmth's steady value".
- **Came in:** with the fold (amendment 2c and 5; ARCH-10).
- **Defect:** the existing `_INITIAL` schema (`need_files.py`) is one scalar `value` per archetype. `warmth.skin` and
  `tissue.skin` hold one value per `skin` point, and the 58 points have different areas. The steady exchange per
  point, perfusion's share less evaporation's, differs by point. A scalar initial can mean three things: the same J
  at every point, a total split by area, or a value per m². Each lands different bytes in member 8 and gives a
  different steady solve.
- **Failure scenario:** the loader reads a scalar and broadcasts it per point, while warmth's steady state splits by
  area. The data test can't hold one number to 58 different steady values, so either it is weakened to a total or
  the join's first second moves the skin (PH2-N3's plant goes red).
- **Fix (unverified):** say in §8.2 whether a per-point field's initial is per point, by site id, or per unit area,
  and so whether need file v2 changes `_INITIAL` for exchanges. Do the same for §3.1's `tissue.skin` unless W-2
  removes it.

### W-4 SHOULD-FIX: landing an exchange is under-specified (overwrite or add; one lump or spread over the substeps)

- **Where:** `bodies.md` §8.2's exchanges bullet ("J landed per writer step ... landed and reset by the target's law
  at its next step"); `sem_stimuli.md` §4.1 step 3 ("contact and tissue substeps").
- **Came in:** with the fold (amendment 2a, 2b).
- **Defect, in two parts:**
  - **Overwrite or add.** If the writer steps again before the target lands the exchange, nothing says whether the
    writer overwrites or adds. This happens with a target whose cadence is coarser than the writer's, and it can
    happen at the join tick, when the applier's initial is in flight. Overwriting loses joules. Adding doesn't.
  - **Lump or spread.** Tissue substeps over (T−1, T]. Nothing says whether the landed J enters at the first substep
    or as constant power across the substeps. Each choice gives different skin bits and a different lag term for the
    bar the checklist derives.
- **Why it is contract:** the exchanges bullet is the interface for every later need's exchange, not only warmth's.
- **Failure scenario:** a later need writes at a finer cadence than its target. It overwrites, the `bodies` ledger's
  "in flight counts as held" books joules that never land, and the residual goes red with no physics bug behind it.
- **Fix (unverified):** state that a writer adds to the field, or refuse at registration any exchange whose writer's
  cadence is finer than its target's. State that the landing is spread as constant power over the target's step.
  Deferred to the 3b build as a checklist test (trigger: tissue's code), but the sentence belongs in §8.2.

### W-5 SHOULD-FIX: an exchange has "one writer", but it is written by four, and tissue can't declare its reset by name

- **Where:** `bodies.md` §8.2's exchanges bullet ("one writer") and its reads-and-writes bullet ("one writer and one
  reader that resets it"); `boundaries.md` §6.4's join row, which now adds "archetype initials (`tissue.skin`,
  exchanges)"; `sim_core.md` §6 (the writers column, the writers' one owner).
- **Came in:** "one writer" in the exchanges bullet and the join row came with the fold. The reads-and-writes bullet
  was there before it.
- **Defect:** `warmth.skin` is written by warmth's law (the exchange), tissue's law (the reset is a write), the
  applier at `join`, and the save's loader. Tissue "names no need", so its declared writes have to be computed from
  the registry, and no text says how. The writers column feeds the header's `registry` digest, ordered "laws in
  cadence and tuple order".
- **Failure scenario:** either the declared-writes test (`test_a_law_reads_and_writes_only_what_it_declares`)
  refuses tissue's reset, or the registry lists the field's writers without tissue. The header's `registry` digest
  then misdescribes who writes the field, and a later fix changes that digest without any recorded break.
- **Fix (unverified):** reword to "one law writer". Have §6's writers column list, in order, the writing need law,
  the target law (reset, by registration), the applier and the loader.

### W-6 SHOULD-FIX: nothing says whether the pre-3b `v2/alley.log` stays committed

- **Where:** checklists "PR (3b), with warmth" ("the `v2/` golden re-recorded on CI's image"); `bodies.md` §12.
- **Came in:** before the fold.
- **Defect:** O275 keeps the scheme at `sha256/raw-3`, which is correct (see below). That makes the header's world
  check (`registry`, `content`, `laws`) the only thing stopping a pre-3b raw-3 log from being stepped and compared
  against the new member 8 members. The precedent kept 5b's raw-2 golden byte for byte as `alley-raw2.log`, with a
  test of its exact refusal. The 3b re-record overwrites `alley.log` under the same name, and no text says to keep
  the old one.
- **Failure scenario:** a later change drops `registry` or `laws` from the world part (or a migration fills them
  in). An old raw-3 log is then stepped and fails with a tick-1 digest mismatch, not a refusal before any tick, and
  no fixture catches the regression.
- **Fix (unverified):** keep the 3a-era golden as `v2/alley-3a.log` (or similar), with an exact-refusal test naming
  `content, laws, registry`. Name the break in 3b's commit, as `sim_core.md` §12 asks.

### W-7 NIT: the archetype format's version move doesn't say what happens to a v1 file

- **Where:** O277 C4 ("the archetype file's format version moves"); `bodies.md` §3.1.
- **Came in:** before the fold (C4). The fold added §3.1's list.
- **Detail:** ARCHETYPE v1 already has a `PARAMS` slot "for the body laws' parameters (tissue, irradiance)". If the
  thermal fields go into `PARAMS`, the schema is unchanged. If they are top-level fields, it changes. Neither text
  says which. Whichever it is, a v1 archetype should be refused, not migrated, since a migration would have to invent
  ε and ρc. Say so in one clause. The current headers' `body archetype` v1 entry already makes old goldens refuse on
  `content`.

### W-8 NIT: member 8's naming, and the collation of "sorted key order"

- **Where:** `sim_core.md` §9, member 8 (came before the fold, O275); `bodies.md` §8.2 (came with the fold).
- **Detail:**
  - Member 1 says "named for it". Member 8 doesn't, although `digest_rows.members` names each member for its field.
  - Where an exchange sits in the registry order within its need isn't stated. The code-primary tuple and the
    committed `fields.md` pin it, so this is acceptable, but `_need_fields`' docstring order has no slot for
    exchanges yet.
  - "Sorted key order" doesn't name the key (the registered field name) or the collation (code point).
  - §9 says "an `<f8` array" but not whether a non-float `body_points` field is refused or cast. The checklist's
    "every digested `body_points` field is `<f8`" test settles that; cite it as a refusal.

### W-9 NIT, for coordination: 6.0b's raw-4 rests on 3b's member 8

- **Where:** O219 and O265 (6.0b) against O275.
- **Detail:** 3b adds member 8 members (`tissue.skin`, warmth's fields) under raw-3 and re-records `v2/`. 6.0b's
  raw-4 golden must therefore be recorded on a base that includes 3b. 6.0b's text also has to say whether its fuel
  members go after member 8 and before `items` (today's member 9) or after it. That is 6.0b's contract to state, not
  3b's defect.

## What I checked and found sound

- **Keeping `sha256/raw-3` is correct (O275).**
  - `tests/fixtures/replay/v2/alley.log`'s header says `"tick_digest":"sha256/raw-3"`. Its `laws` list holds no body
    or need law.
  - `data/needs/` doesn't exist in `tree_head`, and `digest_rows.members` builds member 8 only from
    `state.needs.fields`. So no committed golden carries a member 8 member, and the change from a record to an `<f8`
    array is invisible to every fixture.
  - Adding `tissue.skin` and warmth's fields changes membership inside the scheme's own rule ("each digested
    `body_points` field in registry order"). The header's `registry`, `content` (archetype version) and `laws` pin
    that membership, and replay refuses on them before any tick, as `test_5bs_raw_2_golden_reads_but_its_world_is_refused`
    shows for raw-2.
  - A scheme bump is needed only for a new kind of member, which is why 6.0b's fuel store needs raw-4 and 3b doesn't.
- **Every new saved or digested quantity has one owner.**
  - `tissue.skin` and `warmth.skin` are registry fields (float64, per `skin` point). They are digested through member
    8 (`<f8`, explicit little-endian, bodies by `actor_id`, points in site-set order) and saved through the
    checkpoint's members 6–9.
  - The in-flight exchange is saved and digested (amendment 2c). The `bodies` ledger is derived and not saved, and
    counts in-flight energy as held from saved state, so a restore stays consistent.
  - The checklist plants "drop `warmth.skin` from the checkpoint → diverges".
- **Empty and absent are the same.** A field with no bodies is shape (0,) and still hashed (O219's rule), so there is
  no second reading.
- **Reset timing against the digest point holds for cadence-1 warmth.** Tissue (step 3) lands and resets, warmth
  (later in step 3) writes, and step 4 digests the in-flight value. That is one reading for v1. W-4 covers the cases
  beyond it.
- **Need file v2:** "a v1 file has none" is a stated migration, and the need and coupling files are in the header's
  registry (§6.3).
- **`bodies.md` §12** dropped the stale `sha256/raw-2`. It now points to §9's members, and §13 lists §7.4 and tile
  §2.1.
- **The code (`registry.py`, `run.py`).** The plant/control split changes no format: no new field, no new member.
  Effectors were already digested need fields, and the writer column already lists the law (`_need_fields`). The
  stand-in now sets effectors on cadence ticks, but no committed golden has a need, so no fixture moves.
  `EffectorOutOfRange` raises an engine error and is never input.
- **The wire is unchanged in 3b.** Protocol is 0 in the golden, `welcome`'s store list is step 7's, and the wire
  fixtures (`client/tests/fixtures/wire/`) hold no needs or stores. Warmth's core wire scale is a need-file value,
  with "null: never sent" as its stated alternative.
- **O274's unfunded term and O278's perceivable flags** add no digested quantity. Perceivability is a registry
  column, and "exchanges and effectors never are" is a single rule.
