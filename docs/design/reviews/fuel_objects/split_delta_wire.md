# Wire integrity, delta: the split's fold (7c41961d)

## Status of round 1's findings

| Finding | Status | Reason |
|---|---|---|
| N1 (the known gap cites grid.py for the id rule) | fixed | `docs/known_gaps/world-text-taint-is-permanent.md` now cites ``(`src/simcore/core/regions.py`, `new_row`)``, and `new_row` is where `len(table) + 1` lives. I regenerated every records index in memory with `records_index.generation` over the copy's `docs/**/*.md`. All 17 generated files, `docs/known_gaps.md` among them, match byte for byte, and `unedited()` is True. |
| N2 (`Region`'s docstring cites the superseded world_v2.md §2.4) | fixed | It now cites "world_model.md §5's one accessor". world_model.md line 128, under "## 5. Ownership" (line 124), reads "reached through one accessor". The author is right and my round-1 "§3" was wrong: the clause is under §5. |
| N3 (`fire_solid.md` §2's row contradicts its "read at 396ae10" stamp) | fixed | The row reads `grid.Region.solid` again, which matches the stamp. I could not check 396ae10 itself in an export with no git. Before the split, `Region` lived in grid.py (the round-1 diff moved it from there), so the row is consistent. |
| N4 (`judge` restates `new_row`'s two rules) | fixed, for the predicates | `regions.taken` and `regions.full` are the one clash rule and the one cap. `new_row` and `judge` both call them, and `paint`'s own copy is gone. I proved it by breaking each: `full` returning False turns red only `test_ownership::test_a_world_out_of_region_ids_refuses_another_region` and `test_imagination::test_a_full_region_table_refuses_the_imagine_and_keeps_the_ticks_other_records` (plus the two git-only export failures). `taken` returning None turns 22 tests red across test_validation, test_imagination and test_act_validation, including both new tests. Both mutations were restored, and I diffed the copy against the tree afterwards. The refusal codes and messages are still stated at two sites; see new NIT D1. |

## What I checked

- I read the whole fold diff and the commit message, and traced every caller outside the hunks for each changed
  contract.
  - **`paint`.** Its one caller is `topology.apply`, which `scene.py:424` (scene construction) feeds. Imagination emits
    `Paint` requests with no region (`imagination.py:275`) and names through `NameRegion`.
  - **`name_region`.** Fed by `topology.apply` (imagine's `NameRegion`).
  - **`judge`.** Feeds the imagine record's refusal, which is what the host and wire report.
  - **Other uses of `entity_key`.** `scene._check_spawns` and `fuel_fields.names_once` compare names on their own. They
    cover different namespaces (spawns, and fuel catalogues), not the region table, and the fold did not touch them.
- **Tests in my copy (`wire_copy`).** `simcore.__file__` points into the copy. I ran test_validation, test_imagination,
  test_ownership, test_act_validation, test_scene_v1 and test_records: 1039 passed, 5 xfailed, 1 skipped, 3 failed. All
  three failures run `git ls-files` or `git rev-parse` in the export, so they are environmental.
- **Probes of the changed refusal order and message** (results under the contract table):
  - a scene with two boxes named "crate" and "Crate";
  - a Topology paint that re-uses a taken name with no footprint;
  - the same with an unknown material;
  - the same outside the window.
- **Cited records and sections, read against the new prose.** O264 (`decisions/fire_model/O264-…md`), O265,
  world_model.md §5, sim_core.md §7, fire_solid.md §0, §2 and §5.3, the plan's gate paragraph and item 6, and the
  roadmap's 6.0b row.

## Contract table

| Contract | Producers (before → after) | Consumers (before → after) | What each consumer gets, before → after |
|---|---|---|---|
| Region-name clash rule (`entity_key` equality against the table) | three inline copies (`paint` pre-check, `new_row`, `judge`) → one: `regions.taken` | `new_row` (via `_new_region` from paint and name_region), `judge` → the same, both through `taken` | The same predicate and the same clashing name returned. |
| Region cap | `new_row` (`len + 1 > MAX`), `judge` (`len >= MAX`) → `regions.full` (`len >= MAX`), called by both | `_new_region`, `judge`; tests that monkeypatch `regions.MAX_REGION_ID` | Equivalent predicate. `full` reads the module global at call time, so the patches still take effect (the tests pass and go red under the mutation). |
| `paint`'s refusal for a taken name | `paint`'s own pre-check, first, message "region X already exists" (no suffix) → `new_row` via `_new_region`, message "region X already exists (as Y)" when the case differs | `topology.apply` ← scene construction | **Code:** `name_taken` in both cases. **Message:** gains the "(as 'crate')" suffix (probe: a scene with "crate" and "Crate" now gives `name_taken`, "region 'Crate' already exists (as 'crate')"). **Order:** a taken name now loses to `missing_field` (no footprint), `WindowClosed` / `UndeclaredWriter`, and `KeyError` for an unknown material, all of which come first now. No shipped caller reaches the order change: the scene always passes a footprint with a name (`scene.py:424`) and checks materials earlier (`scene.py:417`). No test, gate row, generated doc or client file pins the old message (grep over `scripts`, `docs/generated` and `client` for "already exists": no hits). Cells and rows are still untouched on refusal (the new test, and my probes). |
| `judge`'s name and cap refusals (the imagine record's code and error, which the wire carries) | inline → calls `taken` and `full` | the imagine record, its reply and its log | Unchanged: `name_taken` "something called 'crate' already exists" and `out_of_range` "this world holds as many regions as it can (N)". Pinned at `test_validation.py:572` and `test_imagination.py:370`, both green. |
| `regions.new_row` (pure row rule) | unchanged signature | `_new_region`, and the new direct test | The same rows, ids, codes and messages. The new test confirms it writes nothing to a `MappingProxyType` table. |
| `Region` docstring citation | world_v2.md §2.4 → world_model.md §5 | readers, O212's repoint item | The citation is correct (line 128). |
| Known gap citation, plus the generated `known_gaps.md` | grid.py `RegionEntry` → regions.py `new_row` | readers, the records index | Correct, and the index regenerates identically. |
| fire_solid.md status line and §0 item 2 | "O215–O220 amend it" and "6.0b lands after step 5b" → adds O264 and O265, and "6.0b runs beside 5b's PR (3) (O264)" | the plan's gate, the roadmap, O264 and O265 (whose `owner_section` is §0) | This matches O264's ruling ("starts beside 5b's PR (3)"). §0 does not state O265's six-PR cut. Only the status line names O265, although O265's owner section is §0. I note this but do not raise it as a finding: the cut is a process rule no module reads, and the no-growth budget is why the text is short. |
| Roadmap 6.0b row | "after 5b's code" → "in six stacked PRs (O265), beside 5b's PR (3) (O264) and after the mass ledger step…" | the coordinator and sessions | This matches O264 and O265. |
| Plan gate paragraph and the "what depends on 5b" lead | the old gate → the old gate plus "O264 overrules this gate for 5b's PRs (3) and (4), and O265 cuts the step into six stacked PRs" | the 6.0b sessions | Matches O264, which overrules a gate that "waits on all four of 5b's PRs", and O265. It still quotes §0 text that the fold removed (D2). |
| Plan item 6 (the `region_ids_exhausted` site) | `grid._new_region` → `regions.new_row` (called by `grid._new_region`) | the PR (4) session (O265 puts `region_ids_exhausted` in PR (4)) | It names the row rule, not the stage-2 site that an imagine's reply comes from (D1). |

## New findings

### BLOCKER
None found.

### SHOULD-FIX
None found.

### NIT

**D1. NIT: `src/simcore/core/imagination.py::judge` and `regions.py::new_row`, plus
`docs/plans/next_steps/6_0b_fuel_objects.md` item 6.**
- **Defect:** the fold makes the predicates one rule, but each refusal's code and message are still written at two
  sites.
  - `judge` raises `SpecRejected(..., code=RefusalCode.OUT_OF_RANGE)` and `NAME_TAKEN` with its own wording.
  - `new_row` raises `Refused(..., code=RefusalCode.OUT_OF_RANGE)` and `NAME_TAKEN` with its wording.
- Item 6 of the plan, which the fold rewrote, says `region_ids_exhausted` is refused by "`regions.new_row` (called by
  `grid._new_region`)". For an imagine, though, `judge` always refuses first (`full` before the window), so the code a
  host or NPC sees comes from `judge`, not `new_row`.
- **Failure scenario:** PR (4) follows item 6 and switches `new_row`'s code to `region_ids_exhausted`.
  - The gate-registry row and `test_ownership::test_a_world_out_of_region_ids_refuses_another_region` both go green on
    the new code.
  - An `imagine` into a full table still records and replies `out_of_range`, because `judge` raises its own, and
    `test_a_full_region_table_…` keeps pinning `OUT_OF_RANGE`.
  - The result is two codes for one condition, and the one on the shipped imagine path is the old one. Nothing turns
    red, because each site's test pins its own code.
- **Proposed fix (unverified):** reword item 6 to name both sites, `judge` first because it gives an imagine's reply. Or
  carry the code in `regions` (for example, a module constant each raise uses) so that one edit changes both. PR (4) is
  the natural place for this, so it could also be deferred there with PR (4) as the trigger.

**D2. NIT: `docs/plans/next_steps/6_0b_fuel_objects.md`, the gate paragraph (line 8).**
- **Defect:** the gate still cites `(§0: "6.0b lands after step 5b"; …)` as a quotation of fire_solid.md §0. The fold
  replaced that §0 text with "6.0b runs beside 5b's PR (3) (O264)". The plan now quotes words its cited section no
  longer holds. Only O264's record keeps the old words, as historical text.
- **Failure scenario:** a session checking the plan's gate against §0 (as the plan asks, "if any hasn't, stop and tell
  the owner") finds no such sentence. It either stops to ask, or reads the "after 5b" gate as still standing before it
  reaches the trailing "O264 overrules" clause.
- **Proposed fix (unverified):** cite `(§0's order before O264; …)`, or drop the quotation, since the next sentence
  already names O264.

**D3. NIT: `src/simcore/core/regions.py::full`, its docstring.**
- **Defect:** the fold added "ids are given from 1 and never reused (sim_core.md §7)". sim_core.md §7 (lines 179–181)
  says only "ids in naming order from 1". The "never reused" rule is stated in world_model.md §5, line 139 ("Region ids
  are never reused, and are versioned (F10)"), and client_rendering.md cites it from there.
- **Failure scenario:** a reader, or a later rule change, checks §7 for the never-reused premise that `full`'s `len >=
  MAX` depends on, and finds nothing. That premise is what makes the count equal the highest id. An edit to world_model
  §5's rule would then not be traced to `full`.
- **Proposed fix (unverified):** cite "world_model.md §5 (F10)" for "never reused" and keep §7 for "from 1".

## Counts

- **Round-1 findings:** N1 fixed, N2 fixed, N3 fixed, N4 fixed for the predicates (the code duplication that remains is
  D1).
- **New findings:** BLOCKER 0, SHOULD-FIX 0, NIT 3 (D1, D2, D3).
