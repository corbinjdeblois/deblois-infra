# Deblois Tech — Infrastructure Requirements Specification

**Version:** 0.6
**Date:** December 2, 2026
**Parent:** [Charter v0.5](01-definition-charter.md)

* * *

## 1. Purpose

This document defines the infrastructure requirements for Deblois Tech.

The environment will support real personal and business services while providing hands-on experience with enterprise infrastructure, networking, systems administration, automation, cloud computing, and platform engineering.

This document defines **what the environment must support**. Architecture and implementation documents will define **how it will be built**.

## 2. Environment Scope

Infrastructure is divided into two logical environments.

### CORE — Operational Infrastructure

Systems used for actual personal or business operations.

Planned capabilities:

* Microsoft 365 business identity, email, and productivity.
* Active Directory and Windows workstation management.
* Microsoft Entra ID and hybrid identity integration.
* Authenticated media streaming, including internet access for authorized users.
* Persistent storage and backups.
* Hosting of internal applications.

CORE services must be reasonably secure, reliable, and recoverable before being relied upon.

### SANDBOX — Engineering Environment

An isolated environment for learning, testing, and experimentation.

Areas of development include:

* Windows Server, Linux, Active Directory, and Group Policy.
* Networking, DNS, firewalls, and storage.
* PowerShell, Python, Ansible, and Terraform.
* Docker, Kubernetes, and CI/CD.
* Infrastructure monitoring and troubleshooting.
* Automated provisioning, configuration, and recovery.

SANDBOX systems may be temporary and disposable.

Experimental activities must be isolated from CORE where practical. Scoped testing in the operational identity domain is permitted under controlled permissions; destructive or domain-wide experiments require an isolated environment.

Both environments may share physical hardware.

## 3. Requirements Priorities

| Priority | Meaning |
| --- | --- |
| Must | Required for the relevant capability to be considered complete. |
| Should | Important but can be implemented later. |
| Could | Optional enhancement. |
| Future | Long-term objective, not required for initial operational acceptance. |
| Retired | Removed from scope; identifier reserved for traceability. |

Priority describes the importance of a capability, not its deployment order. Must requirements may belong to later implementation scope and do not all need to be delivered simultaneously. The Implementation Plan will define scope and sequencing based on dependencies, capacity, licensing, and risk; the Verification and Acceptance Plan will define evidence for each in-scope requirement.

## 4. Functional Requirements

### 4.1 Infrastructure and Networking

| ID  | Requirement | Priority |
| --- | --- | --- |
| FR-001 | Support multiple Windows and Linux virtual machines. | Must |
| FR-002 | Provide controlled networking between infrastructure components. | Must |
| FR-003 | Isolate SANDBOX networks and experimental DNS/identity services from CORE by default. Permit narrowly scoped access to operational AD/DNS for authorized pilot objects; isolate destructive identity, DNS, and network experiments. | Must |
| FR-004 | Maintain an inventory of infrastructure systems, IP addresses, and dependencies. | Must |
| FR-005 | Provide secure remote administration of infrastructure systems. | Must |
| FR-032 | Support optional expansion to multiple virtualization hosts with centralized management of eligible workloads. | Could |

### 4.2 Identity and Endpoint Management

| ID  | Requirement | Priority |
| --- | --- | --- |
| FR-006 | Support Active Directory Domain Services, DNS, organizational units, security groups, and Group Policy. | Must |
| FR-007 | Support automated Active Directory administration using PowerShell. | Must |
| FR-008 | Separate standard-user and privileged administrator accounts for operational systems. | Must |
| FR-009 | Keep existing Microsoft 365 business services operational independently of local infrastructure outages. | Must |
| FR-025 | Support one permanent operational Active Directory domain for managing real Windows workstations. | Must |
| FR-026 | Support workstation authentication, configuration policies, and centralized access management. | Must |
| FR-027 | Support future evaluation of Microsoft Intune for Windows and mobile device management and compliance, subject to licensing. | Future |
| FR-028 | Support operational hybrid identity integration with Microsoft Entra ID, including scoped user synchronization and hybrid Windows device identity, subject to compatibility and licensing. Preserve cloud authentication and recovery independence. | Must |
| FR-029 | Support controlled identity and Group Policy pilot testing with scoped accounts, computers, and OUs; use isolated temporary domains for destructive or domain-wide experiments. | Must |
| FR-030 | Support administration of Microsoft 365 business users, access, and authentication using capabilities included in the existing license. | Must |
| FR-031 | Support evaluation of advanced Microsoft Entra identity policies, including Conditional Access, when appropriate licensing becomes available. | Future |

Identity design must distinguish between traditional Active Directory domain join, Microsoft Entra join, hybrid join, and Intune enrollment.

### 4.3 Applications and Storage

