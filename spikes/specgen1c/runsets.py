"""Which run files one scoring reads, and that they form one run set (plan step 5). Throwaway spike code.

A scoring reads either one R&D step's batch runs (any of its batches, any of its pipelines) or evolution panel runs,
never both: the panel is shown and never counted (brief §7). Each file is held to:

- **its draw:** the draw its provenance records is the one this tree makes for its step and batch (or the panel's
  for its step), and its samples are that draw's, each with the prompt block its row gives; a run that stopped short
  is scored and named;
- **the instrument:** a batch run's is the one this tree reads, so every file of a step was drawn by one instrument
  (round 1 of O186, W-1) and the draw above can be re-derived. A panel run is run once and shown at later steps
  (O187 (2)), whose instrument may have been edited since (it is frozen per step): its draw, re-derived above, is its
  check;
- **the tree:** what re-derivation runs on (stage 1b's frozen checks, ``src/``, the lockfile, ``data/``, stage 1's
  and stage 1c's spike trees and every file the run parsed), refused if it moved unless the scoring asks to rescore
  on this tree, and then named. Panel runs are always rescored on this tree, for the same reason, and named;
- **one key, one file:** a sample key two files hold is refused (O187, N4): two batch files of one pipeline and
  batch, or a pipeline's panel made twice in two directories (O187 (2)).

A pipeline's name is its provenance's, a label for the output: two digests under one name in one scoring are refused.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import protocol  # stage 1's, read-only
from specgen1b import freeze, prompts
from specgen1b import provenance as provenance_1b
from specgen1b.strict import FileRefused

from specgen1c import HERE, instrument, outcomes, records, rescore, runset
from specgen1c.outcomes import Outcome
from specgen1c.records import SampleKey

PANEL = "panel"
TREE = ("frozen", "src_tree", "lockfile", "data_sha256")  # compared as recorded; the spike trees and files apart
SPIKES = ("stage1", "stage1c")


def current_tree() -> dict[str, Any]:
    """The tree this scoring re-derives on, in the provenance's terms (runset.run_provenance). Runs git."""
    now = provenance_1b.engine()
    return {
        "frozen": {"stage1": protocol.check_frozen(), "stage1b": freeze.check()},
        "src_tree": now["src_tree"],
        "lockfile": now["lockfile"],
        "data_sha256": now["data_sha256"],
        "spike_tree": {"stage1": now["stage1_tree"], "stage1c": provenance_1b.spike_tree(HERE)},
    }


@dataclass(frozen=True)
class RunSet:
    kind: str  # an R&D step's name, or "panel"
    outcomes: tuple[Outcome, ...]  # in key order
    digests: Mapping[str, str]  # each pipeline name's digest
    incomplete: Mapping[str, int]  # file: prompt-seed pairs of its draw it lacks
    moved: Mapping[str, tuple[str, ...]]  # file: what moved, when rescoring on a moved tree
    shows: Mapping[str, str]  # a panel run's pipeline name: the step it shows (O187)


def _at(prov: Mapping[str, Any], key: str, kind: type, name: str) -> Any:
    v = prov.get(key)
    if not isinstance(v, kind) or isinstance(v, bool):
        raise FileRefused(f"{name}: its provenance's {key} isn't a {kind.__name__}")
    return v


def drift(prov: Mapping[str, Any], now: Mapping[str, Any], files: Mapping[str, str]) -> list[str]:
    """What re-derivation depends on that differs from the tree scored on."""
    moved = [k for k in TREE if prov.get(k) != now[k]]
    spikes = prov.get("spike_tree")
    moved += [
        f"spike_tree.{s}" for s in SPIKES if not isinstance(spikes, dict) or spikes.get(s) != now["spike_tree"][s]
    ]
    recorded = prov.get("files")
    moved += [] if recorded == files else ["files"]
    return moved


def expected_draw(head: Mapping[str, Any], name: str) -> runset.Draw:
    """The draw this tree makes for the run's step and batch, or the panel's for its step (``runset.draw``)."""
    recorded = _at(head["provenance"], "draw", dict, name)
    if head["step"] == PANEL:
        return runset.draw(recorded.get("for_step"), None, panel=True)
    b = recorded.get("batch")
    if type(b) is not int:
        raise FileRefused(f"{name}: its provenance's draw names no batch")
    return runset.draw(head["step"], b, panel=False)


