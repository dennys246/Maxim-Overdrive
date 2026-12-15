# Planning 3, round 1: Executor

Tree `65502c6811b37c3f0844f3c8daa49abcef87c280` (staged, on `origin/main` `91120b1`), 2026-12-12.

**What I checked.** Every PR and merge commit the roadmap and README cite (`gh pr view` on #110–#135 and
`git log -1` on each sha): all real, states and merge commits as written. CI's job count on #132 (`gh pr checks
132`): six jobs (four `prepush`, `golden`, `windows-shaders`), so correction 5 holds. Each cited decision id exists
under `docs/design/decisions/` (O113–O119, O123, O125, O137, O139, O150–O169; O127–O136 unused, as question 9
says). Every section each brief cites exists (`fire_solid.md` §0–§8, `kinematics.md` §1–§11, `torch_pilot.md`
§2–§12, `sem_stimuli.md` §4.5, §5, §6.2, §7.1, §11.1). Each exit test's preconditions against today's tree
(greps, file existence, `-k` selectors via `grep def test_`). `scripts/lint_standards.py --base origin/main` on
the staged tree: PASS, 0 findings (run with another worktree's interpreter, `PYTHONPATH=src`, read-only). Word
counts: every brief under 1,000 words, the README 2,323. I did not run the test suite.

## BLOCKER

**E-B1. `6_1b_torch_pilot.md::Files you may touch`.** The file list can't hold the brief's own scope. Scope item 3
closes the `ignite` red gates by deletion and item 4 removes the band-aids. `torch_pilot.md` §10 assigns to 6.1b
(its non-† rows) the retirement of `sources` and `source_exposure` (digest members 2 and 3) with `ignite`'s and
`douse`'s writer rows: `sim_core.md` §1, §3, §6, §9 and `boundaries.md` §5's writer table. It also assigns
`content/items/torch.yaml`'s next version with a load check and gate row, and "removal in `core/simulation.py`".
The brief lists none of `src/simcore/core/simulation.py`, `world.py`, `deposit.py`, `exposure.py`, `physics.py`,
`content/items/`, `sim_core.md` or `boundaries.md`. **Failure:** a fresh session follows `rules.md` ("touch only the
files your brief lists") and can't retire `ignite`'s source path. It either stops at the first edit or leaves
`sources` alive behind deleted gates, which is exactly the half-done state its "one job" rules out. **Fix:** add
those files and the `torch_pilot.md` §10 sections marked 6.1b's to the list, or cite "every non-† row of
`torch_pilot.md` §10" as in scope. Unverified.

## SHOULD-FIX

**E-S1. `planning_sweep.md::Exit test`, third grep.** `` ! grep -nE '`place`' docs/design/*.md … | grep -vE '6b|history' ``
matches lines that are correct and must stay. `fire_model.md:237` names `place` as a future NPC fire act ("`light`,
`apply`, `carry`, `drop` and `place` come with item entities"). It is not `imagination.place`. `boundaries.md:24`
and `:150` are the v1-to-v2 change log, which is history. Neither contains "6b" or "history". **Failure:** the exit
test stays red until the session rewrites a correct vocabulary line or pads history lines with the word "history"
to dodge the filter. Scope item 1 says history "may stay if it says so", but the filter only knows two literal
words. Ran: the grep on today's tree gives 28 lines, these three among them. **Fix:** restrict the pattern to the
function's names (`imagination\.place`, `` `place\( ``, `` `place`'s ``, "`place` accepts|refuses|stacks") or list
the allowed lines by file:line in the brief. Unverified.

**E-S2. `planning_sweep.md::Exit test` vs scope item 1.** Scope item 1 names `docs/roadmap.md`'s Phase 6 IP-gate
line, `docs/plans/long_term_features.md` and `checklists.md`'s later sections. The greps don't read the roadmap or
`long_term_features.md`, and they read `checklists.md` only for `imagination.place|` `` `place( ``. Today's stale
hits they miss: `roadmap.md:485` ("An IP gate in front of `simcore.core.imagination.place`"),
`long_term_features.md:106`, `checklists.md:931`, `:1112`. **Failure:** the step can exit green with named
targets untouched. **Fix:** add those files to the greps. Verified (ran the greps with and without them).

**E-S3. `k2_poses.md::Exit test`, the word loop; also `planning_sweep.md`.** `$(git show origin/main:"$f"
2>/dev/null | wc -w || echo 6000)` never takes the `|| echo` branch. The pipeline's status is `wc`'s, so a file
that is new on the branch reads as 0 words. Scope item 1 allows a new K2 composition note under `docs/design/`, and
that note fails "grew" on every run. Ran: `f=docs/design/new_k2.md; echo "[$(git show origin/main:"$f" 2>/dev/null
| wc -w || echo 6000)]"` prints `[       0]`. **Failure:** the session takes the brief's allowed path and its exit
test can't pass. **Fix:** test `git cat-file -e origin/main:"$f"` first and skip new files, or hold new files to
`-le 6000`. The sweep brief has the same dead `|| echo 999999`. It is harmless there only because the sweep adds no
design file. Verified (the command above).

