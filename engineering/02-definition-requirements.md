# Deblois Tech — Infrastructure Requirements

**Version:** 0.7 · **Date:** December 25, 2026  
**Parent:** [Charter](01-definition-charter.md)

## 1. Scope

| Environment | Purpose |
| --- | --- |
| CORE | Operational personal and business services: identity, endpoints, media, storage, backups and internal applications. |
| SANDBOX | Isolated, disposable engineering and automation experiments. |

Physical hardware may be shared. Controlled operational identity pilots are permitted; destructive or domain-wide experiments require isolation. Personal photo management is out of scope.

## 2. Requirements register

Must = required for the applicable capability; Should = important but deferrable; Could = optional; Future = long-term; Retired = excluded. Priority is not deployment order. Existing IDs are retained for traceability.

| ID | Type | Requirement | Priority |
| --- | --- | --- | --- |
| FR-001 | Functional | Support multiple Windows and Linux virtual machines. | Must |
| FR-002 | Functional | Provide controlled networking between infrastructure components. | Must |
| FR-003 | Functional | Isolate SANDBOX networks and experimental DNS/identity from CORE by default; allow only authorized, scoped AD/DNS pilot access. Isolate destructive experiments. | Must |
| FR-004 | Functional | Maintain an inventory of infrastructure systems, IP addresses, and dependencies. | Must |
| FR-005 | Functional | Provide secure remote administration of infrastructure systems. | Must |
| FR-032 | Functional | Support optional expansion to multiple virtualization hosts with centralized management of eligible workloads. | Could |
| FR-006 | Functional | Support Active Directory Domain Services, DNS, organizational units, security groups, and Group Policy. | Must |
| FR-007 | Functional | Support automated Active Directory administration using PowerShell. | Must |
| FR-008 | Functional | Separate standard-user and privileged administrator accounts for operational systems. | Must |
| FR-009 | Functional | Keep existing Microsoft 365 business services operational independently of local infrastructure outages. | Must |
| FR-025 | Functional | Support one permanent operational Active Directory domain for managing real Windows workstations. | Must |
| FR-026 | Functional | Support workstation authentication, configuration policies, and centralized access management. | Must |
| FR-027 | Functional | Support future evaluation of Microsoft Intune for Windows and mobile device management and compliance, subject to licensing. | Future |
| FR-028 | Functional | Support scoped Entra user synchronization and hybrid Windows device identity, subject to compatibility and licensing. Preserve independent cloud authentication and recovery. | Must |
| FR-029 | Functional | Support controlled identity and Group Policy pilot testing with scoped accounts, computers, and OUs; use isolated temporary domains for destructive or domain-wide experiments. | Must |
| FR-030 | Functional | Support administration of Microsoft 365 business users, access, and authentication using capabilities included in the existing license. | Must |
| FR-031 | Functional | Support evaluation of advanced Microsoft Entra identity policies, including Conditional Access, when appropriate licensing becomes available. | Future |
| FR-010 | Functional | Provide authenticated media streaming for authorized local and remote internet users, with public-facing components isolated from private services, operational directory authentication and management. | Must |
| FR-011 | Functional | Retired — personal photo management is outside current project scope. ID retained for historical traceability. | Retired |
| FR-012 | Functional | Provide persistent storage for applications and services. | Must |
| FR-013 | Functional | Back up important data independently of primary storage; provide encrypted off-site recovery copies for irreplaceable data in later maturity. Initial site-loss risk is accepted. | Must |
| FR-014 | Functional | Support hosting internal applications and tools. | Should |
| FR-015 | Functional | Support repeatable server configuration using automation. | Must |
| FR-016 | Functional | Support controlled infrastructure provisioning and teardown using infrastructure as code, with isolated operational and experimental configurations and state. | Must |
| FR-017 | Functional | Maintain desired configuration and reusable automation in one public Git monorepo where safe; restrict sensitive inputs and privileged execution. | Must |
| FR-018 | Functional | Support automated infrastructure validation and configuration testing, with controlled CI/CD approval for operational changes, including dependency updates. | Must |
| FR-019 | Functional | Support deployment and management of containerized applications in appropriately separated environments. | Must |
| FR-020 | Functional | Support Kubernetes for application orchestration and engineering practice. | Future |
| FR-021 | Functional | Support self-service infrastructure provisioning. | Future |
| FR-022 | Functional | Monitor infrastructure, service health, availability, resource usage, logs and backups; independently alert on complete-site outages. | Must |
| FR-023 | Functional | Support documented updates, configuration changes, and rollback procedures for operational services. | Must |
| FR-024 | Functional | Maintain documented restoration procedures for important services and data. | Must |
| NFR-001 | Non-functional | Prevent unintended SANDBOX access and reasonably foreseeable disruption to CORE and residential services through network, privilege, and resource controls. Document residual shared-host and shared-domain failure risks; isolate destructive experiments. | Must |
| NFR-002 | Non-functional | Administrative and service accounts must follow least-privilege principles. | Must |
| NFR-003 | Non-functional | Passwords, API keys, and other secrets must not be committed to Git. | Must |
| NFR-004 | Non-functional | Infrastructure management interfaces must not be directly exposed to the public internet. Remote administration must use an approved authenticated and encrypted access path. | Must |
| NFR-005 | Non-functional | Business identity services must use appropriate authentication controls, including MFA where supported. | Must |
| NFR-006 | Non-functional | Important operational services must have defined recovery expectations (RTO/RPO). Treat household connectivity and network infrastructure as critical; distinguish basic internet restoration from full infrastructure recovery. | Must |
| NFR-007 | Non-functional | Backups of important data must be tested through successful restoration. | Must |
| NFR-008 | Non-functional | Limit maintenance and experimental impact on unrelated services. Provide validated independent ISP-router fallback and offline instructions usable without privileged access by a nontechnical household member. Provisional basic internet recovery target: 15 minutes when ISP/router functions. | Must |
| NFR-009 | Non-functional | Repeated configuration automation should not introduce unintended changes. | Must |
| NFR-010 | Non-functional | Significant infrastructure changes must be traceable through Git or documented change records. | Must |
| NFR-011 | Non-functional | Maintain authoritative design, as-built inventory, system documentation and recovery evidence. Publish reviewed non-sensitive records, including internal IPAM; restrict sensitive fields, secrets, state and privileged execution. | Must |
| NFR-012 | Non-functional | Infrastructure must operate within available hardware resources and account for workload contention. | Must |
| NFR-013 | Non-functional | Infrastructure should be reasonably portable and rebuildable following relocation. | Must |
| NFR-014 | Non-functional | Additional hardware, software, and subscriptions must provide identifiable value. | Must |
| NFR-007 | Non-functional | Successfully complete a documented backup restoration test. | Must |
| NFR-008 | Non-functional | Limit maintenance and experimental impact on unrelated services. Provide validated independent ISP-router fallback and offline instructions usable without privileged access by a nontechnical household member. Provisional basic internet recovery target: 15 minutes when ISP/router functions. | Must |
| NFR-011 | Non-functional | Maintain authoritative design, as-built inventory, system documentation and recovery evidence. Publish reviewed non-sensitive records, including internal IPAM; restrict sensitive fields, secrets, state and privileged execution. | Must |

