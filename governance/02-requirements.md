# Deblois Tech — Infrastructure Requirements Specification

**Version:** 0.1 
**Date:** November 28, 2026  
**Parent:** Platform Charter

---

## 1. Purpose

This document defines the functional and nonfunctional requirements of the Deblois Tech infrastructure environment.

The infrastructure will support real business and personal workloads while providing opportunities to develop, test, and automate enterprise infrastructure capabilities.

Requirements describe what the environment must support. Technical implementation decisions, system dependencies, and delivery tasks will be established during architecture and implementation planning.

## 2. Operating Context

### 2.1 Operational Infrastructure — CORE

CORE systems support real business or personal activities.

Expected capabilities include:

- Microsoft 365 business identity, email, and domain services.
- Active Directory Domain Services for managing Windows computers and identities, when deployed for actual use.
- Windows workstation management through Group Policy.
- Microsoft Entra ID and possible hybrid identity integration.
- Endpoint and application management using Microsoft Intune.
- Business applications and internal tools.
- Personal media, photo management, and persistent storage.

CORE services may begin as engineering projects but must satisfy appropriate operational requirements before becoming relied-upon systems.

### 2.2 Engineering and Testing — SANDBOX

SANDBOX supports safe experimentation with:

- Windows and Linux operating systems.
- Active Directory, Group Policy, and identity automation.
- PowerShell, Python, Ansible, and Terraform.
- Networking, storage, and security configurations.
- Docker, Kubernetes, and CI/CD.
- Application development and deployment.
- Failure testing, recovery, and infrastructure rebuilding.

Sandbox workloads may be temporary and do not require permanent dedicated hardware.

### 2.3 Service Lifecycle

Services may progress through the following stages:

**Experimental → Validated → Operational → Retired**

A service may transition to operational use when its functionality, security, dependencies, and recovery procedures have been adequately verified.

Not all experiments are expected to become operational services.

## 3. Requirements Prioritization

| Priority | Meaning |
|---|---|
| Must | Required for acceptance of the applicable capability |
| Should | Strongly desired, but may be implemented later |
| Could | Optional enhancement |
| Future | Long-term capability |

Requirements do not imply that all systems must be deployed simultaneously.

## 4. Functional Requirements

### 4.1 Infrastructure and Networking

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | Support multiple independently managed Windows and Linux virtual machines. | Must |
| FR-002 | Provide controlled connectivity between authorized systems and services. | Must |
| FR-003 | Isolate experimental networking, DNS, and identity configurations from operational systems. | Must |
| FR-004 | Maintain an inventory of systems, resources, network assignments, and dependencies. | Must |
| FR-005 | Provide secure administrative access to infrastructure components. | Must |

### 4.2 Identity and Endpoint Management

| ID | Requirement | Priority |
|---|---|---|
| FR-006 | Support an on-premises Active Directory domain with DNS, organizational units, security groups, and Group Policy. | Should |
| FR-007 | Automate directory user and group administration using PowerShell. | Should |
| FR-008 | Support separate standard-user and privileged administrative identities. | Must for operational identity |
| FR-009 | Preserve the availability and security of existing Microsoft 365 business services independently of home infrastructure failures. | Must |
| FR-025 | Support the use of an operational AD domain for managing authorized Windows computers. | Should |
| FR-026 | Support workstation enrollment, authentication, configuration policies, and access management using the selected identity architecture. | Should |
| FR-027 | Support testing Microsoft Intune policies, device compliance, and application management on supported, authorized devices. | Should |
| FR-028 | Support evaluation of hybrid identity integration between on-premises Active Directory and Microsoft Entra ID. | Future |
| FR-029 | Provide a way to validate potentially disruptive identity and endpoint changes before applying them to operational systems. | Must for operational identity |

The implementation must distinguish Active Directory domain join, Microsoft Entra join, hybrid join, and Intune device enrollment, as these provide different capabilities.

The choice of identity architecture will be documented during detailed design.

### 4.3 Applications and Storage

| ID | Requirement | Priority |
|---|---|---|
| FR-010 | Support private media streaming for authorized users. | Should |
| FR-011 | Support private photo backup, management, and retrieval. | Should |
| FR-012 | Provide appropriate persistent storage to applications requiring it. | Must |
| FR-013 | Protect important persistent data through independently recoverable backups. | Must before relying on the data |
| FR-014 | Support hosting internal Deblois Tech applications. | Should |

Jellyfin and Immich are the currently preferred applications for media and photo management.

The infrastructure must allow useful services to be operated and maintained beyond their original learning exercises.

### 4.4 Infrastructure Automation

| ID | Requirement | Priority |
|---|---|---|
| FR-015 | Support centralized and repeatable configuration of multiple servers. | Must |
| FR-016 | Support declarative infrastructure provisioning and teardown. | Should |
| FR-017 | Maintain supported infrastructure configurations in version control. | Must |
| FR-018 | Support automated validation of infrastructure changes. | Should |
| FR-019 | Support containerized application deployment and management. | Should |
| FR-020 | Support Kubernetes deployment of selected applications. | Future |
| FR-021 | Support standardized infrastructure provisioning through a self-service interface. | Future |

Automation shall support real infrastructure administration where practical, rather than exist solely as isolated demonstrations.

