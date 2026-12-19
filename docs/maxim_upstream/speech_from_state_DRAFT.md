# An agent's speech from its own state: a question on who owns the voice's body facts (DRAFT)

**Overdrive id:** OD-C22 (`docs/roadmap.md`, Phase 3, tier C). **Venue:** one issue for Maxim's owner, since the only
plan that decided it is archived (§1). Related: #1796 (loop markers render to the narrator as `[OK]` tool rows) and
#1288 (every reader of what an agent said reads `ActionRecord.utterance`). It replaces lesson 46's 2026-12-03
question (whether speech should be checked against the action record) with an input-side one. **Maxim tree read:**
`origin/main` `2f6aeb16` (2026-12-19), pymaxim 1.3.6. **Source:** lesson 46 and slice 2's session 7
(`docs/design/reviews/slice2_build/session7.md`); slice 2 is Overdrive's second playable prototype, with scripted (not
Maxim) characters whose lines a local model writes. **Not filed;** the owner posts it, or gives the go.

## 1. What is asked, and what isn't

**Not asked:** a checker that reads the model's words and refuses lines contradicting the body. Neither measurement
in §2 tested such a checker, so this rests on Maxim's own stance, not on data: its 2026-05-09 audit
(`grounded_language_acquisition.md`, iteration log) counts output-repair code as LLM band-aid surface. What §2 does
show is that the persona and the facts moved the error, and an instruction did not help.

**Asked:** which live plan owns the input side, meaning what the voice is told about its own body when it speaks, and
whether Maxim agrees with the contract Overdrive measured (§3).

**Searched (B22) at `2f6aeb16`:** `docs/plans/` (active, `deferred/`, `archive/`), `DECISIONS.md` and `src/` for
hallucinat(e/ion), confabul(ate/ation), fabricat(e/ion), grounded speech/reply/utterance, self-report, honest,
contradict, `speech_param`, `body_state`, `format_body_state_for_prompt`, `auto_sense`, `acting_coach`,
`persona_prompt`; Maxim's
issues (with `gh`) for speech, body state, persona and hallucination. Found:

- **The body-state section is off by default.** `integration/memory_hub.py::body_state_prompt_enabled` reads
  `MAXIM_ENABLE_BODY_STATE_PROMPT`. Its docstring says turning it on "must go through the pre-registered ablation in
  docs/plans/deferred/acting_coach_body_state_ablation.md before it can become the default". That plan was archived in
  place on 2026-10-18: "its revive trigger keys on ledger row T3-11 … which was DROPPED 2026-08-30 … so it can never
  fire." So the only recorded route to the default runs through a plan that can't run, and no live plan owns the
  decision. The section it would turn on feeds the Acting Coach's layers 2 and 4
  (`prompts/acting_coach.py::_compose_drive_modulation`, `_compose_pain_anticipation`), wired by the live
  `loop_stack_builder.md`; the coach's graduation row T3-11 was dropped on 2026-08-30, and its experience-derived
  sections are private (owner, 2026-12-01).
- **What the voice reads instead is auto-sense**, which the same docstring calls "the prompt's body-state carrier"
  (`runtime/loop_perception.py::auto_sense`): on a tick with a new percept (a transcript or CLI input) it runs the
  auto-fire exteroception tools and `sense` on the self-entity, and the text joins the prompt. It is read when the agent
  is spoken to, which is close to Overdrive's fix (§2); on other ticks the voice gets nothing new. The archived plan's
  July finding that auto-sense "lags one turn behind the drive state" was not re-run here, and nothing below depends on
  it.
- **Personas are free text.** `simulation/entity_designer.py` writes any "personality" into `persona_prompt`, and
  `simulation/dm_runtime.py` injects it beside the NPC's dialogue hints. No rule says what a persona may name.
- **Narration from executed events.** #1288's rule (owner, 2026-10-14) makes `ActionRecord.utterance` the one source of
  what an agent said. #1796 is the mirror case, still open as an owner decision: the narrator reads `_deliberation_noop`
  as `{"success": true}`.
- No plan or issue checks speech against the agent's state, and none duplicates this ask.

## 2. Evidence

**The vertical slice (2026-12-03, lesson 46).** A scripted vendor with one extinguisher charge, spent, and told only
"you can't put it out", produced 35 model lines that narrated attempts it never made ("Throw water from a bucket").

**Slice 2, sessions 5 and 7** (2026-12-18, `qwen2.5:3b`). In session 5 the vendor's persona said "tired", and 4 of its
16 lines spoke of an "energy" it doesn't have. The fix built each prompt from a typed snapshot of what the speaker's
rules hold, read when the line is asked for, and dropped "tired". Measured one lever at a time, 20 lines per prompt,
counted and never read:

| Vendor prompts | Lines naming a body state | "mouth" while fleeing to the far end |
|---|---|---|
| Old (A) | 6 of 120 | 8 of 40 |
| Old facts, persona without "tired" (B) | 0 of 120 | 6 of 40 |
| Snapshot facts and the instruction, "tired" kept (C) | 7 of 120 | 0 of 40 |
| New (D) | 0 of 120 | 0 of 40 |

The persona was the lever for invented body states. The snapshot, added together with the instruction "say nothing about
yourself that this doesn't tell you", was the lever for where the vendor said it was going. No arm isolates the
instruction: with the snapshot present, adding it did not lower body-state lines (C, 7 of 120, against A's 6; one sample
per cell). Maxim's E4 (`grounded_language_acquisition.md`, 2026-05-09) is the clean measurement of a negative
instruction, on another model and another error: `MAXIM_TOOL_FAILURE_HINTS`, n = 6 per arm on qwen2.5-14B, gave no
benefit and possible backfire (4.67 against 3.33 invented-tool calls), and the default was flipped off.

**Limits.** One small model, one designer's sessions, a word-list count. It shows where the lever was for this
model, not a law.

**From Maxim** (its own venv, every endpoint at `127.0.0.1:9`, no model call; the probe and its output are in
[slice2_asks_probe.md](slice2_asks_probe.md)): `body_state_prompt_enabled()` is `False` with the variable unset, and
`tests/unit/test_body_state_wiring.py` passes.

## 3. Questions

1. **Which live plan owns whether, and how, the voice reads its body's current state,** now that the ablation the
   code names can never fire, and the Acting Coach row it served was dropped? The `memory_hub` docstring calls
   auto-sense the carrier: is that, on percept ticks only, the intended design or a stand-in?
2. **The contract Overdrive measured:** each line's facts are a typed record of what the speaker's own state and rules
   hold, read when the line is asked for, and the voice is told that is all it knows. A persona names manner, never a
   bodily state. Does Maxim agree, and should `persona_prompt` (and `entity_designer`'s generated personalities)
   carry that rule?
3. **Past tense only from executed events.** Is the agent's own `ActionRecord` stream the one source its voice
   narrates from, with #1288's rule extended from words said to acts done? (#1796, the narrator's side, is carried by
   Overdrive's OD-C23 issue.)
4. **Negative instructions as grounding.** E4 measured one; Overdrive's session 7 is consistent with it but
   confounded. Should the grounded-language plan's
   crutch table record that an instruction not to say something is not a grounding mechanism, so no plan relies on
   one?

## 4. What Overdrive does meanwhile

Slices keep the typed snapshot and the persona rule (lesson 46, amended 2026-12-18). Phase 4's first Maxim NPC speaks
from whatever question 1's answer names; until then, a Maxim NPC's body-state lines are a known risk, not a solved one.
