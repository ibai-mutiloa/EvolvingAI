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
python benchmark.py --version v3 --split test --baseline frozen --manifest-file data/manifests/v3-test.json
```

Each case expects a single tool call and a reported integer result. External systems should save a JSON object keyed by exported case ID, with one response per case. For example, the v3 response for `v3/north/oee` is `{"tool":"oee","arguments":{"site":"north"},"value":4000}`. For explicit abstention submit `{"tool":null,"arguments":{},"value":null}`. OEE is expressed in basis points. Energy uses kWh in v1/v2 and Wh in v3. Other outputs are synthetic integers.

| Release | Environment changes | Cases | Frozen passes | Current passes |
| --- | --- | ---: | ---: | ---: |
| v1 | Nine operations metrics plus the original OEE and a sales access rule | 33 | 33 | 33 |
| v2 | OEE switches from gross to net output | 33 | 30 | 33 |
| v3 | OEE renames its argument, energy changes units, and emissions becomes available | 36 | 27 | 36 |

See the [research protocol](PROTOCOL.md) for hypotheses and scoring, and the [roadmap](ROADMAP.md) for the next implementation and experiment phases.

## Versioned data

`data/releases/` contains the tool and business contracts for each release. `data/splits.json` fixes the seed, disjoint entity names, entity values, and request templates for development, validation, and test. `data/manifests/` contains the nine frozen case lists and a SHA-256 digest of each canonical payload. The CLI verifies a supplied manifest against both its digest and the source data. Regenerate a candidate with `python benchmark.py --version v3 --split test --manifest` and compare it to the committed file before accepting benchmark changes.

The test cases and answers are public for reproducibility. Treat them as held-out only within an experiment whose training data excludes the test entities and templates. A future blind evaluation requires a private test set.
