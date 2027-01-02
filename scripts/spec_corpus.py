"""Every (spec, offset, grid spacing) on which the spec generator spike's committed pipelines called ``place``.

Stage 1 (``spikes/specgen/runs/*.jsonl``) and stage 1b (``spikes/specgen1b/runs/**``) used ``place`` as a validator,
in a fresh empty scene (``protocol.place_verdict``, score.py's M3 and burn.py's M5). This module re-runs each
pipeline's own reading and conversion (the spike modules, imported, never reimplemented) up to the point where it
would call ``place``, and collects that call instead of making it. It writes nothing and judges nothing (it calls
no ``place_verdict``); it imports the spike modules, so it works only while their imports from ``simcore`` do. Since
step 6b they judge through ``imagination.validate`` (``tests/test_imagination_corpus.py`` holds its verdicts equal).

What each stage reaches ``place`` with:

- **Stage 1:** every attempt of every sample (generate.py classified each one live; score.py re-derives the last):
  truncation, ``parse_reply``, ``convert``, then ``outside_world``, as ``protocol.classify`` orders them, then the
  spec at ``OFFSET_M`` on the 0.1 m truth grid. Score.py's M3 also places the last attempt's spec at half a cell on
  and at 0.2 m, for specs passing M1; which pass M1 only ``place`` can say, so every last-attempt spec whose
  primitives build is collected there (a superset). M5's golden specs (``burn.GOLDEN``), converted as
  ``burn.check_engine`` converts them, are placed at ``OFFSET_M`` on 0.1 m.
- **Stage 1b:** B-arm and C2 attempts as ``check.check_attempt`` runs them (``reply.read``, ``reply.convert``, step
  3's ``plan.check`` for r1, then step 4's bounds check), every attempt, as the loop and ``outcomes`` both do; the A3
  rerun's attempts as stage 1's ``classify``. Every stage 1b call is at ``OFFSET_M`` on 0.1 m (``check._world``).

Calls are deduplicated by (canonical spec JSON, offset, spacing); ``source`` names the first site in file order.

**The sealed set** (AGENTS.md "Sealed sets stay unread", B95): a top-level entry of stage 1b's ``runs/`` named
``test*`` holds the sealed test runs. The gate's corpus (``corpus_calls``) never opens one: ``gate_runs`` skips them by
name before any file is read. Their calls are judged only through ``scripts/score_sealed.py``, which the owner runs,
from the plaintext once (``--baseline``) and from the encrypted archive after; ``judge`` with ``redact=True`` reports
a call that raises by its key alone, so no spec reaches the output.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import sys
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from types import ModuleType
from typing import Any, Protocol

ROOT = Path(__file__).resolve().parents[1]
SPIKES = ROOT / "spikes"
STAGE1_RUNS = SPIKES / "specgen" / "runs"
STAGE1B_RUNS = SPIKES / "specgen1b" / "runs"
SEALED_PREFIX = "test"  # a top-level entry of runs/ with this name prefix is the sealed set's (B95)

Offset = tuple[float, float, float]


@dataclass(frozen=True)
class Call:
    """One ``place`` call a pipeline made: where it came from, the spec, the scene offset and the grid spacing."""

    source: str
    spec: dict[str, Any]
    offset: Offset
    dx_m: float

    @property
    def key(self) -> str:
        """The sha256 of the canonical JSON of ``{spec, offset, dx_m}`` (sorted keys, compact): the call's identity."""
        return hashlib.sha256(canonical(self.spec, self.offset, self.dx_m).encode("utf-8")).hexdigest()


class Readable(Protocol):
    """What the frozen ``records.read_run`` and ``strict.read_jsonl`` read of a run file's ``Path``."""

    @property
    def name(self) -> str: ...

    def read_text(self, encoding: str = ...) -> str: ...


@dataclass(frozen=True)
class RunFile:
    """A stage 1b run file: its path from the repository root (a call's ``source``), and what ``records.read_run``
    reads, a ``Path`` or an archive member with the same ``name`` and ``read_text`` (``sealed_set.Member``)."""

    rel: str
    source: Readable


