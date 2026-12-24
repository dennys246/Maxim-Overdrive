"""The need-name lint (bodies.md §8.2, §8.4): planting the test-only need's name in a consumer turns it red; the need's
own module and the tests may name it. The probe's files are planted as shipped ones, in memory, so the real tree's
check reads only ``data/needs/``."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.test_lint_standards import _load

ROOT = Path(__file__).resolve().parents[1]
check_need_names = _load("lint_need_names").check_need_names

PROBE = (ROOT / "tests" / "fixtures" / "needs" / "probe.yaml").read_text()
COUPLING = (ROOT / "tests" / "fixtures" / "needs" / "couplings" / "probe_coupling.yaml").read_text()
SHIPPED = {"data/needs/probe.yaml": PROBE, "data/needs/couplings/probe_coupling.yaml": COUPLING}


@pytest.mark.parametrize(
    "name",
    [
        "probe",
        "probe_coupling",
        "level",
        "draw",
        "capacity",
        "probe.level",
        "probe.draw",
        "probe.draw.sum",
        "probe.capacity",
        "probe.period.ticks",
    ],
)
def test_a_consumer_that_names_a_shipped_need_fails(name):
    planted = {**SHIPPED, "src/simcore/core/body/part.py": f"X = {name!r}\n"}
    (finding,) = check_need_names(planted)
    assert finding.startswith("src/simcore/core/body/part.py:1: names need"), finding


def test_a_plant_input_written_as_a_bare_name_is_still_a_name_the_lint_holds():
    # Trust N-3 (PR 3a's review): `[capacity]` for `[{name: capacity}]` raised a TypeError in the lint, not a finding.
    bare = {**SHIPPED, "data/needs/probe.yaml": PROBE.replace("[{name: capacity}]", "[capacity]")}
    assert bare["data/needs/probe.yaml"] != PROBE
    (finding,) = check_need_names({**bare, "src/simcore/core/body/part.py": "X = 'capacity'\n"})
    assert "names need 'probe'" in finding


def test_a_script_is_a_consumer_too():
    assert check_need_names({**SHIPPED, "scripts/report.py": "X = 'probe.level'\n"})


def test_the_need_s_own_module_and_the_tests_may_name_it():
    allowed = {
        **SHIPPED,
        "src/simcore/core/body/needs/probe.py": "X = 'probe.level'\n",
        "tests/test_probe.py": "X = 'probe'\n",
    }
    assert check_need_names(allowed) == []


def test_another_need_s_module_may_not_name_it():
    assert check_need_names({**SHIPPED, "src/simcore/core/body/needs/warmth.py": "X = 'probe.level'\n"})


def test_a_file_the_lint_can_t_parse_is_a_finding():
    (finding,) = check_need_names({**SHIPPED, "src/simcore/core/x.py": "def (\n"})
    assert "can't parse" in finding


def test_with_no_shipped_need_there_is_nothing_to_hold():
    assert check_need_names({"src/simcore/core/x.py": "X = 'probe'\n"}) == []


def test_the_tree_names_no_shipped_need():
    files = {
        p.relative_to(ROOT).as_posix(): p.read_text()
        for top in ("data/needs", "src", "scripts")
        for p in (ROOT / top).rglob("*")
        if p.suffix in {".py", ".yaml"} and "__pycache__" not in p.parts
    }
    assert check_need_names(files) == []
