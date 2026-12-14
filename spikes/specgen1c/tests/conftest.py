"""Stage 1c's tests import ``specgen1c`` and ``specgen1b`` from ``spikes/`` (neither is an installed package), and stage
1's read-only modules by their bare names, as ``specgen1b/__init__.py`` arranges. No test calls a model."""

import sys
from pathlib import Path

SPIKES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SPIKES))
if str(SPIKES / "specgen") not in sys.path:
    sys.path.append(str(SPIKES / "specgen"))

import pytest  # noqa: E402 - after the path is set, as every import of the spikes is


@pytest.fixture(autouse=True)
def _no_real_clock(monkeypatch: pytest.MonkeyPatch) -> None:
    """The host's real clock raises in every stage 1c test, so a test that forgets to pass a fake one fails instead
    of reading the wall clock (review D-1; as the slice's tests guard their server's pacing)."""
    from specgen1c import host  # noqa: PLC0415 - imported after the path above is set

    def real_clock() -> float:
        raise AssertionError("a stage 1c test reached the host's real clock: pass a fake one")

    monkeypatch.setattr(host, "wall_clock", real_clock)
