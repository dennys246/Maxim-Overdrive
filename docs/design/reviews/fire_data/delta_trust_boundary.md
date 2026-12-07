# Step 6.0a delta: Trust boundary lens

Diff: `git diff ad1d093 7c1345a` on `phase1/fire-data`. Probes ran with the worktree's venv and
`PYTHONDONTWRITEBYTECODE=1`. Scripts and files are under `<scratchpad>/review60a/delta_trust/` (`amp.py`, `split.py`,
`prof.py`, `hand.py`, `dirs.py`, `rec.py`, `rec2.py`, `fixcheck.py`, `fuzz.py`). Nothing in the worktree was edited.
The machine was heavily loaded the whole time (load averages 67 to 161), so wall times below are inflated. The call
counts are exact.

## Status of round 1's findings

| Finding | Status | Read from the tree |
|---|---|---|
| T-S1 hand-built constructors skip file rules | **fixed** | names are checked with a bounded echo, keys are checked against `.name`, and `retired` values go through `RETIRED`. A residual hole in the new `_filled` helper is raised as D1 below. |
| T-S2 per-table budgets multiply | **fixed** | 256 rows × 32 per map, so at most 8,192 names per table. The recipe set is held to `MAX_FILE_BYTES` in total, the listing count stops as it goes, and tests cover both. The worst case still takes real time, and nothing states it: D2. |
| T-S3 directory OS errors escape | **fixed** | NUL, a lone surrogate, mode 000, no execute bit, a broken link and a symlink loop all give coded refusals; tests added |
| N1 unbounded echoes | **fixed** | `_names_once` (both) and `_loadings_fit` messages are now bounded |
| N2 misleading "two recipes" message | **fixed** | `Chemistry._names_once` uses `entity_key`. The catalogue now says "two {space} names are one name". |
| N3 `.yaml` alone, `.DS_Store` | **fixed** | `_RECIPE_FILE` refuses `.yaml`. A dotfile refuses the directory, which the docstring now states as the rule. |
| N4 count after listing | **fixed** | `scandir` loop. Probe with `MAX_RECIPES = 3` over 5 entries: 4 entries pulled, then `over_budget`. |
| N5 symlinks out of the directory | **deferred** | Reason: the content is still held to `RECIPE`, so harm is low. Trigger: step 8's `content/` recipe set. Accepted. |

Counts: 7 fixed, 1 deferred, 0 open, 0 rejected.

## Reruns

**Hand-built path (`hand.py`).** Each of these is refused with its code, and every message is 250 characters or
fewer:
- `Component` with `"a‮b\n"`, `7` or a 10⁷-character name (the last with both compositions; round 1 gave a
  10,000,054-character message). `Species(7, …)`. `Reaction` with a bidi name.
- `retired` holding `inf`, `nan`, `[1]`, `-5`, `2**70`, a bidi name, a 10⁶-character name, or 300 entries.
- A table key that is not its entry's name, a 10⁶-character key, and a component/species pair that are one name
  under `entity_key`.

Still escaping: `Chemistry(..., retired=None | [..] | "x")` raises `AttributeError`. A typo'd retired table is silently
accepted (D1). `Chemistry({"wood": {"id": 1}}, {}, {})` still raises `AttributeError`. That is the programming error
round 1 described, which mypy catches, so I don't raise it again.

**Recipe directory (`dirs.py`).** Every case is a coded `Refused` with no hang (each finished in under 0.05 s):
- Names: NUL and lone-surrogate directory names (`bad_name`, echoed through `shown`). Entries `.DS_Store`, `.yaml` and
  `a.yaml\n` are `bad_name`.
- Access: a mode-000 directory (`bad_shape`, "can't be listed"). A readable directory without execute (`bad_shape`
  from `_size`).
- Links and special files: a broken link and a symlink loop (`bad_shape` from `_size`). A FIFO, links to `/dev/zero`,
  `/dev/random` and a directory, all with `st_size` 0 or small, are refused by `_text_of`'s `fstat` check
  (`bad_shape`, "not a regular file"). A directory that is a FIFO or a loop is `bad_shape`, "can't be listed".
