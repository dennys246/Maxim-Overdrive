---
version: 1
id: B29
slug: the-client-is-untrusted-input-only-the-file-gates-read-input
title: The client is untrusted input (only the file gates read input)
date: unknown
rule: The client is untrusted input (only the file gates read input)
lands_with: '**done** (step 3b part b)'
status: done
done_in: step 3b part b
---
Two routes go through a value, the input rule's stated blind spot (step 3b delta round 7, D7-N1, D7-N2). `maxim_overdrive.data.data_dir()` hands game code an unrestricted `Path`, so `(data_dir() / 'x.yaml').read_text()` would skip the strict YAML gate; no caller does it today. Dunder attributes on a value reach a module's globals (`contextmanager(len).__globals__['os']`, or a `str.format` field naming `__globals__`). Fixed in step 3b part (b): `data_dir` returns a `loaders.DataPath`, which joins bare names and which only the loaders open; `scripts/lint_inputs.py` refuses `__globals__`, `__dict__`, `__builtins__`, `__subclasses__`, `__code__` and `__closure__` attributes and dunder format fields in `src/`, and filesystem and receive methods on any value outside the gates; the reviewer's four corpus rows are in `tests/test_lint_inputs_corpus.py`.