**E-S4. `6_1b_torch_pilot.md::Exit test`, third line.** `` ! grep -rn 'xfail' tests/test_act_validation.py | grep -qi 'ignite' ``
can't fail. The three `@pytest.mark.xfail(` lines (320, 369, 853) never contain "ignite", because each reason sits
on the following lines. The line also skips `tests/test_cross_tier.py`, which holds
`test_a_fire_that_has_burned_its_fuel_stops_heating`, and the other gates §9.4 lists. **Failure:** a session that
leaves an `ignite` red gate in place passes this line. **Fix:** grep the gate names §9.4 lists, by name, across
`tests/`, as line 2 does for one of them. Verified (ran the grep on today's tree: it exits 1, so `!` passes).

**E-S5. `9_save_v0.md::Scope` item 1 vs `6_1b_torch_pilot.md` (and `torch_pilot.md` §10).** Step 9 serializes
"cells, sources, `source_exposure`, the region table…". 6.1b, which merges before step 8 and so before step 9,
retires `sources` and `source_exposure` and their digest members (`torch_pilot.md` §10, the `sim_core.md` row).
**Failure:** the step-9 session is told to save state that no longer exists. Worse, the brief reads as if those
members must still exist, which pushes the session to argue scope instead of building. **Fix:** say "the
checkpoint's members at your base (`checkpoint.py`)" and drop the list, or name the post-6.1b members (the pilot
records are already item 4). Unverified.

**E-S6. `sem_5a_half.md::Files you may touch` vs its scope.** Item 4 (BF4) says to state `receipt_version` at
`sem_stimuli.md` §6.2, and the exit test greps for it in that document, but the list allows only §5, §7.1 and
§11.1. Item 9 (BD3) names `npcs_and_sem.md` §7.1 as one possible owner, and the exit test greps that file, but it
isn't listed. Items 2 and 6 change the log reader (a v1 header, two new record kinds refused in v0).
`intent_log.py::Header` and `read_log` are gate-registry rows (`scripts/gate_rows.py:288–292`), yet neither
`gate_rows.py` nor `lint_gates.py` is listed. **Failure:** the session meets `lint_gates` red on a new reader path,
or meets BF4's owner section, and can't touch the file that fixes it. **Fix:** add `sem_stimuli.md` §4.5 and §6.2,
`npcs_and_sem.md` §7.1, `scripts/gate_rows.py` and `scripts/lint_gates.py`. Verified (the section, file and gate
rows exist; grep).

