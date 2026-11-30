"""Stage 1b's tests import ``specgen1b`` from ``spikes/`` (it is not an installed package), and stage 1's read-only
modules by their bare names, as ``specgen1b/__init__.py`` arranges for the package itself; the path is set here too,
so a test module may import either first. No test calls a model: the models they talk to are scripted fakes."""

import sys
from pathlib import Path

SPIKES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SPIKES))
if str(SPIKES / "specgen") not in sys.path:
    sys.path.append(str(SPIKES / "specgen"))
