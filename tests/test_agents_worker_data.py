"""``data/agents/`` (checklists "Formats and data" ST-S5, "Provenance of to verify values" TB-S6; agents part 2): each
file loads through its gate, every value carries a provenance tag, a shipped file holds no ``to_verify``, and the
rules across the files hold. Each format's field-by-field rejections are ``tests/test_formats.py``'s, generated from
its schema; this module holds the rules a schema can't state, each with its plant."""

from __future__ import annotations

import shutil
from pathlib import Path

import pytest
import yaml

from simcore.adapters.agent_files import (
    AGENT_FILES,
    load_agent_data,
    load_agent_streams,
    load_thought_budget,
    load_worker_limits,
)
from simcore.adapters.loaders import existing_directory
from simcore.core.agent_data import AgentData, StreamKeys, ThoughtBudget, WorkerLimits
from simcore.core.refusals import RefusalCode, Refused

ROOT = Path(__file__).resolve().parents[1]
SHIPPED = ROOT / "data" / "agents"


def _copy(tmp_path: Path) -> Path:
    shutil.copytree(SHIPPED, tmp_path / "agents")
    return tmp_path / "agents"


def _edit(directory: Path, name: str, edit) -> None:
    path = directory / name
    doc = yaml.safe_load(path.read_text())
    edit(doc)
    path.write_text(yaml.safe_dump(doc))


def _load(directory: Path) -> AgentData:
    return load_agent_data(existing_directory(directory, ["."], "agent data"))


def test_the_shipped_agent_data_loads_and_holds_no_value_to_verify():
    data = _load(SHIPPED)
    assert data.unverified() == ()
    assert sorted(p.name for p in SHIPPED.iterdir()) == sorted(AGENT_FILES)


@pytest.mark.parametrize(
    ("name", "edit", "named"),
    [
        ("worker.yaml", lambda d: d["provenance"]["open_files"].update(tag="to_verify"), "worker.open_files"),
        (
            "thought_budget.yaml",
            lambda d: d["provenance"]["agent_home_bytes"].update(tag="to_verify"),
            "thought_budget.agent_home_bytes",
        ),
        (
            "streams.yaml",
            lambda d: d["streams"]["speed_trait"]["provenance"]["key"].update(tag="to_verify"),
            "streams.speed_trait",
        ),
    ],
)
def test_a_planted_to_verify_value_is_named_so_the_shipped_check_goes_red(tmp_path, name, edit, named):
    # TB-S6: the loader reads to_verify (a fixture may hold one); the shipped check above refuses it.
    directory = _copy(tmp_path)
    _edit(directory, name, edit)
    assert _load(directory).unverified() == (named,)


def test_a_value_with_no_provenance_tag_is_refused(tmp_path):
    directory = _copy(tmp_path)
    _edit(directory, "worker.yaml", lambda d: d["provenance"].pop("open_files"))
    with pytest.raises(Refused) as e:
        load_worker_limits(directory / "worker.yaml")
    assert e.value.code is RefusalCode.MISSING_FIELD


@pytest.mark.parametrize("name", ["a:b", "percept:noise", ":", "x:"])
def test_a_stream_name_holding_a_colon_is_refused_as_bad_identity_key(tmp_path, name):
    # step 3b (npcs_and_sem §3.4): Maxim seeds f"{base_seed}:{agent_id}", so a ':' would make two streams one
    directory = _copy(tmp_path)
    _edit(directory, "streams.yaml", lambda d: d["streams"].update({name: d["streams"]["speed_trait"]}))
    with pytest.raises(Refused) as e:
        load_agent_streams(directory / "streams.yaml")
    assert e.value.code is RefusalCode.BAD_IDENTITY_KEY


def test_two_streams_sharing_a_key_are_refused(tmp_path):
    directory = _copy(tmp_path)
    _edit(directory, "streams.yaml", lambda d: d["streams"]["speed_trait"].update(key=1))
    with pytest.raises(Refused) as e:
        load_agent_streams(directory / "streams.yaml")
    assert e.value.code is RefusalCode.DUPLICATE_ID


def test_a_file_size_limit_at_or_below_the_home_budget_is_refused(tmp_path):
    directory = _copy(tmp_path)
    home = load_thought_budget(directory / "thought_budget.yaml").agent_home_bytes
    _edit(directory, "worker.yaml", lambda d: d.update(file_size_bytes=home))
    with pytest.raises(Refused, match="above its home budget") as e:
        _load(directory)
    assert e.value.code is RefusalCode.OUT_OF_RANGE


def test_a_continuation_body_larger_than_the_home_is_refused(tmp_path):
    directory = _copy(tmp_path)
    _edit(directory, "thought_budget.yaml", lambda d: d.update(agent_home_bytes=2**20, continuation_body_bytes=2**21))
    with pytest.raises(Refused, match="must fit in the agent home") as e:
        load_thought_budget(directory / "thought_budget.yaml")
    assert e.value.code is RefusalCode.OUT_OF_RANGE


@pytest.mark.parametrize(
    "build",
    [
        lambda: WorkerLimits(63, 2**30, 2**30),
        lambda: WorkerLimits(256, True, 2**30),
        lambda: ThoughtBudget(2**20 - 1, 1024),
        lambda: StreamKeys({"a": -1}),
        lambda: StreamKeys({"a:b": 1}),
    ],
)
def test_a_hand_built_value_is_held_to_its_files_rules(build):
    with pytest.raises(Refused):
        build()


def test_a_stream_the_file_does_not_list_is_refused():
    keys = StreamKeys({"percept_noise": 1})
    assert keys.key("percept_noise") == 1
    with pytest.raises(Refused) as e:
        keys.key("speed_trait")
    assert e.value.code is RefusalCode.UNKNOWN_KIND
    with pytest.raises(Refused) as e:
        keys.key("a:b")
    assert e.value.code is RefusalCode.BAD_IDENTITY_KEY
