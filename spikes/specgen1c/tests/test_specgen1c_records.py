"""``specgen1c-run`` v1 (brief §9): a header, then keyed samples whose calls carry the schedule's seeds and name their
scored object. Every refusal path of the reader is tested."""

from __future__ import annotations

import copy
import hashlib
from pathlib import Path
from typing import Any

import pytest
from specgen1b.strict import FileRefused, write_jsonl
from specgen1c import records
from specgen1c.records import SampleKey, header_record, pipeline, read_run, sample_record

from simcore.core.digest import digest

ENGINE = digest({"name": "engine-2", "context": 16384})  # an engine configuration's c14n digest
TEXTS = {"texts_05.yaml": "c" * 64, "feedback.yaml": "d" * 64, "sentences_1b.yaml": "e" * 64}
MECH = {"t2": True, "t3": True, "view": "view-1"}  # O181: T2 and T3, rounds showing view-1
DECODING = {"temperature": 0.7, "top_k": 0, "top_p": 1.0, "min_p": 0.0, "repeat_penalty": 1.0, "thinking": False}


def _pipe(mechanisms: dict[str, Any]) -> dict[str, Any]:
    return pipeline(
        pack="a" * 64, texts=TEXTS, model="R", arm="B3", decoding=DECODING, engine=ENGINE,
        mechanisms=mechanisms, step="P",
    )  # fmt: skip


PIPE = _pipe(MECH)
PROMPTS = "b" * 64  # the prompt file's SHA-256, as the frozen instrument holds it
KEY = SampleKey("T2", PIPE["digest"], PROMPTS, "p1", 7)


def _call(role: str, seed: int, *, attempt: int = 0, round_k: int | None = None) -> dict[str, Any]:
    return {
        "role": role, "round": round_k, "attempt": attempt, "seed": seed, "messages_digest": digest([role, seed]),
        "raw": "{}", "reasoning": None, "finish": "stop", "context_overflow": False, "reasoning_chars": 0,
        "prompt_tokens": 100, "completion_tokens": 20, "wall_s": 1.5, "klass": "accepted",
    }  # fmt: skip


CALLS = [
    _call("list", 10007),
    _call("list", 10107, attempt=1),
    _call("geometry", 7),
    _call("round", 21007, round_k=1),
]
PROMPT = {"stratum": "possible", "family": "seating", "seen": None}


def _write(tmp_path: Path, head: dict[str, Any], samples: list[dict[str, Any]]) -> Path:
    path = tmp_path / "run.jsonl"
    write_jsonl(path, [head, *samples])
    return path


def _head() -> dict[str, Any]:
    return header_record(step="T2", pipe=PIPE, prompt_set=PROMPTS, provenance={"instrument": "x"})


def _sample(calls: list[dict[str, Any]] = CALLS, scored: int | None = 3, key: SampleKey = KEY) -> dict[str, Any]:
    return sample_record(key, PROMPT, calls, scored)


def test_a_run_file_round_trips_and_its_key_is_the_briefs(tmp_path: Path) -> None:
    other = SampleKey("T2", PIPE["digest"], PROMPTS, "p2", 7)
    no_list = _sample([_call("list", 10007), _call("list", 10107, attempt=1)], None, other)  # the list never passed
    head, samples = read_run(_write(tmp_path, _head(), [_sample(), no_list]))
    assert head["pipeline"]["digest"] == digest(
        {k: PIPE[k] for k in ("step", "pack", "texts", "model", "arm", "decoding", "engine", "mechanisms")}
    )
    assert [s["key"] for s in samples] == [KEY.record(), other.record()]
    assert list(KEY.record()) == ["step", "pipeline", "prompt_set", "prompt_id", "seed"]
    assert samples[1]["scored"] is None


def _edit_head(path: list[Any], value: Any) -> Any:
    def edit(head: dict[str, Any], samples: list[dict[str, Any]]) -> None:
        node: Any = head
        for k in path[:-1]:
            node = node[k]
        node[path[-1]] = value

    return edit


