"""Stage 1c's run records (brief §9): ``specgen1c-run`` v1, one JSON-lines file per run, a versioned header line,
then one sample per line with its key, as stage 1b's ``records.py`` does it. The file is the truth and is never
regenerated.

- **A sample's key** is (step, ``final`` or ``panel``, pipeline, prompt-set hash, prompt, seed). ``pipeline`` is the
  digest of the pack, texts, model, arm, decoding, engine configuration and mechanisms, which the header holds and the
  reader re-derives. The mechanisms (O181) are T2, T3 and the view T3 shows: two pipelines that differ only in a
  mechanism are two pipelines. The reader holds every sample's calls to them: a list call exactly under T2, a round
  only under T3. That T3's rounds ran where they should and showed the named view is the scorer's check (plan step 5).
  Each identity is a content hash, so an edited file is another pipeline or set, never the same key: the prompt set
  and the pack are the SHA-256 of their file's bytes in hex, the scheme stage 1b's frozen instrument records the
  prompts in (``freeze.py``) and names a pack by (``Pack.sha256``); the engine configuration, an entry of a file, is
  the ``sha256/c14n-1:`` digest of its mapping.
- **Every call** is recorded with its role (list, geometry, round k), attempt, seed, the digest of the messages it
  sent, its reply and its thinking text apart, its finish, any context overflow, its tokens and its wall time; its
  seed must be the schedule's (``seeds.call_seed``). Calls may carry more (the loop's verdicts), which the scorer
  re-derives and never trusts.
- **The calls run in the schedule's order:** list attempts, then geometry attempts, then rounds; attempts from 0 and
  rounds from 1, each the next, so no two calls share a seed; a round only after a geometry call.
- **The scored object** is named by its call's index: a geometry call or a round. A sample whose list never passed
  made list calls and no geometry call, and names none (``null``): it fails M1 (brief §4). No other sample is null.

What the header's ``provenance`` holds (the frozen instrument, trees, lock, weights) is the runner's step to fix
(stage1c_plan.md); this reader holds it to a mapping.
"""

from __future__ import annotations

import copy
import hashlib
import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, TypeGuard

from specgen1b.strict import FileRefused, exact_keys, read_jsonl

from simcore.core.digest import check_digest, digest
from simcore.core.refusals import Refused
from specgen1c.draws import R_AND_D
from specgen1c.feedback import FEEDBACK, SENTENCES_1B
from specgen1c.request import DECODING_KEYS
from specgen1c.request import check_decoding as check_decoding_request
from specgen1c.seeds import BASE_SEEDS, GEOMETRY, LIST, ROLES, ROUND, SCHEDULE, SeedRefused, call_seed
from specgen1c.texts import TEXTS_5
from specgen1c.view import VERSIONS as VIEWS

FORMAT, VERSION = "specgen1c-run", 2  # v2: the pipeline names the step it enters at (O189 (3))
SHA256_HEX = re.compile(r"[0-9a-f]{64}")  # a file's SHA-256, as stage 1b's freeze manifest and Pack.sha256 write it
STEPS = ("P", "T1", "T2", "T3", "T4", "final", "panel")  # P: the pack step (O165); panel: the evolution panel's runs
HEADER_KEYS = {"kind", "format", "version", "step", "pipeline", "prompt_set", "provenance"}
PIPELINE_KEYS = {"digest", "step", "pack", "texts", "model", "arm", "decoding", "engine", "mechanisms"}
MECHANISM_KEYS = {"t2", "t3", "view"}  # O181
SAMPLE_KEYS = {"kind", "version", "key", "prompt", "calls", "scored"}
KEY_KEYS = {"step", "pipeline", "prompt_set", "prompt_id", "seed"}
PROMPT_KEYS = {"stratum", "family", "seen"}
CALL_KEYS = {
    "role", "round", "attempt", "seed", "messages_digest", "raw", "reasoning", "finish", "context_overflow",
    "reasoning_chars", "prompt_tokens", "completion_tokens", "wall_s",
}  # fmt: skip


@dataclass(frozen=True, order=True)
class SampleKey:
    step: str
    pipeline: str
    prompt_set: str
    prompt_id: str
    seed: int

    def record(self) -> dict[str, Any]:
        return asdict(self)


TEXT_FILES = (TEXTS_5, FEEDBACK, SENTENCES_1B)  # stage 1c's text files, all named whether an arm reads them or not


def text_hashes() -> dict[str, str]:
    """Each text file's name and the SHA-256 of its bytes, as a run's pipeline holds them (delta 2, D2-1): every
    runner gets them here, so none can leave one out."""
    return {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in TEXT_FILES}


