"""Re-deriving a run's samples (plan step 5: the scorer "re-derives every outcome from raw replies, as stage 1b's
does"; brief §9). Throwaway spike code, never imported by ``src/``.

Stage 1c's samples are conversations: a retry's request holds the replies and the feedback before it, and a round's
is built from the object standing. So the scorer doesn't re-check replies one by one with a second copy of the loops;
it runs the pipeline's own code (``pipelines.run_sample``) again, with a ``post`` that answers each request from the
record instead of a server (``Recorded``):

- **The pipeline** is rebuilt from the header's parts (``entry``): its pack found by hash, its engine by digest, its
  text files today's by hash, its mechanisms as the header names them, and the rebuilt block's digest must be the
  header's. Nothing is read from ``pipelines.yaml`` by name.
- **Each request** must carry the seed and the messages digest its recorded call holds, or the sample is refused:
  messages this tree builds that differ from the ones the run sent (review S-1) would make every reply after them an
  answer to another question. This holds every call, a round's messages rebuilt from its prompt's row and the
  header's view included.
- **The calls** must be exactly the ones the pipeline makes: one it makes that the record lacks (a T3 sample whose
  scored attempt passed M1 with no round, plan step 5) or one the record holds that it doesn't make is refused.
- **Warnings:** replaying a list call prints its ``parts_budget`` warning again (``listcall.run_list``'s); the
  counts come from the calls (``listcall.budget_refusals``).
- **The verdicts** the record carries (``passes``, ``faults``, ``fed_back``, a round's ``outcome``...) and its scored
  index are re-derived, never trusted; a difference is counted, as stage 1b's scorer counts ``scored_disagrees``.

A request carries the same messages and seed only if the replies before it were fed back as recorded, so the replayed
calls' server fields (reply, thinking, finish, overflow, tokens) are the record's own; only ``wall_s`` is not
replayed (the clock here reads 0), and it is taken from the record.
"""

from __future__ import annotations

import functools
import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from specgen1b.check import Checked, check_attempt
from specgen1b.instrument import load_instrument as load_instrument_1b
from specgen1b.pack import read_pack
from specgen1b.strict import FileRefused

from specgen1c import alone, pipelines, records, round, t2
from specgen1c.calls import OVERFLOW_TYPE, messages_digest
from specgen1c.engine import load_engines
from specgen1c.listcheck import check_on_list
from specgen1c.parts import PartsList, judge_list
from specgen1c.seeds import GEOMETRY, LIST, ROUND

NOT_REPLAYED = ("wall_s",)  # the clock here reads 0: the record's wall time stands


@dataclass
class Recorded:
    """A ``post`` that answers each request with the next recorded call of one sample, after holding the request to
    it: the seed it was sent at and the digest of its messages."""

    calls: Sequence[Mapping[str, Any]] = ()
    where: str = ""
    used: int = 0

    def load(self, calls: Sequence[Mapping[str, Any]], where: str) -> None:
        self.calls, self.where, self.used = calls, where, 0

    def __call__(self, path: str, data: bytes) -> tuple[int, bytes]:
        body = json.loads(data)
        if self.used >= len(self.calls):
            raise FileRefused(
                f"{self.where}: the pipeline makes call {self.used}, which the record lacks (a T3 sample whose scored"
                " attempt passed M1 makes a round; plan step 5)"
            )
        c = self.calls[self.used]
        if body["seed"] != c["seed"] or messages_digest(body["messages"]) != c["messages_digest"]:
            raise FileRefused(
                f"{self.where} call {self.used}: the request this tree builds isn't the one the run sent (its seed or"
                " messages differ; review S-1): rescoring can't stand in for the run"
            )
        self.used += 1
        if c["context_overflow"]:
            return 400, json.dumps({"error": {"type": OVERFLOW_TYPE}}).encode()
        message = {"content": c["raw"], "reasoning_content": c["reasoning"]}
        usage = {"prompt_tokens": c["prompt_tokens"], "completion_tokens": c["completion_tokens"]}
        answer = {"choices": [{"message": message, "finish_reason": c["finish"]}], "usage": usage}
        return 200, json.dumps(answer).encode()


def _zero() -> float:
    return 0.0


@functools.cache
def _pack_hashes() -> dict[str, int]:
    """Each pipeline pack's SHA-256 and number, read once per process: a scoring reads many files of a few packs."""
    inst = load_instrument_1b()
    return {read_pack(path, inst).sha256: n for n, path in sorted(pipelines.PACKS.items())}


def _pack_number(sha256: str) -> int:
    if sha256 not in _pack_hashes():
        raise FileRefused(f"no pack of stage 1c's pipelines has the hash {sha256}: a run's pack must stay in the tree")
    return _pack_hashes()[sha256]


def _engine_name(digest: str) -> str:
    found = [name for name, e in sorted(load_engines().items()) if e.digest() == digest]
    if not found:
        raise FileRefused(f"no engine.yaml entry has the digest {digest}: a run's engine must stay in engine.yaml")
    return found[0]


