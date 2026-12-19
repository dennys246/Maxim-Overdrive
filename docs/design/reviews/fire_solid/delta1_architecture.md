## Architecture: delta round 1 on the amendment at 4f9dfe0b (diff 82452e6..4f9dfe0b)

Reader: the Architecture reader of the status pass (`status_architecture.md`), 2026-12-18, not the amendment's author.
I read the whole diff `82452e6..4f9dfe0b`: `fire_solid.md`, `subcell_solids.md` §12, the plans `6_0b_fuel_objects.md`,
`6_1_solid.md` and `9_save_v0.md`, `checklists.md`, `roadmap.md`, and the records O215–O220 with their generated index.
I checked each against the text around it: `subcell_solids.md` §2.3, §3.1, §4.3, §7.1, §7.3, §8.4, §11.3, §11.4;
`sim_core.md` §5.1; `torch_pilot.md` §3; the checklists for "Step 5a", "Step 9", 6.1b, S1 and S3; the roadmap's
Phase 2 list; `design_acceptance/round1_architecture.md` N1; and the code at `core/applier.py` (`apply`,
`_check_region`), `core/frames.py` (`Frame.reading`) and `adapters/sem/bridge.py` (`region_parts`). I ran
`scripts/lint_contracts.py` from the worktree's `.venv`, with nothing installed, and it exited 0. I grepped the
design and plan trees for `pending`, `drain`, `object_only_region`/`fuel_only_region`, "step 6 under" and §5.5. I
counted words against the base with `wc -w`: `fire_solid.md` 5,905 to 5,904 and `subcell_solids.md` 5,993 to 5,992,
so neither grew; the three plans are 1,266, 1,151 and 748 words, all under 2,500. I also diffed 6.1's exit-test block
against 82452e6. I used amendment.md's "Where" column only as a pointer.

### Status table

