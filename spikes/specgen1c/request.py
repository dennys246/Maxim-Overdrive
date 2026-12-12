"""A call's request body (plan step 2): the messages, the seed, the engine's output cap, the decoding, thinking on or
off, and the arm's schema when the server decodes under it.

With thinking off at ``engine-1`` it is stage 1b's ``loop.request_body``, key for key and in its order, so the bytes
sent are the same and the replay check (brief §6) can ask for identical replies. Thinking on asks the chat template
for it in so many words rather than leaning on the template's default, which a template edit could flip.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from specgen1c.engine import Engine

DECODING_KEYS = ("temperature", "top_k", "top_p", "min_p", "repeat_penalty")  # stage 1's pinned samplers


def decoding(arms_yaml: Mapping[str, Any]) -> dict[str, Any]:
    """The decoding a pipeline names: stage 1's samplers, read from arms.yaml as ``generate.sampling`` reads them."""
    return {k: arms_yaml["sampling"][k] for k in DECODING_KEYS}


def body(
    *,
    messages: list[dict[str, str]],
    seed: int,
    engine: Engine,
    decoding: Mapping[str, Any],
    thinking: bool,
    schema: Mapping[str, Any] | None,
) -> dict[str, Any]:
    out: dict[str, Any] = {
        "messages": messages,
        "seed": seed,
        "max_tokens": engine.max_output_tokens,
        **{k: decoding[k] for k in DECODING_KEYS},
        "chat_template_kwargs": {"enable_thinking": thinking},
    }
    if schema is not None:
        out["response_format"] = {"type": "json_schema", "json_schema": {"name": "spec", "schema": dict(schema)}}
    return out