def pipeline(
    *,
    pack: str,
    texts: Mapping[str, str],
    model: str,
    arm: str,
    decoding: Mapping[str, Any],
    engine: str,
    mechanisms: Mapping[str, Any],
    step: str,
) -> dict[str, Any]:
    """The header's pipeline block: its parts and their digest, the key's ``pipeline``. ``texts`` maps each of stage
    1c's text files (``TEXT_FILES``) to its SHA-256, read by the arm's calls or not, so an edit to any of them is
    another pipeline (brief §9; delta 1, N5): one fixed set no runner can trim, at the cost of splitting a pipeline
    on an edit to a file it never read (delta 3, F2). ``mechanisms`` is the sample setting's own
    (``t2.mechanisms``), so it names what the calls ran (O181). ``step`` is the R&D step the pipeline enters at, inside
    the digest, so a panel run shows at its pipeline's step only (O189 (3))."""
    copied = dict(decoding) if isinstance(decoding, Mapping) else decoding
    check_decoding(copied, "pipeline()")  # a writer refuses the block the reader would (review T-SF)
    _check_step(step, "pipeline()")
    parts = {"step": step, "pack": pack, "texts": dict(texts), "model": model, "arm": arm, "decoding": copied}
    check_mechanisms(dict(mechanisms), "pipeline()")
    parts["engine"], parts["mechanisms"] = engine, dict(mechanisms)
    return {"digest": digest(parts), **parts}


def header_record(
    *, step: str, pipe: Mapping[str, Any], prompt_set: str, provenance: Mapping[str, Any]
) -> dict[str, Any]:
    """A header holding copies of its parts, never its caller's own mappings (the pipeline's are nested)."""
    head = {"kind": "header", "format": FORMAT, "version": VERSION, "step": step, "pipeline": copy.deepcopy(pipe)}
    return {**head, "prompt_set": prompt_set, "provenance": copy.deepcopy(provenance)}


def prompt_record(prompt: Mapping[str, Any]) -> dict[str, Any]:
    """What a sample keeps of its prompt's stage 1 row: the one builder, which a resume also holds samples to."""
    return {"stratum": prompt["stratum"], "family": prompt.get("family"), "seen": prompt.get("seen")}


def sample_record(
    key: SampleKey, prompt: Mapping[str, Any], calls: Sequence[Mapping[str, Any]], scored: int | None
) -> dict[str, Any]:
    return {
        "kind": "sample",
        "version": VERSION,
        "key": key.record(),
        "prompt": prompt_record(prompt),
        "calls": [dict(c) for c in calls],
        "scored": scored,
    }


def _digest(value: object, what: str) -> None:
    try:
        check_digest(value, what)
    except Refused as exc:
        raise FileRefused(str(exc)) from exc


def _versioned(rec: Mapping[str, Any], kind: str, where: str) -> None:
    if rec.get("kind") != kind:
        raise FileRefused(f"{where}: not a {FORMAT} {kind}")
    if type(rec.get("version")) is not int or rec["version"] != VERSION:
        raise FileRefused(f"{where}: {FORMAT} version {rec.get('version')!r} is not {VERSION}, the only one read here")


def _sha256_hex(v: object) -> bool:
    return isinstance(v, str) and SHA256_HEX.fullmatch(v) is not None


def check_decoding(d: object, name: str) -> None:
    """A decoding names every sampler and whether the model thinks (review W-4): thinking on and off are two
    pipelines, never one digest, and a decoding that leaves thinking out is refused, not read as off."""
    try:
        if not isinstance(d, dict):
            raise ValueError("not a mapping")  # one refusal for both shapes, raised just below
        check_decoding_request(d)
    except ValueError as exc:
        raise FileRefused(f"{name}: the pipeline's decoding holds {list(DECODING_KEYS)}, thinking a flag") from exc


def check_mechanisms(m: object, name: str) -> None:
    """T2 and T3 are flags; the view is one this code renders under T3 and null without it (O181)."""
    if not isinstance(m, dict):
        raise FileRefused(f"{name}: the pipeline's mechanisms are a mapping")
    exact_keys(m, MECHANISM_KEYS, f"{name}: the pipeline's mechanisms")
    if type(m["t2"]) is not bool or type(m["t3"]) is not bool:
        raise FileRefused(f"{name}: the pipeline's t2 and t3 are flags")
    shown = m["view"] in VIEWS if m["t3"] else m["view"] is None
    if not shown:
        raise FileRefused(f"{name}: the view is one of {list(VIEWS)} under T3, and null without it")


