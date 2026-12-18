"""Stage 1c's R&D pipelines (``pipelines.yaml``, ``specgen1c-pipelines`` v1; brief §2, §9; plan step 5): each entry,
read strictly; the sample setting it makes; and the run header's pipeline block, whose mechanisms are derived from
that setting (O181), never copied from the file.

An entry's ``t2`` picks the code path: stage 1b's loop alone (``alone``) or T2's list and geometry call (``t2``), with
T3's rounds as ``t3`` says. T3 without T2 is refused: its caller is built only if T2 is dropped (O182).
"""

from __future__ import annotations

import functools
import re
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import protocol  # stage 1's, read-only
from specgen1b.arms import ARMS
from specgen1b.instrument import load_instrument as load_instrument_1b
from specgen1b.pack import Pack, read_pack
from specgen1b.strict import FileRefused, exact_keys, read_yaml_mapping, version

from specgen1c import STAGE1B, alone, host, records, request, t2
from specgen1c.draws import R_AND_D
from specgen1c.engine import engine
from specgen1c.parts import PACK_5
from specgen1c.texts import TEXTS_5, read_texts
from specgen1c.view import VERSIONS as VIEWS

HERE = Path(__file__).resolve().parent
PIPELINES = HERE / "pipelines.yaml"
FORMAT, VERSION = "specgen1c-pipelines", 2  # v2: each entry names its step (O189 (3))
PACKS = {4: STAGE1B / "packs" / "pack_04.yaml", 5: PACK_5}
NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")
ENTRY_KEYS = {"what", "step", "pack", "arm", "model", "engine", "thinking", "t2", "t3", "view"}

Setting = alone.Setting | t2.Setting


@dataclass(frozen=True)
class Entry:
    name: str
    what: str
    step: str  # the R&D step it enters at: its panel run shows there, its batches run from there (O189 (3))
    pack: int
    arm: str
    model: str
    engine: str
    thinking: bool
    t2: bool
    t3: bool
    view: str | None


def _check_values(raw: Mapping[str, Any], what: str, models: Mapping[str, Any]) -> None:
    if not (isinstance(raw["what"], str) and raw["what"].strip()):
        raise FileRefused(f"{what}: what is text")
    if raw["step"] not in R_AND_D:
        raise FileRefused(f"{what}: step is the R&D step it enters at, one of {list(R_AND_D)}")
    if type(raw["pack"]) is not int or raw["pack"] not in PACKS:
        raise FileRefused(f"{what}: pack is one of {sorted(PACKS)}")
    known = isinstance(raw["arm"], str) and isinstance(raw["model"], str)  # typed first (review TD-2)
    if not (known and raw["arm"] in ARMS and raw["model"] in models):
        raise FileRefused(f"{what}: arm is one of stage 1b's arms and model one of arms.yaml's {sorted(models)}")
    if ARMS[raw["arm"]].hosted:
        raise FileRefused(f"{what}: R&D runs local arms only (brief §7); hosted arms are the final test's (AW-2)")
    engine(raw["engine"])  # refused unless engine.yaml has it
    if not all(type(raw[k]) is bool for k in ("thinking", "t2", "t3")):
        raise FileRefused(f"{what}: engine is an engine.yaml entry; thinking, t2 and t3 are flags")


def _check_mechanisms(raw: Mapping[str, Any], what: str) -> None:
    if raw["t3"] and not raw["t2"]:
        raise FileRefused(f"{what}: T3 runs under T2 only; its caller without T2 is built only if T2 is dropped (O182)")
    if raw["t2"] and raw["pack"] != 5:
        raise FileRefused(f"{what}: T2 reads texts_05.yaml, written beside pack 5")
    if (raw["view"] in VIEWS) if raw["t3"] else (raw["view"] is None):
        return
    raise FileRefused(f"{what}: the view is one of {list(VIEWS)} under T3, and null without it")


