# A legible refusal, "I heard you; I won't": questions to #1743's decision and the plans nearest it (DRAFT)

**Overdrive id:** OD-C23 (`docs/roadmap.md`, Phase 3, tier C). **Venue:** one issue for Maxim's owner: a question to
#1743's decision on declined turns, a scope question to C5, floor-holding (`overdrive_refactor_candidates.md` tier C;
Overdrive's OD-H5), and the evidence for #1796's open decision. **Maxim tree read:** `origin/main` `2f6aeb16`
(2026-12-19), pymaxim 1.3.6. **Source:** slice 2's verdict ("Make a refusal legible") and its sessions 1, 6 and 7.
Slice 2 is Overdrive's second playable prototype, with a scripted (not Maxim) AI, played by its designer. **Not
filed;** the owner posts it, or gives the go.

## 1. The gap

A player who asks an agent for something and sees nothing happen can't tell four cases apart: **not heard**, **heard
but not understood**, **understood and declined** (its values outscored the ask) and **unable** (its means are gone).
A game needs the agent to make the third legible, "I heard you; I won't", and to say which case it is.

**Searched (B22) at `2f6aeb16`:** `docs/plans/` (active, `deferred/`, `archive/`), `DECISIONS.md`, `src/` and its
prompts and components for refuse/refusal of a request, decline, declined, won't, say no, turn down,
acknowledg(e/ment), backchannel, account, comply/compliance, obey/disobey, explain its choice, why it chose; Maxim's
issues (with `gh`) for refuse, refusal and decline. Found:

- **Declining is already decided, and on the default loops it can't be told from a failure.** #1743's owner decision
  (2026-11-24, `runtime/loop_intake.py::accept_llm_proposal`, `declined_is_failure`) applies under planning liveness,
  which is opt-in (bugs ledger D13; `planning_liveness=False` by default in `runtime/agent_loop.py` and
  `runtime/bootstrap.py`, and off for the AUT and the CLI): with it on, an answer with no action is "a turn deliberately
  declined, dropped with no retry" on the deliberation path, and on §2's path a planning failure retried with a
  correction ("Your last answer called no tool. Every answer must call exactly one of your tools",
  `agents/prompt_builder.py::PLANNING_CORRECTIONS`). With it off, the default, "both callers drop the answer alike": a
  turn with no action is dropped with no retry and, on a fresh input's turn, records the `_deliberation_noop` marker
  (`_record_declined_turn`), the same marker an error or a stale drop records, with a reason string for the sim bridge.
  So today a decline exists, but it has no type of its own, no reason drawn from the decision and no addressee; it can't
  be told from a failure, and nothing voices it to the one who asked.
#1796 shows the narrator reading the marker as `{"success": true}`; how it should render ("(declined to act)" is one
option) is an open owner decision.
- **The why exists, as telemetry.** `deferred/decision_provenance.md` (stages 1 and 2 shipped) puts
  `score_components`, `runner_up_score` and `learned_margin` on every `sim_recommend_action`. It never reaches the
  agent's voice. Its revive trigger: "a 1.4 rung names the gap it fills".
- **C5's "account"** is the account given before a yield when an answer is slow, and C5 is content-free:
  "floor-holding acts are never stored or credited". A refusal's account carries the reason, so it is not C5's account
  as agreed.
- **`inbound_comms_1481_approach.md`'s acknowledgement** marks a message consumed inside the loop; the speaker never
  sees it.

## 2. Evidence

**A correction first.** Slice 2's verdict first read session 1's "maybe only one use?" as the designer taking the
AI's keeping its water for a bug (amended 2026-12-19). Session 1's forensics show otherwise: all 8 of the player's
lines went to the stall's vendor (another scripted character), the AI never heard the player, and the "one use" was
the vendor's single extinguisher charge (Overdrive `docs/design/reviews/slice2_build/session1.md`,
`session1_forensics.md`). Session 1 is evidence of the first case: **not heard looked the same as declined**, and the
player guessed a rule that wasn't there. The world then showed the player who heard each line.

**Session 6** (`session5.md`, its session 6). The AI heard all 8 lines said to it and acted once, on its own. None held
a fire word, a spray word or a target. Spraying the burning stall scored 0.1 against the 0.2 threshold, and a request
adds 0.3, so any line naming the fire would have tipped it. The record: "The decision was available and invisible …
a refusal can't be told from a misunderstanding." Across sessions 2 to 6 the AI answered 46 lines; it sprayed once in
seven sessions.

**Session 7** (`session7.md`). Told its tank is full, the AI named it in 13 of 20 lines when asked what it was doing,
which makes its choice not to spray easier to read; the slice can't separate that from the other changes. Neither
voice is told why it acted, which stays a carried finding.

**Limits.** One designer, a scripted AI; nothing here measures whether a legible refusal changes play.

**From Maxim** (its own venv, every endpoint at `127.0.0.1:9`, no model call): the probe and its output are in
[slice2_asks_probe.md](slice2_asks_probe.md); `tests/unit/test_loop_intake_characterization.py` passes.

## 3. Questions

1. **To #1743's decision.** Should a deliberately declined turn become a typed outcome that carries its reason and
   the request it answers, so the agent can voice it to the one who asked, distinct from a turn that produced no
   answer, an error or a stale drop, which share one marker today? Under planning liveness, should §2's path,
   where a no-action answer is corrected, allow it too?
2. **Where does the reason come from?** `decision_provenance.md`'s `score_components` already say why the substrate
   ranked one act over another. Should a stage of that plan carry the reason to the agent's own voice? Overdrive's
   owner ruled on 2026-11-26 that game evidence may earn rungs through Maxim's process, but that ruling is not in
   Maxim's `DECISIONS.md`, so this evidence can't fire the plan's trigger until it is.
3. **Scope, to C5.** Conversation analysis treats declining a request as a dispreferred response: typically delayed,
   mitigated and given with an account (Davidson 1984, on invitations, offers, requests and proposals; Overdrive's
   reading, unreviewed). Is that in the turn-taking plan's scope beside its content-free account, or a plan of its
   own?
4. **The four cases.** Should "heard", "understood", "declined" and "unable" be distinguishable to the other party
   from what the agent does or says? This issue's evidence bears on #1796's rendering decision.

## 4. What Overdrive does meanwhile

The world delivers speech to every listener in earshot and shows the player who heard. Whether a listener judges itself
addressed is a separate ask (Overdrive's OD-C24, [addressee_DRAFT.md](addressee_DRAFT.md)). Until question 1 has an
answer, a Maxim NPC's silence after a request stays ambiguous, and a slice that needs a legible refusal scripts it and
records that it did.
