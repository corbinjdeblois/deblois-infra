# Executable infrastructure

Infrastructure code and automation are grouped here in the public monorepo. Add directories only when content exists: `terraform/`, `ansible/`, `containers/`, `scripts/`, `monitoring/`, `configurations/`, and future `kubernetes/`. GitHub workflows stay at root `.github/workflows/`.

Start with WP-001 Python tooling in `scripts/python/` and colocated tests. Document tool-specific usage in component READMEs. Use reviewed non-sensitive desired values and inject restricted inputs from protected storage at runtime. Never commit secrets, Terraform state, sensitive plans, raw configuration exports or unredacted logs. Public workflows must never run on a privileged infrastructure runner. Privileged execution uses a reviewed pinned revision in a trusted local environment or an isolated approved workflow, with a private execution repository only if required.

This directory does not imply that any infrastructure code has been deployed.

### Live readiness evaluation

The `--live-status` command retrieves actual GitHub
issue states and evaluates them against the dependency
manifest.

Owner approval comments provide explicit completion
attestation and an evidence reference.

Reopened issues require fresh approval.

Manual control labels identify active work, selected
optional enhancements and deferred host alternatives.

Live evaluation is read-only.

### Dashboard generation

The `--dashboard-preview` command generates Markdown
from live evaluated GitHub issue states.

The dashboard includes separate scope progress counts,
a baseline Mermaid dependency graph, ready work packages,
issue links and explanatory blocker reasons.

The preview does not modify files or repository metadata.

Publication is restricted to the designated tracker
section of the root README.md.

### Dashboard publication

The `--update-readme` command updates only the reserved
implementation tracker section of the root README.md.

Marker validation rejects missing, duplicate, reversed
or malformed markers before publication.

Content outside the reserved section is preserved
byte-for-byte.

Unchanged dashboard content does not trigger a file
rewrite or publication timestamp update.

Local changes are checked before replacing the README.
Remote concurrency protection is handled separately
by the hosted publication workflow.
