# Person re-identification probe: results

Protocol: `protocol.md`, frozen at `c9b3070`. Maxim: a local clone at `0dd412e4`, detached, with its own venv
(core dependencies only; numpy 2.5.5). Nothing in this file changes the protocol.

## Step 0, feasibility (2026-11-25)

`spikes/person_reid_probe/step0.py`, run as `<maxim-clone>/.venv/bin/python -I spikes/person_reid_probe/step0.py`:

```text
1 person modality accepted: True
2 same person completes: True; different person separates: True
3 no socket opened: True (a socket would have raised)
4 files written: none
5 deterministic partition: True [0, 0, 1, 0]
```

Reading: the `"person"` modality is accepted by `SensorEncoder.encode_sensors` on a fresh `EntorhinalCortex` with no
runtime, ATL or NAc. One person's frames complete and a different person separates, at threshold 0.95. Nothing opened
a socket, including at import, and nothing was written under the temporary HOME or working directory. Two runs gave
the same partition. Step 0 passes; Stage 1 may start.