def _one_char_of_thinking(count: object) -> Any:
    """A call whose reasoning is one character and whose reasoning_chars is ``count``: a flag that equals 1 passes a
    length comparison alone (delta, G11)."""

    def edit(head: dict[str, Any], samples: list[dict[str, Any]]) -> None:
        samples[0]["calls"][0]["reasoning"] = "x"
        samples[0]["calls"][0]["reasoning_chars"] = count

    return edit


def _edit_sample(path: list[Any], value: Any) -> Any:
    def edit(head: dict[str, Any], samples: list[dict[str, Any]]) -> None:
        node: Any = samples[0]
        for k in path[:-1]:
            node = node[k]
        if value is _DROP:
            del node[path[-1]]
        else:
            node[path[-1]] = value

    return edit


_DROP = object()


def _calls(*calls: dict[str, Any], scored: int | None = 1) -> Any:
    def edit(head: dict[str, Any], samples: list[dict[str, Any]]) -> None:
        samples[0]["calls"], samples[0]["scored"] = [copy.deepcopy(c) for c in calls], scored

    return edit


@pytest.mark.parametrize(
    ("edit", "match"),
    [
        (_edit_head(["version"], 1), "version 1 is not 2"),
        (_edit_head(["version"], True), "version True is not 2"),
        (_edit_head(["kind"], "sample"), "not a specgen1c-run header"),
        (_edit_head(["format"], "specgen1b-run"), "isn't a specgen1c-run header"),
        (_edit_head(["extra"], 1), "unknown keys"),
        (_edit_head(["step"], "T5"), "step 'T5'"),
        (_edit_head(["pipeline", "extra"], 1), "pipeline: missing keys"),
        (_edit_head(["pipeline", "model"], 3), "are text"),
        (_edit_head(["pipeline", "decoding"], []), "decoding holds"),
        (_edit_head(["pipeline", "model"], "S"), "isn't the digest of its parts"),
        (_edit_head(["prompt_set"], "abc"), "prompt_set is the prompt file's SHA-256"),
        (_edit_head(["prompt_set"], digest({"ids": ["p1"]})), "prompt_set is the prompt file's SHA-256"),
        (_edit_head(["prompt_set"], "B" * 64), "prompt_set is the prompt file's SHA-256"),
        (_edit_head(["prompt_set"], "b" * 64 + "\n"), "prompt_set is the prompt file's SHA-256"),
        (_edit_head(["pipeline", "pack"], "pack_05"), "pack is its file's SHA-256"),
        (_edit_head(["pipeline", "pack"], 5), "pack is its file's SHA-256"),
        (_edit_head(["pipeline", "texts"], []), "texts map each of"),
        (_edit_head(["pipeline", "texts"], {}), "texts map each of"),  # delta 2, D2-1: none may be left out
        (_edit_head(["pipeline", "texts", "feedback.yaml"], "x"), "texts map each of"),
        (_edit_head(["pipeline", "texts", "other.yaml"], "c" * 64), "texts map each of"),
        (_edit_head(["pipeline", "texts", "feedback.yaml"], "f" * 64), "isn't the digest of its parts"),
        (_edit_head(["pipeline", "engine"], "engine-2"), "engine must be a digest"),
        (_edit_head(["provenance"], []), "provenance is a mapping"),
        # O181: the mechanisms, typed and in the digest
        (_edit_head(["pipeline", "mechanisms"], []), "mechanisms are a mapping"),
        (_edit_head(["pipeline", "mechanisms", "thinking"], True), "the pipeline's mechanisms: "),
        (_edit_head(["pipeline", "mechanisms", "t2"], 1), "t2 and t3 are flags"),
        (_edit_head(["pipeline", "mechanisms", "t3"], "yes"), "t2 and t3 are flags"),
        (_edit_head(["pipeline", "mechanisms", "t3"], 1), "t2 and t3 are flags"),  # rulings review E-N1
        (_edit_head(["pipeline", "mechanisms", "view"], "view-2"), "the view is one of"),
        (_edit_head(["pipeline", "mechanisms", "view"], None), "the view is one of"),
        (_edit_head(["pipeline", "mechanisms"], {"t2": True, "t3": False, "view": "view-1"}), "the view is one of"),
        (_edit_head(["pipeline", "mechanisms", "view"], "view-1a"), "isn't the digest of its parts"),
        (_edit_head(["pipeline", "mechanisms", "t3"], False), "the view is one of"),
        (_edit_head(["pipeline", "mechanisms"], {"t2": True, "t3": False, "view": ""}), "the view is one of"),
        (_edit_head(["pipeline", "mechanisms"], {"t2": True, "t3": False, "view": False}), "the view is one of"),
        (_edit_sample(["version"], 1), "version 1 is not 2"),
        (_edit_sample(["kind"], "header"), "not a specgen1c-run sample"),
        (_edit_sample(["extra"], 1), "unknown keys"),
        (_edit_sample(["key", "extra"], 1), "key: missing keys"),
        (_edit_sample(["key", "seed"], 100), "base seed below 100"),
        (_edit_sample(["key", "seed"], "7"), "base seed below 100"),
        (_edit_sample(["key", "prompt_id"], 1), "four texts"),
        (_edit_sample(["prompt", "seen"], "yes"), "stratum, family and seen"),
        (_edit_sample(["prompt", "seen"], 1), "stratum, family and seen"),
        (_edit_sample(["prompt", "seen"], 0.0), "stratum, family and seen"),
        (_edit_sample(["prompt", "extra"], 1), "prompt: missing keys"),
        (_edit_sample(["calls"], {}), "calls is a list"),
        (_edit_sample(["calls", 0], "a call"), "a call is a mapping"),
        (_edit_sample(["calls", 0, "wall_s"], _DROP), "a call is a mapping"),
        (_edit_sample(["calls", 0, "role"], "judge"), "role 'judge'"),
        (_edit_sample(["calls", 0, "seed"], 7), "not the schedule's 10007"),
        (_edit_sample(["calls", 0, "seed"], 10007.0), "not the schedule's 10007"),
        (_edit_sample(["calls", 0, "attempt"], 4), "attempt from 0 to 3"),
        (_edit_sample(["calls", 3, "round"], None), "round from 1 to 3"),
        (_edit_sample(["calls", 0, "raw"], None), "raw is text"),
        (_edit_sample(["calls", 0, "reasoning"], 3), "raw is text"),
        (_edit_sample(["calls", 0, "context_overflow"], 0), "context_overflow is a flag"),
        (_edit_sample(["calls", 0, "prompt_tokens"], -1), "token counts"),
        (_edit_sample(["calls", 0, "reasoning_chars"], True), "the length of reasoning"),
        (_edit_sample(["calls", 0, "reasoning_chars"], None), "the length of reasoning"),
        (_one_char_of_thinking(True), "the length of reasoning"),
        (_one_char_of_thinking(1.0), "the length of reasoning"),
        (_edit_sample(["calls", 0, "reasoning_chars"], 3), "the length of reasoning"),
        (_edit_sample(["calls", 0, "wall_s"], "1"), "wall_s"),
        (_edit_sample(["calls", 0, "wall_s"], True), "wall_s"),
        (_edit_sample(["calls", 0, "messages_digest"], "x"), "messages_digest must be a digest"),
        (_edit_sample(["scored"], None), "only a sample whose list never passed"),
        (_edit_sample(["scored"], 4), "a call's index or null"),
        (_edit_sample(["scored"], True), "a call's index or null"),
        (_edit_sample(["scored"], 0), "not a list's"),
        (_edit_sample(["key", "step"], "T3"), "a sample of another run"),
        (_edit_sample(["key", "pipeline"], "sha256/c14n-1:" + "c" * 64), "a sample of another run"),
        (_edit_sample(["key", "prompt_set"], "c" * 64), "a sample of another run"),
        # the schedule's order (build round 1: Executor SF-3, Trust S3)
        (_calls(CALLS[0], CALLS[2], CALLS[2], CALLS[3]), "geometry 0, where 1 is the next"),
        (_calls(CALLS[1], CALLS[2]), "list 1, where 0 is the next"),
        (_calls(CALLS[0], CALLS[2], _call("round", 23007, round_k=3)), "round 3, where 1 is the next"),
        (_calls(CALLS[0], CALLS[2], CALLS[3], CALLS[3]), "round 1, where 2 is the next"),
        (_calls(CALLS[0], CALLS[3]), "a round with no geometry call before it"),
        (_calls(CALLS[3]), "a round with no geometry call before it"),
        (_calls(CALLS[2], CALLS[0]), "a list call after a geometry call"),
        (_calls(CALLS[0], CALLS[2], CALLS[3], _call("geometry", 107, attempt=1)), "a geometry call after a round"),
        (_calls(scored=None), "only a sample whose list never passed"),
        (_calls(_call("geometry", 7), scored=None), "only a sample whose list never passed"),
    ],
)
def test_the_run_reader_refuses_what_isnt_its_format(tmp_path: Path, edit: Any, match: str) -> None:
    head, samples = _head(), [copy.deepcopy(_sample())]
    edit(head, samples)
    with pytest.raises(FileRefused, match=match):
        read_run(_write(tmp_path, head, samples))


