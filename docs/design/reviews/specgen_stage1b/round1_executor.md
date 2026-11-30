# Stage 1b brief, design review round 1: Executor

Reviewed: `docs/design/research/specgen_spike/stage1b_brief.md` at `e537564` (branch `phase6/specgen-structure-brief`).
Lens: are the brief's claims about existing code, documents and numbers true, and is it consistent with itself?

## Summary

Most numbers are true: the labelled §6 result, R-A3's 4 / 10 / 86 split, the eight theme counts, 156 of 218 noted,
"M2(c) flagged 5 of the 20", r050's line contact, the 487 box faults, R's 66 s a sample, and the D32/D33/D34/O57
readings. Three problems remain. The lead numbers cite a "§6, decided" section that is in no commit, only uncommitted
work in another session's worktree. Two claims that steer the design overstate their evidence: area contact explains
5 of the 15 floating notes M2(c) missed, not all 15, and 13 to 20 of R-A3's 86 "accepted by the world" misses were
`too_small` refusals. And the contract contradicts itself: the structure check runs only on accepted specs, but S1 is
over every M1 pass, which includes `too_small`; B0 is stage 1's A3 yet "all arms" get v1 examples; §8 never reads H2
or H3 apart; the ruled ceiling arm is in neither §6 nor §8. One BLOCKER, ten SHOULD-FIX, eight NITs.

## Findings

### BLOCKER

**E1. `stage1b_brief.md §4` (when the check runs) against `§5` S1 and `arms.yaml::protocol`: the structure check
never sees a fifth of R's M1 passes, and H2 can never feed back on them.** §4 says the check "runs after `place`
accepts a spec". But stage 1's M1, which §5 carries over unchanged, counts a `too_small` refusal as a pass
(`plan.md` §5 composite; `protocol.py::Verdict.m1_pass`), and A3's loop ends at `too_small` without feedback
(`arms.yaml::protocol.a3_conversation` comment, `a3_never_fed_back`). In stage 1's paired set, 23 of R-A3's 116 M1
passes are `too_small` refusals (93 accepted). I counted the last attempt of seeds 0 to 3 on the 30 paired prompts in
`spikes/specgen/runs/R-A3-dev.jsonl`. S-A3 has 3 of 67. Failure scenario: B2 on R. The check skips about 20% of its M1 passes, so S1 either counts them
as passing a check that never ran or is undefined. A floating seat on a thin-legged stool (the kind D34 refuses at
0.1 m) is never fed back, because the loop has stopped, and H2 reads as failing on the thin furniture the notes
complain about. The contract says neither whether the check runs on every M1 pass nor whether `too_small` still ends
the loop in H2 arms.

### SHOULD-FIX

**E2. `§1` and the header, "`results.md`, §6, decided": the cited section is in no commit.** At `e537564`,
`results.md` says "§6 waits on the owner's labels" and has "Where §6 stands", not "§6, decided". Branch
`phase6/specgen-labels` has no commit past `dbdb405`, an ancestor of this branch, so `git show
phase6/specgen-labels:…/results.md` gives the unlabelled text too. The numbers exist only as uncommitted edits in that
session's worktree (`results.md` modified, `scores/dev_labelled.json` untracked) and in
`<durable>/specgen_stage1_score/dev_labelled.json`. In both places H, L, Δ and the 4 / 10 / 86 split match the brief
exactly. The same applies to `scores/posthoc_note_tags.json`. It is committed here, but it is keyed by labelling item
ids whose sheet (`spikes/specgen/labelling/`) isn't in this tree, so no committed file joins it to a sample.
"(`results.md`, Post-hoc 1)" uses HEAD's numbering. In the labels worktree the box analysis is Post-hoc 2, and
Post-hoc 1 is the slack analysis. Failure scenario: this brief merges first and the labels fold moves a count or a section
number; the brief then cites text that doesn't say what it claims, and nothing in the tree can check it.

**E3. `§1`, "M2(c) flagged 5 of them, because it counts contact along an edge or a corner as connected": that
explains a third of the misses.** The counts are true: 20 notes are tagged `floating`, all 20 pass M1, and `joined.json`
shows `c_floating` on 5. The causal claim is not. I re-ran connectivity on the 15 unflagged items' authored
primitives (`<scratchpad>/iso/items.json`) under §4's law: positive-area face contact or overlapping volume, and a
cylinder's side tangent to a box or another cylinder treated as a line. Only 5 of the 15 become disconnected. The
other 10 are connected under area contact too. Some are grounded but detached. In one, two boxes both stand on the
floor and never touch, and the note says the steel is "unattached". Neither M2(c) nor §4's `loose` ("no contact chain
to the floor") can see that. Others have face contact the owner still read as floating. So M2(c′) would catch about 10
of the 20, not 20. (Verification: a 60-line integer re-implementation of the law, run on those items. It is not
`geometry.py`, and how it treats cylinders is my reading.) Failure scenario: B2 drives `loose` to zero, the brief
reports floating fixed, and the owner's next notes still say "detached", because detachment that is grounded was
never a code.