| ID  | Requirement | Priority |
| --- | --- | --- |
| FR-010 | Provide authenticated media streaming for authorized local and remote internet users, with public-facing components isolated from private services, operational directory authentication and management. | Must |
| FR-011 | Retired — personal photo management is outside current project scope. ID retained for historical traceability. | Retired |
| FR-012 | Provide persistent storage for applications and services. | Must |
| FR-013 | Back up important data independently of its primary storage. Establish encrypted off-site recovery copies for irreplaceable data as a required later maturity capability; initial site-loss exposure is explicitly accepted. | Must |
| FR-014 | Support hosting internal applications and tools. | Should |

Jellyfin is the selected media application. Replaceable movie files are excluded from mandatory backup scope; important configuration and metadata remain protected.

### 4.4 Automation and Platform Engineering

| ID  | Requirement | Priority |
| --- | --- | --- |
| FR-015 | Support repeatable server configuration using automation. | Must |
| FR-016 | Support controlled infrastructure provisioning and teardown using infrastructure as code, with isolated operational and experimental configurations and state. | Must |
| FR-017 | Maintain version-controlled desired infrastructure configuration and reusable automation in one public monorepo where safe; separate restricted inputs and privileged execution from public contribution and validation workflows. | Must |
| FR-018 | Support automated infrastructure validation and configuration testing, with controlled CI/CD approval for operational changes, including dependency updates. | Must |
| FR-019 | Support deployment and management of containerized applications in appropriately separated environments. | Must |
| FR-020 | Support Kubernetes for application orchestration and engineering practice. | Future |
| FR-021 | Support self-service infrastructure provisioning. | Future |

### 4.5 Monitoring and Operations

| ID  | Requirement | Priority |
| --- | --- | --- |
| FR-022 | Monitor infrastructure and functional service health, availability, resource usage, logs, backup status, and complete-site outage detection through independent alerting. | Must |
| FR-023 | Support documented updates, configuration changes, and rollback procedures for operational services. | Must |
| FR-024 | Maintain documented restoration procedures for important services and data. | Must |

## 5. Nonfunctional Requirements

Nonfunctional requirements define how the infrastructure must perform and be managed.

### Security

| ID  | Requirement |
| --- | --- |
| NFR-001 | Prevent unintended SANDBOX access and reasonably foreseeable disruption to CORE and residential services through network, privilege, and resource controls. Document residual shared-host and shared-domain failure risks; isolate destructive experiments. |
| NFR-002 | Administrative and service accounts must follow least-privilege principles. |
| NFR-003 | Passwords, API keys, and other secrets must not be committed to Git. |
| NFR-004 | Infrastructure management interfaces must not be directly exposed to the public internet. Remote administration must use an approved authenticated and encrypted access path. |
| NFR-005 | Business identity services must use appropriate authentication controls, including MFA where supported. |

### Reliability and Recovery

| ID  | Requirement |
| --- | --- |
| NFR-006 | Important operational services must have defined recovery expectations (RTO/RPO). Treat household connectivity and network infrastructure as critical; distinguish basic internet restoration from full infrastructure recovery. |
| NFR-007 | Backups of important data must be tested through successful restoration. |
| NFR-008 | Minimize unnecessary impact of experimental failures and maintenance on unrelated operational services. Initial household internet dependence on the virtualized gateway and shared host is accepted only with a validated, independent ISP-router fallback for basic household connectivity; provide an offline guide usable by a nontechnical household member without privileged infrastructure access. Target basic internet recovery within 15 minutes when the ISP/router is functional; this is a provisional design target subject to testing. |

### Maintainability

| ID  | Requirement |
| --- | --- |
| NFR-009 | Repeated configuration automation should not introduce unintended changes. |
| NFR-010 | Significant infrastructure changes must be traceable through Git or documented change records. |
| NFR-011 | Maintain authoritative design, as-built inventory, system documentation and recovery evidence; publish reviewed non-sensitive records including internal infrastructure IPAM by default. Restrict sensitive fields, secrets, state and privileged execution. |

### Capacity and Cost

| ID  | Requirement |
| --- | --- |
| NFR-012 | Infrastructure must operate within available hardware resources and account for workload contention. |
| NFR-013 | Infrastructure should be reasonably portable and rebuildable following relocation. |
| NFR-014 | Additional hardware, software, and subscriptions must provide identifiable value. |

## 6. Planned Technologies and Services

This table identifies intended technologies and their expected roles. Final design decisions will be documented in the architecture.

