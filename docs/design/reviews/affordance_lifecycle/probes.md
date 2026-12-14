# The round-1 Executor probes, kept for OD-I14's evidence

Run by the round-1 Executor reader (`round1_executor.md`, "What was run"): Maxim `src/` exported with `git archive
2247994bd`, each probe run with this worktree's `.venv` Python and the export's `src` as its first argument, HOME
moved into the scratchpad and `OPENAI_BASE_URL` pointed at a closed port. Copied here verbatim, because the scratchpad
is not durable.

## probe_acq.py

```python
"""Probe OD-I14 at Maxim 2247994bd: does a successful pick_up acquire under each credit-path condition?"""
import sys

sys.path.insert(0, sys.argv[1])

import logging

logging.disable(logging.CRITICAL)

from maxim.embodiment.body import Embodiment
from maxim.embodiment.component_registry import ComponentRegistry
from maxim.embodiment.entity_map import EntityMap
from maxim.runtime import executor as ex
from maxim.runtime.executor import Executor, speculative_calls
from maxim.runtime.tool_policy import ToolPolicy
from maxim.simulation import sim_logger
from maxim.tools.registry import ToolRegistry


class StubBridge:
    """Stands in for ToolPainBridge: accepts every call, books nothing."""

    def __getattr__(self, name):
        return lambda *a, **k: None


def run(label, *, bridge, entity_map_wired=True, interactive=False, speculative=False):
    reg = ComponentRegistry()
    body = reg.instantiate("bodies/base_humanoid")
    item = reg.instantiate("items/cradle_sharp_rock")
    emap = EntityMap()
    emap.register_self(body)
    emap.register_scene(item)
    registry = ToolRegistry()
    emb = Embodiment(body)
    e = Executor(
        registry,
        policy=ToolPolicy.unrestricted(reason="probe"),
        tool_pain_bridge=bridge,
        embodiment=emb,
        entity_map=emap if entity_map_wired else None,
    )
    # Body tools carry the entity map (the orchestrator's path), so pick_up emits entity_acquired.
    from maxim.embodiment.tool_bridge import generate_tools_for_entity

    generate_tools_for_entity(body, registry, embodiment=emb, entity_map=emap)
    print([t for t in registry.list_all() if "pick" in t]); pick = [t for t in registry.list_all() if t.endswith("pick_up")][0]
    sim_logger.set_interactive_mode(sim_logger.InteractiveMode.ON if interactive else sim_logger.InteractiveMode.OFF)
    if speculative:
        with speculative_calls():
            out = e.execute({"tool_name": pick, "params": {"object": "sharp_rock"}})
    else:
        out = e.execute({"tool_name": pick, "params": {"object": "sharp_rock"}})
    held = emap.is_self(item)
    rock_tools = [t for t in registry.list_all() if "sharp_rock" in t]
    print(
        f"{label:<40} success={out.success} side_effects={out.side_effects!r:.60} "
        f"held={held} rock_tools={len(rock_tools)}"
    )
    return e, registry, emap, item


if __name__ == "__main__":
    run("A: bridge, no suppression (control)", bridge=StubBridge())
    run("B: no bridge (no NAc)", bridge=None)
    run("C: bridge, interactive ON", bridge=StubBridge(), interactive=True)
    run("D: bridge, speculative", bridge=StubBridge(), speculative=True)
    run("E: bridge, no entity_map on Executor (D86)", bridge=StubBridge(), entity_map_wired=False)
```

## probe_drop.py

```python
import sys
sys.path.insert(0, sys.argv[1])
import logging; logging.disable(logging.CRITICAL)
import probe_acq as p
e, registry, emap, item = p.run("A again", bridge=p.StubBridge())
print("after pick_up:", sorted(t for t in registry.list_all() if "sharp_rock" in t))
drop = [t for t in registry.list_all() if t.endswith("_drop")][0]
out = e.execute({"tool_name": drop, "params": {"object": "sharp_rock"}})
print("drop:", out.success, out.side_effects, "held=", emap.is_self(item))
print("after drop:", sorted(t for t in registry.list_all() if "sharp_rock" in t))
```
