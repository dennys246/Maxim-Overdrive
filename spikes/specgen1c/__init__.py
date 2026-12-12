"""Stage 1c of the spec generator spike (docs/design/research/specgen_spike/stage1c_brief.md; the build order is
stage1c_plan.md). Throwaway spike code, never imported by ``src/``.

Stage 1b's package (``spikes/specgen1b/``) and stage 1's modules are frozen and imported read-only. Importing
``specgen1b`` puts stage 1's directory on the path and checks each of its bare names resolves to stage 1's file, so
this package imports it first and edits nothing of either.
"""

from __future__ import annotations

from pathlib import Path

import specgen1b

HERE = Path(__file__).resolve().parent
STAGE1B = specgen1b.HERE
