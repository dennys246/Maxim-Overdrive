---
version: 1
id: 31
slug: an-agent-s-refusal-vocabulary-must-be-closed-and-it-still
title: An agent's refusal vocabulary must be closed, and it still has to steer
date: '2026-11-21'
section: Working with Maxim
amended: []
---
**What the world tells an agent when it refuses is an input to the agent's next thought, so it is a protocol, not a
message.** *Evidence:* step 3b part (b) replaced the SEM membrane's free-text errors with the refusal-code enum
(`simcore/core/refusals.py`, WT-S1; boundaries §5.4). The old words echoed the caller's own values ("got 1e+12", bounded
by `checks.shown`, never scrubbed) and repeated a made-up parameter's name into the next prompt. In Maxim (`origin/main`
043eab8) that text reaches the deliberation prompt (`exec_agent.py`, "tool: FAILED: <error>"), the episode's recall
tokens and its dedup key (`memory/types.py`), so every refused value was a distinct episode; a code makes repeated
refusals of one kind one recognisable episode. The cost was real too, and two pieces had to come back: a field name from
the reader's own schema (`out_of_range (power_w)`, a name we wrote), and the fix for the commonest refusal on Maxim's
orchestrator path, where `OrchestratorActorTool` defaults `target` to the agent under test's body: there `wrong_target`
is the likeliest answer, and bare, it let a caller retry "player" or "self" forever, so it is `wrong_target (target)`
with the rule stated in each affordance's description (round 1 review, Bio-faithful S1). On an NPC's own per-entity tool
`target` has no default, so the refusal arises only when the model adds one. The namesake case kept its own code, as it
had its own words before: "name the crate" would loop it. Authored bounds left the error text; they stay in the
description an agent reads. *Consequence:* codes are append-only from their first shipment (the intent log and the wire
carry them), a refusal names at most a name we wrote (a schema field or a call key), and a code is split when two causes
need different next actions. For Maxim: it already has a closed vocabulary, `ToolErrorKind` and `GATE_REFUSAL_KINDS`
(`tools/base.py`), threaded through credit by `docs/plans/tool_failure_credit.md`, but `ModulatorResult` has no kind, so
`tool_bridge.py`'s `ToolOutput(success=False, error=result.error)` books every SEM refusal as an external failure, which
pain reads as tool failure. That is evidence for OD-A16 (its `call_error` and `wrong_target` kinds, and
`docs/maxim_upstream/propose_settle_amendment_DRAFT.md`), not a new item: the ask is a kind on `ModulatorResult` that
`RefusalCode` maps onto. Maxim's own refusals still answer in prose that echoes its caller (`simulation/tools.py`), so
an agent's prompt mixes both conventions until then. A SEM refusal reaches two readers with no kind at all (`error_kind`
is `None`, `tools/base.py`): the pain detector books it as an external failure (`executor.py:789`), and the replan path
renders it as "Failure type: None" in the replan prompt (`loop_state.py:248`, `plan_document.py:281`). Neither
classifies by the text, though the replan prompt carries it verbatim as "Failure reason:" (`plan_document.py:280`);
Maxim's one text classifier, `classify_failure_type`, runs only from a planner its own docstring calls dormant (delta
rounds 2 and 3, SF-1, R3-5).