def test_an_empty_file_and_a_repeated_key_are_refused(tmp_path: Path) -> None:
    (tmp_path / "empty.jsonl").write_text("")
    with pytest.raises(FileRefused, match="is empty"):
        read_run(tmp_path / "empty.jsonl")
    with pytest.raises(FileRefused, match="appears twice"):
        read_run(_write(tmp_path, _head(), [_sample(), _sample()]))


def test_a_digest_of_another_scheme_is_refused(tmp_path: Path) -> None:
    head = _head()
    head["pipeline"] = pipeline(
        pack="a" * 64,
        texts=TEXTS,
        model="R",
        arm="B3",
        decoding=DECODING,
        engine="sha512/c14n-1:" + "0" * 64,
        mechanisms=MECH,
        step="P",
    )
    with pytest.raises(FileRefused, match="engine is a sha512/c14n-1 digest"):
        read_run(_write(tmp_path, head, []))
    assert records.STEPS == ("P", "T1", "T2", "T3", "T4", "final", "panel")


def test_a_header_holds_copies_so_editing_it_leaves_the_pipeline_unchanged() -> None:
    head = header_record(step="P", pipe=PIPE, prompt_set=PROMPTS, provenance={"instrument": "x"})
    head["pipeline"]["texts"]["feedback.yaml"] = "f" * 64
    assert PIPE["texts"] == TEXTS