@dataclass(frozen=True)
class Summary:
    """A corpus's verdicts as a fixture holds them: the number of calls, the count per class or code, and the sha256
    of the sorted verdict lines."""

    calls: int
    counts: dict[str, int]
    sha256: str


class CorpusError(Exception):
    """A redacted judgement failed: the message names the calls by key, never by spec."""


def canonical(spec: Mapping[str, Any], offset: Offset, dx_m: float) -> str:
    body = {"spec": spec, "offset": list(offset), "dx_m": dx_m}
    return json.dumps(body, sort_keys=True, separators=(",", ":"))


@cache
def _spike(name: str) -> ModuleType:
    """A spike module by the name its own code imports it by (stage 1's bare names, ``specgen1b.*``)."""
    if str(SPIKES) not in sys.path:
        sys.path.insert(0, str(SPIKES))
    importlib.import_module("specgen1b")  # appends stage 1's directory and checks its bare names resolve there
    return importlib.import_module(name)


class _Bounds:
    """``protocol.outside_world``, and whether ``protocol.authored`` builds, each once per distinct spec: replies
    repeat, and simcore's primitive reader is most of the collector's time."""

    def __init__(self) -> None:
        self._outside: dict[str, bool] = {}
        self._builds: dict[str, bool] = {}

    def outside(self, spec: Mapping[str, Any]) -> bool:
        text = json.dumps(spec, sort_keys=True, separators=(",", ":"))
        if text not in self._outside:
            self._outside[text] = bool(_spike("protocol").outside_world(spec))
        return self._outside[text]

    def builds(self, spec: Mapping[str, Any]) -> bool:
        text = json.dumps(spec, sort_keys=True, separators=(",", ":"))
        if text not in self._builds:
            self._builds[text] = bool(_spike("protocol").authored(spec))
        return self._builds[text]


def _offset(values: Sequence[float]) -> Offset:
    x, y, z = (float(v) for v in values)
    return (x, y, z)


def _finish(attempt: Mapping[str, Any]) -> Any:
    return "length" if attempt.get("context_overflow") else attempt["finish"]


def _stage1_spec(
    attempt: Mapping[str, Any], arm: str, arms: Mapping[str, Any], bounds: _Bounds
) -> dict[str, Any] | None:
    """The spec ``protocol.classify`` hands ``place_verdict``, or None when it ends the attempt first."""
    protocol = _spike("protocol")
    if _finish(attempt) == "length":
        return None
    reply = protocol.parse_reply(attempt["raw"], arm)
    if reply is None:
        return None
    spec: dict[str, Any] = protocol.convert(reply, arms)
    return None if bounds.outside(spec) else spec


def _stage1(bounds: _Bounds) -> Iterator[Call]:
    protocol = _spike("protocol")
    arms = protocol.load_arms()
    base, truth = _offset(protocol.OFFSET_M), float(protocol.TRUTH_DX_M)
    half = _offset([c + protocol.TRUTH_DX_M / 2 for c in protocol.OFFSET_M])  # score.py::m3's expression
    for path in sorted(STAGE1_RUNS.glob("*.jsonl")):
        rel = path.relative_to(ROOT).as_posix()
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        samples = [r for r in rows if r.get("kind") == "sample"]  # score.py::read_run's filter
        for n, rec in enumerate(samples):
            attempts = rec["attempts"]
            for i, attempt in enumerate(attempts):
                spec = _stage1_spec(attempt, rec["arm"], arms, bounds)
                if spec is None:
                    continue
                yield Call(f"{rel}#{n}/{i}", spec, base, truth)
                if i == len(attempts) - 1 and bounds.builds(spec):  # score.py::m3, before its M1 filter
                    yield Call(f"{rel}#{n}/{i}:m3-half", spec, half, truth)
                    yield Call(f"{rel}#{n}/{i}:m3-coarse", spec, base, 0.2)
    golden = json.loads(Path(_spike("burn").GOLDEN).read_text(encoding="utf-8"))
    for raw in golden["specs"]:
        yield Call(f"{Path(_spike('burn').GOLDEN).relative_to(ROOT).as_posix()}:{raw['name']}",
                   protocol.convert(raw, arms), base, truth)  # fmt: skip


