# Deblois Tech — Infrastructure Requirements Specification

**Version:** 0.3
**Date:** November 29, 2026
**Parent:** Charter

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
* Private media streaming.
* Personal photo backup and management.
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

Experimental activities must not interfere with CORE services.

Both environments may share physical hardware.

## 3. Requirements Priorities

| Priority | Meaning |
| --- | --- |
| Must | Required for the relevant capability to be considered complete. |
| Should | Important but can be implemented later. |
| Could | Optional enhancement. |
| Future | Long-term objective. |

Requirements do not need to be implemented simultaneously.

## 4. Functional Requirements

### 4.1 Infrastructure and Networking

| ID  | Requirement | Priority |
| --- | --- | --- |
| FR-001 | Support multiple Windows and Linux virtual machines. | Must |
| FR-002 | Provide controlled networking between infrastructure components. | Must |
| FR-003 | Isolate SANDBOX networking, DNS, and identity services from CORE. | Must |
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
| FR-025 | Support an operational Active Directory domain for managing real Windows workstations. | Future |
| FR-026 | Support workstation authentication, configuration policies, and centralized access management. | Could |
| FR-027 | Support evaluation of Microsoft Intune for device management and compliance. | Future |
| FR-028 | Support evaluation of hybrid identity integration with Microsoft Entra ID. | Could |
| FR-029 | Allow identity and Group Policy changes to be tested before deployment to operational systems. | Must |
| FR-030 | Support administration of Microsoft 365 business users, access, and authentication using capabilities included in the existing license. | Must |
| FR-031 | Support evaluation of advanced Microsoft Entra identity policies, including Conditional Access, when appropriate licensing becomes available. | Future |

Identity design must distinguish between traditional Active Directory domain join, Microsoft Entra join, hybrid join, and Intune enrollment.

### 4.3 Applications and Storage

| ID  | Requirement | Priority |
| --- | --- | --- |
| FR-010 | Provide private media streaming for authorized users. | Should |
| FR-011 | Provide private photo backup, organization, and retrieval. | Should |
| FR-012 | Provide persistent storage for applications and services. | Must |
| FR-013 | Back up important data independently of its primary storage. | Must |
| FR-014 | Support hosting internal applications and tools. | Should |

Jellyfin and Immich are candidate applications. Final selections will be made during design.

### 4.4 Automation and Platform Engineering

| ID  | Requirement | Priority |
| --- | --- | --- |
| FR-015 | Support repeatable server configuration using automation. | Must |
| FR-016 | Support infrastructure provisioning and teardown using infrastructure as code. | Should |
| FR-017 | Store infrastructure configurations and automation in Git. | Must |
| FR-018 | Support automated infrastructure configuration testing. | Should |
| FR-019 | Support deployment and management of containerized applications. | Should |
| FR-020 | Support Kubernetes for application orchestration and engineering practice. | Future |
| FR-021 | Support self-service infrastructure provisioning. | Future |

### 4.5 Monitoring and Operations

| ID  | Requirement | Priority |
| --- | --- | --- |
| FR-022 | Monitor infrastructure health, availability, and resource usage. | Should |
| FR-023 | Support documented updates, configuration changes, and rollback procedures for operational services. | Must |
| FR-024 | Maintain documented restoration procedures for important services and data. | Must |

## 5. Nonfunctional Requirements

Nonfunctional requirements define how the infrastructure must perform and be managed.

### Security

| ID  | Requirement |
| --- | --- |
| NFR-001 | SANDBOX failures or misconfigurations must not disrupt CORE services or the residential network. |
| NFR-002 | Administrative and service accounts must follow least-privilege principles. |
| NFR-003 | Passwords, API keys, and other secrets must not be committed to Git. |
| NFR-004 | Infrastructure management interfaces must not be publicly exposed without an approved security design. |
| NFR-005 | Business identity services must use appropriate authentication controls, including MFA where supported. |

### Reliability and Recovery

| ID  | Requirement |
| --- | --- |
| NFR-006 | Important operational services must have defined recovery expectations (RTO/RPO). |
| NFR-007 | Backups of important data must be tested through successful restoration. |
| NFR-008 | Experimental failures must not unnecessarily affect unrelated operational services. |

### Maintainability

| ID  | Requirement |
| --- | --- |
| NFR-009 | Repeated configuration automation should not introduce unintended changes. |
| NFR-010 | Significant infrastructure changes must be traceable through Git or documented change records. |
| NFR-011 | Operational systems must have sufficient documentation for maintenance and recovery. |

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
| Test Active Directory domain | Identity and GPO experimentation | SANDBOX |
| Microsoft Intune | Device management and testing | CORE / SANDBOX |
| Jellyfin | Private media streaming | Planned CORE |
| Immich | Photo backup and management | Planned CORE |
| Proxmox | Virtualization platform; optional multi-node cluster | Shared / SANDBOX |
| Ansible | Configuration automation | Shared |
| Terraform | Infrastructure provisioning | Shared |
| Docker | Containerized applications | CORE / SANDBOX |
| Kubernetes | Container orchestration | Initially SANDBOX |
| Internal platform portal | Self-service provisioning | Future SANDBOX |

## 7. Current Constraints

* One existing gaming PC with approximately 32 GB RAM.
* Several older laptops are available as potential virtualization hosts; their CPU, RAM, storage, Ethernet, and power characteristics have not been assessed.
* Limited initial hardware budget.
* Existing residential network.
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
| FR-003 | Verify SANDBOX network and identity changes do not affect CORE. |
| FR-006 | Deploy AD DS and authenticate a domain-joined test workstation. |
| FR-007 | Use PowerShell to automate user and group administration. |
| FR-009 | Verify Microsoft 365 remains accessible during a local infrastructure outage. |
| FR-013 | Restore important files from backup. |
| FR-015 | Apply repeatable configuration to multiple servers. |
| FR-016 | Provision and destroy a test VM using infrastructure as code. |
| FR-025 | Join an operational Windows workstation to Active Directory. |
| FR-028 | Demonstrate controlled hybrid identity integration or synchronization testing. |
| NFR-007 | Successfully complete a documented backup restoration test. |

Detailed verification procedures will be defined in the verification plan.

* * *

**Document Maintenance**

This specification defines the functional and nonfunctional requirements of Deblois Tech.

It will be reviewed annually and updated as needed when new requirements are identified or existing requirements materially change.

New ideas and proposed capabilities are tracked through GitHub Issues. Architecture, implementation tasks, and project progress are maintained separately.