def _check_step(step: object, name: str) -> None:
    if step not in R_AND_D:
        raise FileRefused(f"{name}: the pipeline's step is the R&D step it enters at, one of {list(R_AND_D)}")


def _check_pipeline(pipe: Mapping[str, Any], name: str) -> None:
    exact_keys(pipe, PIPELINE_KEYS, f"{name}: pipeline")
    parts = {k: pipe[k] for k in sorted(PIPELINE_KEYS - {"digest"})}
    _check_step(parts["step"], name)
    if not all(isinstance(parts[k], str) for k in ("model", "arm")):
        raise FileRefused(f"{name}: the pipeline's model and arm are text")
    check_decoding(parts["decoding"], name)
    if not _sha256_hex(parts["pack"]):
        raise FileRefused(f"{name}: the pipeline's pack is its file's SHA-256 in hex (Pack.sha256)")
    texts, names = parts["texts"], {path.name for path in TEXT_FILES}
    if not isinstance(texts, dict) or set(texts) != names or not all(_sha256_hex(h) for h in texts.values()):
        raise FileRefused(f"{name}: the pipeline's texts map each of {sorted(names)} to its SHA-256 in hex")
    _digest(parts["engine"], f"{name}: the pipeline's engine")
    check_mechanisms(parts["mechanisms"], name)
    if pipe["digest"] != digest(parts):
        raise FileRefused(f"{name}: the pipeline's digest isn't the digest of its parts")


def check_header(head: Mapping[str, Any], name: str) -> None:
    _versioned(head, "header", f"{name}: header")
    if head.get("format") != FORMAT:
        raise FileRefused(f"{name}: the first line isn't a {FORMAT} header")
    exact_keys(head, HEADER_KEYS, f"{name}: header")
    if head["step"] not in STEPS:
        raise FileRefused(f"{name}: step {head['step']!r} is not one of {list(STEPS)}")
    _check_pipeline(head["pipeline"], name)
    if not _sha256_hex(head["prompt_set"]):
        raise FileRefused(f"{name}: prompt_set is the prompt file's SHA-256 in hex, as the frozen instrument holds it")
    if not isinstance(head["provenance"], dict):
        raise FileRefused(f"{name}: provenance is a mapping")


def _whole(v: object) -> TypeGuard[int]:
    return type(v) is int


def _count(v: object) -> bool:
    return v is None or (_whole(v) and v >= 0)


def _text_or_none(v: object) -> bool:
    return v is None or isinstance(v, str)


def _check_call_values(c: Mapping[str, Any], where: str) -> None:
    if not (isinstance(c["raw"], str) and _text_or_none(c["reasoning"]) and _text_or_none(c["finish"])):
        raise FileRefused(f"{where}: raw is text, reasoning and finish text or null")
    if type(c["context_overflow"]) is not bool:
        raise FileRefused(f"{where}: context_overflow is a flag")
    if not all(_count(c[k]) for k in ("prompt_tokens", "completion_tokens")):
        raise FileRefused(f"{where}: token counts are whole numbers or null")
    if type(c["reasoning_chars"]) is not int or c["reasoning_chars"] != len(c["reasoning"] or ""):
        raise FileRefused(f"{where}: reasoning_chars is the length of reasoning")  # review N3, delta W-6
    wall = c["wall_s"]
    if not (wall is None or (isinstance(wall, (int, float)) and not isinstance(wall, bool) and math.isfinite(wall))):
        raise FileRefused(f"{where}: wall_s is a finite number or null")
    _digest(c["messages_digest"], f"{where}: messages_digest")


def check_call(c: object, base_seed: int, where: str) -> None:
    """One call: its keys, its values, and its seed the schedule's for its role, attempt and round."""
    if not isinstance(c, dict) or not set(c) >= CALL_KEYS:
        raise FileRefused(f"{where}: a call is a mapping holding {sorted(CALL_KEYS)}")
    if c["role"] not in ROLES:
        raise FileRefused(f"{where}: role {c['role']!r} is not one of {list(ROLES)}")
    try:
        seed = call_seed(base_seed, c["role"], attempt=c["attempt"], round_k=c["round"])
    except SeedRefused as exc:
        raise FileRefused(f"{where}: {exc}") from exc
    if not _whole(c["seed"]) or c["seed"] != seed:
        raise FileRefused(f"{where}: seed {c['seed']!r} is not the schedule's {seed}")
    _check_call_values(c, where)