| Technology / Service | Purpose | Environment |
| --- | --- | --- |
| Microsoft 365 / Entra ID | Business identity and productivity | CORE |
| Active Directory | Windows identity and endpoint management | CORE |
| AD pilot OUs / temporary isolated domains | Controlled identity and GPO experimentation | CORE pilot / isolated SANDBOX |
| Microsoft Intune | Optional endpoint management and compliance | Future / licensed |
| Jellyfin | Authenticated local and remote media streaming | CORE / restricted MEDIA |
| OPNsense / WireGuard | Gateway, segmentation and remote administration | Shared |
| HTTPS reverse proxy | Restricted public media access | DMZ |
| Proxmox | Virtualization platform; optional multi-node cluster | Shared |
| Ansible | Configuration automation | Shared |
| Terraform / OpenTofu | Infrastructure provisioning and isolated remote state | Shared |
| GitHub Actions | Validation and controlled deployment | Shared |
| Prometheus / Grafana / Loki / Alertmanager | Metrics, dashboards, logs and alerts | Shared |
| External heartbeat monitor | Independent outage detection | External |
| Docker | Containerized applications | CORE / SANDBOX |
| Kubernetes | Container orchestration | Initially SANDBOX |
| Internal platform portal | Self-service provisioning | Future SANDBOX |

## 7. Current Constraints

* One dedicated former desktop with 16 GiB RAM, six physical CPU cores / twelve threads, and an existing 2 TB HDD. The existing HDD may serve as initial system/VM storage within measured capacity. An SSD is optional. Independent recovery storage is required before relying on protected workloads.
* Several older laptops are available as potential virtualization hosts; their CPU, RAM, storage, Ethernet, and power characteristics have not been assessed.
* Limited initial hardware budget.
* Existing residential network; virtualized gateway makes household connectivity dependent on the primary host. ISP, switch, AP and NIC compatibility must be confirmed.
* Potential upcoming relocation.
* Existing Microsoft 365 business tenant and domain.
* One person responsible for engineering and operations.
* No guaranteed physical redundancy.
* CPU, storage, networking, and licensing details require further inventory.
* Microsoft 365 Business Basic (no Teams) is the current cloud subscription.
* Full Intune and Microsoft Entra ID P1 features are not licensed.
* Permanent Windows Server deployments require separate licensing.
* Additional Microsoft licensing is optional and must be justified.

## 8. Requirements Verification

Requirements will be verified through testing, demonstration, or configuration inspection.

Examples:

| Requirement | Verification |
| --- | --- |
| FR-001 | Successfully deploy and operate Windows and Linux VMs. |
| FR-032 | If multiple compatible hosts are adopted, demonstrate their centralized management and the ability to place separate workloads on different nodes. |
| FR-003 | Verify default-deny isolation, authorized pilot exceptions, and containment of destructive experiments. |
| FR-006 | Deploy AD DS and authenticate a domain-joined test workstation. |
| FR-007 | Use PowerShell to automate user and group administration. |
| FR-009 | Verify Microsoft 365 remains accessible during a local infrastructure outage. |
| FR-013 | Restore important files from backup. |
| FR-015 | Apply repeatable configuration to multiple servers. |
| FR-016 | Provision and destroy a test VM using infrastructure as code. |
| FR-025 | Join an operational Windows workstation to Active Directory. |
| FR-028 | Demonstrate scoped user synchronization, supported hybrid device identity and cloud authentication during local outage. |
| FR-010 | Demonstrate authenticated local and remote streaming and isolation from management and private services. |
| FR-018 | Demonstrate automated validation and controlled deployment approval. |
| FR-022 | Demonstrate functional service alerts and independent outage detection. |
| NFR-007 | Successfully complete a documented backup restoration test. |
| NFR-008 | Demonstrate independent household internet recovery using the ISP router and offline instructions without privileged infrastructure access; record elapsed recovery time and verify protected networks remain isolated. |
| NFR-011 | Review published inventory, documentation, code and Git history against the disclosure policy; verify that restricted material and privileged execution remain protected. |

Detailed verification procedures will be defined in the verification plan.

* * *

**Revision History**

| Version | Date | Change |
| --- | --- | --- |
| 0.6 | December 2, 2026 | Refine FR-017 and NFR-011 for reviewed actual inventory and protected execution. |
| 0.5 | December 1, 2026 | Incorporate risk-assessment treatments: household continuity, public-service identity boundary, controlled updates and later off-site recovery. Existing IDs retained. |
| 0.4 | November 30, 2026 | Reconcile approved detailed design; revise scope, priorities, failure boundaries, identity, media, automation, and publication requirements. FR-011 retired; all IDs preserved. |
| 0.3 | November 29, 2026 | Previous requirements baseline. |

**Document Maintenance**

This specification defines the functional and nonfunctional requirements of Deblois Tech.

It will be reviewed annually and updated as needed when new requirements are identified or existing requirements materially change.

New ideas and proposed capabilities are tracked through GitHub Issues. Architecture, implementation tasks, and project progress are maintained separately.
