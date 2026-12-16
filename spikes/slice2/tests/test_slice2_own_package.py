"""Slice 2's tests run slice 2's server, never slice 1's (next_steps/slice2.md; #113's review W1 and D7).

Both spikes' conftests put their own folder first on ``sys.path`` and the gate runs both in one pytest session. Under
one package name, whichever conftest ran last would decide which server every test imported, and the gate would
stay green while one spike's tests ran the other's code. Each spike has its own package name, so this holds by
construction; this test is what fails if a copy or a rename ever brings the names back together.
"""

from pathlib import Path

import slice2_pacing
import slice2_server
from slice2_server import LOG_VERSION, server, sim

SPIKE = Path(__file__).resolve().parents[1]


def test_the_server_and_helpers_imported_are_slice_2s() -> None:
    for module in (slice2_server, server, sim, slice2_pacing):
        assert Path(module.__file__).resolve().is_relative_to(SPIKE), module.__name__
    assert LOG_VERSION == "slice2-log-4"