def test_text_hashes_are_the_shipped_files_bytes_and_satisfy_the_reader() -> None:
    hashes = records.text_hashes()
    assert hashes == {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in records.TEXT_FILES}
    assert set(hashes) == {"texts_05.yaml", "feedback.yaml", "sentences_1b.yaml"}
    assert set(hashes) == set(TEXTS)  # the fixture names the same files the runner will


def _run_of(mechanisms: dict[str, Any], calls: list[dict[str, Any]], scored: int | None) -> tuple[Any, Any]:
    """A header whose pipeline has ``mechanisms``, and one sample of it making ``calls``."""
    pipe = _pipe(mechanisms)
    head = header_record(step="T3", pipe=pipe, prompt_set=PROMPTS, provenance={})
    return head, sample_record(SampleKey("T3", pipe["digest"], PROMPTS, "p1", 7), PROMPT, calls, scored)


GEOMETRY_ONLY = [_call("geometry", 7)]
WITH_ROUND = [_call("geometry", 7), _call("round", 21007, round_k=1)]
NO_T2_T3 = {"t2": False, "t3": True, "view": "view-1a"}  # T3 on B3 alone (O182), view-1a


@pytest.mark.parametrize(
    ("mechanisms", "calls", "scored"),
    [
        (MECH, CALLS, 3),
        ({"t2": True, "t3": False, "view": None}, CALLS[:3], 2),
        (NO_T2_T3, WITH_ROUND, 1),
        (NO_T2_T3, GEOMETRY_ONLY, 0),  # T3 makes no round on a sample that failed M1
        ({"t2": False, "t3": False, "view": None}, GEOMETRY_ONLY, 0),
    ],
)
def test_a_sample_makes_the_calls_its_mechanisms_make(
    tmp_path: Path, mechanisms: dict[str, Any], calls: list[dict[str, Any]], scored: int
) -> None:
    head, sample = _run_of(mechanisms, calls, scored)
    assert read_run(_write(tmp_path, head, [sample]))[1] == [sample]


