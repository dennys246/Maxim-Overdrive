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

**The fold** (the author's account; the delta round's reviewers set the statuses):
- A1, E2: `Feeds` holds only `reach`, the one thing the retention cap reads; `pool`, `sources`, the yields and the
  pool-mate exclusion are gone, and its docstrings say what it is now.
- E1: `test_a_liquid_two_reactions_away_is_reached`; a walk cut at one hop fails it (`() == ('wax_liquid_like',)`).
- T1, E3: the load gap's worst case was wrong (the author's). The retention cap's density per loading is found once
  per catalogue instead of at every corner (98% of the build, Trust's profile), and the gap is re-measured on the
  cap's worst shape, comparing only within one measurement.
- A2, W1: **open, for the owner.** The gap is outside the brief's files; the author asks the owner to add it.
- NITs fixed: A4, T2, W3 (stale comments; `refusals.md` says what each producer means), A5 (`lowest_floor_k`'s
  readers), W2, E4 (`_fire_v2_chemistry` and `_fire_v2_component`), D1 (the v0 test's wording), D2 (the recording,
  below). E5: the roadmap's Floor row is marked when the PR has a number. W4: the PR says `rate_per_s` has no caller
  until 6.1.
- NITs left, with their reviewers' triggers: A3 (`SURFACE_T_HALF_DIGIT_K` stays in `fuel_fields`, as the brief says;
  the next code edit there, or 6.1's second reader); A6 (`producer` as one `str`; the next change of a code's class);
  A7 (the probes run by hand; B5's load-work budget); T3 (`rate_per_s(nan)` is nan; 6.1, its first caller).

## Delta round (fold `fd17532..7e96e90`)

| Lens | BLOCKER | SHOULD-FIX | NIT | Report |
|---|---|---|---|---|
| Executor | 0 | 1 | 0 | `delta_executor.md` |
| Architecture | 0 | 0 | 0 | `delta_architecture.md` |
| Wire integrity | 0 | 0 | 1 | `delta_wire_integrity.md` |
| Trust boundary | 0 | 0 | 1 | `delta_trust_boundary.md` |
| Determinism and replay | 0 | 0 | 0 | `delta_determinism.md` |

The reviewers' statuses of round 1: every SHOULD-FIX fixed (A1, E1, T1) but A2/W1, open for the owner; the NITs fixed
or deferred with their triggers as the fold proposed (E5 and W4 at the PR's opening). Folded from the delta, with no
round after it (the stop rule): Executor's D1, a test that a loading reaching two liquids is sized as the least dense
(it fails with `min` changed to `max`; the gap predates this branch); Trust's TD1, the gap's worst shape named as the
most loadings at the most corners; Wire's DW1, the probe's unused private imports dropped. The rounds stop here.

A2/W1, after the rounds (the author's status, on the owner's ruling, verbatim: "yes, rewrite the hess gap in this
branch"): `hess-admission-near-its-bounds-depends-on-the-machine` is rewritten to the Hess solve alone; the truncation
bounds' margins are gone with them, and the floor's load rule is IEEE arithmetic on the file's own numbers. Fixed.

## The load probe

The known gap `fuel-catalogue-load-time-inside-the-file-budgets` cites two probes: the dense graph below, and the
retention cap's worst shape after it (Trust T1's `melts.py`, its unused imports dropped (Wire DW1), run as `PYTHONPATH=src:.:<probe dir> .venv/bin/python
<probe dir>/melts.py 96`). It runs from the repository root as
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

The retention cap's worst shape (Trust T1):

```python
"""Remaining per-corner work's worst shape: every loading reaches many liquids (retention cap's _liquid_density)."""
import copy, sys, time
from tests import test_fuel_catalogue as t
from simcore.core.fuel_catalogue import FuelCatalogue
from maxim_overdrive import data
CITE = {"tag": "engineering", "source": "probe"}
NL, NM, NS = 32, int(sys.argv[1]) if len(sys.argv) > 1 else 96, 3
def dense(doc):
    proto = copy.deepcopy(doc["components"]["char_like"])
    proto["composition"] = {"kind": "mass_fractions", "fractions": {"C": 1.0}, "provenance": {"fractions": CITE}}
    proto["density_kg_m3"] = 1000.0
    names = ["k000"] + [f"l{i:03d}" for i in range(NL)] + ["h000"] + [f"s{j:03d}" for j in range(NS)]
    names += [f"m{i:03d}" for i in range(NM)] + [f"q{i:03d}" for i in range(NM)]
    doc["components"] = {n: {**copy.deepcopy(proto), "id": i + 1} for i, n in enumerate(names)}
    doc["species"] = {}; doc["ramps"] = {}; doc.pop("retired", None)
    tr0 = doc["transitions"]["wax_melt_like"]
    doc["transitions"] = {}
    for i in range(NM):
        tr = copy.deepcopy(tr0); tr.update(reactant=f"m{i:03d}", product=f"q{i:03d}", latent_heat_j_kg=2.0e5)
        doc["transitions"][f"t{i:03d}"] = tr
    r0 = doc["reactions"]["pyrolysis_like"]
    rx = {}
    def add(name, reactant, yields):
        r = copy.deepcopy(r0); r.update(reactant=reactant, heat_of_reaction_j_kg=0.0, yields=yields); rx[name] = r
    for i in range(NL):
        add(f"rl{i:03d}", f"l{i:03d}", {"h000": 1.0})
    add("rh", "h000", {f"s{j:03d}": 1.0 / NS for j in range(NS)})
    per = NM // NS
    for j in range(NS):
        add(f"rs{j:03d}", f"s{j:03d}", {f"m{i:03d}": 1.0 / per for i in range(j * per, (j + 1) * per)})
    doc["reactions"] = rx
def recipe_doc(k):
    doc = copy.deepcopy(t.RECIPE_DOCS[1])
    doc.update(name=f"probe_{k}", id=100 + k)
    doc["components"] = {"k000": 1.0}
    doc["bulk_density_kg_m3"] = 500.0
    doc["loadings"] = {f"l{i:03d}": 1.0 for i in range(NL)}
    doc["variants"] = {f"v{i}": {"loading": f"l{i:03d}", "min_kg_m3": 0.0, "max_kg_m3": 2.0, "default_kg_m3": 1.0}
                       for i in range(8)}
    return doc
t0 = time.perf_counter(); chem = t._chemistry(dense); print(f"chemistry {time.perf_counter()-t0:.3f} s, {len(chem.components)} components")
recipes = [t._recipe(recipe_doc(k)) for k in range(9)]
cat = FuelCatalogue(data.materials(), chem, tuple(recipes[:1]), data.world_limits())
print("reach of l000:", len(cat.feeds.liquids_reached("l000")))
def best(n, runs=3):
    out = []
    for _ in range(runs):
        t0 = time.perf_counter(); FuelCatalogue(data.materials(), chem, tuple(recipes[:n]), data.world_limits()); out.append(time.perf_counter() - t0)
    return min(out)
one, nine = best(1), best(9)
print(f"1 recipe {one:.4f} s, 9 recipes {nine:.4f} s, marginal {(nine-one)/8:.4f} s per recipe")
import yaml
b = len(yaml.safe_dump(recipe_doc(0), default_flow_style=True, width=10**6).encode())
print(f"recipe bytes (flow style) {b}; recipes in 16 MiB {16*2**20//b}; directory {16*2**20//b*(nine-one)/8/60:.1f} min")
```

## The golden's recording (Determinism D2)

`tests/fixtures/replay/v1/alley.log` was recorded from `git archive 1c1a8d1` unpacked into `<src>`, with
`docker run --rm --platform linux/amd64 -v <src>:/src:ro -v <out>:/out -v <record.sh>:/record.sh:ro ubuntu:26.04 bash
/record.sh`, where `record.sh` is:

```bash
#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq && apt-get install -y -qq curl ca-certificates git >/dev/null
curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null
export PATH=/root/.local/bin:$PATH
cp -a /src /work && cd /work
uv python install 3.14.4
uv venv -q --python 3.14.4 /venv
VIRTUAL_ENV=/venv uv pip install -q -c constraints/py3.14.txt -e '.[dev,maxim]'
/venv/bin/python -c 'import platform,numpy,scipy,sys; print(sys.version, numpy.__version__, scipy.__version__, platform.libc_ver())'
/venv/bin/python -m tests.test_replay && cp tests/fixtures/replay/v1/alley.log /out/alley.1.log
/venv/bin/python -m tests.test_replay && cp tests/fixtures/replay/v1/alley.log /out/alley.2.log
cmp /out/alley.1.log /out/alley.2.log && echo "two recordings byte-identical"
GITHUB_ACTIONS=true /venv/bin/python -m pytest -q -p no:cacheprovider tests/test_replay.py 2>&1 | tail -5
```

It printed `3.14.4 ... 2.5.5 1.18.1 ('glibc', '2.43')`, `two recordings byte-identical` and `32 passed`. It did not
run `scripts/check_lock.py`; numpy and scipy match `constraints/py3.14.txt`, and the header's environment entries equal
main's golden's (Determinism D2).
