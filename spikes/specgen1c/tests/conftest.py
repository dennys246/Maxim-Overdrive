"""Stage 1c's tests import ``specgen1c`` and ``specgen1b`` from ``spikes/`` (neither is an installed package), and stage
1's read-only modules by their bare names, as ``specgen1b/__init__.py`` arranges. No test calls a model."""

import sys
from pathlib import Path

SPIKES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(SPIKES))
if str(SPIKES / "specgen") not in sys.path:
    sys.path.append(str(SPIKES / "specgen"))
