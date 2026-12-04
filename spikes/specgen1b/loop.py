"""Stage 1b's retry loop (brief §4, "The loop" and "Feedback"), for B0 to B3 and C2.

- **An attempt passes** when it passes M1 and, in H2 arms, has no step 5 fault.
- **The loop ends** at a pass, a truncated reply, a hosted model's decline or empty reply (C2 only; O110), or the
  third retry; nothing else ends it (a parse failure is fed back and retried, unlike stage 1's A3).
- **What is fed back,** in step order, in one message: a parse failure; a spec fault of step 2 or 4 (every arm); a plan
  fault (every r1 arm: H1's mechanism, so B1 and B2 differ only in step 5); a world outcome as one sentence naming no
  code; and step 5's faults in H2 arms only. ``too_small`` is never fed back (D34). Steps 1 to 4 stop at their first
  refusal, so an attempt carries one fault from them, or step 5's, never both.
- **The scored attempt** is the first that passes; else the last that passed M1; else the last (W2), so feedback never
  lowers M1.

The model is a callable (``Chat``) that takes a request body and returns stage 1's ``generate.Reply`` and the wall
time it took; the clock lives with the caller (``serve.py``), so this module reads no clock.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict
from typing import Any

import generate  # stage 1's, read-only
import protocol  # stage 1's, read-only

from specgen1b import feedback
from specgen1b.arms import Arm
from specgen1b.check import Checked, check_attempt
from specgen1b.faults import Fault
from specgen1b.instrument import Instrument
from specgen1b.pack import Pack
from specgen1b.reply import DECLINED

Chat = Callable[[dict[str, Any]], tuple[generate.Reply, float | None]]


def passes(arm: Arm, c: Checked) -> bool:
    return c.m1_pass and not (arm.h2 and c.rule_faults)


def ends(arm: Arm, c: Checked, attempt: int, retries: int) -> bool:
    return passes(arm, c) or c.klass in (protocol.TRUNCATED, DECLINED) or attempt == retries


def fed(arm: Arm, c: Checked) -> list[Fault]:
    """The faults this attempt feeds back, in step order. Called only for an attempt the loop continues after."""
    if c.fault is not None:
        return [c.fault]
    if arm.h2 and c.rule_faults:
        return list(c.rule_faults)
    raise AssertionError(f"an attempt that doesn't pass has a fault to feed back: {c}")


def scored(attempts: Sequence[Mapping[str, Any]]) -> int:
    """The scored attempt's index: the first that passes; else the last that passed M1; else the last (brief §4)."""
    for i, a in enumerate(attempts):
        if a["passes"]:
            return i
    m1 = [i for i, a in enumerate(attempts) if a["m1_pass"]]
    return m1[-1] if m1 else len(attempts) - 1


def request_body(
    arms_yaml: Mapping[str, Any], messages: list[dict[str, str]], seed: int, schema: Mapping[str, Any] | None
) -> dict[str, Any]:
    """A3's decoding (brief §6: every B arm keeps A3's decoding and retry budget), with the arm's schema."""
    body: dict[str, Any] = {
        "messages": messages,
        "seed": seed,
        "max_tokens": arms_yaml["sampling"]["max_output_tokens"],
        **generate.sampling(arms_yaml),
    }
    if arms_yaml["sampling"]["thinking"] is False:
        body["chat_template_kwargs"] = {"enable_thinking": False}
    if schema is not None:
        body["response_format"] = {"type": "json_schema", "json_schema": {"name": "spec", "schema": dict(schema)}}
    return body


def attempt_record(
    *, attempt: int, seed: int, reply: generate.Reply, wall_s: float | None, c: Checked, arm: Arm
) -> dict[str, Any]:
    return {
        "attempt": attempt,
        "seed": seed,
        "raw": reply.content,
        "finish": reply.finish,
        "context_overflow": reply.context_overflow,
        "reasoning_chars": reply.reasoning_chars,
        "prompt_tokens": reply.prompt_tokens,
        "completion_tokens": reply.completion_tokens,
        "wall_s": None if wall_s is None else round(wall_s, 3),
        "klass": c.klass,
        "verdict": None if c.verdict is None else asdict(c.verdict),
        "m1_pass": c.m1_pass,
        "passes": passes(arm, c),
        "faults": feedback.as_records([*([c.fault] if c.fault else []), *c.rule_faults]),
        "step5_ran": c.step5_ran,
        "diagnostics": None if c.diagnostics is None else asdict(c.diagnostics),
        "fed_back": None,
    }


def run_sample(
    chat: Chat,
    *,
    pack: Pack,
    arm: Arm,
    prompt_text: str,
    seed: int,
    inst: Instrument,
    arms_yaml: Mapping[str, Any],
    constrained: bool = True,
) -> list[dict[str, Any]]:
    """One sample: up to 1 + retries attempts in one conversation, each retry appending the reply and its feedback.
    ``constrained`` is whether the server decodes under the arm's schema (C2 may not: brief §6)."""
    messages = pack.messages(arm, prompt_text)
    schema = pack.schema(arm) if constrained else None
    full = pack.schema(arm) if arm.hosted else None  # held on this side, whatever the provider took (O110)
    attempts: list[dict[str, Any]] = []
    for attempt in range(inst.retries + 1):
        s = protocol.retry_seed(attempt, seed)
        reply, wall_s = chat(request_body(arms_yaml, messages, s, schema))
        finish = "length" if reply.context_overflow else reply.finish  # an overflow is also the class truncated
        c = check_attempt(
            reply.content, finish, arm=arm, grammar=constrained, inst=inst, arms_yaml=arms_yaml, schema=full
        )
        record = attempt_record(attempt=attempt, seed=s, reply=reply, wall_s=wall_s, c=c, arm=arm)
        attempts.append(record)
        if ends(arm, c, attempt, inst.retries) or (arm.hosted and not reply.content.strip()):
            break  # an empty hosted reply can't be fed back as a turn: it ends the sample (O110)
        record["fed_back"] = feedback.message(fed(arm, c))
        messages = [
            *messages,
            {"role": "assistant", "content": reply.content},
            {"role": "user", "content": record["fed_back"]},
        ]
    return attempts
