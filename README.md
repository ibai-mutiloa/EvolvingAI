# EvolvingAI / EvoEnterprise-Bench

EvoEnterprise-Bench measures how well small language models can adapt to changes in synthetic enterprise tools while retaining prior capabilities. The first release is an offline test harness with two scripted reference policies and an interface for scoring external predictions.

## Run locally

Use Python 3.10 or later from the repository root. The benchmark uses the standard library.

```sh
python -m unittest discover -v
python benchmark.py --version v3 --baseline frozen
python benchmark.py --version v3 --baseline current
python benchmark.py --version v3 --export-cases
python benchmark.py --version v3 --predictions predictions.json
```

Each case expects a single tool call and a reported integer result. External systems should save a JSON object keyed by exported case ID, with one response per case. For example, the v3 response for `v3/north/oee` is `{"tool":"oee","arguments":{"site":"north"},"value":4000}`. For explicit abstention submit `{"tool":null,"arguments":{},"value":null}`. OEE is expressed in basis points. Energy uses kWh in v1/v2 and Wh in v3. Other outputs are synthetic integers.

| Release | Environment changes | Cases | Frozen passes | Current passes |
| --- | --- | ---: | ---: | ---: |
| v1 | Nine operations metrics plus the original OEE and a sales access rule | 33 | 33 | 33 |
| v2 | OEE switches from gross to net output | 33 | 30 | 33 |
| v3 | OEE renames its argument, energy changes units, and emissions becomes available | 36 | 27 | 36 |

See the [research protocol](PROTOCOL.md) for hypotheses and scoring, and the [roadmap](ROADMAP.md) for the next implementation and experiment phases.