@pytest.mark.parametrize(
    ("mechanisms", "calls", "scored", "match"),
    [
        ({"t2": True, "t3": False, "view": None}, CALLS, 3, "a round in a sample whose pipeline has no T3"),
        ({"t2": False, "t3": False, "view": None}, WITH_ROUND, 1, "a round in a sample whose pipeline has no T3"),
        (NO_T2_T3, CALLS, 3, "makes a list call exactly when its pipeline has T2"),
        (MECH, WITH_ROUND, 1, "makes a list call exactly when its pipeline has T2"),
    ],
)
def test_a_sample_making_calls_its_mechanisms_dont_is_refused(
    tmp_path: Path, mechanisms: dict[str, Any], calls: list[dict[str, Any]], scored: int, match: str
) -> None:
    """O181: two pipelines differing only in a mechanism are told apart by their digest, and a header can't name
    mechanisms its samples' calls contradict."""
    head, sample = _run_of(mechanisms, calls, scored)
    with pytest.raises(FileRefused, match=match):
        read_run(_write(tmp_path, head, [sample]))


def test_every_sample_is_held_to_the_mechanisms_not_only_the_first(tmp_path: Path) -> None:
    """Rulings review E-S1: a second sample's round, in a run without T3, is refused too."""
    head, first = _run_of({"t2": True, "t3": False, "view": None}, CALLS[:3], 2)
    second = sample_record(SampleKey("T3", head["pipeline"]["digest"], PROMPTS, "p2", 7), PROMPT, CALLS, 3)
    with pytest.raises(FileRefused, match="line 3: a round in a sample whose pipeline has no T3"):
        read_run(_write(tmp_path, head, [first, second]))


@pytest.mark.parametrize(
    ("mechanisms", "reason"),
    [
        ({"t2": True, "t3": True, "view": "view-9"}, "the view is one of"),
        ({"t2": True, "t3": False, "view": "view-1"}, "the view is one of"),
        ({"t2": 1, "t3": False, "view": None}, "t2 and t3 are flags"),  # rulings delta D-N1: the flag, not a key
        ({"t2": True, "t3": False}, "mechanisms: "),
    ],
)
def test_a_writer_refuses_a_block_the_reader_would(mechanisms: dict[str, Any], reason: str) -> None:
    """Rulings review T-SF: ``pipeline`` holds its mechanisms to the reader's check before it digests them."""
    with pytest.raises(FileRefused, match=r"pipeline\(\).*" + reason):
        _pipe(mechanisms)


NO_THINKING = {k: v for k, v in DECODING.items() if k != "thinking"}


@pytest.mark.parametrize(
    "decoding",
    [NO_THINKING, {**DECODING, "thinking": 0}, {**DECODING, "seed": 1}, [], "off"],
    ids=["no_thinking", "thinking_not_a_flag", "an_extra_key", "a_list", "text"],
)
def test_a_decoding_that_doesnt_name_thinking_as_a_flag_is_refused_by_writer_and_reader(
    tmp_path: Path, decoding: Any
) -> None:
    """Review W-4: thinking on and off are two pipelines, and a decoding without it is never read as off."""
    with pytest.raises(FileRefused, match="decoding holds"):
        pipeline(
            pack="a" * 64, texts=TEXTS, model="R", arm="B3", decoding=decoding, engine=ENGINE, mechanisms=MECH, step="P"
        )
    head = _head()
    parts = {k: head["pipeline"][k] for k in sorted(records.PIPELINE_KEYS - {"digest"})}
    parts["decoding"] = decoding
    head["pipeline"] = {"digest": digest(parts), **parts}  # a block whose digest is right, so only the decoding fails
    with pytest.raises(FileRefused, match="decoding holds"):
        read_run(_write(tmp_path, head, []))


def test_thinking_on_and_off_are_two_pipeline_digests() -> None:
    on = pipeline(
        pack="a" * 64, texts=TEXTS, model="R", arm="B3", decoding={**DECODING, "thinking": True}, engine=ENGINE,
        mechanisms=MECH, step="P",
    )  # fmt: skip
    assert on["digest"] != PIPE["digest"]