| Id | Status | Evidence |
|---|---|---|
| A-B1 | fixed | The scope is the 6.0–6.1 build. `fire_solid.md` §2 (lines 111–114) refuses an act (all but `kindle`) or a reading on an object-only region with `object_only_region`, and says `region_parts` gives it nothing. The consumer table matches: `_check_region` at line 123, `region_parts` at 128, `Frame.reading` at 129. §5.3 lists the code (line 270), §6's pin row tests "each act and reading" (line 321), and O215 states the rule with its owner_section at §2. 6.0b item 2 carries it, with a test per act and per reading. Its files now allow `frames.py` and `sem/bridge.py`, and its exit test asserts `OBJECT_ONLY_REGION` exists. The code has one choke point: `applier.apply` calls `_check_region` for `strike`, `ignite` and `extinguish` alike (`applier.py` lines 89–90), so one refusal covers every act. My scenario (a strike on a plank craters the floor) is closed for 6.0b. The window O215 names ("until S3") is contradicted in `subcell_solids.md`; see new finding F2. That is a defect in another owner's text, not in this row's build. |
| A-S1 | fixed | 6.0b item 2 now carries "the ambient rule … and its Known gap (§3.1)". Its "Files you may touch" adds "§3.1's ambient gap (A-S1)", so the brief can now write the gap. The generated index is still not in that list (NIT F5). |
| A-S2 | deferred | §3.2 (lines 177–178) now says skins and 6a on every structural face are "the 6.2 rung's, in Phase 2". §7's "The 6.2 design" row carries "D-S3 (every structural face)" (line 453), and O208 names §7 as the list of what the 6.2 design is assigned. **Reason:** structural-face skins exchange with zones (`world_model.md`, the skin row), and zones are Phase 2 (`roadmap.md`, "Moved from Phase 1 by D26"), so Phase 1 has nothing for them to couple to except contact, which 6.0b builds. **Carrier:** `fire_solid.md` §7's 6.2-design row. **Trigger:** the 6.2 design's first draft. A weakness, not a defect: the roadmap's Phase 2 line ("rungs 6.2–6.4") doesn't point to §7, so the carrier is found through O208 and §7, not through the roadmap. |
| N1 (step 9 doesn't cite §5.5) | fixed | `9_save_v0.md` item 4 (lines 25–27) names the fuel store as §5.5 says: the tables and counter, `contact` rebuilt and never read, name maps for `recipe_id` and `region_id`, the offset, node-count and node-rule checks, and conservation, each refusal tested. `checklists.md` "Step 9" (lines 513–514) carries the same list. Step 9 starts after step 8, which follows 6.0b, so the store exists when step 9 runs. |
| N2 ("step 6 under the 6.2 design") | fixed | §3.2 line 178 now reads "the 6.2 rung's, in Phase 2". `grep "step 6 under\|with step 6"` finds nothing in `fire_solid.md`. |
| A-N1 of CS-S6 (no status line) | fixed | `fire_solid.md` line 3 now carries a status line pointing to O208 and O215–O220, which is what `round1_architecture.md` N1 asked for. Its wording misattributes "the direction" (NIT F6). |

### New findings

**F1. SHOULD-FIX. O216 removed `pending` from `fire_solid.md` but left it in the documents that restate it, among them the owner of world edits.**
Where it survives:
- `sim_core.md` §5.1 (line 137), which owns Topology and batches: "keyed-table rows (`fire_solid.md` §1.4's `pending` and id counter, whose timing §1.4 owns)";
- `checklists.md` "Step 5a" (line 68), the 6.1b target tests (line 277) and S1 (line 1021);
- `torch_pilot.md` §3 (line 98): "`pending` is excluded, `fire_solid.md` §1.4";
- `subcell_solids.md` §3.1 (lines 91, 114), §4.3 (line 172: "The whole region enters at the drain (`fire_solid.md` §1.4)"), §8.4 (line 350) and §11.4 (line 463: digested "plus `pending` and the counter").

§11.4 directly contradicts O216 ("no `pending` table is digested or saved"). §4.3 cites a drain that §1.4 no longer has. 6.0b can't repair any of these: its files allow `sim_core.md` §9 and §14 only, and not `torch_pilot.md` or `subcell_solids.md`. CLAUDE.md requires a change to a contract stated in two places to move it to one owner in the same branch.

Failure: S1's builder follows `subcell_solids.md` §11.4 and §4.3. They add a `pending` member to the digest and the save list, a digest member the ruling says doesn't exist, or they reintroduce a queue held between batches "at the drain". That reopens FS-B2's two readings of `imagine` then `kindle`. A step-5a or 6.1b builder reading `sim_core.md` §5.1 or `torch_pilot.md` §3 looks for a `pending` table to route through Topology or to exclude. Fix, unverified: replace each mention with a link to `fire_solid.md` §1.4 (O216), and make `sim_core.md` §5.1 say "the id counter, whose timing §1.4 owns".

**F2. SHOULD-FIX. `subcell_solids.md` §2.3 and §11.3 contradict O215 over the S1–S3 window, and the S0 row this diff edits cites §2.3 as the basis.**
- §2.3's "Acts, S1 to S3" row says an act reaches a region's cell parts only and that "a strike meeting none destroys nothing, accepted". For an object-only region every strike meets none.
- §2.3 also says "No row ever changes a refusal code".
- §11.3, "One set of codes serves fuel and structure", has no `object_only_region`.
- §4.3 says "`applier._check_region` follows this rule (§12)", where "gone" means no live cell and no live object. That rule lands with S1.
- O215 says the refusal holds "from step 6.0b until `subcell_solids.md` S3". The edited S0 row (line 485) says "from 6.0b (O215) until S3 (§2.3)", pointing to the row that says the opposite. `fire_solid.md` §2 also cites "S3 (its §2.3)".

Failure: S1 lands after 6.0b ("6.1 … beside S1"). Its builder implements §4.3's "gone" rule in `_check_region` and §2.3's "accepted", and replaces or bypasses 6.0b's `object_only_region` branch, because §11.3's code set doesn't include it. From S1 until S3, `strike plank` is accepted and `damage.strike.loss` (masked by `grid.solid`) craters the floor beneath. That is A-B1's scenario back for the length of S1–S3. Fix, unverified: §2.3's acts row and §11.3 cite O215 and `fire_solid.md` §2, and drop "accepted".

**F3. SHOULD-FIX. `6_1_solid.md` "Exit test" has been reflowed into prose and can't be run.**
- The diff rewraps the fenced block: the fence line is now "```bash set -e test -f src/simcore/core/solid.py grep …", and the `#` comments now run to the end of reflowed lines.
- "the law is in the laws-independent contract" now starts a line, so a shell runs `the` as a command.
- The line "# new with this step MAXIM_OVERDRIVE_ALL_TIERS=1 .venv/bin/pytest -q tests/test_solid.py tests/fire/" is now a comment, so items 7–9's tier run silently disappears.
- `git diff 82452e6 4f9dfe0b -- docs/plans/next_steps/6_1_solid.md` shows that the amendment introduced the break; the block at 82452e6 was correct.

Failure: 6.1's builder or reviewer runs the exit test. It either errors at once, or, if pasted from the rendered page, skips the 0.05 m run of `tests/test_solid.py` and `tests/fire/`, the step's verification gate. Fix, verified by that diff: restore the block from 82452e6.

**F4. SHOULD-FIX. 6.0b's start gate accepts a BLOCKER that has a ruling, whatever its reviewer status.**
- `6_0b_fuel_objects.md` (lines 4–7) and `roadmap.md`'s 6.0b row let 6.0b start when no BLOCKER is left "the owner hasn't ruled on or the fire_solid amendment (O215–O220) hasn't folded".
- `checklists.md` (CS-S6 row) says instead that the delta round sets the statuses. The two gates say different things.
- O215, O217 and O220 rule *contracts*. They don't rule that A-B1, P-S9 or P-B3 are closed. Under the brief's wording, any BLOCKER with a ruling passes even if a delta reader sets it `open` against the folded text.
- "Hasn't folded" can also be read from `amendment.md`'s author claims, which is the reading O25 and O208 exist to prevent.

Failure: a delta reader leaves P-B3 `open`, say because §6's flame-path row can't fail. The 6.0b builder sees O220 exists, counts P-B3 as "ruled on" and starts. Fix, unverified: the brief and the roadmap row require each BLOCKER to be `fixed` or `deferred` by a reviewer, or overruled by the owner in a record, and both say so in one place that the other links to.

**F5. NIT. `fire_solid.md` §3.1 (line 157) says the Known gap is "recorded in `docs/known_gaps.md`".** That file is generated. The record goes under `docs/known_gaps/`, and the index is regenerated by `scripts/records.py index`. 6.0b's "Files you may touch" names the gap records but not `docs/known_gaps.md`, which every new gap changes. A builder who follows the list literally fails `lint_records`. Fix: §3.1 names `docs/known_gaps/`, and the plan adds the generated index.

**F6. NIT. `fire_solid.md` line 3: "the direction for 6.0–6.1 (O208)".** O208 keeps "the direction, not the build spec" for `fire_model.md`. For `fire_solid.md` it rules only the status pass before 6.0b. The line attributes a label to O208 that O208 doesn't give. "Its fold's statuses are set" is also true only of the status pass, not of the amendment's rows, which this round sets. A reader deciding whether 6.0b may start gets a rosier picture than the tree supports.

**Checked, no finding:**
- O215–O220 agree with `fire_solid.md` §2, §1.4, §3.2, §5.4 and §4.4 in each rule's substance, and each record's owner_section names the section that states it.
- `pending` is gone from every `fire_solid.md` section the fold names.
- 6.0b's scope and files permit O215 (`applier.py`, `frames.py`, `sem/bridge.py`, `refusals.py`, `docs/generated/refusals.md`, `gate_rows.py`), O216 (`topology.py`, `applier.py`), O217 and O218 (`coupling.py`) and O219 (`tick_digest.py`, the replay goldens).
- 6.1's item 7 carries FS-S10's rebuild and mass tests within `tests/`, and item 4 carries O220's gate in `core/solid.py`.
- The build order 6.0b → 6.1 → (7, 8) → 9 still runs in that order.
