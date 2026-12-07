# Skill layout

- `original/<id>`: VCFJ-authored skills.
- `imported/<publisher>/<id>`: verbatim upstream files, pinned to a commit.
- `adapted/<language>/<id>`: explicitly separate adaptations or translations, with distinct IDs, `adaptedFrom`, original credits, licenses and modification notes.

Each directory contains `SKILL.md`, `metadata.json` and necessary license notices and supporting resources. Upstream files without frontmatter are preserved as-is and may remain pending until independently assessed for client compatibility. Store editorial limitations in metadata, not imported content. Only independently approved entries appear in the generated MCP catalog.
