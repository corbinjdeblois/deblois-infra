# Deblois Tech | Infrastructure & Platform Engineering

**Real infrastructure. Controlled experimentation. Automation by design.**

Deblois Tech is a personal and small-business infrastructure platform and a hands-on engineering lab. The project follows the complete infrastructure lifecycle — from requirements and architecture to deployment, verification, recovery and continuous improvement.

**Status:** Design and delivery planning complete; Document 07 and readiness review pending.

## Implementation progress

<!-- BEGIN IMPLEMENTATION TRACKER -->
Tracker not yet implemented (WP-001 pending). Live readiness will be generated here after approval and tracker verification.
<!-- END IMPLEMENTATION TRACKER -->

[Tracker guide](executable-infrastructure/implementation-tracker/README.md) · [Implementation plan](engineering/06-delivery-implementation-plan.md)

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
