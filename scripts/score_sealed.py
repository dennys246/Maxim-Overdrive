"""Judge the sealed set's calls and check them against their baseline (B95). Only the owner runs this, in their own
terminal: it is the one code that reads the set, and it prints counts and digests alone.

    .venv/bin/python scripts/score_sealed.py --baseline                          # once, before seal_set.py
    .venv/bin/python scripts/score_sealed.py --identity <age-plugin-se identity> # after: Touch ID decrypts

``--baseline`` reads the plaintext set, still in the tree, and splits the corpus fixture in two: the gate's half
(``corpus_verdicts.json``, every call outside the set) and the set's (``sealed_verdicts.json``). It writes nothing
unless the two halves together give exactly the verdicts the old fixture recorded at 2109aa1.

Without it, the archive is decrypted into memory, its digests checked against its manifest, and its run files'
calls judged and compared with ``sealed_verdicts.json``. Anything raised while reading the set's runs is named by
its type alone (``spec_corpus.sealed_calls``), a ``place`` call that raises by its key alone (``spec_corpus.judge``),
and every refusal prints its message, never a traceback. It refuses a shell with no terminal, as a session's is.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import sys
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import age_cli
import sealed_set
import spec_corpus
from spec_corpus import ROOT, RunFile, Summary

FIXTURES = ROOT / "tests" / "fixtures" / "imagination"
GATE = FIXTURES / "corpus_verdicts.json"
SEALED = FIXTURES / "sealed_verdicts.json"
RECORDED_AT = "2109aa1"  # the verdicts are still the ones place gave there; the baseline checks it


@dataclass(frozen=True)
class Fixtures:
    """Where the two halves of the corpus's verdicts are kept."""

    gate: Path = GATE
    sealed: Path = SEALED


def baseline(fixtures: Fixtures, *, runs: Path = spec_corpus.STAGE1B_RUNS) -> tuple[Summary, Summary]:
    """Split the corpus fixture into the gate's half and the sealed set's, from the plaintext under ``runs``; refused,
    writing nothing, unless the two together are the verdicts the gate fixture holds now."""
    old = spec_corpus.read_summary(fixtures.gate)
    sealed_calls = spec_corpus.sealed_calls(spec_corpus.sealed_runs(runs))
    if not sealed_calls:
        raise sealed_set.SealedSetError("the sealed set has no calls in this tree: it is sealed already, or absent")
    gate_calls = spec_corpus.corpus_calls(runs)
    whole = spec_corpus.judge(spec_corpus.union(gate_calls, sealed_calls), redact=True)
    if whole != old:
        raise spec_corpus.CorpusError(
            f"the split's union gives {whole.calls} calls with digest {whole.sha256}, not the fixture's "
            f"{old.calls} with {old.sha256}: nothing written"
        )
    gate, sealed = (spec_corpus.judge(c, redact=True) for c in (gate_calls, sealed_calls))
    halves = ((fixtures.gate, gate), (fixtures.sealed, sealed))
    for path, half in halves:  # both written aside first, so a failed write leaves the old fixture as it was
        spec_corpus.write_summary(path.with_name(path.name + ".new"), half, recorded_at=RECORDED_AT)
    for path, _ in halves:
        path.with_name(path.name + ".new").replace(path)
    return gate, sealed


def score(archive: Path, manifest: Path, identity: Path, *, fixture: Path, env: Mapping[str, str]) -> Summary:
    """The archive's calls judged, after its digests match ``manifest``; refused unless they match ``fixture``."""
    expected = sealed_set.read_manifest(manifest)
    data = archive.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected.archive_sha256:
        raise sealed_set.SealedSetError("the archive's digest is not the manifest's")
    tar = age_cli.decrypt(archive, identity, env=env)
    if hashlib.sha256(tar).hexdigest() != expected.tar_sha256:
        raise sealed_set.SealedSetError("the decrypted tar's digest is not the manifest's")
    members = sealed_set.unpack(tar)
    runs_prefix = spec_corpus.STAGE1B_RUNS.relative_to(ROOT).as_posix() + "/"
    runs = [RunFile(m.rel, m) for m in members if m.rel.startswith(runs_prefix) and spec_corpus.is_run_name(m.name)]
    got = spec_corpus.judge(spec_corpus.sealed_calls(runs), redact=True)
    want = spec_corpus.read_summary(fixture)
    if got != want:
        raise spec_corpus.CorpusError(
            f"the sealed set's verdicts moved: {got.calls} calls, digest {got.sha256}, counts {got.counts}; "
            f"the baseline has {want.calls}, {want.sha256}, {want.counts}"
        )
    return got


def _report(name: str, summary: Summary) -> None:
    print(f"  {name}: {summary.calls} calls, digest {summary.sha256}")
    print(f"    counts: {summary.counts}")


def main(argv: Sequence[str] | None = None, env: Mapping[str, str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--baseline", action="store_true", help="split the fixture from the plaintext, before sealing")
    mode.add_argument("--identity", type=Path, help="the owner's age identity file (age-plugin-se)")
    args = parser.parse_args(argv)
    try:
        sealed_set.refuse_unless_a_terminal(sys.stdin)
        if args.baseline:
            gate, sealed = baseline(Fixtures())
            print("score_sealed: baseline written")
            _report("gate", gate)
            _report("sealed", sealed)
            return 0
        got = score(sealed_set.ARCHIVE, sealed_set.MANIFEST, args.identity, fixture=SEALED,
                    env=os.environ if env is None else env)  # fmt: skip
    except (spec_corpus.CorpusError, sealed_set.SealedSetError, age_cli.AgeError) as exc:
        print(f"score_sealed: refused: {exc}", file=sys.stderr)  # the message only: a chain may quote a spec
        return 1
    print("score_sealed: the sealed set's verdicts match the baseline")
    _report("sealed", got)
    return 0


if __name__ == "__main__":  # pragma: no cover - the owner's command line; main is tested directly
    raise SystemExit(main())
