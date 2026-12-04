"""The slice's tests import ``slice_server`` from ``spikes/slice`` (it is not an installed package).

B47: no slice test runs the server at the wall clock's real pacing. Every ``Server`` a test builds, directly or
through ``serve``, is paced at ``FAST_S`` or faster; a test that needs time to pass for a deadline hands the server
its own clock. ``_no_real_pacing`` fails a test that builds one at the real tick, so the rule can't erode one test at
a time (three server tests had come to wait about 3 s each on the 0.1 s tick).
"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

FAST_S = 0.001  # a test's wall pacing: a thousandth of a second per tick, so 30 ticks take about 30 ms


@pytest.fixture(autouse=True)
def _no_real_pacing(monkeypatch: pytest.MonkeyPatch) -> None:
    from slice_server import server as server_module  # noqa: PLC0415 - after sys.path has the slice on it

    real_init = server_module.Server.__init__

    def paced_init(self: server_module.Server, *args: object, **kwargs: object) -> None:
        pacing = kwargs.get("wall_tick_s")
        if pacing is None or (isinstance(pacing, (int, float)) and pacing > FAST_S):
            raise AssertionError(f"B47: a test built a Server paced at {pacing!r}; pass wall_tick_s=FAST_S or faster")
        real_init(self, *args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(server_module.Server, "__init__", paced_init)
