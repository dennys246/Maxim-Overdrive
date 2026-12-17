"""Stage 1c's tests import ``specgen1c`` and ``specgen1b`` from ``spikes/`` (neither is an installed package), and stage
1's read-only modules by their bare names, as ``specgen1b/__init__.py`` arranges. No test calls a model."""

import sys
from collections.abc import Iterator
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


@pytest.fixture(autouse=True)
def _closed_record(monkeypatch: pytest.MonkeyPatch, tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Every test reads and writes its own closed record (O189), empty at the start: never the tree's, so a step
    the owner closes doesn't turn the runner's tests red, and no test closes a step in the tree."""
    from specgen1c import closed  # noqa: PLC0415 - imported after the path above is set

    record = tmp_path_factory.mktemp("closed") / "closed.yaml"  # beside, not in, the tmp_path a test inspects
    record.write_text(closed.text(closed.Closed({})), encoding="utf-8")
    monkeypatch.setattr(closed, "CLOSED", record)
    return record


@pytest.fixture(autouse=True, scope="session")
def _closed_record_for_the_session(tmp_path_factory: pytest.TempPathFactory) -> Iterator[None]:
    """Module and session fixtures (a draw, say) read an empty record too, never the tree's: ``_closed_record`` above
    covers each test, and this the fixtures made outside one."""
    from specgen1c import closed  # noqa: PLC0415 - imported after the path above is set

    record = tmp_path_factory.mktemp("closed-session") / "closed.yaml"
    record.write_text(closed.text(closed.Closed({})), encoding="utf-8")
    mp = pytest.MonkeyPatch()
    mp.setattr(closed, "CLOSED", record)
    yield
    mp.undo()
