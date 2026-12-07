# EvolvingAI roadmap

This plan starts from the offline EvoEnterprise-Bench MVP. Durations are estimates for focused part-time work and depend on access to a suitable model and compute.

| Phase | Estimate | Deliverable | Exit criterion |
| --- | --- | --- | --- |
| 1. Benchmark foundation | 1–2 weeks | Versioned scenario files, documented tool contracts, seeded case generation, separate development and held-out test manifests, dataset hashes | A clean checkout reproduces all cases and scores, and the test manifest is frozen before model work |
| 2. Model evaluation | 1–2 weeks | A local or user-provided inference adapter, output parser, run metadata, and frozen-prompt versus updated-context baselines | One small open model can be evaluated across all releases with per-group scores and retained raw predictions |
| 3. Adaptation experiment | 1–2 weeks after budget approval | Matched LoRA and LoRA-with-replay runs, checkpoints, and an experiment log | Both runs use the same base model, train budget, and independent test set; spend stays within an approved limit |
| 4. Analysis and release | 1 week | Multi-seed comparison, forgetting and safety analysis, cost and recovery-time report, reproducibility instructions | Results can be rebuilt from pinned data, model revisions, configuration, and seeds |

## Immediate sequence

1. Move the current hard-coded scenario definitions into versioned data files while keeping execution and scoring deterministic.
2. Expand the scenario generator to include varied wording, entities, tool errors, and permission changes. Freeze a held-out test manifest that does not share request templates or entity values with training.
3. Implement an adapter that takes a case and a tool contract, records the model's response, and submits predictions through the existing evaluator.
4. Measure fixed-prompt, updated-context, and compatibility-code baselines before deciding whether weight updates add value.
5. Check Nebius model availability, regional access, current prices, quotas, and credit terms. Prepare a capped cost estimate and request explicit authorization before any paid experiment or training.
6. Run the LoRA and replay comparison, then publish the full evaluation with limitations and exact replication commands.

## Decision gates

- Keep the hidden test set sealed until the strategies and acceptance thresholds are selected using development and validation cases.
- Advance a candidate only if it meets the predeclared current-release recovery threshold, stays within the earlier-release retention margin, and introduces no restricted tool attempts.
- Treat the current scripted reference scores as harness checks. They do not measure language model performance.
