
# Implementation Tracker

## 1. Purpose

The implementation tracker provides dependency-driven work-package tracking for Deblois Tech.

It operates independently of the physical infrastructure and uses GitHub Issues, a version-controlled dependency manifest, Python and GitHub-hosted workflows.

The tracker manages implementation readiness and progress. It does not provision, configure or modify operational infrastructure.

## 2. Engineering references

- [High-Level Design](../../engineering/03-design-high-level.md)
- [Low-Level Design — Section 13](../../engineering/04-design-low-level.md)
- [Implementation Plan — Section 8](../../engineering/06-delivery-implementation-plan.md)
- [Verification & Acceptance Plan — Section 4](../../engineering/07-plan-verification-acceptance.md)
- [WP-001 Verification Record](../../operations/verification/WP-001-tracker.md)

## 3. Sources of truth

| Record | Authority |
| --- | --- |
| Implementation strategy | Document 06 |
| Dependency definitions | Reviewed dependencies.yml |
| Live implementation status | GitHub Issues |
| Acceptance evidence | Verification records and linked issue evidence |
| Generated dashboard | Derived presentation only |

The generated dashboard is not an independent source of implementation status.

## 4. Repository structure

The following structure represents the intended completed implementation.

    implementation-tracker/
    ├── README.md
    ├── dependencies.yml
    ├── update_implementation.py
    └── tests/
        └── test_tracker.py

Associated repository files:

    .github/
    ├── ISSUE_TEMPLATE/
    │   └── work-package.md
    └── workflows/
        └── implementation-tracker.yml

    operations/verification/
    └── WP-001-tracker.md

The generated dashboard will reside within the reserved section of the root README.md.

## 5. Dependency manifest

The dependency manifest translates the work-package catalogue and prerequisite gates defined in Document 06 into machine-readable YAML.

### 5.1 Structure

| Section | Purpose |
| --- | --- |
| schema_version | Manifest format version |
| milestones | Engineering milestone identifiers and names |
| gates | Prerequisite qualification and approval definitions |
| alternatives | Conditional prerequisite paths |
| work_packages | Work-package identifiers, scope and dependencies |

### 5.2 Identifiers

Engineering identifiers remain independent of GitHub issue numbers.

| Identifier | Meaning |
| --- | --- |
| M0–M7 | Delivery milestones |
| WP-001–WP-037 | Work packages |
| G-00–G-21 | Prerequisite gate definitions |
| G-NN/WP-NNN | Scoped gate instance |
| HOST-PC-QUALIFIED | Existing PC qualification |
| HOST-SERVER-QUALIFIED | Replacement server qualification |

Identifiers remain stable throughout the engineering lifecycle.

### 5.3 Dependency fields

| Field | Purpose |
| --- | --- |
| id | Stable engineering identifier |
| name | Human-readable name |
| scope | Work-package scope classification |
| milestone | Associated delivery milestone |
| requires_all | Mandatory AND prerequisites |
| requires_any | Alternative prerequisite groups |
| scoped | Indicates a gate requiring independent scoped instances |
| completion | Additional completion semantics where applicable |

### 5.4 Dependency semantics

- Every prerequisite in `requires_all` must be satisfied.
- At least one prerequisite in each `requires_any` group must be satisfied.
- Scoped gates apply only to their associated workload or service.
- Host selection requires an explicitly selected qualified host and supporting evidence.
- Invalidated prerequisites require dependent work to be reviewed.
- Closed-not-planned issues do not satisfy prerequisites.
- Milestone order does not override actual dependency relationships.

### 5.5 Scope classifications

| Code | Meaning |
| --- | --- |
| B | Initial baseline |
| L | Required later maturity |
| E | Optional or conditional enhancement |

Optional enhancements are excluded from the baseline completion denominator.

Required later maturity remains part of the overall implementation scope.

## 6. Python implementation

### 6.1 Development dependencies

- Python 3.10 or later.
- PyYAML.
- Python standard library unittest module.

The reviewed software dependency versions will be pinned before hosted workflow deployment.

### 6.2 Manifest loading and validation

The manifest loader reads dependencies.yml and constructs a normalized dependency graph.

Validation includes:

- Supported manifest schema version.
- Duplicate YAML mapping keys.
- Duplicate engineering identifiers.
- Valid milestone references.
- Valid dependency lists and OR groups.
- Valid scope classifications.
- Valid scoped gate references.
- Missing prerequisite references.
- Circular dependencies, including potential OR paths.