def entry(head: Mapping[str, Any]) -> pipelines.Entry:
    """The pipeline entry the header's parts name, held to every check ``pipelines.yaml``'s entries are. Its text
    files must be today's by hash: a pipeline reads them, and a request built from another copy would be another."""
    pipe = head["pipeline"]
    if pipe["texts"] != records.text_hashes():
        raise FileRefused("the run's text files aren't this tree's by their SHA-256: its requests can't be rebuilt")
    m = pipe["mechanisms"]
    raw = {
        "what": "rebuilt from a run's header", "pack": _pack_number(pipe["pack"]), "arm": pipe["arm"],
        "model": pipe["model"], "engine": _engine_name(pipe["engine"]), "thinking": pipe["decoding"]["thinking"],
        "t2": m["t2"], "t3": m["t3"], "view": m["view"],
    }  # fmt: skip
    return pipelines.entry("rescored", raw)


@dataclass
class Replay:
    """One run's pipeline, set up once to replay each of its samples."""

    entry: pipelines.Entry
    setting: pipelines.Setting
    post: Recorded = field(default_factory=Recorded)


def replay_for(head: Mapping[str, Any], name: str) -> Replay:
    """The run's pipeline, rebuilt and held to the header's block: the same digest, or refused."""
    e = entry(head)
    post = Recorded()
    s = pipelines.setting(e, post=post, clock=_zero)
    if pipelines.block(e, s) != head["pipeline"]:
        raise FileRefused(f"{name}: the pipeline this tree builds from the header's parts isn't the header's block")
    return Replay(e, s, post)


@dataclass(frozen=True)
class Rederived:
    """A sample's calls and scored index as this tree's code makes them from the recorded replies, and where the
    record's own verdicts differ."""

    calls: tuple[dict[str, Any], ...]
    scored: int | None
    scored_disagrees: bool
    verdicts_disagree: bool
    checked: Checked | None  # the scored object, checked; None when no list passed
    list_faults: int  # the scored object's list check faults (parts_count), 0 without T2


def _differs(recorded: Mapping[str, Any], made: Mapping[str, Any]) -> bool:
    keys = (set(recorded) | set(made)) - set(NOT_REPLAYED)
    return any(recorded.get(k) != made.get(k) for k in keys)


def rederive(r: Replay, rec: Mapping[str, Any], row: Mapping[str, Any], where: str) -> Rederived:
    """One sample, replayed through its pipeline's code; refused unless its calls are exactly the ones it makes."""
    r.post.load(rec["calls"], where)
    made, scored = pipelines.run_sample(r.setting, row=row, seed=rec["key"]["seed"])
    if r.post.used != len(rec["calls"]):
        raise FileRefused(
            f"{where}: the record holds {len(rec['calls']) - r.post.used} calls the pipeline doesn't make"
        )
    replayed = tuple({**c, **{k: old[k] for k in NOT_REPLAYED}} for c, old in zip(made, rec["calls"], strict=True))
    disagree = any(_differs(old, new) for old, new in zip(rec["calls"], replayed, strict=True))
    checked, counts = scored_object(r, replayed, scored, row, rec["key"]["seed"])
    return Rederived(replayed, scored, scored != rec["scored"], disagree, checked, counts)


def _finish(c: Mapping[str, Any]) -> str | None:
    return "length" if c["context_overflow"] else c["finish"]  # an overflow is a truncated reply, as every loop reads


def _passed_list(calls: Sequence[Mapping[str, Any]]) -> PartsList:
    last = [c for c in calls if c["role"] == LIST][-1]
    _, verdict = judge_list(last["raw"], _finish(last))
    assert isinstance(verdict, PartsList), "a geometry call follows only a list that passed"
    return verdict


def _quiet(line: str) -> None:
    """A round's ``parts_budget`` warning is the run's to print (O164); the scorer counts it from the calls."""


def scored_object(
    r: Replay, calls: Sequence[Mapping[str, Any]], scored: int | None, row: Mapping[str, Any], seed: int
) -> tuple[Checked | None, int]:
    """The scored object, checked as its call's loop checked it: stage 1b's attempt alone, a geometry reply on its
    list under T2, or a kept round's revision."""
    if scored is None:
        return None, 0
    c, s = calls[scored], r.setting
    if isinstance(s, alone.Setting):
        return check_attempt(c["raw"], _finish(c), arm=s.arm, grammar=True, inst=s.inst, arms_yaml=s.arms_yaml), 0
    listed = _passed_list(calls)
    if c["role"] == GEOMETRY:
        on = check_on_list(c["raw"], _finish(c), listed, arm=s.arm, inst=s.inst, arms_yaml=s.arms_yaml)
        return on.checked, len(on.counts)
    assert c["role"] == ROUND
    assert isinstance(s, t2.Setting)
    j = round.judge(t2.look(s), c["raw"], _finish(c), t2=True, meta=row, warn=_quiet, prompt=row["text"], seed=seed)
    assert j.checked is not None, "only a kept revision is scored, and a kept one was checked"
    return j.checked, len(j.counts)
