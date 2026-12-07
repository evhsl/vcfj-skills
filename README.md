# VCFJ Skills

An independent, multilingual library of AI skills for journalists and investigative reporters.

## Architecture

This repository is the source of truth for skills and their provenance. VCFJ Tools consumes a generated JSON catalog; MCP clients can retrieve reviewed skills independently.

- `skills/`: original, imported and adapted workflows.
- `registry/`: upstream sources and review status.
- `scripts/`: catalog generation and validation.
- `mcp-server/`: read-only skill discovery and retrieval.

## Editorial policy

Only reviewed, appropriately licensed material is distributed. Preserve upstream copyright and license notices, pin source commits, identify translations and adaptations, and never execute imported scripts automatically. Legal workflows must specify jurisdiction and verification date. Never commit confidential reporting material.

## Status

Early development. External sources are candidates until their licenses and individual files have been reviewed.
