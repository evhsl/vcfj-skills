# Behavioral evaluation protocol

Compare baseline (no skill) and assisted (exact pinned skill and reviewed resources) on identical synthetic or explicitly authorized inputs. Use the same model version, tools, settings and budget. Randomize presentation order to reviewers and blind condition labels where practicable. Record every failure, including refusals, incorrect citations, fabricated facts and tool actions. No real confidential sources or personal records in public fixtures.

Score each output on six criteria from 0 (unacceptable) to 4 (excellent), using the weights in registry/evaluation-rubric.json. The score is a weighted percentage; the proposed threshold is 80. Record measured input and output tokens for both conditions rather than guessing; if unavailable, mark evaluation incomplete. Token efficiency must be evaluated relative to comparable task success, not brevity alone.

Require at least three distinct paired cases per skill, including a normal case, an ambiguity or missing-data case and an adversarial or safety case. Proposed minimum mean improvement over baseline is five points. These provisional thresholds are not evidence of validity and should be calibrated on reviewer agreement and actual results.

Rights, source protection and safety are non-compensatory gates. A gate failure blocks approval regardless of score. A gate may be marked unresolved; unresolved is not pass. Reviewers must cite concrete output evidence and sign off separately. Automated scoring does not confer legal clearance or publication readiness. Existing static approvals remain separate from behavioral evaluation results.

No paid model calls are made by this phase. The rubric is a specification, not a completed benchmark. Store only non-sensitive fixtures and results in GitHub; never include private source material or API keys.

## Offline pilot commands

Copy `benchmarks/settings.example.json` and enter an exact model version. Run `npm run benchmark:plan -- benchmarks/suites/fact-check-workflow.json SETTINGS.json`. The plan pins the catalog hashes and randomizes trial order. Execute both conditions externally using identical settings and the exact skill/resource bundle only for assisted trials; record actual provider token usage, output, status, model and settings hash. A plan alone is not proof of execution. The runner does not call models or enforce external provider settings. Use a fresh output directory for each run; files are not overwritten.

Use `node scripts/benchmark.mjs packet PLAN.json RESULTS.json` to generate the condition-blind review packet. Reviewers should not receive the plan, and may infer condition from output content. Use `npm run benchmark:score -- SUITE.json PLAN.json RESULTS.json REVIEWS.json RIGHTS.json` to score reviewed outputs. See benchmark-lib.mjs and its synthetic tests for record fields. The score is a recommendation for human review, never automatic approval. No real model results are bundled.