def _check_schedule(calls: Sequence[Mapping[str, Any]], where: str) -> None:
    """The calls in the schedule's order (``SCHEDULE``), each role's attempts from 0 and rounds from 1, each the next
    (so no (role, attempt, round) repeats), and a round only after a geometry call (``check_call`` checked each)."""
    made = {role: 0 for role in SCHEDULE}
    for i, c in enumerate(calls):
        role = c["role"]
        later = [r for r in SCHEDULE[SCHEDULE.index(role) + 1 :] if made[r]]
        if later:
            raise FileRefused(f"{where} call {i}: a {role} call after a {later[0]} call, out of the schedule's order")
        if role == ROUND and not made[GEOMETRY]:
            raise FileRefused(f"{where} call {i}: a round with no geometry call before it")
        step, first = (c["round"], 1) if role == ROUND else (c["attempt"], 0)
        if step != first + made[role]:
            raise FileRefused(f"{where} call {i}: {role} {step}, where {first + made[role]} is the next")
        made[role] += 1


def _check_scored(calls: Sequence[Mapping[str, Any]], scored: object, where: str) -> None:
    if scored is None:
        if any(c["role"] == GEOMETRY for c in calls) or not any(c["role"] == LIST for c in calls):
            raise FileRefused(f"{where}: only a sample whose list never passed (list calls, no geometry) names none")
        return
    if not (_whole(scored) and 0 <= scored < len(calls)):
        raise FileRefused(f"{where}: scored is a call's index or null")
    if calls[scored]["role"] not in (GEOMETRY, ROUND):
        raise FileRefused(f"{where}: the scored object is a geometry call's or a round's, not a list's")


def _check_key(rec: Mapping[str, Any], where: str) -> SampleKey:
    exact_keys(rec["key"], KEY_KEYS, f"{where}: key")
    key = rec["key"]
    texts = all(isinstance(key[k], str) for k in ("step", "pipeline", "prompt_set", "prompt_id"))
    if not (texts and _whole(key["seed"]) and 0 <= key["seed"] < BASE_SEEDS):
        raise FileRefused(f"{where}: a key is four texts and a whole-number base seed below {BASE_SEEDS}")
    exact_keys(rec["prompt"], PROMPT_KEYS, f"{where}: prompt")
    prompt = rec["prompt"]
    if not (
        isinstance(prompt["stratum"], str)
        and _text_or_none(prompt["family"])
        and (prompt["seen"] is None or type(prompt["seen"]) is bool)
    ):
        raise FileRefused(f"{where}: the prompt's stratum, family and seen are text, text or null, a flag or null")
    return SampleKey(**key)


def check_sample(rec: Mapping[str, Any], where: str) -> SampleKey:
    _versioned(rec, "sample", where)
    exact_keys(rec, SAMPLE_KEYS, where)
    key = _check_key(rec, where)
    calls = rec["calls"]
    if not isinstance(calls, list):
        raise FileRefused(f"{where}: calls is a list")
    for i, c in enumerate(calls):
        check_call(c, key.seed, f"{where} call {i}")
    _check_schedule(calls, where)
    _check_scored(calls, rec["scored"], where)
    return key


def check_mechanisms_ran(calls: Sequence[Mapping[str, Any]], mechanisms: Mapping[str, Any], where: str) -> None:
    """A sample made a list call exactly when its pipeline has T2, and a round only when it has T3 (O181; the
    schedule check puts a list call first). A T3 sample may make no round (its scored attempt failed M1): whether it
    should have, and which view its rounds showed, only the scorer can tell (plan step 5)."""
    roles = [c["role"] for c in calls]
    if mechanisms["t2"] != (LIST in roles):
        raise FileRefused(f"{where}: a sample makes a list call exactly when its pipeline has T2")
    if ROUND in roles and not mechanisms["t3"]:
        raise FileRefused(f"{where}: a round in a sample whose pipeline has no T3")


def read_run(path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """A run file's header and samples, refused unless every line is this format's, every sample is the header's
    run (its step, pipeline and prompt set) and each key appears once."""
    rows = read_jsonl(path)
    if not rows:
        raise FileRefused(f"{path.name} is empty")
    head, samples = rows[0], rows[1:]
    check_header(head, path.name)
    seen: set[SampleKey] = set()
    for n, rec in enumerate(samples, start=2):
        key = check_sample(rec, f"{path.name} line {n}")
        if (key.step, key.pipeline, key.prompt_set) != (head["step"], head["pipeline"]["digest"], head["prompt_set"]):
            raise FileRefused(f"{path.name} line {n}: a sample of another run")
        check_mechanisms_ran(rec["calls"], head["pipeline"]["mechanisms"], f"{path.name} line {n}")
        if key in seen:
            raise FileRefused(f"{path.name} line {n}: {key} appears twice")
        seen.add(key)
    return head, samples
