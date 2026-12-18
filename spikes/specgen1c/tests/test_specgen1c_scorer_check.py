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


# A child reads the test's closed record, set in-process as tests/conftest.py sets it, never the tree's: the tree's
# closes steps as the owner labels them, and no flag names another (review 5p, delta 3 S-2).
_CHILD = (
    "import sys; from pathlib import Path; from specgen1c import closed, scorer; "
    "closed.CLOSED = Path(sys.argv[1]); sys.exit(scorer.main(sys.argv[2:]))"
)


@pytest.mark.slow
@pytest.mark.skipif(not ALL_TIERS, reason="slow: two scorer processes, twice; set MAXIM_OVERDRIVE_ALL_TIERS=1")
def test_a_run_set_scores_and_draws_alike_under_two_hash_seeds(tmp_path: Path) -> None:
    # Two pipelines, faults of several kinds and labels of both values, so an order bug has something to reorder.
    runs = [str(make_run(tmp_path / "runs", entry(n), "P", 1)) for n in ("p4-b3", "p5-b3")]
    record = tmp_path / "closed.yaml"
    record.write_text(closed.text(closed.Closed({})), encoding="utf-8")
    env = {
        "PATH": os.environ.get("PATH", ""), "HOME": str(tmp_path), "PYTHONPATH": str(SPIKES.parent / "src"),
        "PYTHONDONTWRITEBYTECODE": "1",
    }  # fmt: skip

    child = [sys.executable, "-c", _CHILD, str(record), "--runs", *runs]
    drawn = []
    for seed in ("1", "2"):
        set_dir = tmp_path / f"set{seed}"
        cmd = [*child, "--out", str(tmp_path / f"d{seed}.json"), "--draw", str(set_dir)]
        done = subprocess.run(
            cmd, cwd=SPIKES, env={**env, "PYTHONHASHSEED": seed}, capture_output=True, text=True, check=False
        )
        assert done.returncode == 0, done.stderr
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
    for seed in ("1", "2"):  # what --check runs, each child reading the test's record
        cmd = [*child, "--labels", str(tmp_path / "set1"), "--out", str(tmp_path / f"r{seed}.json")]
        done = subprocess.run(
            cmd, cwd=SPIKES, env={**env, "PYTHONHASHSEED": seed}, capture_output=True, text=True, check=False
        )
        assert done.returncode == 0, done.stderr
    assert (tmp_path / "r1.json").read_bytes() == (tmp_path / "r2.json").read_bytes()
    assert json.loads((tmp_path / "r1.json").read_text())["label_sets"] == ["P-b01"]