Scoped gate definitions are expanded into independent graph instances.

Invalid dependency definitions prevent tracker evaluation.

### 6.3 Readiness evaluation

The readiness evaluator operates independently of GitHub API access.

It accepts a validated dependency graph and normalized issue states, returning a derived state and explanatory reasons for each graph node.

The GitHub adapter is responsible for retrieving issue states and establishing evidence validity before evaluation.

### 6.4 State model

| State | Meaning |
| --- | --- |
| Complete | Closed as completed with valid evidence and satisfied prerequisites |
| Ready | Applicable work with all prerequisites satisfied |
| In progress | Applicable ready work actively being implemented |
| Blocked | One or more required conditions are unsatisfied |
| Deferred | Optional unselected or inapplicable work |
| Needs review | Previously completed or active work with invalid prerequisites or evidence |

The evaluator does not modify infrastructure or automatically approve work-package completion.

Evidence freshness, explicit deferral handling and revalidation following prerequisite changes require further implementation and verification.

### 6.5 GitHub API adapter

The tracker uses the authenticated GitHub CLI to retrieve
repository milestones and issues.

Engineering milestone identifiers are mapped to GitHub
milestone numbers. Tracker-managed issues are identified
using a hidden `tracker-id` Markdown marker.

Duplicate identifiers and missing milestone mappings
prevent further processing.

The `--github-preview` option provides a read-only preview
of missing tracker issues.

### 6.6 Dashboard generation

Pending implementation.

The generated dashboard will reflect evaluated issue states, prerequisite relationships, blocker reasons and separate progress counts for baseline, required later maturity and selected enhancements.

Only the reserved tracker section of the root README.md may be modified.

## 7. Local usage

### 7.1 Development environment

Create an isolated Python environment and install PyYAML.

Example using PowerShell from the repository root:

    py -m venv "$env:TEMP\deblois-tracker-venv"

    & "$env:TEMP\deblois-tracker-venv\Scripts\python.exe" -m pip install PyYAML

The virtual environment is located outside the repository.

### 7.2 Manifest validation

From the repository root:

    & "$env:TEMP\deblois-tracker-venv\Scripts\python.exe" executable-infrastructure/implementation-tracker/update_implementation.py

The current command-line entry point loads and validates the manifest and reports graph statistics.

Live GitHub evaluation is not yet implemented.

### 7.3 Unit tests

From the implementation-tracker directory:

    python -m unittest discover -s tests -v

Alternatively, from the repository root using the isolated environment:

    Push-Location executable-infrastructure/implementation-tracker

    & "$env:TEMP\deblois-tracker-venv\Scripts\python.exe" -m unittest discover -s tests -v

    Pop-Location

The initial unit-test suite exercises:

- Manifest validation.
- Duplicate identifiers and YAML keys.
- Missing dependency references.
- Circular AND and OR dependencies.
- AND and OR evaluation.
- Host selection.
- Scoped gates.
- Prerequisite invalidation.
- Completion evidence.
- Optional scope.
- Missing issue states.

Tests use synthetic issue states and do not require GitHub credentials or infrastructure connectivity.

## 8. Hosted workflow

Pending implementation and verification.

The workflow will execute using GitHub-hosted runners and refresh the tracker following relevant repository and issue events.

Manual refresh will also be supported.

The workflow must preserve manually maintained README content, prevent uncontrolled write loops and fail safely when configuration or API errors occur.

## 9. Security boundary

The tracker must operate using narrowly scoped repository permissions.

It must not have:

- Privileged infrastructure credentials.
- Private network connectivity to operational infrastructure.
- Infrastructure deployment permissions.
- Access to restricted inventory or recovery information.

Public issue content is treated as untrusted input.

Generated output must contain only reviewed identifiers and sanitized status information.

## 10. Manual fallback

If tracker automation is unavailable, maintain work-package status and evidence manually in GitHub Issues.

Review prerequisites against the dependency manifest and do not mark work complete without valid acceptance evidence.

When automation is restored, reconcile the dashboard and derived labels against authoritative issue states.

The detailed refresh and reconciliation procedure will be completed and verified during WP-001.

## 11. Verification and acceptance

Formal acceptance is governed by Document 07, specifically VT-001-01 through VT-001-12.

Actual results and evidence are maintained in the [WP-001 verification record](../../operations/verification/WP-001-tracker.md).

The tracker is not considered operationally accepted until all applicable acceptance cases pass and owner acceptance is recorded.
