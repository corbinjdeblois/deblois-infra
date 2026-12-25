# Deblois Tech — Infrastructure Requirements

**Version:** 0.8 · **Date:** December 25, 2026  
**Parent:** [Charter](01-definition-charter.md)

## 1. Scope

| Environment | Purpose |
| --- | --- |
| CORE | Operational personal and business services: identity, endpoints, media, storage, backups and internal applications. |
| SANDBOX | Isolated, disposable engineering and automation experiments. |

Physical hardware may be shared. Controlled operational identity pilots are permitted; destructive or domain-wide experiments require isolation. Personal photo management is out of scope.

## 2. Requirements register

Must = required for the applicable capability; Should = important but deferrable; Could = optional; Future = long-term; Retired = excluded. Priority is not deployment order. Existing IDs are retained for traceability. All applicable acceptance criteria must pass; Document 07 defines test procedures, evidence and test references. Future/optional criteria apply only when selected; later Must criteria remain required for full acceptance.

| ID | Type | Requirement | Priority | Acceptance criteria |
| --- | --- | --- | --- | --- |
| FR-001 | Functional | Support multiple Windows and Linux virtual machines. | Must | Windows and Linux guests boot and operate; multiple guests run concurrently within admitted capacity. |
| FR-002 | Functional | Provide controlled networking between infrastructure components. | Must | Approved network flows succeed; prohibited flows fail; deployed VLAN, DHCP and DNS behavior matches design. |
| FR-003 | Functional | Isolate SANDBOX networks and experimental DNS/identity from CORE by default; allow only authorized, scoped AD/DNS pilot access. Isolate destructive experiments. | Must | Default SANDBOX-to-CORE access denied; authorized AD/DNS pilot flows succeed; destructive experiments remain isolated. |
| FR-004 | Functional | Maintain an inventory of infrastructure systems, IP addresses, and dependencies. | Must | Actual systems, IP addresses and dependencies are recorded and match deployed configuration. |
| FR-005 | Functional | Provide secure remote administration of infrastructure systems. | Must | Authorized remote administration succeeds over encrypted access; unauthorized and revoked access fails. |
| FR-032 | Functional | Support optional expansion to multiple virtualization hosts with centralized management of eligible workloads. | Could | When selected, multiple qualified hosts are centrally managed; eligible workloads operate on separate nodes. |
| FR-006 | Functional | Support Active Directory Domain Services, DNS, organizational units, security groups, and Group Policy. | Must | AD DS and DNS function; OUs and groups exist; a domain client authenticates and receives intended GPOs. |
| FR-007 | Functional | Support automated Active Directory administration using PowerShell. | Must | PowerShell creates or modifies test users and groups within authorized scope; unauthorized changes fail. |
| FR-008 | Functional | Separate standard-user and privileged administrator accounts for operational systems. | Must | Separate standard and privileged accounts exist; standard accounts cannot perform restricted administrative actions. |
| FR-009 | Functional | Keep existing Microsoft 365 business services operational independently of local infrastructure outages. | Must | Microsoft 365 remains accessible from an independent internet connection during local outage, including after hybrid sync. |
| FR-025 | Functional | Support one permanent operational Active Directory domain for managing real Windows workstations. | Must | Permanent operational AD domain functions; a real Windows workstation joins and authenticates. |
| FR-026 | Functional | Support workstation authentication, configuration policies, and centralized access management. | Must | Domain workstation authentication succeeds; intended policies apply; centralized permissions allow and deny access correctly. |
| FR-027 | Functional | Support future evaluation of Microsoft Intune for Windows and mobile device management and compliance, subject to licensing. | Future | When licensed and selected, evaluate Windows and mobile management and compliance capabilities; record results and limitations. |
| FR-028 | Functional | Support scoped Entra user synchronization and hybrid Windows device identity, subject to compatibility and licensing. Preserve independent cloud authentication and recovery. | Must | Only scoped users synchronize; supported hybrid device identity is demonstrated; cloud authentication and recovery work during local outage. |
| FR-029 | Functional | Support controlled identity and Group Policy pilot testing with scoped accounts, computers, and OUs; use isolated temporary domains for destructive or domain-wide experiments. | Must | Pilot changes affect only approved accounts, computers and OUs; destructive or domain-wide experiments use isolated temporary domains. |
| FR-030 | Functional | Support administration of Microsoft 365 business users, access, and authentication using capabilities included in the existing license. | Must | Authorized tenant administrator manages users, access and supported authentication controls; license assignments are reviewed. |
| FR-031 | Functional | Support evaluation of advanced Microsoft Entra identity policies, including Conditional Access, when appropriate licensing becomes available. | Future | When licensed and selected, evaluate Conditional Access and advanced identity policies with scoped tests and recovery access preserved. |
| FR-010 | Functional | Provide authenticated media streaming for authorized local and remote internet users, with public-facing components isolated from private services, operational directory authentication and management. | Must | Authorized local and remote playback succeeds; unauthenticated playback fails; public media cannot reach private services, operational directory authentication or management. |
| FR-011 | Functional | Retired — personal photo management is outside current project scope. ID retained for historical traceability. | Retired | Not applicable — retired. |
| FR-012 | Functional | Provide persistent storage for applications and services. | Must | Application data survives restart; storage health and capacity checks pass. |
| FR-013 | Functional | Back up important data independently of primary storage; provide encrypted off-site recovery copies for irreplaceable data in later maturity. Initial site-loss risk is accepted. | Must | Important data restores from independent storage; recovery credentials remain accessible without primary infrastructure; encrypted off-site restore succeeds at later maturity. |
| FR-014 | Functional | Support hosting internal applications and tools. | Should | Selected internal application functions for authorized private users; unauthorized access fails. |
| FR-015 | Functional | Support repeatable server configuration using automation. | Must | Automation applies intended configuration to representative servers; repeated execution produces no unintended changes. |
| FR-016 | Functional | Support controlled infrastructure provisioning and teardown using infrastructure as code, with isolated operational and experimental configurations and state. | Must | Test infrastructure provisions and tears down successfully; CORE and SANDBOX configurations and state are isolated; unauthorized changes fail. |
| FR-017 | Functional | Maintain desired configuration and reusable automation in one public Git monorepo where safe; restrict sensitive inputs and privileged execution. | Must | Desired configuration and reusable automation are versioned; reviewed public content excludes restricted inputs and state; public workflows cannot execute privileged infrastructure changes. |
| FR-018 | Functional | Support automated infrastructure validation and configuration testing, with controlled CI/CD approval for operational changes, including dependency updates. | Must | Automated checks detect invalid changes; operational deployment and dependency updates require controlled approval. |
| FR-019 | Functional | Support deployment and management of containerized applications in appropriately separated environments. | Must | Representative containerized application deploys and operates; persistent configuration survives restart; environment separation is verified. |
| FR-020 | Functional | Support Kubernetes for application orchestration and engineering practice. | Future | When selected, an isolated Kubernetes environment deploys and manages a test workload. |
| FR-021 | Functional | Support self-service infrastructure provisioning. | Future | When selected, an authorized user provisions infrastructure through a controlled self-service workflow; unauthorized requests fail. |
| FR-022 | Functional | Monitor infrastructure, service health, availability, resource usage, logs and backups; independently alert on complete-site outages. | Must | Metrics, availability, functional probes, logs and backup status are observable; simulated complete-site outage triggers independent notification. |
| FR-023 | Functional | Support documented updates, configuration changes, and rollback procedures for operational services. | Must | Operational changes have documented approval, update and rollback steps; rollback restores known-good behavior. |
| FR-024 | Functional | Maintain documented restoration procedures for important services and data. | Must | Important services have accessible restoration procedures; representative recovery exercises succeed. |
| NFR-001 | Non-functional | Prevent unintended SANDBOX access and reasonably foreseeable disruption to CORE and residential services through network, privilege, and resource controls. Document residual shared-host and shared-domain failure risks; isolate destructive experiments. | Must | Approved exceptions succeed and prohibited paths fail; privilege and capacity controls contain representative experiments; residual shared-host/domain risks are documented. |
| NFR-002 | Non-functional | Administrative and service accounts must follow least-privilege principles. | Must | Admin and service permissions match assigned roles; unauthorized privileged actions fail. |
| NFR-003 | Non-functional | Passwords, API keys, and other secrets must not be committed to Git. | Must | Repository content, history and generated outputs pass secret review; secrets remain outside Git. |
| NFR-004 | Non-functional | Infrastructure management interfaces must not be directly exposed to the public internet. Remote administration must use an approved authenticated and encrypted access path. | Must | External checks show no directly exposed management interfaces; approved authenticated encrypted remote access succeeds. |
| NFR-005 | Non-functional | Business identity services must use appropriate authentication controls, including MFA where supported. | Must | Supported business identity accounts enforce MFA; applicable authentication controls and exceptions are documented. |
| NFR-006 | Non-functional | Important operational services must have defined recovery expectations (RTO/RPO). Treat household connectivity and network infrastructure as critical; distinguish basic internet restoration from full infrastructure recovery. | Must | Protected services have documented RTO/RPO before reliance; measured recovery is compared with approved targets; basic internet and full recovery are assessed separately. |
| NFR-007 | Non-functional | Backups of important data must be tested through successful restoration. | Must | Protected data restores successfully; integrity and service functionality are verified; results are recorded. |
| NFR-008 | Non-functional | Limit maintenance and experimental impact on unrelated services. Provide validated independent ISP-router fallback and offline instructions usable without privileged access by a nontechnical household member. Provisional basic internet recovery target: 15 minutes when ISP/router functions. | Must | Representative maintenance and experiments respect approved impact limits; with working ISP/router, nontechnical household member restores basic internet using offline instructions without privileged access; elapsed time recorded against provisional 15-minute target; protected networks remain isolated. |
| NFR-009 | Non-functional | Repeated configuration automation should not introduce unintended changes. | Must | Repeat automation against unchanged desired state produces no unintended changes. |
| NFR-010 | Non-functional | Significant infrastructure changes must be traceable through Git or documented change records. | Must | Significant changes link to Git commits or documented change records. |
| NFR-011 | Non-functional | Maintain authoritative design, as-built inventory, system documentation and recovery evidence. Publish reviewed non-sensitive records, including internal IPAM; restrict sensitive fields, secrets, state and privileged execution. | Must | Design, as-built inventory and recovery evidence match actual deployment; reviewed non-sensitive IPAM is published; restricted data and execution remain protected. |
| NFR-012 | Non-functional | Infrastructure must operate within available hardware resources and account for workload contention. | Must | Each workload passes capacity admission against supported minima and LLD thresholds; concurrent resource readings and contention exceptions are recorded. |
| NFR-013 | Non-functional | Infrastructure should be reasonably portable and rebuildable following relocation. | Must | Representative rebuild or recovery succeeds using reviewed configuration and independent data; migration verified if selected. |
| NFR-014 | Non-functional | Additional hardware, software, and subscriptions must provide identifiable value. | Must | Additional purchases or subscriptions have documented value and owner justification before acquisition. |