**E4. `§1`, "86 are accepted by the world but labelled partly or no": between 13 and 20 of them were refused.**
From the paired run records and the joined labels, bounded per prompt, between 13 and 20 of R-A3's 86 non-good,
non-degenerate samples ended as `too_small` refusals, not acceptances. The conclusion "more acceptance won't move R"
still holds, since `too_small` already counts as a pass. But "accepted by the world" is false for up to a quarter of
them, and it hides the fact that E1 builds on. (The labels worktree's `results.md` has the same wording, "the world
accepts the object"; it should be fixed at both sites.)

**E5. `§1`, "S's `out_of_range` is the box encoding": the source says the opposite.** `results.md` Post-hoc 1 (HEAD)
says the faults "are consistent with an encoding confusion, and equally with a capability limit that code-only
feedback can't reach; no arm separates the two". The counts the brief quotes (487, all with a box fault) are true. The
heading asserts a cause the source declines to assert. H3 is the test that would separate the two causes, so its
premise can't be stated as already settled. Failure scenario: B3's grammar removes the
faults, S's M1 rises, and the gain is credited to the encoding when the grammar may only have moved a capability limit
into another failure.

**E6. `§6` against `§6`'s own table: B0 cannot be both "stage 1's A3" and on v1 examples.** "All arms keep stage 1's
A3 decoding, examples and retry budget. Its examples are rewritten to v1." Yet the B0 row says "stage 1's A3, rerun",
and §6 says B0 is rerun "so model, engine and prompts match". If B0's examples are v1 (with `parts`), B0 has plan
first, which its row says it doesn't. If they are v0, "all arms … rewritten to v1" is false. B1 and B2 also need a
third form: v1 fields with v0's `min_cm`/`max_cm` boxes (§3, "Arms without H3"). So there are three example sets, not
one. Failure scenario: one v1 example set is built; B0's
examples carry parts lists, H1's Δ is understated, and B0 no longer matches stage 1's A3, losing the drift baseline.

**E7. `§8`'s rule against `§2` and `§6`: no decision reads H2 or H3 apart.** §2 states three separable hypotheses,
"each with its own arm". §3 keeps v0 boxes in B1 and B2 "so H1 and H3 can be read apart". But §8 compares only "the
best arm" with B0, by its lower bound and its paired Δ. B2 against B1 (H2) and B3 against B2 (H3) appear in no rule.
"Best arm" is also undefined across the two models R and S that §8 runs, and the rule doesn't say how the best arm
is chosen from three. Failure scenario: B3 is best on R, its Δ over B0 excludes zero, and rule 2 says "adopt its
mechanisms", meaning all three, although nothing pre-registered shows that H2 or H3 contributed.

**E8. `§9` item 2 (ruled) against `§6` and `§8`: the ceiling arm the owner ruled in exists nowhere in the
contract.** The owner took "a hosted frontier model as a ceiling arm, B2's pack run on it". §6's table has B0 to B3
only. §8's run is "B0 to B3, with the frozen pack, on R and S". The power, labels and stop rule don't mention it.
Failure scenario: the pre-registration,
written from §6 and §8, drops the ruled diagnostic or adds it later with no frozen pack, role or label budget.

**E9. `§3` against `§4`: where `part_ref` runs, and which reference faults have a code.** §3 says references are
"checked before geometry", while §4 lists `part_ref` first among codes of a check that "runs after `place` accepts a
spec". §3 also requires part names to be "unique". The schema grammar can't enforce that (llama.cpp's JSON schema
cannot express uniqueness by field). Yet `part_ref` covers only an unknown name, a part with no primitive, and an
unknown `rests_on` target. A duplicate part name, a `rests_on` naming its own part, and a part whose `material`
differs from its primitives' have no code. §5 says stage 1's metrics carry over unchanged, but a pre-place `part_ref`
refusal is a new M1 failure class that B0 can't produce, and the brief doesn't say whether M1 counts it. Failure
scenario: R writes two parts named `leg`. `rests_on: ["leg"]` resolves to either one, `loose` and `rest_mismatch`
answer depending on which, and the reply's own references are judged by whichever the code finds first.

