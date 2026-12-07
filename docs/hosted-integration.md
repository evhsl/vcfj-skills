# Hosted integration contract

VCFJ Tools owns the remote Streamable HTTP MCP and authentication. This repository owns the public catalog and reviewed skill files. Fetch catalog and files from the same pinned GitHub commit; cache validated snapshots and never expose upstream credentials. The local stdio server remains optional.

## Access

Public UI and downloads: no login. Remote MCP: require authenticated non-anonymous users for every protocol operation, except public OAuth discovery metadata. Use standards-compliant OAuth for the actual client, validate issuer, audience/resource, expiry and scope; deny invalid tokens and return appropriate authentication challenges. No public tool execution endpoint or bearer tokens in URLs. Use existing VCFJ Tools identity where available.

## Tools

- search_skills(query, language?, category?, limit?): return only id, name, short description, language, category; default 5, max 20.
- get_skill(id): return reviewed instructions plus attribution and version; never execute upstream scripts.
- list_skill_resources(id): list approved supporting resources without content.
- get_skill_resource(id, resource_id): fetch one approved resource, bounded response size; never accept arbitrary URL or path.

Catalog schema v1: registry/catalog.json. Empty catalog is valid. Only reviewStatus=approved entries are served. Unknown IDs return explicit errors. External content needs author, license, source URL, pinned commit and attribution. Do not promise resources until the registry explicitly includes them.

## Privacy and abuse prevention

No storage or analytics of search strings, prompts, documents or tool payloads. Do not log authorization headers. Apply per-account and global rate limits server-side, with configurable defaults and 429 responses. Aggregate operational counters only, short retention. No model calls, embeddings or AI billing on the server. No service credentials in frontend.

## Acceptance tests

Anonymous remote MCP access denied; valid account can initialize/list/call; expired/wrong audience tokens denied; public catalog accessible; search limits enforced; unknown/unapproved skills denied; no path traversal; revoked access handled according to documented token lifetime; no sensitive logging. Verify at least one real MCP client OAuth flow before declaring production ready.