def _check_draw(head: Mapping[str, Any], samples: Sequence[Mapping[str, Any]], name: str) -> tuple[runset.Draw, int]:
    d = expected_draw(head, name)
    if head["provenance"]["draw"] != dict(d.record):
        raise FileRefused(f"{name}: its draw isn't the one this tree's instrument makes for it")
    rows = {(row["id"], seed): row for row, seed in d.rows}
    for rec in samples:
        k = rec["key"]
        row = rows.get((k["prompt_id"], k["seed"]))
        if row is None or rec["prompt"] != records.prompt_record(row):
            raise FileRefused(f"{name}: a sample outside its draw, {k['prompt_id']} at seed {k['seed']}")
    return d, len(rows) - len(samples)


def _check_step(head: Mapping[str, Any], d: runset.Draw, name: str) -> None:
    """A panel run shows at its pipeline's step and a batch is of that step or a later one (O189 (3))."""
    enters, order = head["pipeline"]["step"], runset.R_AND_D
    if d.step == PANEL and d.record["for_step"] != enters:
        raise FileRefused(f"{name}: its pipeline enters at step {enters}, so its panel run shows there (O189 (3))")
    if d.step != PANEL and order.index(d.step) < order.index(enters):
        raise FileRefused(f"{name}: its pipeline enters at step {enters}, after this batch's step {d.step} (O189 (3))")


def _kind(heads: Sequence[tuple[Path, Mapping[str, Any]]]) -> str:
    steps: list[str] = sorted({h["step"] for _, h in heads})
    if len(steps) != 1:
        raise FileRefused(f"the runs are of {steps}: score one R&D step's batches, or panel runs, at a time")
    if steps[0] not in (*runset.R_AND_D, PANEL):
        raise FileRefused(f"step {steps[0]} is the final test's, scored by its own step (plan step 6)")
    return steps[0]


def _names(read: Sequence[tuple[Path, Mapping[str, Any], Any]]) -> dict[str, str]:
    digests: dict[str, str] = {}
    for path, head, _ in read:
        name = str(_at(head["provenance"], "pipeline_name", str, path.name))
        if digests.setdefault(name, head["pipeline"]["digest"]) != head["pipeline"]["digest"]:
            raise FileRefused(f"{path.name}: two pipelines are named {name!r} in these runs; score them apart")
    return digests


def load(
    paths: Sequence[Path],
    meta: Mapping[str, Mapping[str, Any]],
    *,
    now: Mapping[str, Any],
    rescore_on_this_tree: bool,
) -> RunSet:
    """Every sample of one run set, re-derived."""
    read = [(p, *records.read_run(p)) for p in paths]  # a file passed twice is read twice and refused below
    kind = _kind([(p, h) for p, h, _ in read])
    digests = _names(read)
    inst_sha = instrument.load_instrument().sha256
    out: dict[SampleKey, tuple[str, Outcome]] = {}
    incomplete: dict[str, int] = {}
    moved: dict[str, tuple[str, ...]] = {}
    shows: dict[str, str] = {}
    for path, head, samples in read:
        prov = head["provenance"]
        if _at(prov, "instrument_sha256", str, path.name) != inst_sha and kind != PANEL:
            raise FileRefused(f"{path.name} was drawn by another instrument than this tree's (O186, W-1)")
        d, missing = _check_draw(head, samples, path.name)
        if missing:
            incomplete[path.name] = missing
        r = rescore.replay_for(head, path.name)
        found = drift(prov, now, runset.parsed_files(r.entry))
        if found and not (rescore_on_this_tree or kind == PANEL):
            raise FileRefused(f"{path.name} was run on another tree ({found}); rescore on this one only on purpose")
        if found:
            moved[path.name] = tuple(found)
        batch = None if kind == PANEL else d.record["batch"]
        _check_step(head, d, path.name)
        if kind == PANEL:
            shows[prov["pipeline_name"]] = d.record["for_step"]
        for n, rec in enumerate(samples, start=2):
            key = SampleKey(**rec["key"])
            if key in out:
                raise FileRefused(f"{path.name} and {out[key][0]} both hold {key} (O187, N4)")
            where = f"{path.name} line {n}"
            o = outcomes.outcome(
                rec, rescore.rederive(r, rec, meta[key.prompt_id], where), meta[key.prompt_id],
                name=prov["pipeline_name"], batch=batch,
            )  # fmt: skip
            out[key] = (path.name, o)
    outs = tuple(out[k][1] for k in sorted(out))
    return RunSet(kind, outs, digests, dict(sorted(incomplete.items())), moved, dict(sorted(shows.items())))


def dev_meta() -> dict[str, dict[str, Any]]:
    """Every dev prompt's stage 1 row by id: the rows the draws take and M2's flags read."""
    return {p["id"]: p for p in prompts.tuning_pool()}
