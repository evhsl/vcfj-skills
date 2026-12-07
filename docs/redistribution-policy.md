# Redistribution and creator credit

Only redistribute files whose rights have been checked individually at a pinned upstream commit, including nested licenses, notices, references and bundled code. Public availability alone is not permission. Currently the automated importer accepts MIT and Unlicense only. Other permissive licenses may be enabled after implementing their specific obligations; noncommercial, unclear and unlicensed material is excluded by default.

Every external skill must identify the original creator(s), original repository and exact source file at a full commit SHA, SPDX license, attribution, and complete upstream license text. Preserve all relevant copyright and third-party notices. Translations and adaptations require explicit modification notes and must never imply authorship by VCFJ of upstream work. Keep attribution visible in the GitHub folder, catalog UI and MCP response, including when a resource is retrieved alone.

Static review is not functional verification or legal clearance. Exclude files with unresolved rights or dependencies. Never execute imported scripts on the server. Keep investigative material and private data outside the public repository.

## Originals and adaptations

The canonical imported SKILL.md must be byte-identical to the pinned upstream file, even when the file is repackaged under a different filename. Never edit upstream text in place. Record the upstream Git blob SHA in metadata as `sourceBlob` when verified. Editorial warnings and limitations belong in metadata `reviewNotes`, not inside the original. Do not activate an original with unresolved safety or rights concerns. Optional VCFJ adaptations live in `skills/adapted/<language>/<distinct-id>/`, retain licenses and attribution, link to the original with `adaptedFrom`, and are separately reviewed. Do not count variants as distinct upstream skills or represent upstream ratings as VCFJ assessments. Prefer original VCFJ work for genuinely new methods. Existing public pending files remain subject to rights review; pending does not establish redistribution permission.