### 4.5 Monitoring and Operations

| ID | Requirement | Priority |
|---|---|---|
| FR-022 | Support monitoring of infrastructure resources and important application services. | Should |
| FR-023 | Support documented updates, validation, and recovery from unsuccessful changes. | Must for operational services |
| FR-024 | Provide documented restoration procedures for protected services and data. | Must for protected services |

## 5. Nonfunctional Requirements

### Security

**NFR-001 — Isolation:** Experimental systems must not unintentionally disrupt operational services or the residential network.

**NFR-002 — Least Privilege:** Administrative and service identities must have appropriate access limitations.

**NFR-003 — Credential Security:** Passwords, API keys, private keys, and authentication secrets must not be committed to Git.

**NFR-004 — Management Protection:** Hypervisor, directory, and other management interfaces must not be exposed publicly without a reviewed security design.

**NFR-005 — Business Identity Security:** Real business identity systems must use appropriate authentication and access controls, including MFA where supported.

### Reliability and Recovery

**NFR-006 — Recovery Objectives:** Important services must have documented recovery expectations appropriate to their actual use and data importance.

**NFR-007 — Backup Validation:** Backups of important data must be tested through successful restoration.

**NFR-008 — Failure Isolation:** Experimental failures must not unnecessarily affect unrelated operational services.

### Maintainability

**NFR-009 — Configuration Consistency:** Reapplying automation should preserve the intended system state without unnecessary changes.

**NFR-010 — Change Traceability:** Significant infrastructure changes must have traceable configuration and implementation records.

**NFR-011 — Operational Documentation:** Important systems must have sufficient information for maintenance, troubleshooting, and recovery.

### Capacity and Portability

**NFR-012 — Resource Capacity:** The initial environment must operate within available hardware resources and account for workload contention.

**NFR-013 — Relocation:** Infrastructure design and documentation should support readdressing, reconnecting, or rebuilding services following relocation.

**NFR-014 — Cost Management:** Additional hardware, licensing, and recurring services must provide identifiable operational or learning value.

## 6. Service Classification and Intended Use

| Service | Intended use | Classification |
|---|---|---|
| Microsoft 365 and business email | Actual business operations | CORE |
| Microsoft Entra ID | Business identity and device management | CORE |
| Operational Active Directory | Manage real Windows devices and access | Planned CORE |
| Disposable AD test domain | Test GPOs, scripts, and directory changes | SANDBOX |
| Intune | Manage supported real and test devices | Planned CORE / SANDBOX use |
| Windows workstations | Real devices and disposable clients | CORE or SANDBOX by device |
| Jellyfin | Personal media streaming | Planned CORE |
| Immich | Personal photo management | Planned CORE |
| Proxmox | Host infrastructure workloads | Shared infrastructure |
| Ansible / Terraform | Configure and provision infrastructure | Engineering tooling |
| Kubernetes | Application orchestration and learning | Initially SANDBOX |
| Internal portal | Develop self-service infrastructure capabilities | Initially SANDBOX |

Classification reflects intended use, not current implementation status.

Shared components must be managed according to the impact their failure could have on dependent operational services.

## 7. Current Constraints

- One existing gaming PC with approximately 32 GB RAM.
- Limited initial equipment budget.
- Existing residential networking.
- Upcoming relocation.
- Existing Microsoft 365 tenant and business domain.
- One person responsible for development and operation.
- No guaranteed physical redundancy.
- Exact CPU, disk capacity, licensing, and network capabilities remain to be inventoried.

## 8. Requirements Verification

Requirements shall be verified through appropriate demonstrations, tests, configuration inspections, or recovery exercises.

Examples include:

| Requirement | Acceptance evidence |
|---|---|
| FR-006 | Domain controller provides directory services and DNS to an authorized test workstation |
| FR-007 | PowerShell creates, updates, reports on, and disables test accounts correctly |
| FR-025 | Authorized Windows workstation joins the operational domain and authenticates successfully |
| FR-027 | A supported enrolled device receives and reports the intended Intune policy |
| FR-013 | Important files and application data are restored from an independent backup |
| FR-015 | Ansible configures multiple systems consistently |
| FR-016 | Terraform provisions and removes a disposable VM reproducibly |
| NFR-001 | Destructive sandbox testing does not affect designated operational services |

Implementation records and verification evidence will be maintained alongside the relevant project or system documentation, not continuously appended to this specification.

## 9. Architecture Decisions Still Required

The following questions will be resolved during discovery and architecture design:

- Which Windows devices should be joined to AD DS, Entra ID, or a hybrid configuration?
- Should operational AD DS exist permanently, and what workloads genuinely depend on it?
- How should lab Active Directory experiments be separated from operational identity?
- Which devices should be fully managed by Intune versus work-app management only?
- Whether and when on-premises AD should synchronize with the existing Entra tenant.
- How DNS, networking, storage, and backup dependencies will be structured.
- Which services require continuous availability and which can be shut down when not in use.

These decisions will determine implementation tasks and system dependencies.

---

**Document Maintenance**

This specification defines the required capabilities of Deblois Tech.

Requirements will be reviewed when the organization's needs or intended services materially change.

Deployment status, project scheduling, and implementation progress will be tracked separately.

*End of DTE-002 — Draft v0.2*