# O186 (g07 joins the evolution panel): review round 1

Commit b481fa6 on `phase6/specgen1c-panel`, read by three independent readers, each on their own export: Executor,
Architecture and Wire integrity. Result: 0 BLOCKER, 1 SHOULD-FIX, 5 NIT. The readers' findings are summarized below
in their own terms; the statuses in the fold table are the author's proposals, for a delta reader to set.

## Executor

Ran the stage 1c suite (663 passed) after checking that the spike modules were imported from the export. Checked each
claim in O186 against the tree. The panel is f16 f29 f30 f44 b35 b39 g07 g19 m23 m41 (4 furniture, 2 barriers, 2
glass, 2 mixed). b34 enters batches k = 7, 10, 13 and 14, and g07 enters none from k = 5 to 14. B5 moves by g07 out
and g05 in. The label claim (k02 and k04 only) holds: g07's B3 on R is labelled `floating`, its A3 on R `structure`,
and the only glass `missing_part` label is on S (g12 B0). The brief stays at 2,496 words. Mutants: the owner list
without g07 and the old `panel.yaml` are each red; the fill loop deleted gives 10 failures elsewhere, but not in the
renamed test.

- **E-1 (SHOULD-FIX), `test_specgen1c_draws.py::test_the_panel_draws_one_prompt_for_each_stratum_the_owners_leave_empty`:**
  the test can't fail on the mechanism it names. At seed 4000, g19 leads the seeded order, so the three-owner draw is
  the same with the fill deleted. Proposed fix (verified by the reader): seed 4001, four prompts, glass is `g13` with
  the fill and absent without it.
- **E-2 (NIT), `stage1c_plan.md` step 5 Files:** the plan grew one word, to 2,496 of 2,500.

## Architecture

The panel rule has one owner, brief §7, which cites O186; the ids live only in `instrument.yaml::panel.owner`;
`panel.yaml` is a record its reader redraws; the test's `PANEL` pin is a deliberate second copy. O186's front matter
matches O185's, `amends: [O185]` is valid (`records_layout.md` §6), and its body is 221 words. Brief 2,496 words before
and after; plan 2,495 to 2,496. No band-aid: two tests pass a three-owner instrument to keep the fill branches under
test.

- **A-1 (NIT), `instrument.yaml::panel.owner` comment:** it paraphrases brief §7's criterion and would go stale if §7
  is reworded.
- **A-2 (NIT), `panel.yaml` header:** "the owner's four" is hand-kept; `read_panel` compares only the data.
- **A-3 (NIT), `instrument.yaml::seeds.panel` comment:** "fixed before the draw was read" is true of the seed, but the
  owner list changed after the draw was read (O186 exists because the fill gave glass only g19); a reader could take
  the panel's makeup to be fixed blind.

## Wire integrity

Ran the suite (663 passed); read `draws.py`, `instrument.py`, `runset.py` and `records.py`. No committed run output
under `spikes/specgen1c`. A pre-O186 run file would be refused loudly on resume: its header holds the instrument's and
`panel.yaml`'s SHA-256, the draw and the spike tree hash, and `_same_header` compares the whole header. `panel.yaml`
needs no version bump: its shape and meaning are unchanged, and the reader refuses a draw that disagrees with the
instrument. `prompt_set` hashes the dev split, which this change doesn't touch.

- **W-1 (NIT, a deferral), `records.py::SampleKey` with the step 5b scorer and panel page:** a key doesn't carry the
  instrument or panel hash, so a reader merging a step's files could merge a pre-O186 file with a post-O186 one on the
  overlapping prompts. Proposed fix (unverified): the scorer and panel page refuse a step's files unless they agree on
  `provenance.instrument_sha256` and `panel.yaml`'s hash. Trigger: step 5b's scorer. Moot today only if no run was
  written before O186.

## Fold (author's proposed statuses)

**A correction:** the commit message and my report to the owner said the fill is still exercised by the three-owner
test. E-1 showed that test passed with the fill deleted, so the claim was false.

| Finding | Fold | Proposed status |
|---|---|---|
| E-1 | the test draws O185's three at seed 4001 with room for four and pins `[f30, b39, g13, m23]`; with the fill loop deleted it is red (the author's mutant, this test alone) | fixed |
| E-2 | "the owner's four, O186, and the seeded rest": the plan is back to 2,495 words (the reader's wording would have added two) | fixed |
| A-1 | the comment cites `brief §7; O185, O186` without restating the criterion | fixed |
| A-2 | the header says "the owner's prompts (its panel.owner)", no count | fixed |
| A-3 | the seed's comment says the owner list was amended after the draw was read (O186) | fixed |
| W-1 | not changed: no stage 1c run file exists on the mini or this machine (searched both for `P-k*`, `T*-k*` and `panel-*` run files, 2026-12-16), so no run predates O186; the guard belongs to the scorer, whose duty `instrument.yaml`'s header already states ("a step's runs are scored on one instrument"); one instrument fixes one panel, since `read_panel` redraws it from the instrument | deferred to step 5b's scorer |

## Delta 1 (the reader's statuses, on e91d198)

The delta reader set every row from its own export: E-1 **fixed** (with the fill loop deleted, the test alone is red:
`['f30', 'b39', 'm23', 'm32']` against `['f30', 'b39', 'g13', 'm23']`); E-2 **fixed** (2,495 words); A-1, A-2 and A-3
**fixed**; W-1 **deferred** to step 5b's scorer and panel page (one instrument hash fixes one panel through
`read_panel`; trigger: building the scorer). The reader did not recheck the run-file search, which lies outside its
export. Two new NITs, folded in the next commit (author's proposed statuses), and no further round needed:

| Finding | What was wrong | Fold | Proposed status |
|---|---|---|---|
| N-1 | the plan's "the owner's four, O186," reads O186 as a list item | "the owner's four (O186)", 2,495 words; O186 amends O185, so the trail holds | fixed |
| N-2 | `draws.py::panel_record` said the panel "is fixed for all of stage 1c", which O186 just changed | "fixed for all of stage 1c's runs" | fixed |
