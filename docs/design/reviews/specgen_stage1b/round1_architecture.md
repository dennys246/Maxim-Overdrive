# Stage 1b brief, round 1: Architecture

Reviewed: `stage1b_brief.md` at e537564, against `plan.md`, `results.md`, `spikes/specgen/`, D31 to D34, D38, O56 to
O58 and `imagination.py`.

## Summary

The world's side stays clean: `place` and spec v0 are untouched, the new fields and the conversion stay in the
generator, and O57 holds. The trouble is in the spike's own contract. Three things that decide the primary outcome or
a hypothesis's reading are missing or contradictory: where `part_ref` sits relative to `place` and M1; B0 frozen
while B1 to B3 are iterated packs, which confounds H1 with tuning; and a structure check that runs only on accepted
specs while S1 counts `too_small` ones, so about a fifth of R's samples never reach H2. The
"provisional, replaced by D33" story is sound for the code but not for the results or for rule 2's "adopt its
mechanisms". The brief has no owner for a support check that the generator might ship, and the floor-only rule
decides some prompts differently from any rule D33 could plausibly adopt. Counts: 3 BLOCKER, 10 SHOULD-FIX, 4 NIT.

## Findings

### BLOCKER

**A1. `stage1b_brief.md` §3 (last bullet) and §4 (opening, `part_ref` row), §5 (primary outcome): `part_ref` has no
place in M1, so the primary outcome is undefined for B1 to B3.**
Defect: §3 says every reference is "checked before geometry" and "refused with its own code". §4 puts `part_ref` first
in a check that "runs after `place` accepts a spec". §5 says stage 1's metrics "carry over unchanged", and stage 1's
M1 classes (`plan.md` §5) know no `part_ref`. A JSON-schema grammar can't enforce cross-references between dynamic
names, so these replies will occur.
Failure scenario: an R reply under B2 names a primitive's part `leg_4` while `parts` lists only `leg_1` to `leg_3`,
and its geometry is a good chair. If `part_ref` runs before `place` and counts as an M1 failure, B1 to B3 carry a
failure class B0 cannot have, and Δ over B0 drops for a bookkeeping reason. If it runs after `place` and is only a
structure finding, the sample passes M1 and can be labelled "yes", so a reply with a dangling reference counts as
good. In both cases §8's rule reads a different number from the one the author meant. Which attempt ends the loop on
a last-attempt `part_ref` is also unstated.
Fix (unverified): state in one place whether `part_ref` is a reply-validity class (refused before `place`, its own M1
class beside parse failure and truncation) or a structure finding, and say how B0 is compared under that choice.

**A2. `stage1b_brief.md` §6 (table, "All arms keep… examples are rewritten to v1") and §7 (iteration protocol), §8
rule 2: H1 is confounded with prompt tuning, and B0's examples contradict themselves.**
Defect: B0 is "stage 1's A3, rerun", so it runs on frozen `arms.yaml`: its instructions are never tuned. B1 to B3 come
from the last of N iterated packs whose instructions, examples and feedback sentences were tuned on the dev pool
(§7). B1 minus B0 therefore measures plan-first plus N rounds of instruction tuning plus new examples. The brief also
says all arms' examples are "rewritten to v1, still four", and B0 can't carry v1 examples: it has no `parts`.
Failure scenario: the tuned instructions fix S's box encoding in words ("write the far corner, not the size") and
lift B1 by 0.15 on the test set. §8 rule 2 says "adopt its mechanisms", and plan-first is adopted (and, by §10, made
the first call of decomposition with assembly) on a gain it didn't cause.
Fix (unverified): either B0 is iterated in the same packs (the tuned instructions without `parts`), or the brief
states that B1 minus B0 measures "the tuned pack with plan first" and rule 2 adopts the pack, not plan-first. Name
which examples B0 uses.

