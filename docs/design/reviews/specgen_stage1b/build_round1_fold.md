# Stage 1b build, round 1 fold: the author's account

The six reports in this directory (`build_round1_*.md`) read 04837f2. This is the author's account of how each finding
was folded. **Every status is the author's proposal** (O25); the delta round's readers read the tree and set them.
Owner rulings during the fold: O102 (A3's two open readings), and the plan's two lines and the brief's three-sentence
swap (A5, WB4, A8; owner, 2026-11-30).

## How fixes were checked

Every code fold has a test, and every new guard was proven by deletion: 51 single mutations (50 here at first; build delta 1, XD8) of the fold's
mechanisms, each run against the suite (counts in the fold commit). The labelling page's resume was driven in headless
Chrome (stage 1's labels refused, a good file loaded, a bad row refusing the whole file) before and after its lines
were rewrapped. The fuzz test's reach was measured on 4,000 examples.

## BLOCKER

| Id | Fold | Proposed |
|---|---|---|
| A1 | `freeze.FROZEN` names plan §7's instrument; `UNFROZEN` the host side, page and tools; any other root file is refused until placed. A test edits every unfrozen file after a freeze and the check still passes | fixed |
| DB1, WB1, X4 | `runset.load`: one split and iteration per scoring, the A3 rerun of its matching split, one pack per (model, arm); `Outcome.run` carries the run; a draw or `--decide` refuses a run set of another context | fixed |
| DB2, X5 | `provenance.drift`: a header's `src_tree`, lock, data and stage 1's tree must match the tree scored on, else refused; `--rescore-on-this-tree` scores anyway and the output names each moved file | fixed |
| TB1 | `reply.read` takes Python's digit-limit `ValueError` as a parse failure; step 2 refuses any value beyond §2.1's domain (100 m) as `out_of_range`, cause `domain`, before anything converts it | fixed |
| X1 | C0 and C1 weight each labelled candidate by its inverse inclusion (four of a cell's candidates at an iteration; 4 for the 25% sample); `scorer.estimable` reports None, with why, where a draw can't support a composite | fixed |
| X2 | `stats.bounds` is public and tested against `np.percentile` at 0.625 and 99.375 | fixed |
| X3 | A test with overlapping primitives whose parts differ from their indices pins `part` and `other_part` | fixed |

## SHOULD-FIX

| Id | Fold | Proposed |
|---|---|---|
| A2 | `read_pack` holds every pack: each arm says "may touch", "never overlap" and not "touch or overlap"; each example's r1 and r1_h3 forms convert to its r0 spec; the function list fills `$functions` from the instrument | fixed |
| A3 | The three readings are in `instrument.yaml`'s `subcell_solids.readings`, so every header carries them; the owner ruled the two open ones (O102); the `src/` cross-check stays a checklist item for S1 | fixed |
| A4 | The test key's header records the cut (`labels.read_key` refuses any but S's, at the test set); `--decide` reads it; `--decide-skip` is gone | fixed |
| A5 | Plan §4 states the slice's 120 possible prompts (owner); the count is 127, corrected in build delta 1 (AD2) | fixed |
| DB3 | Each cell's draw and each test sample's coin has its own generator, from its seed and its name; tests show a missing cell changes no other | fixed |
| DB4 | The two-hash-seed test scores both models, several fault codes and both candidate kinds, and compares a drawn set's files under two seeds | fixed |
| WB2 | As X1 | fixed |
| WB3, X6 | The page's load handler is replaced whole: the first line must be this set's header, and any row `read_labels` would refuse refuses the file | fixed |
| WB4 | The brief's §4 and §7 say what O101 says (owner) | fixed |
| WB5 | `read_test_prompts` refuses a test id stage 1's pools hold | fixed |
| TB2 | `test_specgen1b_fuzz.py`: near-valid replies through every B arm, grammar on and off; reach measured (fold commit) | fixed |
| TB3 | `records.read_run` types every header, key, prompt and attempt field it or the scorer reads | fixed |
| TB4 | `labels.read_key` types every key field (finite weight of at least 1); a label id must be text | fixed |
| TB5 | `probe_grammar.check_reply` reports a digit-limit or nesting failure as a violation; the probe counts truncated replies apart | fixed |
| BB1 | `arms.B_ARMS` is every arm without the hosted flag; `read_instrument` refuses a rule arm outside it, naming O58; the test draw picks C2 by the flag | fixed |
| X7 | Reach of exactly 300 cm passes, for a box and both cylinder edges | fixed |
| X8 | A context overflow ends the loop as a truncated reply | fixed |
| X9 | In-process CLI tests for an iteration's draw and labels and the final test's draw, cut and decision | fixed |
| X10 | `--decide` without `--labels` is a usage error | fixed |

## NIT

| Id | Fold | Proposed |
|---|---|---|
| A6 | `prompts.POSSIBLE` is stage 1's; the sentences' numbers are tested against their owners (with WB6). `check._world` keeps its three lines of stage 1's step 4, which `protocol.classify` can't be called for on a converted spec | fixed, one part rejected with reason |
| A7 | Kept: stage 1's directory is appended, never prepended, so an installed module always wins | rejected (reason above) |
| A8 | As WB4 | fixed |
| DB5 | The header's schema digest must be its pack's | fixed |
| DB6 | `stats.rng_for` takes the instrument's bootstrap seed; a test pins it to stage 1's formula | fixed |
| DB7 | `scorer.check` makes every path absolute and parses `--out=` | fixed |
| WB6 | A test ties "300 cm", "500 kg" and "32 primitives" to the instrument and `imagination.Budget` | fixed |
| WB7 | The pack's citation names the real test | fixed |
| WB8 | The README states it; brief §4's loop end implies it | fixed |
| WB9, X12 | S2 counts steps 2 to 5 at the scored attempt, the A3 rerun included | fixed |
| WB10 | The A3 rerun's header records stage 1's retries | fixed |
| TB6 | Items: `kind`, an int `version`, a `test` or `kNN` label set, and the page's primitives are checked; `main` refuses without a traceback | fixed |
| TB7 | A test id must be text, `expect` a list of names | fixed |
| TB8 | A second `prompts_test` line is refused | fixed |
| TB9 | A boolean radius isn't whole centimetres | fixed |
| BB2 | `feedback.sentence` raises for a never-fed code | fixed |
| BB3 | The docstring, the YAML header and the README state step 4's engine-written exception; a property test drives step 4 and `plan_form` with markers | fixed |
| BB4 | A malformed plan is `plan_form`, this loop's own code | fixed |
| X11 | Boundary mutants unreachable from whole-centimetre replies, or equivalent; recorded, not chased | rejected (no reachable defect) |
| X13 | As DB5: the pack is now read | fixed |
| X14 | The page and the scorer refuse with a `refused:` line; `check` reports a failing child | fixed |
| X15 | The README says which entry points check the freeze | fixed |
| X16 | Tests for a key's `drawn_as` and duplicate id, a manifest's repeated line, and the per-cell seed moving with k; LP1 (the page's "exactly once") is equivalent while each pattern occurs once in stage 1's page | fixed, LP1 rejected (equivalent) |
| X17 | `_reach_cm` already reads a cylinder's top; the reader's mutant hit another line | rejected (already covered) |

## Fold 2's rows

The Architecture and Wire readers set every DA, A, DW and W row of `fold2.md` (their tables). W14, deferred by the Wire
reader until the probe ran: the probe has since run on the mini (README, `evidence/`); the delta round sets its status.
