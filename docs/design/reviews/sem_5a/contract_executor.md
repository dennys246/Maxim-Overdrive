# Executor, contract round

Diff read: `git diff origin/main...60f2658` (c86bb67 records O191; 60f2658 is the contract edit). I checked it against the code at `origin/main` (`src/simcore/host/intent_log.py`, `replay.py`, `recorder.py`, `src/simcore/core/law.py`, `physics.py`, `fields.py`, `simulation.py`, `tests/test_tooling_config.py`, `tests/fixtures/`), the brief `docs/plans/next_steps/sem_5a_half.md`, and the rulings O123, O152, O177 and O191. `scripts/lint_standards.py --base origin/main` passes at 60f2658 (`PASS (0 finding(s))`, rc 0).

## Findings

### E1. BLOCKER: §5's "none without an NPC" means 5a can never have a lane, so the brief's toy-row plants can't be built
**Where:** `docs/design/sem_stimuli.md::§5 Replay, digest, versioning` (the "Lanes, never dense ids" bullet); also `docs/plans/checklists.md::Step 5a` (the "Digest plants 5a can build, on a toy row" item).

**The defect:**
- The new text says a row lane chains its `(npc_key, site index, value)` arrays, and that "the header lists the keys, each tick line the chains …, none without an NPC".
- 5a has no NPC, no body and no site set. `join` and bodies are 5b's (O177), and `body_key` and site sets come later still.
- So in every world 5a can build, test worlds included, the header's `lanes` is `[]` and every tick line's `lanes` is `{}`.
- The brief needs lanes to exist in 5a:
  - item 5's plant: item 10's toy row with its `derivation_version` bumped reaches `found["sem"]`;
  - item 10's plants: a one-quantum toy law change named "through the lanes", and a two-hop producer bump changing the row's key;
  - the brief says the `lanes` slot is "keyed for real only on item 10's toy row".
- The contract doesn't say where a toy row's lane key comes from in 5a. A row's `name` and `derivation_version` live in `core/stimuli/schema.py`, which is `phase1/agents`' (§11.1). It also doesn't say what a lane's chain hashes when no NPC exists.

**Failure scenario:** the session writes `test_sem_lanes.py`. Either the plants can't fire (lanes are always empty), or the session invents a stand-in NPC or site set to feed the chain. The brief rules out that kind of stand-in for bindings, because it would be a second contract. Either way the exit test's plants aren't built from the contract.

**Fix (unverified):** state at §5 that a row lane exists for each registered row whatever NPCs exist. Its key comes from the row's registration, and with no NPC its chain runs over empty arrays. "Empty in every shipped world" then holds because no shipped world registers a row. Alternatively, state the toy NPC fixture as contract. Either way, say where 5a registers a row (the brief allows "a new `stimuli/` package only for the lane keys").

### E2. SHOULD-FIX: §5 still says "an unbound row's law swap keeps goldens green", but `laws` in the world part is refused on any change
**Where:** `docs/design/sem_stimuli.md::§5` (the "Replay compares lanes …" bullet, which the diff edits); against `docs/design/boundaries.md::§6.3` ("Every version: … each body, need and coupling law's name, version and cadence … in the world part, refused on mismatch") and `replay.py::replay`.

**The defect:**
- At `origin/main`, `replay` refuses `CONTENT_MISMATCH` when `laws` differs. `_LAW` holds each law's name, version and cadence.
- A swapped law changes `laws`, so the replay is refused before any lane is compared. The golden goes red, not green.
- So the "reported" side of O191's policy can only ever be reached through a row's `derivation_version`. A producer change is always caught as a world-part refusal first. The brief itself says so for item 5 ("a changed law version can't serve: the world part refuses it first").
- The sentence predates the diff, but it sits in a bullet the diff rewrote, and the rewritten policy now leans on it.

**Failure scenario:** a builder writes the "unbound row's law swap stays green" plant. It goes red with `content_mismatch: laws`. The builder then loosens the world part, or files a false bug.

**Fix (unverified):** say that a producer's version change is refused by the world part (`laws`). Say a lane's key change is reported only through `derivation_version` or an added row. Drop "or an unbound row's law swap".