**A3. `stage1b_brief.md` §4 ("It runs after `place` accepts a spec"), §5 (S1), against `plan.md` §5 M1 and
`spikes/specgen/generate.py::loop_ends`: the check's scope and S1's denominator disagree, and H2 never reaches
`too_small` specs.**
Defect: M1 passes include specs refused only as `too_small` (D34, `plan.md` §5). S1 is "the fraction of M1 passes with
no structure finding", so its denominator includes them, but the check runs only after `place` accepts, so it never
judges them. A3's loop also ends at a `too_small` refusal (`loop_ends`'s docstring), so under B2 those samples get no
structure feedback.
Failure scenario: R-A3 ended on `too_small` in 241 of 1,200 dev samples (`results.md`, M1), mostly furniture with thin
parts, which is the stratum where the owner's notes about structure concentrate. Under B2 none of them gets H2, so
H2's effect is diluted by about a fifth for R. S1 counts them either as clean (no finding was computed) or not at
all, depending on how the build reads the brief. The check is judged in metres from authored geometry, so it doesn't
need `place`'s acceptance to run. Gating it on acceptance couples it to the grid outcome that D34 keeps out of the
generator's score.
Fix (unverified): state that the structure check runs on every spec that passes M1's metre checks (accepted, or
refused only as `too_small`), and state what the loop does for a `too_small` spec that has a structure finding
(fed back without the `too_small` code, or ends).

### SHOULD-FIX

**A4. `stage1b_brief.md` §4 ("provisional… replaced by it, and stage 1b's results say which rule judged them") and
§8 rule 2: the provisional support rule has no owner once it is adopted, and the results can't be re-judged under
D33.**
Defect: D33 makes support `place`'s refusal, with "loose" settled together with D32's bodies, and leaves open whether
an imagined object anchors another. The brief's `loose`, `rest_mismatch` and `unstable` are a working support and
stability rule. Area contact, a floor-only anchor and centre of mass inside the hull of the floor contact are
stability judgements that D31 and D32 own. Re-scoring is deterministic, so stage 1b's specs could be re-scored under
D33's rule later. But H2's arms generated their replies in answer to this rule's feedback, so H2's measured effect
belongs to this rule and never transfers. Rule 2's "adopt its mechanisms" would put H2 into the Phase 6 generator,
and the only rule it could ship with is this one: a second definition of support on the generator's side, beside the
one D33 assigns to `place`.
Failure scenario: B2 wins for R. The Phase 6 caller adopts structure feedback and needs findings before D33 exists,
so `structure.py` gets promoted. D33's design then has to match it or break the caller, and its contact law gets
decided by precedent instead of by the D32 research. A second case, specific to the floor-only rule: the dev prompt
"a glass shelf on steel brackets" is a wall-mounted object. Every faithful reply is `loose`, the feedback pushes the
model toward an invented floor stand, and the owner labels the result "partly". H2 then scores lower for a reason
that lies in the rule's scope, not in the feedback.
Fix (unverified): state that H2's result is conditional on this rule. State that adopting it waits on D33's rule, or
is a recorded owner decision naming who owns the generator-side check until then. List the prompts the floor-only
anchor misjudges, or report them apart, as `hard: shape` is.

**A5. `stage1b_brief.md` §4 ("Retries") and §5: which attempt is scored once the loop continues past acceptance is
unstated.**
Defect: stage 1 scores the last attempt, and A3 stops at the first M1 pass. Under H2 a structure finding on an
accepted spec spends a retry, so a later attempt can be refused by `place`.
Failure scenario: attempt 1 is accepted with a `rest_mismatch` finding. Attempts 2 and 3 are refused `out_of_range`,
and the scored last attempt fails M1. B2's M1 and good-spec rates fall below B1's because of feedback that made a
working spec worse, and the brief offers no reading that separates this effect.
Fix (unverified): name the scored attempt (the last, or the last accepted, or the best by a fixed order), and report
the M1 rate lost to retries that ran after an acceptance.

**A6. `stage1b_brief.md` §4 ("Codes, in check order"), §5 S2: whether checking stops at the first finding is not
contract, and S2 depends on it.**
Defect: "the codes and their order are contract", but the brief doesn't say whether one finding stops the later
checks. `place` stops at its first refusal. S2 ("the counts per code") and the fed-back text both change with that
choice.
Failure scenario: a spec with a loose part and an unstable whole reports only `loose` under first-finding, so S2
undercounts `unstable` and the mix reflects the order, not the failures.
Fix (unverified): state "all findings" or "first finding" for both the feedback and S2. They may differ, and the
brief should say so.

