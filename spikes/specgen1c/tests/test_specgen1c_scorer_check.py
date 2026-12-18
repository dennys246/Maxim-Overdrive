"""Plan step 5's exit test: a fixture run set scores to one digest under two hash seeds, and draws one label set. The
runs are made here with the real provenance (stage 1b's frozen checks and the engine tree, which read git), so the
scorer's children, which read the same tree, find nothing moved; apart from ``test_specgen1c_scorer``, whose
autouse fixture fixes the provenance."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from _runs1c import entry, make_run
from specgen1c import closed, labels

ALL_TIERS = bool(os.environ.get("MAXIM_OVERDRIVE_ALL_TIERS"))  # tests/conftest.py's switch, which the gate sets
SPIKES = Path(__file__).resolve().parents[2]


# The test's record for every process it starts, the shipped scorer's `-m` entry and the children its --check starts:
# Python imports a sitecustomize from PYTHONPATH at start-up, before the scorer, so each reads the test's record and
# never the tree's, which closes steps as the owner labels them. The shipped code names no other record (review 5p,
# deltas 3 S-2 and 4 SF-1). It replaces any sitecustomize the interpreter has (Homebrew's only sets paths). Python
# turns an error in it into a warning, so every output is checked to name the test's record (delta 5 SF-A).
_SITECUSTOMIZE = """import os
from pathlib import Path

from specgen1c import closed

closed.CLOSED = Path(os.environ["SPECGEN1C_TEST_CLOSED_RECORD"])
"""


@pytest.mark.slow
@pytest.mark.skipif(not ALL_TIERS, reason="slow: two scorer processes, twice; set MAXIM_OVERDRIVE_ALL_TIERS=1")
def test_a_run_set_scores_and_draws_alike_under_two_hash_seeds(tmp_path: Path) -> None:
    # Two pipelines, faults of several kinds and labels of both values, so an order bug has something to reorder.
    runs = [str(make_run(tmp_path / "runs", entry(n), "P", 1)) for n in ("p4-b3", "p5-b3")]
    boot = tmp_path / "boot"
    boot.mkdir()
    (boot / "sitecustomize.py").write_text(_SITECUSTOMIZE, encoding="utf-8")
    record = tmp_path / "closed.yaml"
    record.write_text(
        "# the test's record: its bytes are not the tree's\n" + closed.text(closed.Closed({})), encoding="utf-8"
    )
    env = {
        "PATH": os.environ.get("PATH", ""), "HOME": str(tmp_path), "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONPATH": os.pathsep.join(map(str, (boot, SPIKES, SPIKES.parent / "src"))),
        "SPECGEN1C_TEST_CLOSED_RECORD": str(record),
    }  # fmt: skip
    scored = [sys.executable, "-m", "specgen1c.scorer", "--runs", *runs]
    drawn = []
    for seed in ("1", "2"):
        set_dir = tmp_path / f"set{seed}"
        cmd = [*scored, "--out", str(tmp_path / f"d{seed}.json"), "--draw", str(set_dir)]
        done = subprocess.run(
            cmd, cwd=SPIKES, env={**env, "PYTHONHASHSEED": seed}, capture_output=True, text=True, check=False
        )
        assert done.returncode == 0, done.stderr  # delta 5 N-B: a refusal shows its text
        drawn.append([(set_dir / f).read_bytes() for f in ("sheet.jsonl", "items.jsonl", "key/key.jsonl")])
    assert drawn[0] == drawn[1]
    key = labels.read_key(tmp_path / "set1" / "key" / "key.jsonl")
    ids = sorted(key.samples)
    rows = [labels.header(labels.LABELS, "P-b01", key.draw, rater="owner")]
    rows += [
        {"id": i, "value": "yes" if n % 2 else "not_yes", "reason": None if n % 2 else "other"}
        for n, i in enumerate(ids)
    ]
    (tmp_path / "set1" / "labels.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    checked = subprocess.run(
        [*scored, "--labels", str(tmp_path / "set1"), "--out", str(tmp_path / "r.json"), "--check"],
        cwd=SPIKES, env=env, capture_output=True, text=True, check=False,
    )  # fmt: skip
    assert checked.returncode == 0, checked.stdout + checked.stderr
    assert "scorer --check: PASS" in checked.stdout
    assert json.loads((tmp_path / "r.json").read_text())["label_sets"] == ["P-b01"]  # the checked result, written
    for out in ("d1.json", "d2.json", "r.json"):  # every process read the test's record, --check's children too
        assert json.loads((tmp_path / out).read_text())["closed_record"] == closed.labels_digest(record)