- Budget: two files totalling 16 MiB + 1 byte are refused `over_budget` before any read. So is a sparse 1 TiB file,
  from its `stat` alone.

A missing directory raises `FileNotFoundError`, as `_text_of` does for a missing file. That is the documented behaviour.

**`_listed`'s handler order.** Nothing inside the `try` raises `Refused`: the count overflow `break`s and is refused
after the block. So the `except ValueError` clause can't catch a `Refused` and recode it. `FileNotFoundError` comes
before the general `OSError`. Exceptions other than `OSError` and `ValueError` (a `KeyboardInterrupt`, say)
propagate, which is correct. `os.stat` follows links: `/dev/zero` and FIFOs stat as size 0, so they pass the budget,
and the per-file gate refuses them.

**Fuzz.** I reran round 1's Hypothesis fuzz against the new code twice, 3,000 examples each run, with no database.
It makes one to three hostile edits to the chemistry fixture, a recipe and `limits.yaml`, then runs the full
`read` → constructor → `FuelCatalogue` chain. **There were zero escapes.** Reach: 18 chemistry examples, 40 recipe
examples and 2 limits examples built fully. Codes hit include `duplicate_id`, `dangling_reference`, `joint_loading`,
`variant_bounds`, `name_in_two_namespaces` and `bad_text`.

**Chemistry at the new caps (`amp.py`).** The largest file I could build has 256 components, 256 species and 256
reactions aliased to one body. Each reaction yields 32 species, each at 1/32, and every name is 120 characters. It is
136,657 bytes and is **accepted**. Rows 257 and yields 33 or more are refused `over_budget` within about 1 s. The
profile counts **18,432** `Text.convert` calls: each yield key is converted twice, once by `CHEMISTRY.read` and again
by `Reaction.__post_init__`'s `checked`. Inside them, `text._blank` runs **2.2 million** times, and its range scan
runs 22 million generator steps. Wall time was 19.6 s and 31.6 s on two runs (load average about 100 to 160).
cProfile took 136 s. Round 1 measured 13.3 s for its N = 256 file. The quadratic growth is gone, but the worst
accepted file is not faster than that row. See D2.

## New findings

### SHOULD-FIX

**D1. `src/simcore/core/chemistry.py::_filled` (called by `Chemistry.__post_init__`): a hand-built `retired` drops
unknown keys silently, and a non-mapping escapes as `AttributeError`.**

`_filled` builds `{f.name: retired.get(f.name, f.default) for f in RETIRED.fields}` and hands the result to
`RETIRED.check`. Any key that isn't one of the three field names is dropped, so nothing refuses it. The file path
reads the same table through `Nested(RETIRED)`, whose `known_keys` refuses an unknown key (`unknown_field`). Probes:

- `Chemistry(C, S, R, {"component": {"gone": 1}})` (singular, a typo) is **accepted**, and `.retired` comes back all
  empty. The retired id 1 is not retired, so `duplicate_ids` never sees it, and a later component may take id 1.
  Through the file, the same table is refused.
- `retired=None`, `[...]` or `"components"` raises `AttributeError: '…' object has no attribute 'get'`. That is not a
  `ValueError` and has no code.

This is the same class of problem as T-S1: the fold's claim, "reads `retired` through its schema", holds for the
values but not for the keys. The test `test_a_hand_built_chemistry_meets_the_files_rules` covers `{"recipes": [1]}`,
an inner non-mapping, but not an unknown key or an outer non-mapping.

Failure scenario: 6.0b's scene build, a migration or a fixture helper builds `Chemistry` with a misspelt retired
table. The retirement vanishes without a word, and an id the owner meant never to reuse is free again. Ids flow into
the recipe-set digest and save formats, so a reused id is a silent cross-version collision.

Fix (**verified**, `fixcheck.py`): replace `RETIRED.check(_filled(self.retired), …)` with
`RETIRED.read(self.retired, "chemistry retired")` and delete `_filled`. `Schema.read` applies `known_keys` and the
defaults. I checked:
- `{"component": {}}` is refused `unknown_field`.
- `[1]`, `None` and `"x"` are refused `bad_shape`.
- `_NONE_RETIRED`, `{}` and `{"recipes": {"a": 3}}` read to the same value `check(_filled(...))` gives today, so the
  Wire S1 equality and the digest are unchanged.
