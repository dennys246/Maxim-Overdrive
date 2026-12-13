"""The slice's tests import ``slice2_server`` from ``spikes/slice2`` (it is not an installed package).

B47: no slice test runs the server at the real pacing on the wall clock. Every ``Server`` a test builds, directly or
through ``serve``, is paced at ``FAST_S`` or faster, or runs on a clock the test hands it (so a test can check the real
pacing without waiting for it). ``_no_real_pacing`` fails a test that builds one at the real tick on the wall clock,
so the rule can't erode one test at a time (three server tests had come to wait about 3 s each on the 0.1 s tick).
"""

import inspect
import sys
from pathlib import Path

import pytest
from slice2_pacing import FAST_S

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(autouse=True)
def _no_real_pacing(monkeypatch: pytest.MonkeyPatch) -> None:
    from slice2_server import server as server_module  # noqa: PLC0415 - after sys.path has the slice on it

    real_init = server_module.Server.__init__
    wall_clock = inspect.signature(real_init).parameters["clock"].default  # the server's own default: the wall clock

    def paced_init(self: server_module.Server, *args: object, **kwargs: object) -> None:
        pacing = kwargs.get("wall_tick_s")
        on_the_wall_clock = kwargs.get("clock", wall_clock) is wall_clock
        if on_the_wall_clock and (pacing is None or (isinstance(pacing, (int, float)) and pacing > FAST_S)):
            raise AssertionError(f"B47: a test built a Server paced at {pacing!r}; pass wall_tick_s=FAST_S or faster")
        real_init(self, *args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(server_module.Server, "__init__", paced_init)
