# Draft issue for HypothesisWorks/hypothesis (not posted; owner ruling O193)

The owner decides whether and when to post this. It names nothing private: no paths, hosts or accounts.

---

**Title:** `derandomize=True` examples depend on which modules are imported (local constants); please add a way to
turn the pool off.

**Version:** hypothesis 6.170.15, CPython 3.12 and 3.14, pytest 9 with pytest-xdist.

**What happens.** With `derandomize=True`, the same test can draw different examples depending on which other test
modules pytest collected. `HypothesisProvider._maybe_draw_constant` draws from `_get_local_constants()` on about one
choice in twenty (`p=0.05`). That pool holds the literals mined from every module in `sys.modules` that sits outside
site-packages and the standard library and isn't a test file. So it grows with whatever the run has imported, and the
choices that follow shift with it.

**Why it matters.** `derandomize` is documented as the way to make CI deterministic. In our suite, a failure the full
run finds is meant to reproduce when that one test is rerun alone. It doesn't when the pool differs. Under
pytest-xdist the pool also depends on which tests a worker ran before, because modules imported lazily inside tests
join it.

**Measured** (our repository, five `@given` fuzz tests; examples compared per test from
`--hypothesis-verbosity=verbose`):

| Run | Tests whose examples matched the test files run alone |
|---|---|
| derandomize, whole suite collected, same tests selected | 1 of 5 |
| derandomize, every package module imported first | 2 of 5 |
| derandomize, `_get_local_constants` returning an empty `Constants()` | 5 of 5, in both runs |

**Minimal reproduction.**

```python
# test_pool.py
from hypothesis import given, settings, strategies as st

seen = []

@settings(derandomize=True, database=None, max_examples=200)
@given(st.text(max_size=6))
def test_probe(s):
    seen.append(s)
```

Two runs as written record identical `seen` lists. Add a local `literals.py` holding 300 strings (`'w0'` to
`'w299'`), put `import literals` in a `conftest.py`, and run again: the 200 examples change, and the module's own
strings (`'w122'`, `'w36'`, …) appear among them.

**Ask.** A public way to turn the pool off, or to freeze it, for example a setting or a profile option. It doesn't
change Hypothesis's defaults. Today the only way is to replace a private function, which a release can break without
warning.