### E3. SHOULD-FIX: the contract doesn't say what a lane-chain mismatch does to a replay's result
**Where:** `docs/design/sem_stimuli.md::§5` ("naming its first differing tick … reports the rest"); `docs/design/sim_core.md::§14` (the tick line's `lanes`).

**The defect:**
- At `origin/main`, `replay` stops at the first tick whose `Ending(status, digest, raised)` differs, and returns `first_difference`. `Replay.exact` reads that field.
- The contract adds per-tick chains to each tick line, but it doesn't say:
  - whether a chain mismatch on a lane whose key is unchanged is a `first_difference` (and stops the replay);
  - whether it is a separate finding (and lets the replay continue);
  - whether it makes the replay not `exact`;
  - whether the chains of a lane whose key changed are compared at all.
- The `Replay` result is an interface that tests and bug reports read, so this is contract, not mechanism.
- A world-digest mismatch at the same tick (the usual case, since a toy law that writes a digested field moves both) also has no stated precedence.

**Failure scenario:** two builders, or the build and the agent line, disagree. One treats a lane mismatch as `first_difference`. The other reports it beside an `exact` replay. A changed lane's chain then either turns goldens red or hides a divergence.

**Fix (unverified):** state the result field and its precedence at §5, for example "a lane whose key is unchanged and whose chain differs is named with its first tick in `Replay`'s lane finding; the replay is not exact". Also state that changed-key lanes' chains are not compared.

### E4. SHOULD-FIX: the v0 migration doesn't say what happens to a v0 log whose `lanes` slot isn't null
**Where:** `docs/design/boundaries.md::§6.3` ("A v0 log (O123) migrates, null slots read as no lanes"); `docs/design/sim_core.md::§14` ("a v0 log migrates to v1, its slots and tick lines with no lanes").

**The defect:**
- At `origin/main`, `SEM_SLOTS.lanes` is `Field("lanes", Digest(), nullable=True)`. The v0 reader accepts any valid digest there.
- The recorder always writes `EMPTY_SEM`, but the log is held by others (strangers' machines, `boundaries.md` §5's strictest gate), so a v0 log can carry a non-null `lanes`.
- v1 retypes `lanes` as a list of per-lane entries, and a single digest can't be converted into one. The contract states only the null case.

**Failure scenario:** a crafted v0 log with `lanes: "sha256/c14n-1:…"`. The migration either crashes on the type change, or quietly maps it to `[]`, a silent swallow that drops data. The rule is "malformed input gets an error reply, never a crash".

**Fix (unverified):** state that the migration refuses a v0 log with a non-null `lanes` by name (`bad_shape`, `field=sem.lanes`), with a gate-registry row and a test.

### E5. SHOULD-FIX: reserving `contact_exchange` and `radiant_emitters` changes the registry digest, so no v0 log replays on 5a's build, and the contract doesn't name this
**Where:** `docs/plans/checklists.md::Step 5a` ("`contact_exchange` and `radiant_emitters` reserved in the registry"); `docs/design/boundaries.md::§6.3` ("A v0 log … migrates"); `docs/design/bodies.md::§12`.

**The defect:**
- `Simulation.identity` digests `asdict(f) for f in fields.FIELDS`, reserved fields included (`simulation.py`, `"registry": digest(registry)`).
- Adding two reserved `FieldSpec`s therefore moves the world part's `registry`. The committed golden `tests/fixtures/replay/v0/alley.log` will migrate and then be refused `content_mismatch: registry` on 5a's build.
- The brief requires that break to be named. `bodies.md` §12 describes the goldens' fate only at 5b. Nothing in the contract says that 5a's `v0/` golden stops replaying, or that 5a records `tests/fixtures/replay/v1/`. `bodies.md` §12 assumes that golden exists.
- It also means "v0 migrates" can't be tested by replaying any real v0 log, only at the reader.

**Failure scenario:** the session keeps `test_bar_4_replay_from_construction_equals_every_tick` on `v0/` and it goes red. Or the session re-records without naming the registry break. Either way the claimed migration has no shipped-path consumer it can be shown on.

**Fix (unverified):** in the contract or in Step 5a's checklist item, state the following:
- 5a's registry change breaks the `v0/` replay;
- `v0/` stays as the migration's reader fixture;
- `v1/` is recorded on CI's Linux image (O152 (4), O153 (2)).

### E6. SHOULD-FIX: `sim_core.md` §5 still calls the law tuple "`sem_stimuli.md` §5's slot"
**Where:** `docs/design/sim_core.md::§5` ("The header records the tuple in order, with each law's `name`, `version` and cadence (`sem_stimuli.md` §5's slot)").

**The defect:** the new `boundaries.md` §6.3 says "Law versions are `laws`, not a slot". The brief makes "no SEM `laws` slot is added" an explicit rule. This parenthetical, in a document the diff edits (only §14 was touched), still says the opposite. It is a stale restatement against one owner per contract (B36).

**Failure scenario:** a builder reading `sim_core.md` §5 adds a `laws` entry to `SEM_SLOTS`, or a later review counts two owners for the tuple's header site.

**Fix (unverified):** replace it with "(the header's world part `laws`, `boundaries.md` §6.3)".

### E7. SHOULD-FIX: per-tick lane chains change the 64 MiB log budget, and the contract doesn't size the change
**Where:** `docs/design/sim_core.md::§14` (the tick line's `lanes`; "the log at most 64 MiB").

**The defect:**
- The old §5 stored chains so that they found "the first bad interval". O191 moves to one chain per lane on every tick line.
- Lanes are row lanes, plus an events lane and a bound lane per NPC, so the count grows as rows + 2 × NPCs.
- Hand estimate, unverified and not counted exactly: at `tick_us = 100_000` (`config.py`), a tick line today is about 150 B, so 64 MiB holds about 12 h. With 10 NPCs and 5 rows (25 lanes at about 90 B each in c14n), a tick line is about 2.4 KB, so 64 MiB holds about 45 to 50 minutes.
- Nothing in 5a fills lanes, so this bites at `phase1/agents`. But the per-tick placement is being fixed now, in a format version.

**Failure scenario:** the agent line's first real session hits the writer's 64 MiB refusal within an hour. It then needs another log version, or a budget ruling.

**Fix (unverified):** state the per-tick line cost as "measured at `phase1/agents`" in §14, or add it as a checklist item there with the trigger. Count it exactly from a c14n-encoded tick line before stating any number.

### E8. NIT: §6.3 doesn't name the filling step for `constants`
**Where:** `docs/design/boundaries.md::§6.3`.

The brief requires every null slot to name its filling step. `constants` reads only "null until every member has a source". The member-by-member steps are in `checklists.md::The SEM stimulus laws`, which is correct per the brief, but §6.3 doesn't link to it. The commit message says "the rest null with their filling step", which is true for six slots and only indirectly for `constants`.

**Fix:** add "(checklist 'The SEM stimulus laws')".

### E9. NIT: two meanings of "v0" next to each other in one bullet
**Where:** `docs/design/bodies.md::§6.1`.

The bullet opens "A v0 log is refused by its vocabulary, never migrated" and ends "a format v0 or v1 log migrates first (O191)". In §6.1, "Action vocabulary v1", the lead means vocabulary v0. Read on its own, it contradicts the ending.

**Fix:** "A vocabulary-v0 log …".

### E10. NIT: only bodies.md states the v1→v2 migration, not the format's owner
**Where:** `docs/design/sim_core.md::§14`.

`bodies.md` §6.1 and §12, and checklist Step 5b §12, say that a v1 log "migrates" at 5b. `sim_core.md` §14 states only v0→v1. v1→v2 is 5b's to define, but the claim now lives only outside the owner.

### E11. NIT: the O191 record's `owner_section` is empty
**Where:** `docs/design/decisions/boundaries/O191-…md` (front matter).

The text says the rulings are stated in `sem_stimuli.md` §5 and `boundaries.md` §6.3, but `owner_section: []`. The O152 record, which O191 amends, has `owner_section: §6.3`. The generated index row therefore shows "—". The record also says `bodies.md` is corrected to "the next after 5a's" (v2), but the text actually says "v2". That's harmless.

### E12. NIT: line over 120 characters
**Where:** `docs/plans/checklists.md::The SEM stimulus laws` (the `constants` item).

One line runs past the file's 120-column wrap.

## What I checked and found true

- **The SEM slots:** the eight `SEM_SLOTS` fields (`stimulus_schema_version`, `bound_frame_version`, `receipt_version`, `vocabulary`, `rows`, `lanes`, `id_maps`, `constants`) are each given exactly one meaning in §6.3. `lanes` is filled. Six are null until `phase1/agents`. `constants` is null as a whole.
- **`rows`:** "by sorted name, with unit, site set and version" matches the code comment.
- **Law versions:** `laws` (`_LAW`: name, version, cadence) is in `WORLD_KEYS` and refused by `replay` as `CONTENT_MISMATCH`, so "Law versions are `laws`, not a slot" is true of the code.
- **`_SEM_CONSTANTS`:** it has seven required members (`k_tolerance`, `k_omega_error`, `event_byte_budget`, `max_cognition_divisor`, `max_emitters`, `refresh_and_clustering`, `cutoff_floors`). All seven are named in the checklist item, with a source each.
  - `max_emitters` goes to the irradiance law, so the irradiance and tissue laws source five members, not the brief's "four". That is defensible: D12's re-ruling is at "the scene's maximum emitter count".
  - §6.3's prose list matches the seven.
- **`Cadence.PER_TICK`:** it exists in `law.py`. Nothing runs it: `physics._RUN = (PER_RECORD, PER_SUBSTEP)`, and `check_laws` refuses a per-tick law. So "the `per_tick` law slot" is a real seam to build. "§4.1's step 3" matches `sim_core.md` §5's cadence list.
- **Reserved fields:** `FieldSpec(reserved=True)` exists (6.0a's fuel tables), so reserving `contact_exchange` and `radiant_emitters` can be built.
- **`EMPTY_SEM`:** used at `replay.py` (`_differ(log.header.sem, EMPTY_SEM)`) and `recorder.py` (`dict(EMPTY_SEM)`), as the checklist and brief say.
- **Fixtures:** the layout is `tests/fixtures/formats/v0/intent_log_{header,record,tick}.json` and `tests/fixtures/replay/v0/alley.log`. There is no `replay/v1/` yet, consistent with `bodies.md` §12's "5a's golden … `v1/`" as a future one.
- **`_core_modules()`:** it is in `tests/test_tooling_config.py`. It classifies packages whole and isn't recursive, so the checklist's "a recursive `_core_modules()` with `as_packages = false`" correctly describes work still to do.
- **Word counts** (`wc -w`, `origin/main` → 60f2658): `sem_stimuli.md` 5887 → 5886, `boundaries.md` 10645 → 10644, `sim_core.md` 3756 → 3755, `bodies.md` 5390 → 5386. These match the README and the commit message exactly. The README is 445 words.
- **The brief's documentation greps:**
  - `receipt_version` in `sem_stimuli.md`: absent on `origin/main`, present at 60f2658 (§6.2), so the grep can fail.
  - `known without being perceived` in `boundaries.md`: absent on `origin/main`, present at §4.4.
  - Item 9: BD3 is tagged ANALOG at §4.4, with "its attribution is accepted" and the earning step (the perceiver half, names included, with the first NPC body). It is also stated in checklist "The SEM stimulus laws".
- **Items the brief requires of the contract commit:**
  - item 1: lanes; events and bound lanes reserved by name;
  - item 2: v1 with per-lane entries, the v0 migration, and the 5b numbers corrected to v2 in `bodies.md` §6.1 and §12 and in Step 5b's three lines;
  - item 3: the policy at §5, with the refuse side as state in "The agent line's PR";
  - item 4: slot meanings, stated at §6.3 rather than §5, which the README flags as the header's owner;
  - BF4: `receipt_version` names the kinds' version at §6.2;
  - item 7: §7.1's seams;
  - item 8: §11.1 and the checklist;
  - O177's moves: `join`, `leave`, `body_points` and the lifecycle records go to Step 5b and §11.1's 5b row. "phase1/sim-clock reserves …" is removed from §5. No other design still gives them to 5a (grep).
- **Commit message claims:** all true, apart from E8 (the `constants` filling step is named only through the checklist).
- **The review README:** its flags (two sections outside the brief's file list, edited with the owner's go; the slot meanings placed at §6.3) are accurate.
