# The probe behind OD-C21 to OD-C23 (DRAFT appendix)

Run 2026-12-19 on Maxim `origin/main` `2f6aeb16` (pymaxim 1.3.6), in its own venv, with `OPENAI_BASE_URL`,
`ANTHROPIC_BASE_URL` and `OLLAMA_HOST` at `127.0.0.1:9`, a fresh `MAXIM_DATA_HOME`, and `python -I`. It makes no model
call and reads only Maxim's own functions and tables. Cited by [other_agent_model_DRAFT.md](other_agent_model_DRAFT.md),
[speech_from_state_DRAFT.md](speech_from_state_DRAFT.md) and [legible_refusal_DRAFT.md](legible_refusal_DRAFT.md).
Maxim's own tests `tests/unit/test_agent_permissions.py`, `test_body_state_wiring.py` and
`test_loop_intake_characterization.py` pass on the same tree (65 passed).

```python
"""Read-only probe of Maxim for OD-C21..C23. Makes no model call."""
import ast, os, pathlib, sys
import maxim
from maxim.integration.memory_hub import body_state_prompt_enabled
from maxim.agents.permissions import PerceivedAuthorityTracker
from maxim.agents.prompt_builder import PLANNING_CORRECTIONS

src = pathlib.Path(maxim.__file__).parent
print("maxim at", src)
os.environ.pop("MAXIM_ENABLE_BODY_STATE_PROMPT", None)
print("C22 body_state_prompt_enabled() with the env unset:", body_state_prompt_enabled())

# C21: every module under src/ that names PerceivedAuthority*, outside its own module (AST names, not text)
users = []
for p in src.rglob("*.py"):
    if p.name == "permissions.py" and p.parent.name == "agents":
        continue
    tree = ast.parse(p.read_text(encoding="utf-8"))
    for n in ast.walk(tree):
        name = getattr(n, "id", None) or getattr(n, "attr", None) or getattr(n, "name", None)
        if isinstance(name, str) and name.startswith("PerceivedAuthority"):
            users.append(str(p.relative_to(src)))
            break
print("C21 modules under src/ naming PerceivedAuthority* besides its own:", users)
t = PerceivedAuthorityTracker()
t.observe("player", -1.0)
print("C21 tracker after one painful outcome from 'player':", t.get("player"))

# C23: what the planning loop tells a model whose answer called no tool
for k in ("proposal_without_action", "proposal_completed_without_action"):
    print(f"C23 correction[{k}]:", PLANNING_CORRECTIONS[k])
```

The two corrections it prints are sent only under planning liveness, which is opt-in (D13) and off by default for
the AUT and the CLI.

Output:

```text
maxim at <clone>/src/maxim
C22 body_state_prompt_enabled() with the env unset: False
C21 modules under src/ naming PerceivedAuthority* besides its own: []
C21 tracker after one painful outcome from 'player': PerceivedAuthority(authority_id='player', score=0.4, observations=1)
C23 correction[proposal_without_action]: Your last answer called no tool. Every answer must call exactly one of your tools: {own}.
C23 correction[proposal_completed_without_action]: Your last answer said the goal is achieved but called no tool. Every answer calls one of your tools: {own}.
```
