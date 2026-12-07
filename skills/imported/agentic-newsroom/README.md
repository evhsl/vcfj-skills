# Agentic Newsroom

Original creators: Emma Bingham and Ian Clester. Copyright (c) 2026 Emma Bingham and Ian Clester. MIT license; original notices are preserved in each skill folder.

Upstream: https://github.com/emmapbingham/agentic-newsroom
Pinned revision: 3c044439f5c53edd90a5cb903edcd94d2a9177dc

## Seven workflows

- profile-dataset: inspect raw structured data.
- ingest-to-sqlite: build an auditable corpus.
- orient-sqlite-corpus: audit coverage and quality.
- explore-sqlite-corpus: prepare an exploration notebook.
- sweep-for-screens: design reproducible screening queries.
- fish-for-leads: run screens and triage candidate leads.
- track-investigation: verify and maintain case files.

## Integration prerequisites

The last three form a coupled suite and remain pending in the public catalog until integration is verified. Bind an authorized read-only corpus, private working directory, private editorial ledger initialized with fish-for-leads/assets/schema_newsroom.sql, corpus documentation, and human reviewer roster. The upstream project-specific shell launcher is not bundled. Do not copy upstream case files or datasets into this library. Use a disposable working directory and synthetic data for smoke tests. Review scripts and authorize local writes, dependency installation, external queries and paid agent fan-out separately. Never execute imported code on the hosted MCP. Do not send sensitive investigation material to external services without authorization. Require human verification, privacy review and editorial sign-off before contact or publication. Contradictions and statistical anomalies are leads, not proof; a failed refutation is not certainty.

These notes are VCFJ integration guidance, not a modification of the original skills. Functional integration has not yet been verified.