**E10. `§3`, "A box's far corner beyond 300 cm is caught by the bounds check": not between 300 and 349 cm.** The
scorer's bounds check (`protocol.py::outside_world`) tests the 4 m scene at offset 0.503 m, so a far corner is
refused only above 349.7 cm. `place` checks the object's extent (3 m, `imagination.py::_within_world_rules`), not
its frame. In v0 the grammar alone held every box to 0 to 300 cm (`arms.yaml` schema; `results.md` M8, "the grammar
bounds a box at 300 cm"). Under H3, `at_cm` 250 with `size_cm` 90 converts to `max_cm` 340, passes both checks, and is
accepted, though the instructions say every point lies between 0 and 300. "As a cylinder's radius already is" is
accurate in that cylinders have the same 300 to 349 cm hole. But it means B3 can emit specs B2 cannot. It also changes
what M8's extent acceptance measures in B3, against "stage 1's metrics carry over unchanged". The exactness claim
itself is true: every `*_cm` value is a grammar integer, so `at + size` is exact, and `v / 100` follows as in v0
(`protocol.py::_to_m`).

**E11. `§8` Power: a half-width "derived from stage 1's measured within-prompt correlation" doesn't define a
size.** ρ sets the design effect (`plan.md` §6 Power: 1 + 3ρ for 4 samples a prompt). It turns a target half-width
into a prompt count, but it can't supply the target. The brief gives no source for the target, such as an effect
size from stage 1's measured Δ or the gap to P. ρ is also not measured yet: `results.md` reports none (searched
"correlat" in both trees' `results.md` and `errata.md`, nothing found). Failure scenario: any half-width can be
called "derived from ρ", so the size is chosen, which §7 says it won't be.

### NIT

**E12. `§1` table: there are ten themes, not eight.** `posthoc_note_tags.json` also has `viewer` (7) and
`beyond_prompt` (3). The eight counts listed are exact. "Six of the eight themes" and §9 item 5's "The list is §1's
themes" silently drop two tags the reader used.

**E13. `§1`, "r050's seat meets its legs on one 20 cm line".** It meets each of its two legs on its own 20 cm line,
at y = 0.5 m, z = 0.4 m, for x 0 to 0.2 and x 1.8 to 2.0. That is two lines, and no area, which still makes the
point. "The owner noted 20 floating parts" means 20 notes tagged `floating`, not 20 parts.

**E14. `§4` "What's fed back": stage 1 had no "fixed sentence per code".** `arms.yaml::feedback_template` is one
sentence for every code, wrapped around `agent_text` ("code" or "code (field)").

**E15. `§4`, "This is the only law the codes below depend on".** `buried` depends on containment, `unstable` on the
centre of mass and a hull, and `upside_down` on roles. Contact is the only law that differs from M2(c), which is what
the sentence seems to mean. It also differs in unit: parts, where M2(c) uses primitives (`geometry.py::components`).

**E16. `§7`, "its size set by §8's cost … the whole pool at 4 seeds takes 11 h".** §8 has no cost section. The
arithmetic is true per arm and model: 150 × 4 × 66.0 s = 11.0 h (`results.md` M9, R-A3). An iteration of four arms is
about 44 h on R before the longer v1 replies and structure retries, and S adds more.

**E17. `§7`, "Their stage 1 labels and notes are known".** Labels exist for 38 of the 150 dev prompts
(`joined.json`), not the pool.

**E18. `§4`, "`upside_down` … reports only in arms whose feedback the owner rules on".** The sentence doesn't parse
as a rule. §9 item 4 is the open question, and the table's "yes" in the fed-back column contradicts "only reported"
until it is ruled.

**E19. `§8`, "Stage 1's B0 samples".** Stage 1 had no B0. This means A3. The same gloss is needed in §6's "Its stage 1
samples".

## Claims checked

Rows that only restate a finding (E6 to E10) and trivially true schema readings are left out for the budget.

| # | Claim (brief §) | Verdict | Source |
|---|---|---|---|
| 1 | R-A3 0.167 [0.083, 0.267], S-A3 0.058 [0.008, 0.125] (header) | true, uncommitted | `<durable>/…/dev_labelled.json` `decision`; labels worktree `results.md` §6, decided |
| 2 | Δ 0.108 [0.025, 0.200], rule 3 | true, uncommitted | same |
| 3 | `results.md` has "§6, decided" | false at `e537564` and on `phase6/specgen-labels` | `git show` of both |
| 4 | R-A3 non-good: 4 fail M1, 10 degenerate, 86 labelled partly/no | true | labels worktree `results.md`; 116 − 106, 106 − 20 |
| 5 | the 86 are "accepted by the world" | false for 13 to 20 | `runs/R-A3-dev.jsonl` paired, last attempts; `joined.json` |
| 6 | 156 of 218 labels carry a note | true | `joined.json` (156 non-empty notes of 218) |
| 7 | theme counts 48/34/28/27/20/18/15/8 | true | recount of `scores/posthoc_note_tags.json` |
| 8 | eight themes | false: ten (`viewer` 7, `beyond_prompt` 3) | same |
| 10 | `arms.yaml` says "Every part must touch another part or the floor" | true | `arms.yaml::instructions` |
| 11 | M2(c) flags 0.04 to 0.09 of M1 passes | true (dev; held-out 0.06 to 0.10) | `results.md` M2 |
| 12 | M2(c) flagged 5 of the 20 noted floating | true | `joined.json` `deg` |
| 13 | ... because it counts edge or corner contact | partly: explains 5 of 15 | E3 re-run on `<scratchpad>/iso/items.json` |
| 14 | M2(c) counts edge and corner contact as connected | true | `geometry.py::_overlap` (closed intervals), `touches` |
| 15 | r050's seat meets its legs on a 20 cm line | true (two lines, one per leg) | r050's primitives |
| 16 | 487 S-A3 final `out_of_range` all hold a zero-extent or inverted box | true | `scores/posthoc_boxes.json` (219 + 165 + 103) |
| 17 | "S's `out_of_range` is the box encoding" | stronger than source | `results.md` Post-hoc 1 |
| 18 | cited as "Post-hoc 1" | true at HEAD, Post-hoc 2 on the labels worktree | both `results.md` |
| 19 | labels judged the exact shape, as the page told the owner | true | `<durable>/…/label_page_tools/build3d.py` guide text; `labelling.py` docstring |
| 21 | v0: intent ≤ 300, snake_case name, five materials, 1 to 32 primitives | true | `arms.yaml::schema` |
| 22 | `intent` dropped before `place` | true | `arms.yaml::protocol.drop_before_place`; `protocol.py::convert` |
| 23 | `place` and spec v0 unchanged | true | additions dropped before `place` |
| 24 | `max = at + size` exact before cm to m | true | grammar integers; `protocol.py::_to_m` |
| 26 | far corner beyond 300 cm caught by the bounds check | false for 300 to 349 cm | `protocol.py::outside_world`, `SCENE_EXTENT_M`, `OFFSET_M` |
| 28 | later primitive's material wins in overlap | true | `imagination.py::_voxelize` comment |
| 30 | D33 makes support `place`'s job when Phase 2's support lands, from authored geometry | true | D33 |
| 31 | D32's bodies settle "loose" | true | D33 ("settled together with D32's bodies") |
| 32 | `too_small` never fed back (D34) | true | `arms.yaml::a3_never_fed_back`; D34 |
| 33 | hollows need D34 for this stage | doubtful: labels judge exact shape and `too_small` passes M1, so panel hollows count here | `build3d.py`; `plan.md` §5 |
| 34 | O57 places the generator on the world's side | true | O57 |
| 36 | stage 1 fed back "a fixed sentence per code" | false: one template | `arms.yaml::feedback_template` |
| 38 | retries at most 3, as A3 | true | `arms.yaml::arms.A3` |
| 39 | A3 has four examples | true | `arms.yaml::examples` |
| 40 | 150 dev prompts; held-out 50, texts in tree, unlabelled | true | `prompts_dev.yaml`, `prompts_heldout.yaml`; labelling is dev-only |
| 41 | dev prompts' labels and notes known | false: 38 of 150 prompts | `joined.json` |
| 43 | R 66 s a sample; 11 h for the pool at 4 seeds | true per arm and model | `results.md` M9 |
| 44 | follow-up 4: doors, ladders, booths cross the split | true (it reads "stage 2's held-out split") | `plan.md` §9 item 4 |
| 45 | stage 1 measured within-prompt correlation | not yet: no ρ reported | `results.md`, `errata.md` |

No fix in this report has been verified by running a build. E3's and E4's numbers come from the scripts described
there, which I ran read-only on the files named.
