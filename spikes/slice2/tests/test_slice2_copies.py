"""B68: slice 1 and slice 2 each keep the log reader and the redactor, copied by hand. Slice 1's reads its committed
playtest logs, so a fix made to one copy must reach the other: this holds each pair equal once the package and log
names are read as one. What each slice logs differently (the AI's lines) lives in its ``config.py``, never here."""

import re
from pathlib import Path

import pytest

SPIKES = Path(__file__).parents[2]
NAMES = re.compile(r"slice2?(?=_server|-log)")


def _read_as_one(path: Path) -> str:
    return _read_as_one_text(path.read_text())


def _read_as_one_text(text: str) -> str:
    return NAMES.sub("slice", text)


@pytest.mark.parametrize("module", ["logbook.py", "redact.py"])
def test_the_slices_copied_readers_are_one_reader(module: str) -> None:
    one, two = SPIKES / "slice" / "slice_server" / module, SPIKES / "slice2" / "slice2_server" / module
    assert _read_as_one(one) == _read_as_one(two), f"a fold to one slice's {module} must reach the other's (B68)"


def test_reading_as_one_folds_only_the_names() -> None:
    assert _read_as_one_text("from slice2_server.config import X  # slice2-log-5, slice-log-1, slice2 spike") == (
        "from slice_server.config import X  # slice-log-5, slice-log-1, slice2 spike"
    )
