# Stage 1c brief, delta 2: restructure (O157, O158)

Lenses: Executor, Architecture, Wire integrity, Bio-faithful integration. Diff: `git diff f443115 fa92680`. I edited nothing. I ran no model, and I did not touch `_durable/`.

## New findings

**NF-1, SHOULD-FIX (wire integrity, records): `O157-…md` and `O158-…md` frontmatter, and the edited `O156-stage-1c-round-1-rulings.md`.**
- The fold appends "Replaced the same day by O157…" to the body of O156 (3). The index header says "rulings are never edited; a new ruling is a new row", and status "comes from supersessions and amendments the rulings state".
- `scripts/records.py` has `RELATIONS = ("supersedes", "amends", "confirms", "corrects")` for exactly this, and O106 uses `amends: [O56]`. O157 declares no relation.
- Result: the generated index shows O156 as plain `live`, not "live; amended by O157".
- O154 is also shown as plain `live`, while its body still states the per-test design: "Each test runs on R with C2 as the reference. It is sized to the effect that matters, with a pre-registered stop. Its judge is validated … before it labels the bulk".
- O158 answers O154's open question ("Left open: whether the shipped game may use a hosted caller") and reaffirms O58, but declares neither relation.
- Failure scenario: a later session reads the index or O154 and runs sized, sealed per-question tests with C2 as the reference, which is what O157 replaced.
- Fix (unverified): revert the O156 body edit. Add `amends: [O154, O156]` to O157 and `amends: [O154]` plus `confirms: [O58]` (or whatever relation O154's open question calls for) to O158. Then regenerate the index.

**NF-2, SHOULD-FIX (executor): the final test's bar is not fully defined. Location: `stage1c_brief.md::§7` "The final test", and O157 (2).**
- **Confidence level.** O106's rule 1 is two bounds "each at the rule's 98.75% over four arms" (0.05/4). The final test has two lanes, and the brief says only "meets stage 1b's rule 1 (O106)". That could be read as 98.75%, as 97.5% (0.05/2), or as 95% per lane, if each lane is its own decision. The level changes the Clopper-Pearson bound that must reach 0.8, and with it the sizing.
- **Sizing.** "The test's plan sizes it for rule 1 before any sample exists" does not say:
  - the alternative precision it is powered against;
  - the power;
  - which lane drives the size. R's precision was 0.58 and the hosted model's 0.89, so the needed number of C1 candidates differs several-fold, and the candidate count is random through C1's rate.
- These values set the prompt count, the label load, and through it whether J0 runs ("only if its label load needs a judge", which has no threshold). Other parts depend on them, so they are contract. Each may read "set in the final test's plan, before unsealing", but the rule for choosing them should be stated.
- **Failure scenario:** the plan picks the level and the alternative after seeing the R&D results, and the bar becomes a choice.

**NF-3, SHOULD-FIX (executor and architecture): "the same pipeline on a hosted model" is undefined. Location: `stage1c_brief.md::§7`, §6, §9.**
- The pipeline is defined as "the digest of the pack, model, arm, decoding and engine configuration". It runs:
  - under grammars (`parts-1`, `r1p`, the round's "one grammar");
  - at temperature 0.7 with samplers off and retry seeds;
  - with a thinking cap set on local output (§6);
  - on `engine-2`.
- Stage 1b's hosted path (`spikes/specgen1b/hosted.py`, O109 and O110) behaves differently:
  - it drops seed, temperature and every sampler;
  - thinking is always on at a fixed effort, and `reasoning_chars` is 0;
  - the API cannot hold numeric bounds or patterns, so schema breaks are read as parse failures on this side.
- The brief never says how the hosted lane maps these. Each mapping changes calls per C1 candidate (the cost bound in rule 1): a hosted schema break is a retry that a local grammar would have prevented.
- **Failure scenario:** two implementers build different hosted lanes, or the hosted lane fails cost for an artefact of the mapping.
- What it needs (unverified): a statement that the hosted lane follows O109 and O110's path. Name what replaces decoding, the grammar, the thinking cap and engine config in its pipeline digest.

**NF-4, SHOULD-FIX (executor): the final set's source and "object types" are undefined. Location: `stage1c_brief.md::§7`, O157 (2).**
- The text is: "drawn by a separate session from object types no R&D batch used, in stage 1b's strata".
- **No term for "object type".** Stage 1b dealt by a `family` field (`stage1b_brief.md` §7). Neither the brief nor O157 says that "object type" means `family`.
- **Unclear source.** The existing pools are:
  - stage 1's 150 dev prompts, which R&D draws from;
  - stage 1b's test set, already run, labelled and seen.

  Neither is held out, so "drawn" presumably means newly written prompts. Who writes them, and whether that happens before R&D starts, is not stated.
- **Ordering.** If the set is written after R&D, its types depend on which families R&D used, and those must be recorded per batch. If before, R&D can't know which types to avoid without unsealing.
- **Failure scenario:** the final set shares families with dev, so the generalisation claim in O157 is false.

**NF-5, SHOULD-FIX (executor): leftovers in `stage1c_j0.md` from the paired design. Location: `stage1c_j0.md::§3`, §4.**
- **Wrong bias check.** §4's second fallback compares "the judge's yes rate minus the owner's … between the test's lanes … Judge error that differs by arm is what moves a paired Δ." The final test has no paired Δ; each lane is read against an absolute bar (precision ≥ 0.8). Uniform judge yes-bias raises both lanes' precision equally. This check cannot see that, and it passes J0's κ margin. The check that matters is the judge-minus-owner yes rate within each lane, against the bar.
- **Wrong population.** §3 validates on "the population the judge will label: R's C1 candidates". The final test also labels the hosted lane's candidates, a different population with yes near 0.9, where κ behaves differently. It also labels a changed local pipeline.
- **Failure scenario:** a lane is declared ready because of judge bias.

**NF-6, SHOULD-FIX (wire integrity, one owner): O157 restates O106 in conflict.**
- O157 (2) reads rule 1 as "calls per good object at most 10" and reports "dollars per good object".
- O106 and the brief count calls "over the C1 candidates", and the brief reports dollars "per C1 candidate". A "good object" reads as owner-yes, a smaller denominator.
- Fix (unverified): change O157's wording to C1 candidates, or cite O106 without paraphrasing it. NF-1 already reopens the record.

**NF-7, SHOULD-FIX (architecture): O158 is cited for a ruling it doesn't contain. Location: `stage1c_brief.md::§10`.**
- §10 says "Ruled (O158): … The latency ceiling is set after the final test." O158's text says nothing about latency.
- O156 (4) left the ceiling until "the hosted-caller question is answered". O158 answers that question, so the open item now has no stated owner or date anywhere in the records.
- Fix: record it in O158 (or a new record), or mark it as the author's proposal.

**NF-8, SHOULD-FIX (executor): the R&D keep rule and its draw are ambiguous. Location: `stage1c_brief.md::§7` "R&D steps".**
- "At most 10 batches per step" against "kept if its batch's yes rate isn't lower". It is unclear which batch counts (the last, the pooled set), and who stops at fewer than 10.
- "The slice drawn with seed `1000 + k`" reuses stage 1b's slice seeds on the same 150-prompt pool. Unless k continues past stage 1b's iterations, batches replay stage 1b's tuning slices. If k restarts per step, every step sees the same prompts. Neither is stated.
- The panel's "never in an R&D batch" needs the draw to exclude the panel's 10 prompts. Stage 1b's procedure doesn't do that.
- Up to 4 steps × 10 × 20 draws from 150 prompts. That would leave few dev families unused, and NF-4's "held-out" types may need them.

**NF-9, SHOULD-FIX (architecture): a failed final test has no next step.**
- O158 (1) says the local system "is refined until it does [work]". O157 and the brief "decide readiness once" on a sealed set.
- Neither says what follows a not-ready local lane. If R&D resumes, does a second final test need a fresh held-out set, and drawn by whom? This is the likely outcome given R's 0.58.
- **Failure scenario:** the same unsealed set is reused after more tuning, and the second verdict is contaminated.

**NF-10, NIT: per-test wording left in the brief.**
- §6: "The cap is set on the dev slice, before the test", and "T1's dev slice". There is no T1 test now, and "slice" is stage 1b's word for a batch.
- §6 "Every verdict reports" and §9 "A sample's key is (step, …)": the final test is not a step. Give it a step value.
- The intro still describes stage 1c as "a sequence of small tests with one question each … (O154)" and does not cite O157.
- §3 says "Hosted models run only in the final test's hosted lane". J0's judge is also hosted; this should say hosted generators.

**NF-11, NIT: J0's owner-decision list is stale.**
- `stage1c_j0.md::§5` still lists "The 60 re-labels" as an owner decision. O157 (3) says they are accepted.

**NF-12, NIT (one owner): the roadmap adds a rule O158 doesn't state.**
- The Phase 6 bullet "Content standards (O158)" adds "designed before any hosted caller or shared content ships". O158 says only that a lawyer reviews the rules before release.
- Either the record states this or the roadmap should not.

**Bio-faithful integration.** I found nothing new. The O57 fence holds:
- the generator stays the world's writer;
- part names stay inside the loop and are stripped at step 2;
- no view item states a world outcome (D36 (3) and O156 (1) are kept);
- nothing reaches `agent_text` or an NPC.

O158 adds no mechanism around IG §6. It cites O58, which routes the opt-in through `third_party`'s opt-in and spending cap, and guests' acceptance still applies under IG §6. I see no Maxim dependency that needs an upstream search.

## What I checked

- The full diff: the brief, J0, the O156 edit, the new O157 and O158, both generated indexes, and the two roadmap edits (the row at line 93 and Phase 6).
- Whether the records and docs agree with each other. They agree on:
  - R&D in local-only batches of about 20 prompts;
  - the owner's judgement as the keep rule;
  - the T4 trigger reading the owner's labels;
  - J0 running only before the final test;
  - the open items moving to stage 1c's build.

  The conflicts are NF-6, NF-7 and NF-12.
- The cited records against their sources:
  - **O106:** its levels and denominators (NF-2, NF-6).
  - **O154:** its body still states the per-test design and C2's role (NF-1).
  - **O156:** (3) is replaced, and (4)'s latency item is now orphaned (NF-7).
  - **O58:** consistent.
  - **IG §6:** consent and `third_party`, and §8's spend and cache gap. O158's call for caching conflicts with neither.
  - **`ip_and_licensing.md` §3:** "A lawyer reviews the pipeline before commercial release" supports O158's "as the IP gate already requires".
- How records state relations, from `scripts/records.py` RELATIONS and the frontmatter and index status of O56, O106 and O6.
- C2's actual hosted behaviour, from `spikes/specgen1b/hosted.py`'s docstring and `_SAMPLING`, and O109 and O110 (NF-3).
- Stage 1b's prompt pools, families and seeds, from `stage1b_brief.md` §7, `plan.md` §4 and `instrument.yaml` (`slice: 1000`, `slice_prompts: 20`, `P_q` and `C_max`) (NF-4, NF-8).
- Leftover terms in both briefs: test, adopt, sized, C2, panel, seed, label, verdict, sealed, arm, and the record key.
- Word counts: the brief dropped from 2,474 to 2,458, and J0 grew from 713 to 736. Both files are new on this branch and both are under 2,500.
- I did not run any lint or records check: the worktree has no `.venv`, and I installed nothing.
