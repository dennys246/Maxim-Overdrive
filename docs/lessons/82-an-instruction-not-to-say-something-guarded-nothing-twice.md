---
version: 1
id: 82
slug: an-instruction-not-to-say-something-guarded-nothing-twice
title: "An instruction not to say something is not a guard: Maxim measured one failing, and our levers were the inputs"
date: '2026-12-19'
section: Acting, refusals and learning
amended: []
---
**Telling a model not to say something did not stop it in Maxim's measurement, and in ours what moved the error was
what the model was given: its persona and its facts. So an agent's grounding is asked for in its inputs, and an
instruction is never counted as a guard.** *Evidence:* Maxim's E4 (`docs/plans/grounded_language_acquisition.md` at
Maxim `2f6aeb16`, iteration log, 2026-05-09) is the clean measurement: a prompt section listing tools the agent had
invented (`MAXIM_TOOL_FAILURE_HINTS`), n = 6 per arm on qwen2.5-14B, gave no benefit and possible backfire (4.67
invented-tool calls against 3.33), and its default was flipped off. Slice 2's session 7
(`docs/design/reviews/slice2_build/session7.md`, qwen2.5:3b, 20 lines per prompt) agrees but is confounded: no arm
isolates the instruction, which arrived with the typed snapshot (with both and "tired" kept, body-state lines were 7
of 120 against 6 of 120 before); dropping "tired" from the persona alone took them to 0 of 120, and the snapshot with
the instruction took a wrong destination from 8 of 40 to 0. Both are small samples (one sample per cell here), a
direction, not a law. Neither tested a checker that reads the output: declining to ask Maxim for one rests on Maxim's
own audit, which counts output-repair code as LLM band-aid surface (about 845 lines, 2026-05-09), not on data.
*Consequence:* Overdrive's ask to Maxim (OD-C22, `docs/maxim_upstream/speech_from_state_DRAFT.md`) is for an
input-side contract, meaning which plan owns what the voice is told about its body; it replaces lesson 46's question
whether speech should be checked against the action record. A voice's rules are tested by changing its inputs one at
a time, and an instruction alone is never the guard. The upstream search found E4 after lesson 46's 2026-12-18
amendment had measured the instruction without knowing Maxim already had.
