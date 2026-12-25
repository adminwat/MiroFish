# AGENTS.md

## Repository Classification

This repository is part of the WaterLux multi-repository platform.

**Disposition**: Check `.repo-disposition` or infer from `Cargo.toml` / `package.json`.

## Non-Negotiable Mandates

1. **Zero Hardcoding**: No hardcoded domains, peer service URLs, locale codes, repository names, crate names, or secrets in source code, Dockerfiles, deploy configs, or CI workflows. Every configurable value loads from typed config structs, environment variables, or schema-registry TOML files.

2. **SSOT Schema-Driven Artifacts**: All service configs, route tables, webhook contracts, template schemas, and edge rules derive from typed source-of-truth definitions. Never hand-edit generated artifacts or duplicate magic strings across files.

3. **Typed Locale Propagation**: Every user-facing route, message template, currency/unit formatter, and event payload carries a typed `LocaleId` (or the platform equivalent). Adding new countries/languages requires zero schema rewrites.

4. **Backward-Compatible Evolution**: New fields on shared payloads use `#[serde(default)]` (Rust) or optional types (TypeScript) so existing producers/consumers never break during rolling deploys.

5. **Verification Before Conclusion**: Run the full local test suite (`cargo test` / `npm test` / project-specific checks) and confirm CI green before claiming any task complete. An edit, merge, or HTTP 200 alone is not proof of correctness.

## Governance Sync

- `AGENTS.md` is the canonical governance file. `CLAUDE.md` is a symlink to it.
- `.githooks/pre-push` runs the project's test suite before allowing a push.
- These files must contain zero hardcoded repository names, crate names, domains, or locale strings.
