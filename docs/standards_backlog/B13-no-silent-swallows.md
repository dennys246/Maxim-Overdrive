---
version: 1
id: B13
slug: no-silent-swallows
title: No silent swallows
date: unknown
rule: No silent swallows
lands_with: open
status: open
---
Ruff's BLE and S110 catch `except Exception` and `except: pass`. They don't catch a narrow `except` that returns a fallback without reporting it; that is a reviewer's job until a lint exists.
