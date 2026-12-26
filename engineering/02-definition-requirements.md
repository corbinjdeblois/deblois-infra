# Deblois Tech — Infrastructure Requirements

**Version:** 0.9 · **Date:** December 26, 2026  
**Parent:** [Charter](01-definition-charter.md)

## 1. Scope

| Environment | Purpose |
| --- | --- |
| CORE | Operational personal and business services: identity, endpoints, media, storage, backups and internal applications. |
| SANDBOX | Isolated, disposable engineering and automation experiments. |

Physical hardware may be shared. Controlled operational identity pilots are permitted; destructive or domain-wide experiments require isolation. Personal photo management is out of scope.

## 2. Requirements register

Must = required for the applicable capability; Should = important but deferrable; Could = optional; Future = long-term; Retired = excluded. Priority is not deployment order. Initial baseline, required later and optional delivery scope are defined in Document 06; Must does not mean initial-release mandatory. Existing IDs are retained for traceability.

| ID | Type | Requirement | Priority |
| --- | --- | --- | --- |
| FR-001 | Functional | The infrastructure shall run multiple virtual machines, including Windows and Linux guests. | Must |
| FR-002 | Functional | The infrastructure shall permit approved network flows between infrastructure components and deny prohibited flows according to the approved network policy. | Must |
| FR-003 | Functional | The infrastructure shall isolate SANDBOX networks and experimental DNS/identity from CORE by default; allow only authorized, scoped AD/DNS pilot access. Isolate destructive experiments. | Must |
| FR-004 | Functional | The infrastructure shall maintain an inventory of deployed systems, assigned IP addresses and service dependencies that matches the actual infrastructure. | Must |
| FR-005 | Functional | The infrastructure shall allow authorized administrators to manage approved infrastructure services remotely through an authenticated, encrypted connection; deny unauthorized access. | Must |
| FR-032 | Functional | The infrastructure shall support optional expansion to multiple virtualization hosts with centralized management of eligible workloads. | Could |
| FR-006 | Functional | The infrastructure shall support Active Directory Domain Services, DNS, organizational units, security groups, and Group Policy. | Must |
| FR-007 | Functional | The infrastructure shall support automated Active Directory administration using PowerShell. | Must |
| FR-008 | Functional | The infrastructure shall separate standard-user and privileged administrator accounts for operational systems. | Must |
| FR-009 | Functional | The infrastructure shall keep existing Microsoft 365 business services operational independently of local infrastructure outages. | Must |
| FR-025 | Functional | The infrastructure shall support one permanent operational Active Directory domain for managing real Windows workstations. | Must |
| FR-026 | Functional | The infrastructure shall support workstation authentication, configuration policies, and centralized access management. | Must |
| FR-027 | Functional | The infrastructure shall support future evaluation of Microsoft Intune for Windows and mobile device management and compliance, subject to licensing. | Future |
| FR-028 | Functional | The infrastructure shall support scoped Entra user synchronization and hybrid Windows device identity, subject to compatibility and licensing. Preserve independent cloud authentication and recovery. | Must |
| FR-029 | Functional | The infrastructure shall support controlled identity and Group Policy pilot testing with scoped accounts, computers, and OUs; use isolated temporary domains for destructive or domain-wide experiments. | Must |
| FR-030 | Functional | The infrastructure shall support administration of Microsoft 365 business users, access, and authentication using capabilities included in the existing license. | Must |
| FR-031 | Functional | The infrastructure shall support evaluation of advanced Microsoft Entra identity policies, including Conditional Access, when appropriate licensing becomes available. | Future |
| FR-010 | Functional | The infrastructure shall provide authenticated media streaming for authorized local and remote internet users, with public-facing components isolated from private services, operational directory authentication and management. | Must |
| FR-011 | Functional | Retired — personal photo management is outside current project scope. ID retained for historical traceability. | Retired |
| FR-012 | Functional | The infrastructure shall preserve application and service data across guest restarts. | Must |
| FR-013 | Functional | The infrastructure shall back up important data independently of primary storage; provide encrypted off-site recovery copies for irreplaceable data in later maturity. Initial site-loss risk is accepted. | Must |
| FR-014 | Functional | The infrastructure shall support hosting internal applications and tools. | Should |
| FR-015 | Functional | The infrastructure shall apply approved server configurations repeatably through automation. | Must |
| FR-016 | Functional | The infrastructure shall support controlled infrastructure provisioning and teardown using infrastructure as code, with isolated operational and experimental configurations and state. | Must |
| FR-017 | Functional | The infrastructure shall maintain desired configuration and reusable automation in one public Git monorepo where safe; restrict sensitive inputs and privileged execution. | Must |
| FR-018 | Functional | The infrastructure shall support automated infrastructure validation and configuration testing, with controlled CI/CD approval for operational changes, including dependency updates. | Must |
| FR-019 | Functional | The infrastructure shall support deployment and management of containerized applications in appropriately separated environments. | Must |
| FR-020 | Functional | The infrastructure shall support Kubernetes for application orchestration and engineering practice. | Future |
| FR-021 | Functional | The infrastructure shall support self-service infrastructure provisioning. | Future |
| FR-022 | Functional | The infrastructure shall provide infrastructure resource metrics, service availability checks, searchable logs, backup status and independent notification of complete-site outages. | Must |
| FR-023 | Functional | The infrastructure shall support documented updates, configuration changes, and rollback procedures for operational services. | Must |
| FR-024 | Functional | The infrastructure shall maintain documented restoration procedures for important services and data. | Must |
| NFR-001 | Non-functional | The infrastructure shall prevent unintended SANDBOX access and reasonably foreseeable disruption to CORE and residential services through network, privilege, and resource controls. Document residual shared-host and shared-domain failure risks; isolate destructive experiments. | Must |
| NFR-002 | Non-functional | The infrastructure shall restrict administrative and service identities to the permissions required for their approved tasks. | Must |
| NFR-003 | Non-functional | Passwords, API keys, and other secrets must not be committed to Git. | Must |
| NFR-004 | Non-functional | Infrastructure management interfaces must not be directly exposed to the public internet. Remote administration must use an approved authenticated and encrypted access path. | Must |
| NFR-005 | Non-functional | The infrastructure shall require MFA for business and administrative services that support it; document unsupported authentication paths and their risk controls. | Must |
| NFR-006 | Non-functional | The infrastructure shall define RTO and RPO for each protected operational service before reliance and measure recovery against those targets; distinguish basic household internet from full infrastructure recovery. | Must |
| NFR-007 | Non-functional | The infrastructure shall demonstrate successful restoration of protected data and service functionality using independent backups. | Must |
| NFR-008 | Non-functional | The infrastructure shall limit maintenance and experimental impact on unrelated services. Provide validated independent ISP-router fallback and offline instructions usable without privileged access by a nontechnical household member. Provisional basic internet recovery target: 15 minutes when ISP/router functions. | Must |
| NFR-009 | Non-functional | Reapplying an unchanged desired configuration shall produce no unintended configuration changes. | Must |
| NFR-010 | Non-functional | The infrastructure shall record significant infrastructure changes with the affected configuration, approval and rollback reference in Git or a documented change record. | Must |
| NFR-011 | Non-functional | The infrastructure shall maintain authoritative design, as-built inventory, system documentation and recovery evidence. Publish reviewed non-sensitive records, including internal IPAM; restrict sensitive fields, secrets, state and privileged execution. | Must |
| NFR-012 | Non-functional | The infrastructure shall admit each workload only after measured concurrent resource usage meets the approved capacity thresholds or a documented exception is approved. | Must |
| NFR-013 | Non-functional | The infrastructure shall rebuild infrastructure from reviewed configuration and independent recovery data on qualified hardware; reaccept affected services after relocation against their approved recovery targets. | Must |
| NFR-014 | Non-functional | The infrastructure shall document the operational or learning benefit and cost of additional hardware, software and subscriptions before acquisition. | Must |

Acceptance conditions and test procedures are maintained in [Document 07 §7](07-plan-verification-acceptance.md#7-requirements-traceability), keyed by requirement ID. All applicable assertions must pass; optional branches are not mandatory. Recovery and capacity thresholds are defined in Document 04 and referenced by Document 07. No test is claimed passed by this register.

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

Revision 0.7 consolidates the existing baseline into a register; prior revisions remain in Git history. Stable IDs are retained; independently testable clauses within a row must each pass the applicable assertions in Document 07.