**A7. `stage1b_brief.md` §4 (`loose`, Contact) and §5 (M2(c), M2(c′)): the unit of the contact graph (part or
primitive) is not stated, and the structure check can pass a spec the composite calls degenerate.**
Defect: `loose` is per part ("a part has no contact chain to the floor"). M2(c) is per primitive (`geometry.py::components`).
A part made of two primitives can be supported through one of them while the other floats.
Failure scenario: a `rail` part has two boxes. One spans two posts, the other hangs 5 cm clear of everything. The part
has a chain to the floor, so the structure check is clean and S1 counts the spec, but M2(c) flags a floating
component and the composite rejects it. H2's feedback then tells the model the spec is sound while the outcome
metric fails it.
Fix (unverified): state that contact is judged per primitive and that every primitive needs a chain to the floor, or
add a per-part internal-connectivity rule.

**A8. `stage1b_brief.md` §4 (the structure check), §3 (`role`), §7 ("An iteration… role list and feedback sentences,
each hashed"): the measuring instrument can be tuned between iterations.**
Defect: the pack is hashed per iteration, and it includes the role list. `structure.py` with its tolerances, hull
test and role rules is not in the pack and is not frozen. §3 says the role list is "fixed at freeze", and §7 versions
it per pack. `upside_down`'s rule names `leg`, `base`, `seat` and `top` as contract, so it depends on a list that
iteration may change.
Failure scenario: iteration 3 relaxes an `unstable` tolerance that "over-fires on stools"; S1 rises, the final test
reports H2 under a check tuned on the dev pool, and no run record shows it.
Fix (unverified): freeze `structure.py` (with its tolerances) and the role list at pre-registration, hash them in each
run's header, and keep them out of the pack. If they must change, the change is a new pre-registration, not an
iteration.

**A9. `stage1b_brief.md` §3 (schema v1): `material` lives on both the part and the primitive, with no rule for a
mismatch.**
Defect: two sources of truth in one reply. `place` reads only the primitive's material. Nothing says whether a
mismatch is refused, ignored or a finding.
Failure scenario: part `top` says `glass`, its primitive `wood`. The world builds wood, and the records can't say
which the model meant.
Fix (unverified): drop one, or name its check.

**A10. `stage1b_brief.md` §2 (H3), §3 ("so H1 and H3 can be read apart"), §6: the arms are a ladder, so H3 is never
read alone, and its bar is stated as a code count.**
Defect: no arm has H3 without H1 and H2, so B3 minus B2 reads H3 only on top of both. The claim that H1 and H3 "can be
read apart" is not true of this table. H3 is phrased as removing `out_of_range` "by construction". With `max = at +
size`, a far corner past 300 cm becomes `over_budget` (`imagination.py::_within_world_rules`, extent over 3 m) or the
scorer's outside-world class, so the fault can move from one class to another.
Failure scenario: B3 cuts S's `out_of_range` to near zero, M1 barely moves (the faults reappear as `over_budget`),
and H3 is reported as confirmed.
Fix (unverified): read H3 on M1 and the full refusal mix, not on one code, and either add a B0 plus H3 arm or say that
H3 is measured only given H1 and H2.

**A11. `stage1b_brief.md` §10 ("B1's `parts` list, kept as its format"): the promise binds the v1 format to a next
step that it can't serve as written.**
Defect: an assembler that "places each part from its stated relations", with each part's primitives in a local frame,
needs at least each part's frame and where it attaches. `rests_on` gives only names. Either the next design extends
the format, which breaks "kept as its format", or the assembler has nothing to place parts by. The reply also
carries no schema version: the pack hash stands in for one, so a later reader can't tell a v1 parts list from an
extended one.
Failure scenario: decomposition's brief adds `anchor` and `offset_cm` per part, and stage 1b's plan-first evidence no
longer describes the call it was promised to.
Fix (unverified): either state that v1's `parts` list is an input the next brief may extend under a new version, or
put a `schema` version field in the reply now.

**A12. `stage1b_brief.md` §9 (the rulings on items 1 and 2), the opening ("The owner chose structure and support
first"), §10 (owner, 2026-11-29): owner decisions live only inside the design.**
Defect: CLAUDE.md ("One owner per contract") keeps decision tables in `docs/design/reviews/` and the decision logs,
not in a design. No record under `docs/design/decisions/` carries these three rulings (commits bcc06c1 and e537564
touch only the brief). Item 2 also departs from what `plan.md` §2 put on record ("No… hosted model… no prompt leaves
the owner's machines"), and a reader of O58 would expect a record. Its arm is also missing from the arms table
(§6) and the final run (§8), so it is undefined which prompts go to the hosted service (the tuning pool, the sealed
test set, or both) and whether its results may inform tuning.
Failure scenario: the ceiling arm runs on the sealed test set early, breaking §7's "never run until the final test".
Fix (unverified): file the rulings as decision records, and define the ceiling arm in §6 and §8 (which pack, which
prompts, when it runs).

**A13. The brief's premises and its records: it cites a §6 decision that its base tree doesn't hold, and it doesn't
say where stage 1b's code and records live.**
Defect: the brief cites `results.md`, "§6, decided" and label-derived rates (R-A3 0.167, S-A3 0.058). At e537564,
`results.md` says "§6 is not decided", the labels aren't committed, and no local branch I searched
(`phase6/specgen-labels`, `phase6/specgen-results`) has that section. `posthoc_note_tags.json` is keyed by labelling
item ids whose labels aren't in the tree. Separately, the brief needs changes to shared spike code:
`protocol.convert` drops only top-level keys (`arms.yaml::protocol.drop_before_place`), so the primitive-level `part`
and `at_cm`/`size_cm` need new conversion code, and `score.py` needs S1 and M2(c′). The brief doesn't say whether this
is a new directory or an edit of stage 1's modules. `plan.md` §7 says stage 1's records are never regenerated, and
`results.md`'s Reproduce commands depend on those modules.
Failure scenario: stage 1b edits `protocol.convert` in place. A later rerun of stage 1's Reproduce commands at
`HEAD` then converts differently from the commit they cite, and stage 1's evidence becomes reproducible only by
archaeology.
Fix (unverified): make the pre-registration's base carry the labels and the §6 record, and state that stage 1b's code,
packs and runs live in their own directory, leaving stage 1's frozen files, modules and records untouched.

### NIT

**A14. `stage1b_brief.md` §4 ("This is the only law the codes below depend on"):** false as written: `unstable`,
`upside_down` and `buried` depend on a hull law, role rules and `place`'s later-wins overlap rule.

**A15. `stage1b_brief.md` §4 (bullet 1, "reports only in arms whose feedback the owner rules on"):** the sentence
doesn't parse. It is unclear whether `upside_down` is computed in every arm and fed back nowhere until item 4 is
ruled, or computed only in some arms.

**A16. Naming: "schema v1" (the reply) beside "spec v1" (the world's next types, §8 rule 2, §10).** The two will be
confused in the pre-registration and the results. A distinct name ("reply v1") avoids that.

**A17. `stage1b_brief.md` §8 rule (1) and (2), "the best arm":** picking the best of four arms per model, then testing
its Δ, is a selection step the power calculation doesn't account for. This is mostly Executor's territory, but it is
also contract: name the comparison before the run (for example, a fixed arm per model, or a correction).

## Checked and found sound

- **O57 holds.** The reply's new fields, the conversion and the structure check all live in the generator. `place`
  and spec v0 are unchanged, and nothing in `src/` imports the spike. Imagined geometry still enters only through
  `place`.
- **The corner-plus-size conversion belongs in the spike, not the world's types.** It is the encoding between the
  model and the generator. Integer `max = at + size` before the exact `/ 100` keeps stage 1's whole-centimetre,
  no-knife-edge property (`protocol._to_m`).
- **"No `src/` change"** holds for everything I traced. The conversion, the drop of the new fields, the contact law,
  the centre of mass (densities through simcore's public material loader, as stage 1 already imports), and S1 and
  M2(c′) are all spike-side changes. The gaps are in spike code (A13), not in `src/`.
- **The closed `role` list** is read only inside the spike, so it needs no `lint_contracts` row; its owner problem
  is brief against pack (A8).
- **Judging contact from authored metres, never cells,** keeps the resolution rule and matches how D33 says its check
  will be judged. `too_small` stays out of the feedback (D34).
- **Area contact is strictly stronger than M2(c)'s closed-interval touch** (`geometry.py::_overlap`). Keeping M2(c) in
  the composite and reporting M2(c′) beside it keeps the composite comparable with stage 1.
- **The sealed, by-family, pre-hashed test set** keeps tuning and testing apart (apart from A8 and A12). The brief is
  2,351 words, under the plan budget.