**E-S7. `imagination_budget.md::Exit test` vs scope item 3 and "one job".** The job is one budget that "stage 1,
stage 2, the header and the spec generator's validator all read". Scope item 3 says `DEFAULT_BUDGET` leaves `src/`
or keeps "no `src/` reader". The exit test greps only `applier.py` and `simulation.py`. Today
`imagination.py:274` reads it as `validate`'s default (`budget: Budget = DEFAULT_BUDGET`), which is the validator's
path. **Failure:** the validator keeps judging against the code constant while the exit test passes. **Fix:** grep
`src/` for any `DEFAULT_BUDGET` reader outside its definition, e.g. `! grep -rn 'DEFAULT_BUDGET' src/ | grep -v
'^src/simcore/core/imagination.py:[0-9]*:DEFAULT_BUDGET ='`. The spikes grep also hits
`spikes/specgen1c/tests/` (two files), so name them in scope item 4 rather than leave them to "the import only".
Verified (grep on today's tree).

**E-S8. Every brief's `Ids` section vs `rules.md` "Records" and README correction 2.** The README says "Until it is
ruled, `rules.md` governs". Each brief's first instruction, though, is "take the next free id at writing time",
with `rules.md` as the fallback "if the owner keeps reservations". `rules.md` says the opposite: with no reserved
id, ask the owner, and without an answer write no record id. **Failure:** chemistry v1 must record D2's ruling.
A fresh session reads its brief, mints a decision id without asking, and breaks the rule the README says governs.
Two sessions running side by side (6.0b, the store, K1) can mint the same id. **Fix:** until question 9 is ruled,
invert each `Ids` line ("ask the owner, per `rules.md`; if question 9 is ruled as recommended, mint at writing
time"). The same applies to "six CI jobs" vs `rules.md`'s "five": state that the brief overrides it, or amend
`rules.md` in this PR as question 9 recommends. Unverified.

**E-S9. `docs/roadmap.md::5b row` and `README.md::Questions 2, 4`.** Both cite `reviews/bodies/README.md` ("its
round 1 found 14 BLOCKERs and put four questions"). That file is on no ref: `phase1/bodies-design` is a local
branch at `91120b1` with no commits and no PR, and the file exists only uncommitted in that session's worktree.
**Failure:** once this PR merges, `main`'s roadmap states a count and cites a path that no reader of `main` (or of
any pushed branch) can check, and if that session's work changes or is lost the claim goes stale silently. **Fix:**
mark it as "on `phase1/bodies-design`, uncommitted at 2026-12-12", or drop the count and keep the question numbers,
which the step 7 and 8 briefs need. Verified (`git branch -a`, `git worktree list`, `gh pr list --search bodies`,
`git show origin/main:docs/design/reviews/bodies/README.md`).

**E-S10. `6_1_solid.md::Files you may touch`.** Scope item 4: "the loader refusing m''_ext ≥ m''_flash". That
refusal sits in the fuel data's gates (`adapters/loaders.py`, `core/fuel_catalogue.py` or `core/chemistry.py`,
all gate-registry rows), with a code in `refusals.py` and `docs/generated/refusals.md`. None of these is listed,
nor are `scripts/gate_rows.py`, `scripts/lint_gates.py` or `data/materials/`. **Failure:** the session builds the
refusal and fails `lint_gates`, or can't add the code. **Fix:** add them. Unverified.

**E-S11. `7_protocol.md::Files you may touch`.** Scope item 2 reads session and guest caps "from `data/server/`"
(new; `ls data/server` finds nothing). Only `src/simcore/adapters/loaders.py` and `host/server.py` may read input
(`scripts/lint_inputs.py::INPUT_GATES`), and the YAML gate is `loaders.py`, which isn't listed. Neither is
`scripts/lint_inputs.py`. **Failure:** the session can't add the caps' file gate where `lint_inputs` allows it.
**Fix:** add `src/simcore/adapters/loaders.py` (and `src/maxim_overdrive/data.py`, already covered by
`src/maxim_overdrive/`). Verified (`INPUT_GATES`, `ls data/server`).

## NIT

**E-N1. `7_protocol.md::Exit test`, line 1.** `grep -rqn 'intent_result' src/simcore/protocol/` already passes
today (`messages.py`), so it proves nothing. Fix: grep the reply builder (`replies.py`) or a registry row. Verified.

**E-N2. `content_store.md::Exit test`, line 2.** `t.SCHEME != "sha256/raw-1"` passes before the store's work if
6.0b merges first and bumps the scheme (fire_solid §5.4 adds fuel members), and question 6 recommends they run
side by side. Fix: compare with `origin/main`'s `SCHEME` at the branch's merge base. Unverified.

**E-N3. `chemistry_v1.md` and `sem_5a_half.md::Exit test`, the `-k` lines.** Both select existing tests today:
`yields` matches `test_yields_that_miss_one_…` in `tests/test_fuel_catalogue.py`, and `lane` and `sem_slot` match
`test_the_network_lane_contract_…` and `test_the_sem_slots_are_reported_never_refused`. `-k` also matches module
names. So the lines pass before the work, and "at least one test per item" is a manual claim. Fix: name the new
tests' files or node ids. Verified (`grep def test_`).

**E-N4. `6_0b_fuel_objects.md::Exit test`, line 3.** `grep -B12 'def test_an_object_partly_outside…' | grep -q
xfail` also passes if the test is deleted. Fix: also assert that the test exists. Verified (reading the grep).

**E-N5. `6_0b_fuel_objects.md::Scope` item 3.** It judges spec v1 against "the budget step's" budget, but 6.0b's
trigger (README, the order table) is only 5b's code, and the budget step is ordered before step 7, not before
6.0b. Fix: add "and the budget step" to 6.0b's trigger, or say what 6.0b reads if it lands first. Unverified.

**E-N6. `chemistry_v1.md::Files you may touch`.** "the decision log D2's ruling goes in" names no log. There is no
`decisions/fire_solid/`, and D2 comes from fire_data's review. Fix: name it (`docs/design/decisions/fire_model/`?).
Unverified.

**E-N7. `k1_shift.md::Files you may touch`.** `kinematics.md` §10 has "§7.2: the adapter refuses undeclared kinds"
and "modulator refuses undeclared kinds", but `src/simcore/adapters/sem/` isn't listed. Nor are the Godot wire
fixtures (`client/tests/fixtures/wire/`, `scripts/wire_fixtures.py`) in case the frame's `pose_um` is carried on
the snapshot. Unverified.

**E-N8. `README.md::What was reconciled`, "Merged since".** #131 (OD-C18, merged) is missing from the list of
merged inputs. It is harmless if it was judged irrelevant to Phase 1; say so. Verified (`gh pr view 131`).

## Counts

BLOCKER 1, SHOULD-FIX 11, NIT 8.
