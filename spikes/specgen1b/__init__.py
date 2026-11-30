"""Stage 1b of the spec generator spike (docs/design/research/specgen_spike/stage1b_brief.md). Throwaway spike code,
never imported by ``src/``.

Stage 1's modules (``spikes/specgen/``) are frozen and imported read-only, by their bare names (``protocol``,
``generate``, ``geometry``, ``score``), as stage 1's own code imports them; this package puts their directory on the
path once, here, so no stage 1b module edits or copies them.
"""

from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAGE1 = HERE.parent / "specgen"
if str(STAGE1) not in sys.path:
    sys.path.append(str(STAGE1))  # appended, so stage 1's bare names can never shadow an installed module