## 3. Constraints

| ID | Type | Requirement / constraint |
| --- | --- | --- |
| CON-001 | Constraint | Initial hardware expenditure is limited; no approved numerical ceiling is specified. |
| CON-002 | Constraint | Use available qualified hardware; independent recovery storage is required before relying on protected workloads. |
| CON-003 | Constraint | Confirm ISP, switch, AP and NIC compatibility before residential cutover. |
| CON-004 | Constraint | Retain the existing Microsoft 365 business tenant and domain. |
| CON-005 | Constraint | Microsoft 365 Business Basic (no Teams) is the current subscription; full Intune and Entra ID P1 are not licensed. |
| CON-006 | Constraint | Permanent Windows Server deployments require separate licensing; additional Microsoft licensing must be justified. |
| CON-007 | Constraint | One person is responsible for engineering and operations. |
| CON-008 | Constraint | Physical redundancy is not guaranteed. |
| CON-009 | Constraint | Account for potential relocation and unqualified hardware. |
| CON-010 | Constraint | Replaceable movie files are excluded from mandatory backup; important configuration and metadata remain protected. |

## 4. Supporting documents

| Document | Authority |
| --- | --- |
| [Hardware inventory](../inventory/) | Actual hardware and capacity |
| [High-level design](03-design-high-level.md) | Architecture and technology selection |
| [Low-level design](04-design-low-level.md) | Detailed implementation and recovery targets |
| [Security and risk](05-design-security-risk.md) | Risk controls and acceptance |
| [Implementation plan](06-delivery-implementation-plan.md) | Scope and sequencing |
| [Verification plan](07-plan-verification-acceptance.md) | Tests and acceptance evidence |

Review annually or on material change. Track proposed capabilities through GitHub Issues.

Revision 0.7 consolidates the existing baseline into a register; prior revisions remain in Git history. Qualitative targets and compound legacy IDs are retained pending owner-approved refinement.
