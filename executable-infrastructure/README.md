# Executable infrastructure

Infrastructure code and automation are grouped here in the public monorepo. Add directories only when content exists: `terraform/`, `ansible/`, `containers/`, `scripts/`, `monitoring/`, `configurations/`, and future `kubernetes/`. GitHub workflows stay at root `.github/workflows/`.

Start with WP-001 Python tooling in `scripts/python/` and colocated tests. Document tool-specific usage in component READMEs. Use reviewed non-sensitive desired values and inject restricted inputs from protected storage at runtime. Never commit secrets, Terraform state, sensitive plans, raw configuration exports or unredacted logs. Public workflows must never run on a privileged infrastructure runner. Privileged execution uses a reviewed pinned revision in a trusted local environment or an isolated approved workflow, with a private execution repository only if required.

This directory does not imply that any infrastructure code has been deployed.
