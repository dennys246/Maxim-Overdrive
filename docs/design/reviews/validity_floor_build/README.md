# The validity floor build's review

The step is `docs/plans/next_steps/validity_floor_build.md`, built on `phase1/validity-floor` from main at `1d776db`.
Its lenses: Executor, Architecture, Wire integrity, Trust boundary (the chemistry loader is a gate) and Determinism and
replay (the goldens). Reports are kept verbatim.

## The stop rule (written before round 1, `rules.md`)

- A BLOCKER or SHOULD-FIX is folded.
- If a fold changes text or code, one delta round reads only that fold's diff, and no round follows it. A BLOCKER the
  delta round finds goes to the owner for a ruling, not to another round.
- A NIT is the author's call: fixed in a fold or left, recorded here with its reviewer's trigger either way.
- Reviewers, not the author, set each finding's status (O25).

## Round 1 (on `4b4880b`)

| Lens | BLOCKER | SHOULD-FIX | NIT | Report |
|---|---|---|---|---|
| Executor | 0 | 1 | 4 | `round1_executor.md` |
| Architecture | 0 | 2 | 5 | `round1_architecture.md` |
| Wire integrity | 0 | 1 | 3 | `round1_wire_integrity.md` |
| Trust boundary | 0 | 1 | 2 | `round1_trust_boundary.md` |
| Determinism and replay | 0 | 0 | 2 | `round1_determinism.md` |

Architecture A2 and Wire W1 are one finding: a third known gap, `hess-admission-near-its-bounds-depends-on-the-machine`,
still describes the truncation bounds, and the brief's file list leaves it out.

## The load probe

The known gap `fuel-catalogue-load-time-inside-the-file-budgets` cites this probe. It runs from the repository root as
`PYTHONPATH=src:.:<probe dir> .venv/bin/python -c 'import probe; probe.marginal(3)'`, and against `main` the same way
from a `git archive` of `src`, `tests` and `data`.

```python
"""The fuel catalogue's load time at the budgets' dense case (Trust DT2's shape): 256 pure-C components, reaction r<i>
taking c<i> to the next 32 components at 1/32 each (a DAG, ~7,200 edges), one recipe of 8 loadings with 8 variants
(256 corners). Prints seconds per recipe build, best of N, and the chemistry build time."""

import copy
import sys
import time

from tests import test_fuel_catalogue as t
from simcore.core.fuel_catalogue import FuelCatalogue
from maxim_overdrive import data

N = 256
FAN = 32
CITE = {"tag": "engineering", "source": "probe"}


def dense(doc):
    proto = copy.deepcopy(doc["components"]["char_like"])
    proto["composition"] = {"kind": "mass_fractions", "fractions": {"C": 1.0},
                            "provenance": {"fractions": CITE}}
    proto["density_kg_m3"] = 1000.0
    doc["components"] = {f"c{i:03d}": {**copy.deepcopy(proto), "id": i + 1} for i in range(N)}
    doc["species"] = {}
    doc["transitions"] = {}
    doc["ramps"] = {}
    doc.pop("retired", None)
    r0 = doc["reactions"]["pyrolysis_like"]
    reactions = {}
    for i in range(N - FAN):
        r = copy.deepcopy(r0)
        r.update(reactant=f"c{i:03d}", heat_of_reaction_j_kg=0.0,
                 yields={f"c{j:03d}": 1.0 / FAN for j in range(i + 1, i + 1 + FAN)})
        reactions[f"r{i:03d}"] = r
    doc["reactions"] = reactions


def recipe_doc():
    doc = copy.deepcopy(t.RECIPE_DOCS[1])
    doc["components"] = {"c000": 1.0}
    doc["bulk_density_kg_m3"] = 500.0  # (1 - 0.5) / (1 / 1000)
    doc["loadings"] = {f"c{i:03d}": 10.0 for i in range(1, 9)}
    doc["variants"] = {
        f"v{i}": {"loading": f"c{i:03d}", "min_kg_m3": 0.0, "max_kg_m3": 50.0, "default_kg_m3": 10.0}
        for i in range(1, 9)
    }
    return doc


def main(runs):
    t0 = time.perf_counter()
    chem = t._chemistry(dense)
    built = time.perf_counter() - t0
    edges = sum(len(r.yields) for r in chem.reactions.values())
    recipe = t._recipe(recipe_doc())
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        FuelCatalogue(data.materials(), chem, (recipe,), data.world_limits())
        times.append(time.perf_counter() - t0)
    print(f"edges {edges}; chemistry {built:.3f} s; per recipe (incl. feed graph) " +
          " ".join(f"{x:.4f}" for x in sorted(times)))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 3)


def marginal(runs):
    """Seconds per extra recipe once the feed graph is built: (t(9 recipes) - t(1 recipe)) / 8, best of ``runs``."""
    chem = t._chemistry(dense)
    docs = []
    for k in range(9):
        d = recipe_doc()
        d.update(name=f"probe_{k}", id=100 + k)
        docs.append(t._recipe(d))

    def best(n):
        out = []
        for _ in range(runs):
            t0 = time.perf_counter()
            FuelCatalogue(data.materials(), chem, tuple(docs[:n]), data.world_limits())
            out.append(time.perf_counter() - t0)
        return min(out)

    one, nine = best(1), best(9)
    print(f"1 recipe {one:.4f} s, 9 recipes {nine:.4f} s, marginal {(nine - one) / 8:.4f} s per recipe")
```