- An already-read `doc["retired"]` from `from_document` reads back unchanged.

Add the typo and outer-non-mapping cases to the test.

### NIT

**D2. `src/simcore/core/chemistry.py::MAX_ENTRIES`/`MAX_PARTS` and `src/simcore/adapters/loaders.py::_recipe_files`:
the worst accepted input still costs tens of seconds to minutes, and nothing states or measures it.**

The fold turned an unbounded product into bounds you can count. That was the round-1 defect, so T-S2 is fixed. But
the bound's cost was never measured:
- **Chemistry:** the 137 kB file above takes about 20 to 30 s under load. Per name, `Text.convert` on a 120-character
  name costs about 0.5 to 0.9 ms, it runs 18,432 times, and every yield key is converted twice.
- **Recipe set:** `rec.py` built recipes with 8 variants, 32 loadings and 1.28 kB each, so 13,086 of them fit in 16
  MiB. They cost about 24 ms each under load: about 11 ms of PyYAML, then 1 ms reading and building, then about 6 ms
  of `_loadings_fit`, which visits 256 corners × 32 loadings. That extrapolates to about 5 minutes under load. Most
  of it is PyYAML on 16 MiB, which any single data file is already allowed (the `MAX_FILE_BYTES` choice predates the
  fold). The corner check adds about 80 s.

Failure scenario: as in round 1, a bad edit or a step-8 mod set slows server start, now by tens of seconds to
minutes rather than without limit. The rule "Performance has budgets, measured, not guessed" applies.

Fix (unverified): record a known gap with the measured worst case on a quiet machine, or have the owner lower the
recipe-set byte budget below one data file's 16 MiB. Dropping the second conversion of yields (`checked` re-running
`Amounts` on a value `read` already converted) would halve the chemistry cost, but that is a design choice for the
Architecture lens.

**D3. `src/simcore/adapters/loaders.py::_listed`, `::_size`, `::_recipe_files`: the directory path is echoed
unbounded.** The NUL branch echoes through `shown`, but the `OSError`, count and budget branches print `{directory}`
raw. With a 10⁷-character path, `load_recipes` raises a 10,000,179-character `Refused` ("File name too long"). The
path comes from code (`DataPath`), not from a file, and `_text_of` has had the same pattern since before this step,
so the harm is low. It does fall short of §5.4's "bounded echo through `shown`". Fix (unverified): `shown(str(...))`
in each message.

**D4. `src/simcore/adapters/loaders.py::_recipe_files`: the total budget is checked with `stat`, then the files are
read.** A file that grows between the two passes the total, and each file is still capped at `MAX_FILE_BYTES + 1` by
`_text_of`. Only a local writer racing the load can do this, and it gives at most 16 MiB per file instead of 16 MiB in
total. Note it, or count the bytes `_text_of` actually returns against the running total.

**D5. `scripts/lint_gates.py` row `fuel_catalogue.py::Variant` ("no input"): `Variant` is a public frozen dataclass
that checks nothing.** Today it is built only from mappings `RECIPE` has validated, through `Recipe.variant_specs`. If
6.0b or a test builds one by hand, nothing checks `min <= default <= max` or a non-finite bound. Make it private
(`_Variant`), or have its constructor run `VARIANT.check`.

**D6. Not from this fold: `chemistry.py::Element` and the YAML 1.1 "Norway" case.** In `amp.py`, an unquoted `No`
(nobelium) in a formula reads as `False` and is refused with "must be an element's symbol, got False". The refusal is
safe, but the message misleads the author. Quote the symbol in the fixture comment or the format docs, or name the
case in the message. Recorded for whoever owns the strict YAML grammar.

## Summary

All 8 of round 1's Trust boundary findings are resolved in the tree: 7 fixed (T-S1..T-S3, N1..N4) and N5
deferred to step 8. The delta adds **0 BLOCKER, 1 SHOULD-FIX (D1, fix verified), 5 NIT**.
D1 is the only one I'd fold before hand-off: a hand-built chemistry can silently un-retire ids through a typo in
`retired`, and the file path refuses the same input.
