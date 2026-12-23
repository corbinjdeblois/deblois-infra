# Deblois Tech | Infrastructure & Platform Engineering

**Real infrastructure. Controlled experimentation. Automation by design.**

Deblois Tech is a personal and small-business infrastructure platform and a hands-on engineering lab. The project follows the complete infrastructure lifecycle — from requirements and architecture to deployment, verification, recovery and continuous improvement.

**Status:** Design and delivery planning approved; implementation underway. See the tracker below for current readiness.

<!-- BEGIN IMPLEMENTATION TRACKER -->
Last successful dashboard publication (UTC): 2026-12-23T22:19:35Z

## Implementation progress

Generated from GitHub issue states and the reviewed dependency manifest.

### Progress summary

| Scope | Complete | Total | Progress |
| --- | ---: | ---: | ---: |
| Initial baseline | 1 | 17 | 6% |
| Required later maturity | 0 | 9 | 0% |
| Selected enhancements | 0 | 1 | 0% |

### Baseline dependency graph

Solid arrows represent mandatory prerequisites. Dotted arrows entering OR groups represent alternative prerequisites.

```mermaid
flowchart TD
    n_G_00["G-00<br/>Complete"]:::complete
    n_G_01["G-01<br/>Needs review"]:::review
    n_G_02["G-02<br/>Complete"]:::complete
    n_G_03["G-03<br/>Ready"]:::ready
    n_G_04["G-04<br/>Ready"]:::ready
    n_G_05["G-05<br/>Ready"]:::ready
    n_G_06["G-06<br/>Ready"]:::ready
    n_G_07["G-07<br/>Ready"]:::ready
    n_G_08__WP_013["G-08/WP-013<br/>Ready"]:::ready
    n_G_08__WP_014["G-08/WP-014<br/>Ready"]:::ready
    n_G_09__WP_013["G-09/WP-013<br/>Ready"]:::ready
    n_G_09__WP_014["G-09/WP-014<br/>Ready"]:::ready
    n_G_09__WP_015["G-09/WP-015<br/>Ready"]:::ready
    n_G_10__WP_016["G-10/WP-016<br/>Ready"]:::ready
    n_HOST_PC_QUALIFIED["HOST-PC-QUALIFIED<br/>Needs review"]:::review
    n_HOST_SERVER_QUALIFIED["HOST-SERVER-QUALIFIED<br/>Deferred"]:::deferred
    n_WP_001["WP-001<br/>Complete"]:::complete
    n_WP_002["WP-002<br/>Ready"]:::ready
    n_WP_003["WP-003<br/>Needs review"]:::review
    n_WP_004["WP-004<br/>Needs review"]:::review
    n_WP_005["WP-005<br/>Needs review"]:::review
    n_WP_006["WP-006<br/>Blocked"]:::blocked
    n_WP_007["WP-007<br/>Blocked"]:::blocked
    n_WP_008["WP-008<br/>Blocked"]:::blocked
    n_WP_009["WP-009<br/>Blocked"]:::blocked
    n_WP_010["WP-010<br/>Blocked"]:::blocked
    n_WP_011["WP-011<br/>Blocked"]:::blocked
    n_WP_012["WP-012<br/>Blocked"]:::blocked
    n_WP_013["WP-013<br/>Blocked"]:::blocked
    n_WP_014["WP-014<br/>Blocked"]:::blocked
    n_WP_015["WP-015<br/>Blocked"]:::blocked
    n_WP_016["WP-016<br/>Blocked"]:::blocked
    n_WP_028["WP-028<br/>Blocked"]:::blocked
    n_WP_002 --> n_G_01
    n_WP_002 --> n_HOST_PC_QUALIFIED
    n_WP_002 --> n_HOST_SERVER_QUALIFIED
    n_G_00 --> n_WP_001
    n_G_00 --> n_WP_002
    n_WP_002 --> n_WP_003
    n_G_01 --> n_WP_003
    n_WP_003 --> n_WP_004
    n_WP_004 --> n_WP_005
    n_G_02 --> n_WP_005
    n_WP_005 --> n_WP_006
    n_G_03 --> n_WP_006
    n_WP_002 --> n_WP_007
    n_G_04 --> n_WP_007
    n_WP_004 --> n_WP_008
    n_WP_007 --> n_WP_008
    n_G_05 --> n_WP_008
    n_WP_008 --> n_WP_009
    n_WP_007 --> n_WP_010
    n_WP_009 --> n_WP_010
    n_G_06 --> n_WP_010
    n_WP_006 --> n_WP_011
    n_WP_009 --> n_WP_011
    n_WP_010 --> n_WP_011
    n_WP_012 --> n_WP_011
    n_G_07 --> n_WP_011
    n_WP_006 --> n_WP_012
    n_WP_008 --> n_WP_012
    n_WP_009 --> n_WP_012
    n_G_07 --> n_WP_012
    n_WP_006 --> n_WP_013
    n_WP_009 --> n_WP_013
    n_WP_028 --> n_WP_013
    n_G_08__WP_013 --> n_WP_013
    n_G_09__WP_013 --> n_WP_013
    n_WP_013 --> n_WP_014
    n_G_08__WP_014 --> n_WP_014
    n_G_09__WP_014 --> n_WP_014
    n_WP_005 --> n_WP_015
    n_WP_006 --> n_WP_015
    n_WP_009 --> n_WP_015
    n_WP_028 --> n_WP_015
    n_G_09__WP_015 --> n_WP_015
    n_WP_006 --> n_WP_016
    n_WP_009 --> n_WP_016
    n_WP_012 --> n_WP_016
    n_WP_028 --> n_WP_016
    n_G_10__WP_016 --> n_WP_016
    n_WP_004 --> n_WP_028
    n_WP_006 --> n_WP_028
    n_G_01_or_0{"OR"}
    n_HOST_PC_QUALIFIED -.-> n_G_01_or_0
    n_HOST_SERVER_QUALIFIED -.-> n_G_01_or_0
    n_G_01_or_0 --> n_G_01
    classDef complete fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef ready fill:#fef9c3,stroke:#ca8a04,color:#713f12
    classDef active fill:#dbeafe,stroke:#2563eb,color:#1e3a8a
    classDef blocked fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    classDef deferred fill:#f1f5f9,stroke:#94a3b8,color:#334155
    classDef review fill:#ffedd5,stroke:#ea580c,color:#7c2d12
```