## 3. Constraints

| ID | Type | Requirement / constraint | Acceptance criteria |
| --- | --- | --- | --- |
| CON-001 | Constraint | Initial hardware expenditure is limited; no approved numerical ceiling is specified. | Owner reviews expenditure against available budget; numerical ceiling remains TBD. |
| CON-002 | Constraint | Use available qualified hardware; independent recovery storage is required before relying on protected workloads. | Host qualification recorded; independent recovery storage available before protected workloads are admitted. |
| CON-003 | Constraint | Confirm ISP, switch, AP and NIC compatibility before residential cutover. | ISP, switch, AP and NIC qualification recorded before cutover. |
| CON-004 | Constraint | Retain the existing Microsoft 365 business tenant and domain. | Existing tenant and domain retained and operational. |
| CON-005 | Constraint | Microsoft 365 Business Basic (no Teams) is the current subscription; full Intune and Entra ID P1 are not licensed. | Subscription and feature entitlements verified; unlicensed features not relied upon. |
| CON-006 | Constraint | Permanent Windows Server deployments require separate licensing; additional Microsoft licensing must be justified. | Required Windows entitlements verified; additional Microsoft licensing justified before purchase. |
| CON-007 | Constraint | One person is responsible for engineering and operations. | Operational responsibilities and recovery procedures assigned to owner. |
| CON-008 | Constraint | Physical redundancy is not guaranteed. | Single points of failure and residual risks documented; no unverified redundancy claimed. |
| CON-009 | Constraint | Account for potential relocation and unqualified hardware. | Hardware qualification and relocation/rebuild considerations recorded. |
| CON-010 | Constraint | Replaceable movie files are excluded from mandatory backup; important configuration and metadata remain protected. | Backup scope excludes replaceable movies only as approved; important media configuration and metadata restore successfully. |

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

Revision 0.8 adds acceptance criteria and removes duplicate register entries. Prior revisions remain in Git history.
