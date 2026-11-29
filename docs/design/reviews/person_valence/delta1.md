# Person-valence draft: Bio-faithful integration, delta 1

- **Lens:** Bio-faithful integration. This file sits beside `bio_faithful.md` because appending to it would take
  that file over 3,000 words.
- **Reviewed:** the uncommitted fold of `docs/maxim_upstream/person_valence_DRAFT.md` (`git diff 2c644ed`), on
  branch `phase1/slice2-design`.
- **Maxim read:** `b7380ee7`, through `git show` and `git grep` only. Overdrive read:
  `src/simcore/adapters/sem/bridge.py` and `git grep` for the bridge's callers.

## Fold status (each read from the folded text)

| Finding | Status | Where |
|---|---|---|
| BF1 | fixed | §2 item 4 quotes the ΣV row; Q2 is now questions to that row, and asks who may run the probe |
| BF2 | fixed, with one new defect in the added text (D1-1) | §2 item 8; Q5 names G16's scope, the narrated stamp and Recovery as the positions argued against |
| BF3 | fixed | §2 item 7; Q3 asks whether the operant claim and the Pavlovian claim are distinct |
| BF4 | fixed | the "no second store" charge is gone; Q3 asks which path writes §3.4's positive row under each option |
| BF5 | fixed | Q2's closing paragraph (relative validity, Wagner et al. 1968; agency not computed) |
| BF6 | fixed | Q2's pushback bullet on the bystander invariant |
| BF7 | fixed | §4's "could carry … once built", with the four missing pieces listed |
| BF8 | fixed, with one nit (D1-2) | §1 "Scope, as a divergence" |
| BF9 | fixed | the header names the venue, "if it is held", and the fallbacks |
| BF10 | fixed | §2 items 9 and 10; Q4 asks about `trust(source)`; the search terms are listed |
| BF11 | fixed | §2 item 6 now says "is proposed as an input" |
| BF12 | fixed | Q1 names `Entity.name` and its class grain |

I checked every new claim about Maxim in §2 items 1–10 and in Q1–Q5 against `b7380ee7`. Each is true there:
G16's wording ("harness writes to a drive"), the narrated actor path, the Recovery rule, `cause_pid` joining only
the agent's own call, the ΣV row's text, `credit_operant_reward`'s docstring, the PainBus subscriber, the per-track
state, and `trust(source)`. I found no claim the tree contradicts.

On the Q2 pushback: the invariant is quoted correctly, and so is Tanimoto et al. 2004 (cues presented at shock
offset gain value). Scoping the invariant to the oracle rows is a coherent ask.

## New findings

### D1-1 SHOULD-FIX: Q5's sentence about the bridge is wrong on both halves

`person_valence_DRAFT.md::Q5`: "Today an Overdrive NPC acts through its own affordance calls on the SEM bridge,
which also accepts `OrchestratorActorTool`'s `target=`."

- **"Today an NPC acts."** No shipped code drives the bridge. `git grep` for `StructureModulator` and
  `to_maxim_entity` finds callers only in `tests/`. The slice's vendor (`spikes/slice/data/npc.yaml`) is scripted,
  not a Maxim agent. `StructureModulator.execute` submits through a port "its test or host owns", and the
  `TEMPORARY(phase1/agents)` marker in `bridge.py` says the NPC host is still to come.
- **"Accepts `target=`."** The bridge accepts a `target` only when it is absent or names this region. Any other
  target is refused (`bridge.py`, the comment above `_TARGET_RULE`, and `execute`'s `WRONG_TARGET` branch). The
  comment says `OrchestratorActorTool` defaults `target` to the agent's own body, and that default is refused.
  "Accepts" therefore reads backwards: a call that comes in with the tool's default target fails.

*Failure scenario:* Maxim's reviewers take the sentence to mean that Overdrive NPCs run live on the bridge, and that
the narrated actor path works there. They then answer Q5 about a path that refuses that tool's default call, and
about an NPC loop that doesn't exist.

*Fix (verified by reading `bridge.py` lines 107–200 and running `git grep` for the callers):* "Overdrive's SEM
bridge offers per-structure affordances (strike, ignite, extinguish) for an NPC's own tool calls. No Maxim NPC
drives it yet: the host is step phase1/agents, and only tests call it. It refuses `OrchestratorActorTool`'s default
target (the agent's body), and takes `target=` only when it names the structure itself."

### D1-2 NIT: §1's divergence says "infants" and uses Maxim's gap label as if it were ours

- Harlow (1958) studied infant rhesus monkeys, and the text should say so. The citation is stated correctly
  otherwise: the infants preferred the cloth surrogate even when the wire one fed them. Bowlby (1969) is stated
  correctly too: he rejected the view that attachment is secondary to feeding.
- "OPEN … in `bio_faithful_roadmap.md`'s terms" assigns a gap intent, which only Maxim can do. Write "which we read
  as OPEN in Maxim's vocabulary; the label is Maxim's to set".

### D1-3 NIT: §2 item 9 merges two sources

`trust(source)` is learned only for an Oasis-mirror source. For the LLM source, `foreign_advice_layer.md` sets it as
"a frozen constant … never learned from outcomes". Add "for a mirror source" to item 9.

## Verdict

**File after one more fold.** D1-1 is a false public statement about Overdrive's own side, so it has to be fixed
before filing. D1-2 and D1-3 are wording. Nothing in the folded text misstates Maxim's tree.
