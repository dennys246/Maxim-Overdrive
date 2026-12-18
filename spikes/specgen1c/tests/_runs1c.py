"""Fixture run sets for stage 1c's scorer tests: real ``specgen1c-run`` files, written by the runner's own functions
(``runset.header``, ``runset.run``) from a scripted fake model. No test calls a model or reads git: stage 1b's
provenance is fixed (``STAGE1B_PROVENANCE``) and the scorer's tree is the matching ``tree()``."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from _support1c import listed, parts_text
from specgen1b import provenance as provenance_1b
from specgen1c import HERE, pipelines, runset, runsets
from specgen1c.calls import OVERFLOW_TYPE
from test_specgen1c_alone import GOOD, OVERLAP, UNREAD
from test_specgen1c_t2 import LEG_A, LEG_B, SEAT, STOOL, TALL, answer, r1p

STAGE1B_PROVENANCE: dict[str, Any] = {
    "frozen": {"stage1": "x", "stage1b": "y"},
    "spike_tree": {"stage1": "a", "stage1b": "b"},
}
WEIGHTS = "ab" * 32
DONE = json.dumps({"format": "done-1"})
LIST = parts_text(*STOOL)
DUPLICATE = parts_text(listed("seat", ["floor"]), listed("seat", ["floor"]))  # parts_ref: the list is refused
R1P_GOOD = r1p(SEAT, LEG_A, LEG_B)
R1P_SHORT = r1p(SEAT, LEG_A)  # one leg short of its count: a list fault, which T2's geometry loop feeds back
R1P_TALL = r1p(SEAT, TALL, LEG_B)  # a step 5 fault (parts_overlap), so not a C1 candidate

OVERFLOW = "<overflow>"  # not a reply: the server's context-overflow refusal (Scripted answers 400)
REPLIES = {GOOD, OVERLAP, UNREAD, DONE, LIST, DUPLICATE, R1P_GOOD, R1P_SHORT, R1P_TALL}
ROLE_FORMATS = (("round", "done-1"), ("list", "parts-1"), ("r1p", "r1p"))  # each grammar names its format
Reply = Callable[[str, str, int], str]  # (role, prompt, attempt) -> the reply's content


def tree() -> dict[str, Any]:
    """The tree the scorer compares the fixture runs' provenance to: the fixed stage 1b part, today's stage 1c."""
    return {
        "frozen": STAGE1B_PROVENANCE["frozen"],
        "src_tree": None,
        "lockfile": None,
        "data_sha256": None,
        "spike_tree": {"stage1": "a", "stage1c": provenance_1b.spike_tree(HERE)},
    }


def pick(prompt: str, choices: Sequence[str]) -> str:
    """One of ``choices`` by the prompt's hash: a fixed mix that differs across prompts."""
    return choices[hashlib.sha256(prompt.encode()).digest()[0] % len(choices)]


def mixed(role: str, prompt: str, attempt: int) -> str:
    """Faults of several kinds across prompts, some fixed on a retry and some kept: a list refused once or always, a
    list fault, a step 5 fault, an unread reply."""
    kind = pick(prompt, ["good", "good", "fixed", "kept", "unread"])
    if role == "round":
        return DONE
    if role == "list":
        return {"fixed": DUPLICATE if attempt == 0 else LIST, "unread": DUPLICATE}.get(kind, LIST)
    first = attempt == 0
    if role == "r1p":
        return {"fixed": R1P_SHORT if first else R1P_GOOD, "kept": R1P_TALL}.get(kind, R1P_GOOD)
    return {"fixed": OVERLAP if first else GOOD, "kept": OVERLAP, "unread": UNREAD}.get(kind, GOOD)


class Scripted:
    """A fake server: each request's role read from its grammar (``parts-1``, ``r1p``, ``done-1``, else stage 1b's
    form); its prompt, the user turn before the sample's first reply (a pack's worked examples come before it); its
    attempt, how many of this file's replies the conversation holds."""

    def __init__(self, reply: Reply = mixed) -> None:
        self.reply = reply

    def __call__(self, path: str, data: bytes) -> tuple[int, bytes]:
        body = json.loads(data)
        grammar = json.dumps(body.get("response_format"))
        role = next((r for r, name in ROLE_FORMATS if f'"{name}"' in grammar), "r1")
        msgs = body["messages"]
        ours = [i for i, m in enumerate(msgs) if m["role"] == "assistant" and m["content"] in REPLIES]
        before = msgs[: ours[0]] if ours else msgs  # the conversation up to this sample's first reply
        prompt = [m["content"] for m in before if m["role"] == "user"][-1]
        content = self.reply(role, prompt, len(ours))
        if content == OVERFLOW:
            return 400, json.dumps({"error": {"type": OVERFLOW_TYPE, "message": "past the context"}}).encode()
        return answer(content)


def entry(name: str, *, t2: bool = False, t3: bool = False, pack: int = 5, step: str = "P") -> pipelines.Entry:
    """A pipeline entry: one of ``pipelines.yaml``'s by name, or a T2 or T3 one built here (the file has none yet)."""
    if not t2:
        return pipelines.pipeline(name)
    raw = {
        "what": "a test pipeline", "step": step, "pack": pack, "arm": "B3", "model": "R", "engine": "engine-1",
        "thinking": False,
        "t2": True, "t3": t3, "view": "view-1" if t3 else None,
    }  # fmt: skip
    return pipelines.entry(name, raw)


def make_run(
    out: Path, e: pipelines.Entry, step: str, b: int | None, *, reply: Reply = mixed, name: str | None = None
) -> Path:
    """One run file of ``e`` on batch b of ``step`` (or the panel, b None), written as the runner writes it."""
    d = runset.draw(step, b, panel=b is None)
    ticks = iter(range(1_000_000))
    s = pipelines.setting(e, post=Scripted(reply), clock=lambda: float(next(ticks)))
    prov = runset.run_provenance(e, d, weights_sha256=WEIGHTS, server="build 1 (abc)")
    head = runset.header(e, s, d, prov)
    path = out / (name or f"{'panel' if b is None else f'{step}-b{b:02d}'}-{e.name}.jsonl")
    out.mkdir(parents=True, exist_ok=True)
    runset.run(s, head, d, path, resume=False)
    return path


def load(paths: Sequence[Path], *, rescore: bool = False) -> runsets.RunSet:
    return runsets.load(list(paths), runsets.dev_meta(), now=tree(), rescore_on_this_tree=rescore)
