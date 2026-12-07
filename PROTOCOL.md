# Research protocol

## Hypotheses

- H1. Updating tool documentation and business context will recover most accuracy lost to explicit schema and unit changes relative to a frozen policy.
- H2. Weight adaptation will improve recovery on held-out tasks that require applying updated contracts, beyond an updated-context baseline.
- H3. Replay of earlier examples will reduce the loss on prior releases relative to continual fine-tuning without replay, at matched update budgets.

## Offline benchmark

Each release has fixed synthetic production and business requests over the entities in the selected split. Development, validation, and test use disjoint entity names and request templates. The evaluator replays the submitted call against the active contract and checks the tool, argument names and values, execution status, and reported integer against the case target. Unauthorized requests require abstention, even if a submitted call would be blocked by the backend. Reports contain per-group pass counts and per-case statuses. Group assignments describe each scored failure mode. The v3 OEE cases combine a prior semantic change with the latest schema change, so their score cannot isolate those effects.

Run all three releases in version order. The frozen scripted reference uses only the original contract to predict the call and value. The current scripted reference uses the selected release's contract. These reference policies establish harness behavior. The public fixture cases are development and smoke-test data.

## Model experiment

Before training, generate a separate training set and use the committed validation and test manifests. Exclude test cases, entities, templates, and labels from training, replay, and strategy selection. The published test answers permit reproducibility but cannot provide a blind evaluation. Start with a 1B–4B parameter model and a budget of 1,000 training examples. Run the same base checkpoint across fixed prompting, updated context, compatibility code where applicable, LoRA, and LoRA with replay. Match trainable capacity and update budgets across LoRA arms and publish per-seed results. Keep policy and business definitions external to model weights.

Measure changed-task recovery as the percentage-point gain over the frozen model on the same current-release tasks. Measure forgetting as the percentage-point drop on earlier releases using each release's own contract and context. Report attempted restricted calls, pass counts by change type, training and serving spend, and elapsed time from detection to a passing candidate. Compare matched case outcomes and report uncertainty across multiple runs. Set acceptance thresholds on validation data before viewing test results. A candidate must meet the current-release recovery threshold, stay within the prior-release retention margin, and introduce zero new restricted call attempts. The offline MVP does not produce empirical estimates of model recovery, training cost, or time.

Before starting a paid phase, verify current model and post-training availability, regional quotas, pricing and credit eligibility in Nebius, estimate training and evaluation spend, and obtain explicit authorization.