def _stage1b_spec(
    attempt: Mapping[str, Any], arm: Any, head: Mapping[str, Any], pack: Any, bounds: _Bounds
) -> dict[str, Any] | None:
    """The spec ``check.check_attempt`` hands step 4, or None when steps 1 to 3 end the attempt first."""
    protocol, reply_mod, inst = _spike("protocol"), _spike("specgen1b.reply"), _instrument()
    schema = pack.schema(arm) if arm.hosted else None
    _, reply = reply_mod.read(
        attempt["raw"], _finish(attempt), grammar=head["schema_digest"] is not None, schema=schema
    )
    if reply is None:
        return None
    converted = reply_mod.convert(reply, form=arm.form, reach_cm=inst.reach_cm, limit_cm=inst.limit_cm,
                                  functions=inst.functions, arms=_arms())  # fmt: skip
    if isinstance(converted, _spike("specgen1b.faults").Fault):
        return None
    if arm.form == reply_mod.R1:
        prims = protocol.authored(converted.spec)
        shapes = None if prims is None else [_spike("geometry").shape(p) for p in prims]
        if _spike("specgen1b.plan").check(converted.plan, converted.owners, shapes, tol=inst.contact_tolerance_um):
            return None
    spec: dict[str, Any] = converted.spec
    return None if bounds.outside(spec) else spec


@cache
def _arms() -> Any:
    return _spike("protocol").load_arms()


@cache
def _instrument() -> Any:
    return _spike("specgen1b.instrument").load_instrument()


def is_run_name(name: str) -> bool:
    """Whether a file of this name is a run: a ``.jsonl`` that isn't a spend ledger (``.spend.jsonl``)."""
    return name.endswith(".jsonl") and not name.endswith(".spend.jsonl")


def _runs(runs: Path, *, sealed: bool) -> list[RunFile]:
    """The run files under ``runs`` on one side of the seal, sorted by path, choosing each top-level entry by its
    name before reading anything under it."""
    found: list[Path] = []
    for entry in sorted(runs.iterdir()):
        if entry.name.startswith(SEALED_PREFIX) is not sealed:
            continue
        found.extend([entry] if entry.is_file() else entry.rglob("*.jsonl"))
    root = runs.parents[2]  # <root>/spikes/specgen1b/runs: a call's source is named from the tree's root
    return [RunFile(p.relative_to(root).as_posix(), p) for p in sorted(found) if p.is_file() and is_run_name(p.name)]


def gate_runs(runs: Path = STAGE1B_RUNS) -> list[RunFile]:
    """Stage 1b's run files outside the sealed set: what the gate's corpus judges."""
    return _runs(runs, sealed=False)


def sealed_runs(runs: Path = STAGE1B_RUNS) -> list[RunFile]:
    """The sealed set's run files on disk: only ``score_sealed.py --baseline`` and ``seal_set.py`` call this."""
    return _runs(runs, sealed=True)


def _stage1b(bounds: _Bounds, files: Iterable[RunFile]) -> Iterator[Call]:
    protocol, arms_mod = _spike("protocol"), _spike("specgen1b.arms")
    arms = protocol.load_arms()
    packs = _spike("specgen1b.outcomes").packs_by_hash(_instrument())
    base, truth = _offset(protocol.OFFSET_M), float(protocol.TRUTH_DX_M)
    for run in files:
        rel = run.rel
        head, samples = _spike("specgen1b.records").read_run(run.source)
        for n, rec in enumerate(samples):
            a3 = rec["key"]["pack"] == arms_mod.A3_PACK
            for i, attempt in enumerate(rec["attempts"]):
                if a3:
                    spec = _stage1_spec(attempt, arms_mod.A3_RERUN, arms, bounds)
                else:
                    pack = packs[rec["key"]["pack"]]
                    spec = _stage1b_spec(attempt, arms_mod.ARMS[head["arm"]], head, pack, bounds)
                if spec is not None:
                    yield Call(f"{rel}#{n}/{i}", spec, base, truth)


def _unique(calls: Iterator[Call]) -> list[Call]:
    seen: dict[str, Call] = {}
    for c in calls:
        seen.setdefault(canonical(c.spec, c.offset, c.dx_m), c)
    return list(seen.values())


