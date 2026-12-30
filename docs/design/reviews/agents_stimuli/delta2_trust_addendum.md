# Delta 2, Trust: addendum on the N1 change (pattern-bounded scheme)

Read: `<scratchpad>/n1_change.diff` and the staged export's `core/digest.py`, its callers and the tests.

## The change

`_DIGEST` now caps the scheme's parts at 16, 16 and 6 characters. `check_digest` has two refusal paths. The
`bad_shape` message echoes only `what` and the constant `SCHEME`. The `bad_version` message echoes `match["scheme"]`,
which the pattern holds to at most 40 characters (16+1+16+1+6). Every path's echo is bounded. `what` comes from the
callers' own constants or declared field names: `wire.py`'s two literals, `converters.Digest`, `specgen1c/records.py`.

## Real schemes in the tree

A grep of `src/`, `tests/`, `scripts/` and `spikes/specgen1c/` found `sha256/c14n-1` (123), `sha256/raw-1..4`, `sha1`,
`sha512` and `md5/c14n-1`, plus the new test's 16-character `md5abcdefghijklm`. All fit the caps. Every `check_digest`
caller reads c14n-1 digests (the log header, frame header, wire and specgen1c records). No value the code produces or
reads moves from `bad_version` to `bad_shape`. The only schemes that move are past the caps, and they are still refused.

## Runs (export, `simcore.__file__` checked)

- `tests/test_refusals.py`: 36 passed.
- `spikes/specgen1c/tests/test_specgen1c_records.py` **could not run here**. It imports `specgen1b.strict`, which the
  sealed exclusion leaves out, so collection fails with a ModuleNotFoundError. In its place I called `check_digest` on
  the test's input (`sha512/c14n-1:` + 64 zeros, what=`engine`). The result was `bad_version`, and the message
  `engine is a sha512/c14n-1 digest; this reader knows sha256/c14n-1` matches the test's regex. `records._digest`
  passes `str(exc)` through, so the test should pass, but that is unverified here. The pre-slot gate's full run is
  the real evidence.
- Plant, in a copy (deleted since): the pattern unbounded (`+` in place of each cap). The result was
  `test_a_refused_digest_echoes_its_scheme_bounded` FAILED at the `BAD_SHAPE` assertion, 1 failed and 35 passed. The
  test can fail.

## Statuses

- **N1: fixed.** The bound is now in the pattern, not in `shown()`. My report's N1 row, which says `shown`, describes
  the superseded fix, and this addendum replaces it.
- **D2-T1: fixed.** `digest.py` imports only `refusals` again (stdlib aside), so O270's sentence "imports only
  `refusals`" is true as written. No edit to O270 was needed.

No blocking finding under the stop rule.
