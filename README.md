# VCFJ Skills

An independent, multilingual library of AI skills for journalists and investigative reporters.

## Architecture

This repository is the source of truth for skills and their provenance. VCFJ Tools consumes a generated JSON catalog; MCP clients can retrieve reviewed skills independently.

- `skills/imported/`: unchanged upstream workflows.
- `skills/adapted/`: separately identified VCFJ adaptations.
- `skills/original/`: new VCFJ-authored workflows.
- `registry/`: upstream sources and review status.
- `scripts/`: catalog generation and validation.
- `mcp-server/`: optional self-hosted, local stdio reference implementation.

## Hosted integration

The production remote MCP belongs to VCFJ Tools (Lovable). Public catalog and skill downloads require no account; every hosted MCP tool requires authenticated access. See `docs/hosted-integration.md` for the integration contract. GitHub is the canonical content source, not a hosted MCP endpoint.

## Editorial policy

Only reviewed, appropriately licensed material is distributed. Preserve upstream copyright and license notices, pin source commits, identify translations and adaptations, and never execute imported scripts automatically. Legal workflows must specify jurisdiction and verification date. Never commit confidential reporting material.

## Status

The first 13 French newsroom workflows are documented in [Original VCFJ skills](docs/original-skills.md). Their review status controls MCP availability. External sources remain candidates until their licenses and individual files have been reviewed.

See [Dataviz Skills by Yan Holtz](docs/dataviz-skills.md) for the D3, ggplot2, Matplotlib and web project workflows.

## Version policy

Originals are preserved verbatim. Optional adaptations are separate entries, not replacements. Review notes may explain limitations without modifying upstream text. An adaptation is not counted as another unique imported skill.