def _entry(name: object, raw: object, models: Mapping[str, Any]) -> Entry:
    if not (isinstance(name, str) and NAME.fullmatch(name)):
        raise FileRefused(f"pipelines.yaml: a pipeline's name is lower-case letters, digits and dashes, not {name!r}")
    what = f"pipelines.yaml: {name}"
    if not isinstance(raw, dict):
        raise FileRefused(f"{what}: a mapping is required")
    exact_keys(raw, ENTRY_KEYS, what)
    if not isinstance(raw["engine"], str):
        raise FileRefused(f"{what}: engine is an engine.yaml entry's name")
    _check_values(raw, what, models)
    _check_mechanisms(raw, what)
    return Entry(name=name, **raw)


def entry(name: str, raw: Mapping[str, Any]) -> Entry:
    """One entry held to every check ``pipelines.yaml``'s are, for an entry rebuilt from a run's header (the
    scorer's, ``rescore.entry``), so a header names only a pipeline this file could."""
    return _entry(name, dict(raw), protocol.load_arms()["engine"]["models"])


def read_pipelines(path: Path) -> dict[str, Entry]:
    raw = read_yaml_mapping(path)
    exact_keys(raw, {"format", "version", "pipelines"}, path.name)
    if raw["format"] != FORMAT:
        raise FileRefused(f"{path.name}: format {raw['format']!r} isn't {FORMAT!r}")
    version(raw, VERSION, path.name)
    entries = raw["pipelines"]
    if not isinstance(entries, dict) or not entries:
        raise FileRefused(f"{path.name}: pipelines is a mapping of at least one entry")
    models = protocol.load_arms()["engine"]["models"]
    return {name: _entry(name, e, models) for name, e in entries.items()}


@functools.cache
def load_pipelines() -> dict[str, Entry]:
    return read_pipelines(PIPELINES)


def pipeline(name: str) -> Entry:
    entries = load_pipelines()
    if name not in entries:
        raise FileRefused(f"pipelines.yaml has no {name!r}; it has {sorted(entries)}")
    return entries[name]


def pack_of(e: Entry) -> Pack:
    return read_pack(PACKS[e.pack], load_instrument_1b())


def setting(e: Entry, *, post: host.Post, clock: host.Clock) -> Setting:
    """The sample setting an entry selects, its calls made through ``post`` and timed by ``clock``."""
    arms_yaml, pack, inst = protocol.load_arms(), pack_of(e), load_instrument_1b()
    eng, decoding, arm = engine(e.engine), request.decoding(arms_yaml, thinking=e.thinking), ARMS[e.arm]
    if not e.t2:
        return alone.Setting(
            post=post, clock=clock, engine=eng, decoding=decoding, pack=pack, arm=arm, inst=inst, arms_yaml=arms_yaml
        )
    # Without T3 the setting still names a view, which nothing shows and the mechanisms leave out (t2.mechanisms).
    return t2.Setting(
        post=post, clock=clock, engine=eng, decoding=decoding, pack=pack, texts=read_texts(TEXTS_5, pack), arm=arm,
        inst=inst, arms_yaml=arms_yaml, rounds=e.t3, view=e.view or next(iter(VIEWS)),
    )  # fmt: skip


def mechanisms(s: Setting) -> dict[str, Any]:
    """The mechanisms the setting's calls run (O181): stage 1b's loop alone by one function, T2's by another."""
    return alone.mechanisms() if isinstance(s, alone.Setting) else t2.mechanisms(s)


def block(e: Entry, s: Setting) -> dict[str, Any]:
    """The run header's pipeline block for samples ``s`` makes (``records.pipeline``)."""
    return records.pipeline(
        pack=s.pack.sha256, texts=records.text_hashes(), model=e.model, arm=e.arm, decoding=s.decoding,
        engine=s.engine.digest(), mechanisms=mechanisms(s), step=e.step,
    )  # fmt: skip


def run_sample(s: Setting, *, row: Mapping[str, Any], seed: int) -> tuple[tuple[dict[str, Any], ...], int | None]:
    """One sample on the path the setting selects: its calls and the scored call's index."""
    if isinstance(s, alone.Setting):
        a = alone.run_sample(s, row=row, seed=seed)
        return a.calls, a.scored
    b = t2.run_sample(s, row=row, seed=seed)
    return b.calls, b.scored