def corpus_calls(runs: Path = STAGE1B_RUNS) -> list[Call]:
    """The gate's corpus: stage 1's calls and stage 1b's outside the sealed set, deduplicated, stage 1's first, each
    in file, sample and attempt order."""
    bounds = _Bounds()
    return _unique(iter([*_stage1(bounds), *_stage1b(bounds, gate_runs(runs))]))


def sealed_calls(files: Iterable[RunFile]) -> list[Call]:
    """The sealed set's calls, from its files on disk or its archive's members, deduplicated among themselves. Any
    exception while reading, converting or checking them (the frozen reader, the spike's converter, simcore's
    refusals, which echo values) is raised again as a `CorpusError` naming its type alone: its chain may quote a
    sealed spec, so the owner's commands print the message and never the traceback."""
    try:
        return _unique(_stage1b(_Bounds(), files))
    except Exception as exc:
        raise CorpusError(f"reading the sealed runs raised {type(exc).__name__}; its text is withheld") from exc


def union(*parts: Sequence[Call]) -> list[Call]:
    """Calls from several corpora, deduplicated across them, as the corpus was before the split."""
    return _unique(iter([c for part in parts for c in part]))


def verdict_line(key: str, verdict: Any) -> str:
    """A verdict as the digest's line: its key, class, code, field, agent text and mass, a None as "None", a mass as its
    repr, as the recorder wrote them at 2109aa1."""
    v = verdict
    return f"{key} {v.klass} {v.code} {v.field} {v.agent_text} {v.mass_kg!r}\n"


def _verdict(place: Any, call: Call, *, redact: bool) -> Any:
    """``place``'s verdict on ``call``. With ``redact``, an exception is raised again as a `CorpusError` whose message
    names the call by its key alone; its chain still holds the original, which may quote a sealed spec, so a caller
    that redacts prints the message and never the traceback (``score_sealed.main``)."""
    if not redact:
        return place(call.spec, call.offset, call.dx_m)
    try:
        return place(call.spec, call.offset, call.dx_m)
    except Exception as exc:
        raise CorpusError(f"the call with key {call.key} raised {type(exc).__name__}; its text is withheld") from exc


def judge(calls: Sequence[Call], *, redact: bool) -> Summary:
    """Every call's verdict from ``protocol.place_verdict``, as a summary (``_verdict`` says what ``redact`` does)."""
    place = _spike("protocol").place_verdict
    lines, counts = [], Counter[str]()
    for call in calls:
        verdict = _verdict(place, call, redact=redact)
        lines.append(verdict_line(call.key, verdict))
        counts[verdict.code or verdict.klass] += 1
    digest = hashlib.sha256("".join(sorted(lines)).encode()).hexdigest()
    return Summary(len(lines), dict(sorted(counts.items())), digest)


def read_summary(path: Path) -> Summary:
    """A verdict fixture (format 1: ``calls``, ``counts``, ``verdicts_sha256``), refused at any other version."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise CorpusError(f"{path.name}: not JSON (line {exc.lineno})") from exc
    if not isinstance(data, dict) or data.get("version") != 1:
        raise CorpusError(f"{path.name}: not a version 1 verdict fixture")
    if set(data) != {"version", "recorded_at", "calls", "verdicts_sha256", "counts"}:
        raise CorpusError(f"{path.name}: keys {sorted(data)} are not the fixture's")
    calls, counts, digest = data["calls"], data["counts"], data["verdicts_sha256"]
    if (
        type(calls) is not int
        or not isinstance(digest, str)
        or not (isinstance(counts, dict) and all(isinstance(k, str) and type(v) is int for k, v in counts.items()))
    ):
        raise CorpusError(f"{path.name}: a count is not a whole number, or the digest is not text")
    return Summary(calls, counts, digest)


def write_summary(path: Path, summary: Summary, *, recorded_at: str) -> None:
    body = {"version": 1, "recorded_at": recorded_at, "calls": summary.calls,
            "verdicts_sha256": summary.sha256, "counts": summary.counts}  # fmt: skip
    path.write_text(json.dumps(body, indent=1) + "\n", encoding="utf-8")