### Ready to implement

- [WP-002](https://github.com/corbinjdeblois/deblois-infra/issues/44) — Hardware inventory and qualification

### Work-package status

#### Initial baseline

| Work package | Name | State | Reason |
| --- | --- | --- | --- |
| [WP-001](https://github.com/corbinjdeblois/deblois-infra/issues/1) | Bootstrap implementation tracker | Complete | — |
| [WP-002](https://github.com/corbinjdeblois/deblois-infra/issues/44) | Hardware inventory and qualification | Ready | — |
| [WP-003](https://github.com/corbinjdeblois/deblois-infra/issues/45) | Primary host preparation | Needs review | Prerequisite incomplete: WP-002; Prerequisite incomplete: G-01 |
| [WP-004](https://github.com/corbinjdeblois/deblois-infra/issues/46) | Proxmox foundation | Needs review | Prerequisite incomplete: WP-003 |
| [WP-005](https://github.com/corbinjdeblois/deblois-infra/issues/47) | Persistent storage | Needs review | Prerequisite incomplete: WP-004 |
| [WP-006](https://github.com/corbinjdeblois/deblois-infra/issues/48) | Independent backup and recovery | Blocked | Prerequisite incomplete: WP-005; Prerequisite incomplete: G-03 |
| [WP-007](https://github.com/corbinjdeblois/deblois-infra/issues/49) | Physical network preparation | Blocked | Prerequisite incomplete: WP-002; Prerequisite incomplete: G-04 |
| [WP-008](https://github.com/corbinjdeblois/deblois-infra/issues/50) | OPNsense staging deployment | Blocked | Prerequisite incomplete: WP-004; Prerequisite incomplete: WP-007; Prerequisite incomplete: G-05 |
| [WP-009](https://github.com/corbinjdeblois/deblois-infra/issues/51) | VLAN and segmentation policy | Blocked | Prerequisite incomplete: WP-008 |
| [WP-010](https://github.com/corbinjdeblois/deblois-infra/issues/52) | Wireless infrastructure | Blocked | Prerequisite incomplete: WP-007; Prerequisite incomplete: WP-009; Prerequisite incomplete: G-06 |
| [WP-011](https://github.com/corbinjdeblois/deblois-infra/issues/53) | Residential network cutover | Blocked | Prerequisite incomplete: WP-006; Prerequisite incomplete: WP-009; Prerequisite incomplete: WP-010; Prerequisite incomplete: WP-012; Prerequisite incomplete: G-07 |
| [WP-012](https://github.com/corbinjdeblois/deblois-infra/issues/54) | Emergency household recovery | Blocked | Prerequisite incomplete: WP-006; Prerequisite incomplete: WP-008; Prerequisite incomplete: WP-009; Prerequisite incomplete: G-07 |
| [WP-013](https://github.com/corbinjdeblois/deblois-infra/issues/55) | Operational Active Directory | Blocked | Prerequisite incomplete: WP-006; Prerequisite incomplete: WP-009; Prerequisite incomplete: WP-028; Prerequisite incomplete: G-08/WP-013; Prerequisite incomplete: G-09/WP-013 |
| [WP-014](https://github.com/corbinjdeblois/deblois-infra/issues/56) | Windows endpoints and pilot management | Blocked | Prerequisite incomplete: WP-013; Prerequisite incomplete: G-08/WP-014; Prerequisite incomplete: G-09/WP-014 |
| [WP-015](https://github.com/corbinjdeblois/deblois-infra/issues/57) | Local Jellyfin | Blocked | Prerequisite incomplete: WP-005; Prerequisite incomplete: WP-006; Prerequisite incomplete: WP-009; Prerequisite incomplete: WP-028; Prerequisite incomplete: G-09/WP-015 |
| [WP-016](https://github.com/corbinjdeblois/deblois-infra/issues/58) | Secure remote administration | Blocked | Prerequisite incomplete: WP-006; Prerequisite incomplete: WP-009; Prerequisite incomplete: WP-012; Prerequisite incomplete: WP-028; Prerequisite incomplete: G-10/WP-016 |
| [WP-028](https://github.com/corbinjdeblois/deblois-infra/issues/70) | Baseline operational health and change controls | Blocked | Prerequisite incomplete: WP-004; Prerequisite incomplete: WP-006 |

#### Required later maturity

| Work package | Name | State | Reason |
| --- | --- | --- | --- |
| [WP-017](https://github.com/corbinjdeblois/deblois-infra/issues/59) | Public media access | Blocked | Prerequisite incomplete: WP-015; Prerequisite incomplete: WP-028; Prerequisite incomplete: G-09/WP-017; Prerequisite incomplete: G-10/WP-017 |
| [WP-018](https://github.com/corbinjdeblois/deblois-infra/issues/60) | Hybrid Microsoft identity | Blocked | Prerequisite incomplete: WP-013; Prerequisite incomplete: WP-014; Prerequisite incomplete: WP-028; Prerequisite incomplete: G-08/WP-018; Prerequisite incomplete: G-09/WP-018; Prerequisite incomplete: G-11 |
| [WP-019](https://github.com/corbinjdeblois/deblois-infra/issues/61) | Monitoring and independent alerting | Blocked | Prerequisite incomplete: WP-009; Prerequisite incomplete: WP-028; Prerequisite incomplete: G-09/WP-019; Prerequisite incomplete: G-12 |
| [WP-020](https://github.com/corbinjdeblois/deblois-infra/issues/62) | Centralized logging | Blocked | Prerequisite incomplete: WP-019; Prerequisite incomplete: G-09/WP-020 |
| [WP-021](https://github.com/corbinjdeblois/deblois-infra/issues/63) | Reusable VM templates | Blocked | Prerequisite incomplete: WP-004; Prerequisite incomplete: WP-005; Prerequisite incomplete: G-09/WP-021 |
| [WP-022](https://github.com/corbinjdeblois/deblois-infra/issues/64) | Infrastructure as Code in SANDBOX | Blocked | Prerequisite incomplete: WP-021; Prerequisite incomplete: WP-009; Prerequisite incomplete: G-09/WP-022; Prerequisite incomplete: G-13 |
| [WP-023](https://github.com/corbinjdeblois/deblois-infra/issues/65) | Configuration automation in SANDBOX | Blocked | Prerequisite incomplete: WP-021; Prerequisite incomplete: WP-009; Prerequisite incomplete: G-09/WP-023 |
| [WP-024](https://github.com/corbinjdeblois/deblois-infra/issues/66) | Controlled CI/CD and operational adoption | Blocked | Prerequisite incomplete: WP-022; Prerequisite incomplete: WP-023; Prerequisite incomplete: WP-006; Prerequisite incomplete: WP-028; Prerequisite incomplete: G-13; Prerequisite incomplete: G-14 |
| [WP-027](https://github.com/corbinjdeblois/deblois-infra/issues/69) | Encrypted off-site recovery | Blocked | Prerequisite incomplete: WP-006; Prerequisite incomplete: G-17 |

#### Selected enhancements

| Work package | Name | State | Reason |
| --- | --- | --- | --- |
| [WP-025](https://github.com/corbinjdeblois/deblois-infra/issues/67) | Additional host deployment | Deferred | Scope not selected |
| [WP-026](https://github.com/corbinjdeblois/deblois-infra/issues/68) | Primary server migration | Blocked | Prerequisite incomplete: WP-004; Prerequisite incomplete: WP-006; Prerequisite incomplete: G-16 |
| [WP-029](https://github.com/corbinjdeblois/deblois-infra/issues/71) | Dedicated administrative VM | Deferred | Scope not selected |
| [WP-030](https://github.com/corbinjdeblois/deblois-infra/issues/72) | Dedicated physical backup server | Deferred | Scope not selected |
| [WP-031](https://github.com/corbinjdeblois/deblois-infra/issues/73) | Internal applications and directory integration | Deferred | Scope not selected |
| [WP-032](https://github.com/corbinjdeblois/deblois-infra/issues/74) | Intune and advanced Entra controls | Deferred | Scope not selected |
| [WP-033](https://github.com/corbinjdeblois/deblois-infra/issues/75) | Kubernetes laboratory | Deferred | Scope not selected |
| [WP-034](https://github.com/corbinjdeblois/deblois-infra/issues/76) | Self-service provisioning | Deferred | Scope not selected |
| [WP-035](https://github.com/corbinjdeblois/deblois-infra/issues/77) | Physical firewall and power resilience | Deferred | Scope not selected |
| [WP-036](https://github.com/corbinjdeblois/deblois-infra/issues/78) | Isolated identity application experiments | Deferred | Scope not selected |
| [WP-037](https://github.com/corbinjdeblois/deblois-infra/issues/79) | Alternative hypervisor laboratory | Deferred | Scope not selected |

Unselected enhancements do not contribute to the progress denominator.

[Implementation plan](engineering/06-delivery-implementation-plan.md)

[Verification and acceptance plan](engineering/07-plan-verification-acceptance.md)
<!-- END IMPLEMENTATION TRACKER -->

[Tracker guide](executable-infrastructure/implementation-tracker/README.md) · [Implementation plan](engineering/06-delivery-implementation-plan.md)

## Current build path

The initial Proxmox foundation uses the Acer’s existing 2 TB HDD. WP-004 follows host preparation. G-02 qualifies the selected storage before WP-005. See the [migration runbook](operations/runbooks/acer-to-server.md) for the planned move to a replacement server.

## Architecture

- **CORE:** Operational identity, business services, media and private applications.
- **SANDBOX:** Isolated learning, development and controlled failure testing.
- **Shared infrastructure:** Virtualization, segmented networking, storage, backup and observability.

**Planned stack:** Proxmox · OPNsense · Active Directory · Microsoft Entra ID · Jellyfin · Terraform/OpenTofu · Ansible · Python · PowerShell · Docker · GitHub Actions · Prometheus/Grafana/Loki

[Architecture overview](engineering/03-design-high-level.md) · [Detailed design](engineering/04-design-low-level.md) · [Implementation plan](engineering/06-delivery-implementation-plan.md)

## Engineering lifecycle

```mermaid
flowchart LR
    A["Define"] --> B["Design"] --> C["Plan"] --> D["Implement and verify"] --> E["Operate and improve"]
    E -.->|Feedback| B
```

Documents 01–07 establish the engineering baseline. Following readiness approval, work is delivered through dependency-driven work packages, with progressive automation and evidence-based acceptance.

## Repository guide

| Location | Purpose |
| --- | --- |
| [`engineering/`](engineering/) | Requirements, architecture, risks, delivery and acceptance plans |
| [`inventory/`](inventory/) | Living IPAM, hardware, VM, switch-port and service records |
| [`systems/`](systems/) | As-built system architecture and configuration rationale |
| [`operations/runbooks/`](operations/runbooks/) | Repeatable maintenance and recovery procedures |
| [`operations/verification/`](operations/verification/) | Actual test results and acceptance evidence |
| [`operations/incidents/`](operations/incidents/) | Incident analysis and corrective actions |
| [`executable-infrastructure/`](executable-infrastructure/) | Infrastructure as code, configuration, automation and tracker tooling |
| [`.github/`](.github/) | Workflows and issue templates |

## Working on the infrastructure

1. **Select** a ready work package from the tracker; consult the relevant design and acceptance criteria.
2. **Build** the capability and commit reproducible code or configuration where practical.
3. **Document** actual changes in the inventory and system records. Copy the colocated templates when a new document is needed.
4. **Verify** against Document 07; record actual results and evidence in the verification folder or issue, as appropriate.
5. **Operate** with repeatable runbooks; capture significant incidents and create improvement tasks.
6. **Close** the issue after acceptance, documentation updates and publication review. Dependent tasks can then become ready.

Update design documents when the approved design materially changes. Use Git commits and issues as the engineering history rather than duplicating it in separate reports.

## Security and transparency

Public by default, restricted by necessity. Reviewed internal addressing and non-sensitive configurations are public; credentials, private keys, infrastructure state and sensitive operational evidence remain protected. Public workflows do not have privileged access to the live infrastructure.
