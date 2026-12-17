# Wire integrity review: `docs/plans/next_steps/5b_code.md` + roadmap edit (bfa78e4)

All reads are of the worktree at bfa78e4 and `origin/main` (c74e5aa). I proposed no fixes, so none are marked verified.

## SHOULD-FIX

**W1. `5b_code.md::Scope` / "Not yours": the refused join on "an invalid binding table" is claimed by two owners.**
Checklist "Step 5b" (the `join` and `leave` item) and `bodies.md` §6.2 have 5b log a refused join for an invalid binding table (`agent_failed(build)`). But `sem_stimuli.md` §11.1 gives "binding validation" to `phase1/agents`, and `sem_5a_half.md` item 1 says "bindings ride `join` records and are `phase1/agents`'". The brief's "Not yours" lists the bound lane's key and its refusal. It does not say whether 5b's `join` carries or validates a binding table.
Failure scenario: the 5b session either builds a binding validator, which duplicates the agent line's `schema.py` work and becomes a second binding contract, or it skips the checklist item while the checklist still holds 5b to it. In the second case, the item's plant and the refused-join golden for that cause have no owner.

**W2. `5b_code.md::Measure and propose a cut` / starting shape: the moved lifecycle records are not placed, which puts "each format's version moves once" at risk.**
`agent_ready` and `agent_failed` move to 5b (O177). `sem_5a_half.md` item 6 says reserving them "is a vocabulary bump (`intent_log.VOCABULARY` counts record kinds)", and `intent_log.py:58` confirms the constant counts record kinds. The starting shape puts `join`/`leave` and vocabulary v1 in part (2), but it never names the lifecycle records. Its "SEM contract's 5b half" sits in part (3).
Failure scenario: the session places the moved O177 items with the SEM half in PR (3). That reserves two record kinds after vocabulary v1 has shipped, so the vocabulary needs a second bump inside the step, which breaks the brief's own rule. Their payload (keyed on `body_key`) also has no stated owner section. `bodies.md` §1's build list omits them.

**W3. `5b_code.md::Files you may touch`: `src/simcore/core/inputs.py` is missing.**
`inputs.py` is where "a world's documents [are] read by their formats … and named by digest for an intent log's header". `bodies.md` §12 has the header's world part gain "the new content" (archetypes, items, needs, `type_index.yaml`) and scene v2. The checklist's §8.4 item needs a need's registry to reach the header digest.
Failure scenario: the new data files load through `data.py` and `loaders.py` but never enter `WorldDocuments` or `Identity`. A log can then name a world whose archetypes differ, and `replay.py`'s `CONTENT_MISMATCH` can't see it. The other way round, the session edits a file outside its allowance with no review signal.

**W4. `5b_code.md::Ids` vs `::Files you may touch`: the record directories are not listed.**
The Ids section expects decisions, Known gaps and a lesson, and the Scope section requires Known gaps for verification and validation misses. Yet `docs/design/decisions/`, `docs/known_gaps/` and `docs/lessons/` (and the generated indexes `scripts/records.py index` writes) are absent from the file list. As written, a validation miss can't be recorded without leaving the brief's allowance.

**W5. Handoff 5b → step 7: per-session withholding and late-join appearance have no caller test on the shipped path.**
Two checklist "Step 5b" items depend on which session the encoder serves: §7 (needs rows and `charge` for the session's own actor only, others' `charge` as −2³¹) and §4 ("a session that connects after a join gets every appearance row"). 5b has no sessions, so it can test only an encoder given an actor. Step 7's checklist item for the `bodies` message covers cadence, a stall and `path_version`. It never says the push loop passes each session's own actor, and it has no plant for sending another session's view.
Failure scenario: step 7 calls the encoder with one view for every session. Every 5b test stays green while each client receives other bodies' needs and extinguisher charge, which is the leak `bodies.md` §7.2 forbids. The brief's "Not yours" hands only the sending to step 7, not this obligation.

**W6. Handoff 5b ↔ budget step: the replay golden's directory.**
`imagination_budget.md` item 5 and its file list re-record `tests/fixtures/replay/v0/`. If 5b merges first, `v0/` becomes the format-refusal fixture (`bodies.md` §12, the brief's Replay bullet) and the live golden is `v1/`. The brief covers the `actions.yaml` version race (O178 Q5) but not this one.
Failure scenario: the budget step, merging second, re-records `v0/` under v1 formats. That either fails (`v0` is now refused by format) or overwrites the committed refusal fixture, which breaks "old fixtures stay committed".

**W7. `5b_code.md::Not yours` + `imagination_budget.md` item 2: per-actor budget values fall between steps.**
The budget brief says per-actor values "arrive when 5b's archetypes exist" and lists them as not its own. 5b lists "the imagination budget (its own step)" as not its own. No checklist section carries them.
Failure scenario: after both steps merge, every actor keeps the single entry. O23's per-actor data (`boundaries.md` §12 item 4) has no step or trigger, which is a silent deferral.

## NIT

**W8. `roadmap.md::5b design` row: #147 is not part of the 5b design.**
`git diff --stat 7ce0a8e^1 7ce0a8e` shows that #147 touched no 5b design file. It carried OD-C20 and lesson 62's amendment, which is O176 R3's part. Listing it among "Done" overstates the design. Name it as O176 R3's lesson edit, or drop it.
The other citations check out: #140 = 0e8a025, #146 = 4209780, #147 = 7ce0a8e (all PR merges on `origin/main`); #146 is an ancestor of #147; O175 and O176 landed via #146.

**W9. `roadmap.md::5b` (phases table): text left stale.**
The row still ends "Its questions move the 6.0b, K1, content store, step 7 and step 8 briefs, which state each answer's effect", but those questions are ruled (O172–O176). It also never mentions O176 (unit vocabulary, item numbers), which the code's first commit depends on.

**W10. `7_protocol.md` §"What depends on the 5b design's question 4": an answered branch is still offered.**
It still offers the "5b waited for `tick`" branch (JSON tables, TP11's typed tables dropped), although O172 R4 settled it. Step 7 is told to "read the answer in the tree", so the risk is low, but the dead branch could be followed by mistake.

**W11. `5b_code.md::Exit test`: checks are missing.**
- No `test -d tests/fixtures/replay/v1`, although the step's closing condition is the CI-recorded golden.
- Nothing checks that `join`/`leave`, the lifecycle record kinds or the held-thing rows exist. A run that dropped the moved O177 items would pass every line.
- `MAXIM_OVERDRIVE_GODOT=1` on `godot_check.py` does nothing (the variable gates pytest, not the script).

**W12. `5b_code.md::Start`: the waiting steps are listed incompletely.**
"6.0b, the content store, K1 and step 7 … wait on you" omits `phase1/agents`. The held-thing rows' delivery (checklist "The agent line's PR", lines 709–710) and the receipts' layer-6 mapping wait on 5b too.

## Checked and consistent
- O175 R2's sending goes to step 7: checklist "Step 7" line 475 and `7_protocol.md` both take it.
- O175 R4 and O174's held-thing delivery are carried by "The agent line's PR", so no receipt ships before its sense.
- The `douse` Known gap sits with 6.1b (`6_1b_torch_pilot.md:38`).
- `body_points` matches checklist "Step 5b" (A3-S4), and `sem_5a_half.md` (b) agrees on what moves.
- K1's, 6.0b's and the content store's expectations (owner sections edited in place, `body_key` on `join`, a protocol and vocabulary bump) match the brief.
- The exit-test greps match real constants today (`PROTOCOL = 0`, `VOCABULARY = 0`, `SCHEME = "sha256/raw-1"`), so each check can fail.
