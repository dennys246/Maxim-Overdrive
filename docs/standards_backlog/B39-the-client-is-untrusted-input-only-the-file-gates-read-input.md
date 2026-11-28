---
version: 1
id: B39
slug: the-client-is-untrusted-input-only-the-file-gates-read-input
title: The client is untrusted input (only the file gates read input)
date: unknown
rule: The client is untrusted input (only the file gates read input)
lands_with: untrusted code (mods, plugins) able to reach `src/`
status: open
---
`scripts/lint_inputs.py` guards mistakes, not adversaries (owner, 2026-11-21): five review rounds of step 3b(b) each found a further deliberate spelling (a computed `getattr`, `vars(module)['_private']`, `__builtins__.getattr`, frame attributes, format fields), each folded into the corpus. Code that reaches `src/` from outside this repository makes `src/` adversarial; then the input rule needs a capability boundary (a separate process or interpreter for that code), not a longer list.
