# Library audit

Run `npm run audit` from the repository root. The deterministic offline report is written to `audit-output/report.json`. It includes all metadata-bearing skills, including pending and rejected entries, with stable ordering, hashes, resource checks, dependency flags and duplicate candidates.

The audit is read-only with respect to the skills and public catalog. It does not execute upstream examples or make network calls. Review flags are heuristic prompts for human investigation, not evidence of wrongdoing, verified license clearance, or quality scores. Similarity uses five-word shingles and Jaccard overlap (threshold 0.65); translated or methodologically similar skills can escape this test. References are detected only for selected local path forms.

Structural errors are recorded rather than hiding other findings. Use `npm run audit -- --strict` to fail on structural errors. CI initially produces an informational report so existing issues can be triaged before requiring strict mode.

Local MIT/Unlicense text checks do not prove upstream rights. Review exact source commits and nested notices separately. A behavioral benchmark must use synthetic or explicitly authorized material, compare baseline and skill-assisted outputs, and record model, rubric, token usage and evidence before approval.
