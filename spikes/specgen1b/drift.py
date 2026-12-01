"""The A3 rerun replayed against stage 1's own A3 replies, prompt by prompt (plan §4; owner, 2026-11-30; O106).

The dev A3 rerun runs stage 1's ``arms.yaml`` exactly, at the instrument's sample seed (0), on the 150 dev prompts stage
1 ran at that seed on the same engine build and weights. Its replies can be held to stage 1's reply by reply, with no
labels: per model, how many prompts got identical replies (every attempt's text equal), and how many end in the same
M1 class and refusal code (``outcomes.a3_verdict``, the scorer's own reading, for both). Identical replies mean the
engine, the weights and the prompts didn't move; where sampling isn't bit-for-bit deterministic, the class agreement is
the replay's measure, over 150 pairs rather than the handful of drift labels an iteration draws. It is reported, and
decides nothing (O106). Stage 1's run files are pinned by SHA-256 in ``instrument.yaml``, so the reference can't move.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import protocol  # stage 1's, read-only

from specgen1b.instrument import Instrument
from specgen1b.outcomes import Outcome, a3_verdict
from specgen1b.records import SampleKey
from specgen1b.strict import FileRefused, read_jsonl

STAGE1_RUNS = protocol.HERE / "runs"


def stage1_replies(model: str, inst: Instrument, runs: Path = STAGE1_RUNS) -> dict[str, list[Mapping[str, Any]]]:
    """Stage 1's dev A3 attempts at the instrument's sample seed, by prompt, refused unless the file is the pinned one
    (``model`` is one the run set's gate admitted, so the pin exists)."""
    path = runs / f"{model}-A3-dev.jsonl"
    try:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError as exc:
        raise FileRefused(f"{path.name}: stage 1's A3 run can't be read ({type(exc).__name__})") from exc
    if digest != inst.stage1_a3_runs[model]:
        raise FileRefused(f"{path.name} isn't the stage 1 run instrument.yaml pins (stage1_a3_runs.{model})")
    seed = inst.seeds["sample"]
    return {r["prompt_id"]: r["attempts"] for r in read_jsonl(path)[1:] if r.get("seed") == seed}


def _code(verdict: Any) -> tuple[str, str | None]:
    return verdict.klass, verdict.code


def compare(
    outs: Sequence[Outcome],
    attempts: Mapping[SampleKey, Sequence[Mapping[str, Any]]],
    inst: Instrument,
    arms_yaml: Mapping[str, Any],
    runs: Path = STAGE1_RUNS,
) -> dict[str, Any]:
    """The run set's dev A3 rerun (its outcomes, and the attempts ``runset.load`` validated) against stage 1's, per
    model; a run set without one says so."""
    rerun = [o for o in outs if o.key in attempts]
    if not rerun:
        return {"models": {}, "why": "no dev A3 rerun in this run set"}
    out: dict[str, Any] = {}
    for model in sorted({o.key.model for o in rerun}):
        reference = stage1_replies(model, inst, runs)
        mine = sorted((o for o in rerun if o.key.model == model), key=lambda o: o.key.prompt_id)
        same_reply, differ = 0, []
        for o in mine:
            theirs = reference.get(o.key.prompt_id)
            if theirs is None:
                raise FileRefused(f"stage 1's {model}-A3-dev run has no prompt {o.key.prompt_id!r} at the sample seed")
            same_reply += [a["raw"] for a in attempts[o.key]] == [a["raw"] for a in theirs]
            if (o.klass, o.code) != _code(a3_verdict(theirs, arms_yaml)[0]):
                differ.append(o.key.prompt_id)
        out[model] = {
            "prompts": len(mine),
            "replies_identical": same_reply,
            "m1_class_agrees": len(mine) - len(differ),
            "class_differs": differ,
            "stage1_run_sha256": inst.stage1_a3_runs[model],
        }
    return {"models": out}
