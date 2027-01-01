# Deblois Tech — Implementation Plan

**Document:** 06 — Delivery Planning  
**Version:** 1.4  
**Date:** January 1, 2027  
**Status:** Initial implementation authorized on December 3, 2026 ([G-00 decision](https://github.com/corbinjdeblois/deblois-infra/issues/2)). Individual gates still apply.  
**Parents:** [Charter](01-definition-charter.md) · [Requirements](02-definition-requirements.md) · [HLD](03-design-high-level.md) · [LLD](04-design-low-level.md) · [Security & Risk Assessment](05-design-security-risk.md)

---

## 1. Purpose and delivery strategy

This document defines how the approved infrastructure design will be delivered through independent, verifiable work packages. It is the authoritative delivery strategy, not the live task database, an installation manual, or an assertion that any hardware or service is operational. Document 04 defines technical design; Document 05 establishes risk treatments and activation gates; Document 07 will define test cases and acceptance evidence. Actual configuration, commands and runbooks are created during implementation; restrict sensitive material only where necessary.

**Delivery principles**

- Start with whichever qualified hardware is available. Prefer the potential replacement server if available and suitable before build; do not wait indefinitely or buy equipment speculatively.
- Use progressive automation: manually learn and validate the foundations, then automate useful repeatable tasks and reproduce them in SANDBOX. Do not rebuild every service solely for the sake of automation.
- Allow work in parallel when dependencies, capacity and security permit. Initial operational scope is distinct from required later maturity and optional enhancements.
- Apply security and recovery controls before the *affected capability* is relied on; do not block unrelated work for future PAW, PBS, off-site recovery or clustering.
- Track completion, readiness, blockers and hardware expenditure, not hours, estimates or arbitrary deadlines. GitHub issue closure means evidence-backed completion, not merely task attempted.
- No infrastructure deployment is initiated by the progress tracker. The tracker works independently of the home infrastructure.

```mermaid
flowchart LR
    manual["Manual build and understand"] --> test["Validate"] --> doc["Document"] --> auto["Automate useful steps"] --> lab["Reproduce in SANDBOX"] --> adopt["Adopt reviewed automation"]
    test -->|Failure| manual
    lab -->|Failure| auto
    classDef learning fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef verified fill:#dcfce7,stroke:#16a34a,color:#14532d
    class manual,doc,auto,lab learning
    class test,adopt verified
```

## 2. Delivery milestones and scope

Milestones describe achievements, not dates or universal sequential gates. An early automation experiment may complete before hybrid identity. The initial baseline includes local Jellyfin, not public exposure; authenticated remote streaming remains a Must requirement delivered later. No partial milestone implies that all Must requirements are satisfied.

| Milestone | Outcome | Completion scope |
| --- | --- | --- |
| M0 | Ready to build and tracking operational | G-00, WP-001 |
| M1 | Virtualization and recovery foundation | WP-002–006, WP-028 |
| M2 | Segmented household network | WP-007–012 |
| M3 | Initial operational services | WP-013–016 |
| M4 | Hybrid identity and remote media | WP-017–018 |
| M5 | Observable infrastructure | WP-019–020 |
| M6 | Repeatable infrastructure engineering | WP-021–024 |
| M7 | Continued resilience and platform maturity | WP-027; optional selected WP-025–026, WP-029–037 |

Scope codes: **B** initial baseline, **L** required later maturity, **E** optional or conditional enhancement. Optional work is not counted against baseline completion. WP-001 is the first practical work package after G-00, but safe inventory/read-only qualification may proceed in parallel if the tracker is not yet functional; record progress manually and import it later. The milestones do not override package dependencies.

## 3. Dependency architecture

Each work package has stable IDs. All listed prerequisites are AND conditions unless explicitly marked OR. A gate represents evidence of a prerequisite rather than an arbitrary waiting period. Hardware availability is independent from workflow completion. For per-workload gates, record separate instances (e.g. `G-09/WP-018`) so completion for one workload does not unlock every other workload. A gate is satisfied only for the associated scope and current configuration; revalidate after material change. Tasks can be performed as safe staging prior to activation, but no package is completed or service activated without required prerequisites and verification.

```mermaid
flowchart TD
    review["G-00 Ready-to-build"] --> tracker["WP-001 Tracker"]
    review --> inventory["WP-002 Inventory"]
    inventory --> pc["Qualify existing PC"]
    inventory -.-> server["Qualify optional server"]
    pc --> either{"OR: eligible host"}
    server --> either
    either --> select["Select one host"] --> prep["WP-003 Prepare host"]
    prep --> pve["WP-004 Proxmox"]
    ssd["G-02 Qualified system disk"] --> storage
    pve --> storage["WP-005 Storage"] --> backup["WP-006 Backup"]
    disk["G-03 Independent backup"] --> backup
    inventory --> switch["WP-007 Switch and wiring"]
    pve --> fw["WP-008 Firewall staging"]
    switch --> fw --> vlan["WP-009 Segmentation"]
    vlan --> wifi["WP-010 Wireless"]
    vlan --> fallback["WP-012 Fallback test"]
    backup --> fallback
    wifi --> cutover["WP-011 Household cutover"]
    fallback --> cutover
    backup --> cutover
    classDef foundation fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef gate fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef outcome fill:#dcfce7,stroke:#16a34a,color:#14532d
    class inventory,prep,pve,storage,backup,switch,fw,vlan,wifi,fallback foundation
    class either,ssd,disk,select gate
    class cutover outcome
```

```mermaid
flowchart LR
    base["Qualified compute + storage + safe network"] --> ad["WP-013 AD"] --> endpoint["WP-014 Windows clients"] --> hybrid["WP-018 Hybrid identity"]
    base --> media["WP-015 Local Jellyfin"] --> publish["WP-017 Public media"]
    base --> remote["WP-016 Remote administration"]
    base --> health["WP-028 Baseline health"] --> metrics["WP-019 Monitoring"] --> logs["WP-020 Logging"]
    base --> template["WP-021 Templates"]
    template --> iac["WP-022 Terraform SANDBOX"]
    template --> config["WP-023 Ansible SANDBOX"]
    iac --> ci["WP-024 Controlled CI/CD"]
    config --> ci
    classDef service fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef automation fill:#ede9fe,stroke:#7c3aed,color:#3b0764
    class ad,endpoint,hybrid,media,publish,remote,health,metrics,logs service
    class template,iac,config,ci automation
```

These diagrams show major relationships for readability; the work-package and gate tables below are authoritative for initial dependency seeding, including additional requirements not shown in the diagrams. There is no dependency on residential cutover for isolated service staging. Before operational access, verify the actual approved route and security path; public and remote access require their respective ingress qualification and a safe activation window. If the ISP cannot support the intended access, keep the affected service private and record an approved alternative or defer it.

## 4. Work package catalogue

Each issue will contain objective, ordered tasks, dependencies, relevant requirement/risk references, expected evidence and rollback. Sub-issues are created only when independently actionable, not for every shell command. Package closure requires all mandatory subtasks and applicable Document 07 checks to pass, with evidence recorded. Specific test IDs will be assigned in Document 07; they are not invented here. Public issue evidence must be sanitized; reviewed internal infrastructure addresses may be public; credentials, sensitive identifiers, raw logs and sensitive recovery details remain restricted. No checkboxes below are evidence of completion.

| ID | Scope | Work package | Required prerequisites (AND) |
| --- | --- | --- | --- |
| WP-001 | B | Bootstrap implementation tracker | G-00 |
| WP-002 | B | Hardware inventory and qualification | G-00 |
| WP-003 | B | Primary host preparation | WP-002, G-01 |
| WP-004 | B | Proxmox foundation | WP-003 |
| WP-005 | B | Persistent storage | WP-004, G-02 |
| WP-006 | B | Independent backup and recovery | WP-005, G-03 |
| WP-007 | B | Physical network preparation | WP-002, G-04 |
| WP-008 | B | OPNsense staging deployment | WP-004, WP-007, G-05 |
| WP-009 | B | VLAN and segmentation policy | WP-008 |
| WP-010 | B | Wireless infrastructure | WP-007, WP-009, G-06 |
| WP-011 | B | Residential network cutover | WP-006, WP-009, WP-010, WP-012, G-07 |
| WP-012 | B | Emergency household recovery | WP-006, WP-008, WP-009, G-07 |
| WP-013 | B | Operational Active Directory | WP-006, WP-009, WP-028, G-08, G-09 |
| WP-014 | B | Windows endpoints and pilot management | WP-013, G-08, G-09 |
| WP-015 | B | Local Jellyfin | WP-005, WP-006, WP-009, WP-028, G-09 |
| WP-016 | B | Secure remote administration | WP-006, WP-009, WP-012, WP-028, G-10 |
| WP-017 | L | Public media access | WP-015, WP-028, G-09, G-10 |
| WP-018 | L | Hybrid Microsoft identity | WP-013, WP-014, WP-028, G-08, G-09, G-11 |
| WP-019 | L | Monitoring and independent alerting | WP-009, WP-028, G-09, G-12 |
| WP-020 | L | Centralized logging | WP-019, G-09 |
| WP-021 | L | Reusable VM templates | WP-004, WP-005, G-09 |
| WP-022 | L | Infrastructure as Code in SANDBOX | WP-021, WP-009, G-09, G-13 |
| WP-023 | L | Configuration automation in SANDBOX | WP-021, WP-009, G-09 |
| WP-024 | L | Controlled CI/CD and operational adoption | WP-022, WP-023, WP-006, WP-028, G-13, G-14 |
| WP-025 | E | Additional host deployment | WP-004, G-15 |
| WP-026 | E | Primary server migration | WP-004, WP-006, G-16 |
| WP-027 | L | Encrypted off-site recovery | WP-006, G-17 |
| WP-028 | B | Baseline operational health and change controls | WP-004, WP-006 |
| WP-029 | E | Dedicated administrative VM | WP-013, G-09, G-08 |
| WP-030 | E | Dedicated physical backup server | WP-006, G-18 |
| WP-031 | E | Internal applications and directory integration | WP-013, WP-006, WP-009, WP-028, G-09 |
| WP-032 | E | Intune and advanced Entra controls | WP-018, G-19 |
| WP-033 | E | Kubernetes laboratory | WP-022, WP-023, G-09 |
| WP-034 | E | Self-service provisioning | WP-024, WP-033, G-09 |
| WP-035 | E | Physical firewall and power resilience | WP-011, G-20 |
| WP-036 | E | Isolated identity application experiments | WP-021, WP-009, G-09 |
| WP-037 | E | Alternative hypervisor laboratory | WP-002, G-21 |

### 4.1 Work package execution details

#### WP-001 — Bootstrap implementation tracker

**Dependencies:** G-00.  
**Traceability:** FR-017, NFR-010, NFR-011; R-015.

- [ ] Create milestones and issue templates.
- [ ] Define stable identifiers and dependency schema.
- [ ] Implement Python readiness evaluator and unit tests.
- [ ] Seed issues and dependencies.
- [ ] Configure hosted workflow and generated Mermaid dashboard within the reserved root `README.md` section; keep tracker files together under `executable-infrastructure/implementation-tracker/`.
- [ ] Exercise close/reopen and OR scenarios; verify safe README marker handling, preservation of manual content and repeatable refresh.
- [ ] Document tracker use and manual fallback in `executable-infrastructure/implementation-tracker/README.md`; record actual test evidence in `operations/verification/WP-001-tracker.md`.

**Completion evidence:** Root README dashboard reflects verified issue states; content outside the marked section is unchanged; malformed or missing markers fail safely; no infrastructure access; manual fallback documented.

#### WP-002 — Hardware inventory and qualification

**Dependencies:** G-00.  
**Traceability:** FR-004, NFR-012–014; R-013, R-018.

- [ ] Inventory existing PC, optional server, disks, NICs and licenses.
- [ ] Inspect disk health, virtualization, memory, Ethernet and power.
- [ ] Populate reviewed `inventory/hardware.md` and relevant inventory records; store restricted fields separately.
- [ ] Compare candidate hardware and select eligible path.

**Completion evidence:** At least one qualified host candidate; missing hardware recorded as gates.

#### WP-003 — Primary host preparation

**Dependencies:** WP-002, G-01.  
**Traceability:** FR-001, FR-004, NFR-013; R-001, R-009.

- [ ] Select qualified host.
- [ ] Preserve existing data and configuration before destructive changes.
- [ ] Transfer eligible HDDs only if using replacement server.
- [ ] Confirm boot/storage controller and NIC mapping.
- [ ] Prepare install media and recovery console.

**Completion evidence:** Selected host and storage layout documented; no unapproved data loss.

#### WP-004 — Proxmox foundation

**Dependencies:** WP-003.  
**Traceability:** FR-001, FR-004, NFR-002, NFR-004, NFR-012; R-002, R-018.

- [ ] Inspect and retain or reinstall supported Proxmox as appropriate.
- [ ] Restrict staging management to the authorized admin workstation and verify permitted and denied access. Until WP-007–009 deliver physical networking and segmentation, a persistent host firewall allowlist on the existing LAN is an accepted temporary arrangement. Retain independent local-console recovery and record the allowed source and recovery procedure.
- [ ] Patch and secure local admin access.
- [ ] Verify console and hardware mapping.
- [ ] Create disposable Linux VM.

**Completion evidence:** Supported hypervisor, independent local login, test guest and baseline resource measurements.

#### WP-005 — Persistent storage

**Dependencies:** WP-004, G-02.  
**Traceability:** FR-012, NFR-012; R-009, R-013.

- [ ] Validate the selected disk and any additional media disk.
- [ ] Configure intended ext4 and LVM-thin layout.
- [ ] Set capacity thresholds.
- [ ] Prepare a separate bulk-media volume within verified physical capacity.
- [ ] Document disk identities and mount behaviour.

**Completion evidence:** Storage roles, data/metadata thresholds and sample guest persistence verified.

#### WP-006 — Independent backup and recovery

**Dependencies:** WP-005, G-03.  
**Traceability:** FR-013, FR-024, NFR-006–007; R-009–011.

- [ ] Size independent target.
- [ ] Configure restricted backup access and independent keys.
- [ ] Back up host configuration and a representative guest. Put test data on an included volume and verify exclusions against the archive.
- [ ] Restore to isolated target.
- [ ] Define attachment/rotation and failed-backup awareness.

**Completion evidence:** Representative restore succeeds without local AD; protected recovery instructions available.

#### WP-007 — Physical network preparation

**Dependencies:** WP-002, G-04.  
**Traceability:** FR-002, FR-004, NFR-004; R-002, R-012.

- [ ] Identify switch models and supported VLANs.
- [ ] Map ports, cables and NIC roles in reviewed `inventory/switch-ports.md`; restrict sensitive identifiers.
- [ ] Configure switch management and restricted trunk/access roles in staging.
- [ ] Label equipment.
- [ ] Preserve known-good configuration.

**Completion evidence:** Qualified switch and cabling; safe management path demonstrated.

#### WP-008 — OPNsense staging deployment

**Dependencies:** WP-004, WP-007, G-05.  
**Traceability:** FR-002, NFR-004; R-002, R-012.

- [ ] Create firewall VM with supported sizing.
- [ ] Configure isolated WAN and LAN bridges.
- [ ] Test behind ISP router without household cutover.
- [ ] Establish DNS/DHCP and basic egress.
- [ ] Export configuration to protected staging storage.

**Completion evidence:** Firewall operates on isolated test network; WAN has no host management exposure.

#### WP-009 — VLAN and segmentation policy

**Dependencies:** WP-008.  
**Traceability:** FR-002–003, NFR-001–004; R-012, R-014.

- [ ] Configure required zones and tags. Prove tagged management and local fallback before removing temporary access. Reboot and recheck.
- [ ] Establish DHCP/DNS and time policy.
- [ ] Apply default-deny and explicit service paths.
- [ ] Test Guest, IoT, SANDBOX and management boundaries.
- [ ] Document IPv6 decision.

**Completion evidence:** Positive and negative reachability checks pass; no rogue DHCP leakage.

#### WP-010 — Wireless infrastructure

**Dependencies:** WP-007, WP-009, G-06.  
**Traceability:** FR-002, NFR-001; R-014.

- [ ] Qualify AP and power source.
- [ ] Map residential, IoT and guest SSIDs.
- [ ] Restrict AP management.
- [ ] Test client isolation and DHCP.
- [ ] Confirm coverage.

**Completion evidence:** SSID-to-zone mapping and denied paths verified.

#### WP-011 — Residential network cutover

**Dependencies:** WP-006, WP-009, WP-010, WP-012, G-07.  
**Traceability:** FR-002, NFR-006, NFR-008; R-001, R-012, R-019.

- [ ] Schedule local maintenance window.
- [ ] Capture known-good ISP and firewall settings.
- [ ] Connect intended WAN/LAN topology.
- [ ] Verify household DNS and internet.
- [ ] Verify protected segments and rollback readiness.

**Completion evidence:** Household connectivity and isolation verified; rollback available.

#### WP-012 — Emergency household recovery

**Dependencies:** WP-006, WP-008, WP-009, G-07.  
**Traceability:** FR-024, NFR-006, NFR-008; R-001, R-002, R-019.

- [ ] Retain original ISP router and supported restoration settings.
- [ ] Label cabling.
- [ ] Write offline nonprivileged household guide.
- [ ] Simulate unavailable host in controlled window.
- [ ] Have nontechnical participant restore internet and measure time.

**Completion evidence:** Basic internet restored independently; 15-minute target assessed; protected VLANs not bridged.

#### WP-013 — Operational Active Directory

**Dependencies:** WP-006, WP-009, WP-028, G-08, G-09.  
**Traceability:** FR-006–009, FR-025, FR-029, NFR-002, NFR-005–007; R-004, R-018.

- [ ] Install supported licensed Windows Server.
- [ ] Configure AD DS/DNS/time.
- [ ] Create OUs and scoped groups, separate admin/service accounts.
- [ ] Apply baseline GPO and supported LAPS.
- [ ] Configure audit and supported AD backup.
- [ ] Test recovery and authentication.

**Completion evidence:** Domain and DNS work; least privilege and supported restore verified; cloud independent.

#### WP-014 — Windows endpoints and pilot management

**Dependencies:** WP-013, G-08, G-09.  
**Traceability:** FR-007, FR-025–026, FR-029; R-004.

- [ ] Create pilot user/computer objects.
- [ ] Join a test workstation and validate GPO and DNS.
- [ ] Exercise group permissions and PowerShell administration.
- [ ] Join intended operational workstation after approval.
- [ ] Record support and rollback.

**Completion evidence:** Operational client authenticates and receives intended policies; scope and LAPS tested.

#### WP-015 — Local Jellyfin

**Dependencies:** WP-005, WP-006, WP-009, WP-028, G-09.  
**Traceability:** FR-010 (local portion), FR-012–013, FR-019; R-003, R-009, R-014.

- [ ] Deploy dedicated Linux VM in MEDIA.
- [ ] Configure Compose and supported image.
- [ ] Follow [LLD §4.2](04-design-low-level.md#42-capacity-and-disk-ownership) to reassign the prepared disk from VM 501, confirm sole ownership and mount it read-only in the container.
- [ ] Enable trusted local HTTPS and permit only approved Residential playback clients per LLD §5.6.
- [ ] Create unique local accounts.
- [ ] Verify persistent config, missing mount handling, restore and playback.

**Completion evidence:** Authorized local playback and restoration pass; no operational AD access; no public ingress.

#### WP-016 — Secure remote administration

**Dependencies:** WP-006, WP-009, WP-012, WP-028, G-10.  
**Traceability:** FR-005, NFR-004; R-002, R-016.

- [ ] Configure approved encrypted remote path.
- [ ] Assign unique device keys and restricted routes.
- [ ] Configure split DNS where needed.
- [ ] Verify revoked credentials and denied paths.
- [ ] Test from external network and document local recovery.

**Completion evidence:** Remote management works only via approved path; revocation and recovery verified.

#### WP-017 — Public media access

**Dependencies:** WP-015, WP-028, G-09, G-10.  
**Traceability:** FR-010, NFR-001–004; R-003, R-008, R-014.

- [ ] Deploy DMZ proxy with supported TLS.
- [ ] Restrict WAN ingress and backend flows. Prove local HTTPS through the proxy, remove direct playback permits and rehearse private rollback (§8.1 of the LLD).
- [ ] Verify no MEDIA-to-AD or management access and restricted egress.
- [ ] Test external playback and authentication.
- [ ] Capture config and rollback procedure.

**Completion evidence:** External HTTPS playback and negative security tests pass; no direct backend publication.

#### WP-018 — Hybrid Microsoft identity

**Dependencies:** WP-013, WP-014, WP-028, G-08, G-09, G-11.  
**Traceability:** FR-009, FR-028–030, NFR-005; R-004–005, R-018.

- [ ] Verify cloud-only recovery and MFA.
- [ ] Select supported sync technology and device identity path.
- [ ] Deploy supported agent with scoped unlicensed pilot.
- [ ] Review identity matching/deletion and monitoring.
- [ ] Test cloud auth during local outage.
- [ ] Obtain approval before matching real account.
- [ ] Validate hybrid device identity.

**Completion evidence:** Scoped sync and hybrid join demonstrated; existing cloud account preserved; no unexpected objects.

#### WP-019 — Monitoring and independent alerting

**Dependencies:** WP-009, WP-028, G-09, G-12.  
**Traceability:** FR-022, NFR-012; R-013, R-017.

- [ ] Deploy sized metrics/dashboard/alert stack.
- [ ] Configure supported exporters, backup checks and black-box probes.
- [ ] Configure external heartbeat with independent notification.
- [ ] Test service and whole-site failure alerts.
- [ ] Set retention.

**Completion evidence:** Functional alerts and independent site-outage notification demonstrated.

#### WP-020 — Centralized logging

**Dependencies:** WP-019, G-09.  
**Traceability:** FR-022, NFR-002–003; R-004, R-017.

- [ ] Deploy Loki and supported collectors.
- [ ] Restrict access, sanitize data and size retention.
- [ ] Collect relevant firewall, host and identity events as available.
- [ ] Validate searches and failure handling.

**Completion evidence:** Useful logs and restricted retention confirmed; no credentials in logs.

#### WP-021 — Reusable VM templates

**Dependencies:** WP-004, WP-005, G-09.  
**Traceability:** FR-001, FR-015, NFR-009; R-008, R-018.

- [ ] Build minimal Linux template.
- [ ] Generalize supported Windows template when licensed.
- [ ] Remove secrets and machine-specific identities.
- [ ] Test clones in isolated SANDBOX.
- [ ] Record image versions.

**Completion evidence:** Repeatable clean clones with unique identities; Windows branch gated by G-08.

#### WP-022 — Infrastructure as Code in SANDBOX

**Dependencies:** WP-021, WP-009, G-09, G-13.  
**Traceability:** FR-016–017, NFR-003, NFR-009–010; R-006, R-008.

- [ ] Select provider and protected backend.
- [ ] Establish separate roots/state and scoped credentials.
- [ ] Manually inspect API and plan.
- [ ] Provision and destroy disposable guest.
- [ ] Verify state locking and recovery.
- [ ] Validate public reusable modules.

**Completion evidence:** Repeatable SANDBOX plan/apply/destroy; no access to FOUNDATION or CORE changes.

#### WP-023 — Configuration automation in SANDBOX

**Dependencies:** WP-021, WP-009, G-09.  
**Traceability:** FR-007, FR-015, FR-017, NFR-009; R-006, R-008.

- [ ] Manually configure representative Linux service.
- [ ] Develop Ansible roles and example inventory.
- [ ] Practise PowerShell for AD using pilot or isolated identities.
- [ ] Test repeated runs and secret handling.
- [ ] Document reusable code.

**Completion evidence:** Reproducible idempotent configuration and scoped identity automation.

#### WP-024 — Controlled CI/CD and operational adoption

**Dependencies:** WP-022, WP-023, WP-006, WP-028, G-13, G-14.  
**Traceability:** FR-016–018, NFR-003, NFR-009–010; R-006–008, R-015.

- [ ] Create hosted validation workflows.
- [ ] Pin third-party actions and review dependencies.
- [ ] Configure authorized local execution or isolated trusted runner and scoped network/credentials; private execution repository only if required.
- [ ] Verify approval and untrusted-job exclusion.
- [ ] Enable update proposals.
- [ ] Adopt reviewed automation incrementally for eligible operational resources.

**Completion evidence:** Approvals enforced; runner isolated; test deployment, rollback and update proposal verified.

#### WP-025 — Additional host deployment

**Dependencies:** WP-004, G-15.  
**Traceability:** FR-032, NFR-012; R-001, R-013.

- [ ] Qualify extra host.
- [ ] Start standalone unless cluster justified.
- [ ] Review quorum and management boundaries.
- [ ] Assign workloads and validate connectivity.
- [ ] Verify recovery and contention.

**Completion evidence:** Additional host usable; no implied HA; quorum tested if clustered.

#### WP-026 — Primary server migration

**Dependencies:** WP-004, WP-006, G-16.  
**Traceability:** FR-004, FR-024, NFR-007–008, NFR-013; R-001, R-009, R-012.

- [ ] Capture live inventory and dependency order.
- [ ] Verify independent backup and recovery.
- [ ] Prepare replacement host and test console/network.
- [ ] Schedule downtime and shut down guests.
- [ ] Transfer eligible disks or restore guests.
- [ ] Verify services and rollback readiness.
- [ ] Retire old host only after acceptance.

**Completion evidence:** All deployed affected services reaccepted; old recovery path retained until sign-off.

#### WP-027 — Encrypted off-site recovery

**Dependencies:** WP-006, G-17.  
**Traceability:** FR-013, NFR-006–007; R-011.

- [ ] Select independent encrypted target.
- [ ] Protect independent decryption material.
- [ ] Replicate irreplaceable recovery data.
- [ ] Test retrieval and restore from off-site.
- [ ] Review R-011.

**Completion evidence:** 3-2-1 protection demonstrated for selected critical data.

#### WP-028 — Baseline operational health and change controls

**Dependencies:** WP-004, WP-006.  
**Traceability:** FR-023–024, NFR-006, NFR-010–012; R-009, R-013, R-017.

- [ ] Establish basic host and storage checks.
- [ ] Monitor backup outcomes and service health.
- [ ] Establish change/rollback records and supported update checks.
- [ ] Record manual alerting limitations.
- [ ] Define per-service recovery targets before reliance.

**Completion evidence:** Basic checks and backup failure awareness working; not full monitoring acceptance.

#### WP-029 — Dedicated administrative VM

**Dependencies:** WP-013, G-09, G-08.  
**Traceability:** NFR-002, NFR-004; R-004, R-016.

- [ ] Qualify trusted host/access and Windows licensing.
- [ ] Deploy hardened on-demand PAW-style VM.
- [ ] Restrict administrative usage and access.
- [ ] Verify local recovery and privilege separation.

**Completion evidence:** Administrative separation verified; shared host trust limitation documented.

#### WP-030 — Dedicated physical backup server

**Dependencies:** WP-006, G-18.  
**Traceability:** FR-013, NFR-007; R-009–010.

- [ ] Qualify independent host and storage.
- [ ] Deploy PBS and restricted credentials.
- [ ] Configure retention and verification.
- [ ] Migrate backup jobs and test restore.

**Completion evidence:** Independent PBS recovery proven; local disaster exposure remains.

#### WP-031 — Internal applications and directory integration

**Dependencies:** WP-013, WP-006, WP-009, WP-028, G-09.  
**Traceability:** FR-014, NFR-002; R-004.

- [ ] Select useful internal application.
- [ ] Deploy private VM and protect persistent data.
- [ ] Configure scoped LDAP over TLS or supported identity integration.
- [ ] Test group-role mappings and independent admin recovery.

**Completion evidence:** Internal application and scoped authentication work; public media remains independent.

#### WP-032 — Intune and advanced Entra controls

**Dependencies:** WP-018, G-19.  
**Traceability:** FR-027, FR-031; R-005, R-018.

- [ ] Validate subscription and pilot scope.
- [ ] Test device enrollment/compliance or advanced policies.
- [ ] Preserve cloud-only recovery and review policy impact.
- [ ] Adopt only approved settings.

**Completion evidence:** Licensed pilot verified without business lockout.

#### WP-033 — Kubernetes laboratory

**Dependencies:** WP-022, WP-023, G-09.  
**Traceability:** FR-020; R-013.

- [ ] Learn container orchestration in isolated SANDBOX.
- [ ] Provision test cluster.
- [ ] Deploy disposable app.
- [ ] Test recovery and teardown.

**Completion evidence:** Reproducible isolated cluster and documented lessons.

#### WP-034 — Self-service provisioning

**Dependencies:** WP-024, WP-033, G-09.  
**Traceability:** FR-021; R-006–007.

- [ ] Define safe service catalog.
- [ ] Build a scoped provisioning interface.
- [ ] Validate permissions, quotas, approvals and teardown.
- [ ] Document service ownership.

**Completion evidence:** Approved request provisions isolated resource with controlled permissions.

#### WP-035 — Physical firewall and power resilience

**Dependencies:** WP-011, G-20.  
**Traceability:** NFR-008, NFR-014; R-001, R-012.

- [ ] Evaluate measured outage and power needs.
- [ ] Qualify appliance or UPS independently.
- [ ] Design migration and test fallback.
- [ ] Reaccept affected network services.

**Completion evidence:** Selected improvement verified; no untested availability claim.

#### WP-036 — Isolated identity application experiments

**Dependencies:** WP-021, WP-009, G-09.  
**Traceability:** FR-003, FR-029; R-003–005.

- [ ] Create no-uplink or tightly isolated test network.
- [ ] Deploy temporary directory with test credentials.
- [ ] Experiment with Jellyfin LDAP and role mapping.
- [ ] Remove lab after learning.

**Completion evidence:** Test identity integration without operational AD or tenant connectivity.

#### WP-037 — Alternative hypervisor laboratory

**Dependencies:** WP-002, G-21.  
**Traceability:** NFR-014; R-013, R-018.

- [ ] Verify VMware or other hypervisor entitlements and spare capacity.
- [ ] Deploy isolated lab.
- [ ] Practise guest lifecycle and networking.
- [ ] Document comparison and teardown.

**Completion evidence:** Supported isolated experiment; no change to primary Proxmox architecture.

## 5. Hardware, capacity and licensing gates

A gate may be implemented as a small GitHub issue, or as a scoped prerequisite issue attached to a particular work package. Gate closure records an inspected, compatible item or other affirmative evidence, not simply a purchase receipt. Reuse qualified equipment. Purchase only for an actual dependency, measured limitation or justified learning objective. Cost and hardware details may be recorded privately; public dashboard uses sanitized blocker descriptions.

| Gate | Condition | Evidence / scope |
| --- | --- | --- |
| G-00 | Ready-to-build review | Approve Documents 01–07, initial scope, risk decisions and test plan; does not require future hardware. |
| G-01 | Select qualified primary host (OR) | Existing PC qualified OR replacement server qualified; select exactly one active host. Optional server acquisition is not a blocker. |
| G-02 | Selected system/VM storage qualified | Record the selected HDD or SSD, health, root and thin-pool data/metadata headroom, and a successful guest boot. For the reused Acer HDD, verify the extended SMART result before operational reuse. Admit each workload against measured performance and require independent recovery before protected use. |
| G-03 | Independent backup medium | Separate healthy appropriately sized recovery storage, access and credentials available. |
| G-04 | Managed switch | Existing or acquired switch supports required VLANs, ports and safe management. |
| G-05 | WAN/LAN interfaces | Two supported wired NICs qualified and mapped; staging uplink isolated. |
| G-06 | Wireless equipment | VLAN-capable AP and supported power qualified; only wireless/cutover path blocked if missing. |
| G-07 | ISP/fallback qualification | Confirm handoff, router routing mode, DHCP/Wi-Fi and rollback feasibility; no assumption about bridge mode. |
| G-08 | Windows licensing | Verify supported Windows versions and relevant server/client entitlements/CALs per workload; Windows-only gates do not block Linux. |
| G-09 | Capacity admission (per workload) | Measure concurrent RAM/CPU/storage, supported minima and service headroom; stop discretionary lab workloads or expand if required. Never treat a one-time global check as permanent. |
| G-10 | Remote ingress feasibility (per service) | Verify ISP terms, reachable addressing or approved alternative, IPv6 policy, upload bandwidth and approved service path; public media and VPN evaluated separately. |
| G-11 | Hybrid compatibility | Validate tenant features, agent OS, sync scope, device identity compatibility and cloud-only recovery before sync. |
| G-12 | Observability compatibility | Select supported exporters, collectors, notification and independent heartbeat service. |
| G-13 | IaC compatibility | Verify provider/backend, scoped API access, lock/version/restore support and approved dependency sources. |
| G-14 | Privileged deployment readiness | Verify authorized local execution or isolated trusted workflow, scoped credentials and enforceable approval; no privileged runner registered to public repo; private repo only if required by execution design. |
| G-15 | Extra host available | Qualified hardware and justified extra capacity; quorum design required if clustered. |
| G-16 | Replacement host available after deployment | Qualified replacement and approved migration window; if selected from start, migration is not applicable. |
| G-17 | Off-site target | Independent encrypted target and accessible recovery key; required later, initial site-loss risk accepted. |
| G-18 | Independent PBS hardware | Suitable separate physical host and storage; not required to start. |
| G-19 | Optional identity licences | Justified eligible subscription and scoped test plan. |
| G-20 | Resilience equipment | Measured availability/power need and suitable equipment; split appliance and UPS tasks as applicable. |
| G-21 | Alternative hypervisor lab entitlement | Supported license and isolated spare compute. |

### 5.1 Host selection and conditional implementation

```mermaid
flowchart TD
    start["Inventory available equipment"] --> choice{"Replacement server available and qualified?"}
    choice -->|Yes| new["Select replacement server"]
    choice -->|No| old["Select existing PC if qualified"]
    new --> preserve["Preserve data and transfer eligible HDDs safely"]
    old --> prepare["Prepare selected host"]
    preserve --> prepare
    prepare --> run["Deploy qualified Proxmox baseline"]
    run --> later{"Replacement acquired later?"}
    later -->|No| normal["Continue available work"]
    later -->|Yes| migrate["WP-026 Controlled migration"] --> normal
    classDef gate fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef operational fill:#dcfce7,stroke:#16a34a,color:#14532d
    class choice,later gate
    class run,normal operational
```

The 16 GiB PC remains a viable *conditional* start, not a promise of simultaneous full inventory. The LLD's 4 GiB firewall + 4 GiB AD + 4 GiB media + 2 GiB host allowance totals 14 GiB nominal, before any extra workload. Approximately 15.5 GiB was reported usable. Qualify actual overhead and workload headroom; defer extra VMs, use another qualified node, or upgrade based on measurements. Do not undersize below supported minima. A possible larger server is unconfirmed; inspect RAM, CPU, controller/disk compatibility, drive count and power before selection. Do not assume all HDDs can safely be wiped or transplanted. Preserve any important existing data before modifying partitions or moving disks.

The owner selected the Acer HDD on December 7, 2026. Proceed with WP-004 on the existing installation after WP-003. G-02 controls persistent storage in WP-005; G-03 controls independent recovery. Observe I/O contention and capacity as workloads are added. Defer or move a workload if the measured result is inadequate.

## 6. Primary server migration and rollback

**Relocation (NFR-013).** A change of site or ISP can invalidate the handoff, addressing, inbound access and household fallback even if the same host moves. Requalify affected paths before reliance. Use WP-026 only for host replacement. Before moving, verify independent recovery access and a fallback plan. At the destination, update inventory and IPAM, repeat affected gates and use Document 07 §6 to record reacceptance.

**Acer-to-server execution plan.** Use [the migration runbook](../operations/runbooks/acer-to-server.md) when the replacement arrives. Continue building on the Acer in the meantime. Rehearse with an isolated disposable guest before transferring a service. Use VM 501 only if still available and exclude the library disk.

WP-026 is conditional: if a qualified replacement is selected from the start, it is deferred/not applicable, not counted as unfinished baseline work. If acquired later, migration is a planned change, not an untested disk swap. It applies only to services actually deployed at migration time.

```mermaid
flowchart TD
    qualify["Qualify destination"] --> inventory["Inventory dependencies and disk identities"] --> backup["Verify independent recovery"] --> decision{"Recovery and destination ready?"}
    decision -->|No| stop["Defer migration; continue source operations"]
    decision -->|Yes| window["Maintenance window and household fallback"] --> shut["Gracefully stop affected services"] --> move["Transfer eligible disks or restore guests"] --> check{"Reaccept affected services?"}
    check -->|No| rollback["Recover source or restore known-good backup"]
    check -->|Yes| retire["Approve retirement or reuse of source"]
    classDef warning fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef failure fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    class decision,check warning
    class stop,rollback failure
```

Preserve reviewed host/network/storage inventory and restricted recovery fields, supported AD recovery material, VM configs and service dependencies. Confirm CPU/firmware/driver support, disk controller mode and filesystem/storage import procedures; do not assume a physical drive move preserves interface names or bootability. Test destination management before connecting household traffic; maintain independent ISP routing contingency. Shut down dependents before foundation services; avoid running duplicated active DCs or conflicting DHCP gateways. Restore foundation, AD/DNS, dependent applications and monitoring in dependency order; repeat applicable acceptance tests, including backup and cloud independence. Keep source and independent backups usable until acceptance. If rollback requires moving the drives back, document that limitation and a separately verified restore alternative. Reconcile inventory, Git desired state and actual configuration; do not claim zero downtime.

## 7. Security, change control and acceptance checkpoints

Document 05 §6.5 is authoritative for capability gates and residual-risk acceptance. The table below operationalizes it. Prior to each operational activation, verify mandatory controls, review risk and record evidence; medium risks require justification, high risks explicit review/treatment or justified acceptance, critical risks must be resolved before affected activation. Future controls do not count as present protection. The household fallback 15-minute target is provisional and applies only to basic internet with working ISP/router; it does not restore OPNsense or local services.

| Capability | Required activation checks | If not satisfied |
| --- | --- | --- |
| Virtualization / storage | Supported release, independent local admin and console, restricted management, measured capacity; backup before protected reliance | Keep staged, fix compatibility or capacity |
| Household gateway | WAN isolation, approved zone flows, tested nontechnical fallback, known-good config and emergency management | Retain ISP router as household gateway |
| AD / endpoints | Supported licenses, least privilege, scoped GPO, audit, supported restore, independent cloud admin | Keep test identities isolated; do not rely on AD |
| Hybrid sync | Cloud-only recovery, PHS, scoped pilot, verified matching/deletion behaviour and sync monitoring | Keep business identity cloud-managed |
| Local / public media | Restricted MEDIA, local accounts and config backup; before publishing, DMZ TLS, denied private paths, supported patches and egress review | Keep local-only; disable ingress |
| Remote administration | Scoped encrypted access, unique device keys, revoke test, MFA at supported services, independent local recovery | Local-only management |
| IaC / CI/CD | Isolated roots/state, protected secrets, review/approval and runner trust, dependency review | SANDBOX only, or no privileged automation |
| Monitoring / recovery | Basic checks initially, representative restore, backup failure awareness; full functional checks and independent heartbeat before claiming observability | Limit scope and document actual gap |
| Public documentation and tracker | Review Git history and changes, scan for secrets, sanitize issues/logs/labels and generated output | Keep unpublished until reviewed |

**Rollback policy:** For every change record pre-change state, blast radius, known-good configuration or independent backup, trigger for rollback, and post-rollback checks. For network changes preserve console and ISP fallback; for AD use supported recovery rather than arbitrary snapshots; for containers preserve config and reviewed image versions; for IaC review plans and restore state only as part of controlled reconciliation, not as a substitute for restoring actual resources. For sync, stop or scope the affected sync process and use supported identity recovery; do not assume reversing source attributes restores all cloud effects. For repository automation disable the workflow and manually track issues while correcting it. Document 07 will define test IDs and pass/fail evidence. A failed test blocks dependent activation, not unrelated work.

```mermaid
flowchart LR
    ready["Ready task"] --> implement["Implement"] --> verify{"Verify and review risk"}
    verify -->|Pass| evidence["Record evidence"] --> close["Close issue"] --> unlock["Unlock dependents"]
    verify -->|Fail| fix["Fix or roll back"] --> implement
    classDef completed fill:#dcfce7,stroke:#16a34a,color:#14532d
    class evidence,close,unlock completed
```

## 8. GitHub tracker — WP-001 design

### 8.1 Bootstrap and ownership

The tracker is the first practical engineering deliverable after ready-to-build approval. Begin with this Markdown and manual status tracking, then create the tracker, seed the issues, validate its behaviour and close WP-001 in the tracker itself. No physical infrastructure is needed. The public `deblois-infra` repository is authoritative for sanitized work-package issues and their status; the implementation plan is the strategy baseline. Reviewed inventory resides in `inventory/`; sensitive implementation details remain outside the public tracker. GitHub Projects is an optional visual board, not another authoritative state database.

| Level | Representation | Purpose |
| --- | --- | --- |
| Milestone | GitHub milestone | Capability achievement |
| Work package | Parent issue with stable WP ID | Deliverable and dependency boundary |
| Task / gate | Sub-issue or linked issue | Independently actionable task or prerequisite |

Use native GitHub issue dependencies for unconditional AND prerequisites when available. Native blocked-by relations alone do not express OR semantics: the Python evaluator must explicitly model alternative groups and scoped gates; do not add both candidates as mandatory native blockers. Store machine-readable IDs, `requires_all`, `requires_any` (groups), gate instances and scope in a reviewed manifest or structured issue metadata. Prefer a versioned manifest for complex edges, with native links synchronized or checked for consistency; GitHub issue states are authoritative for completion. Exact API schema and permissions will be verified during WP-001 against current GitHub documentation and account capabilities. Keep a stable mapping between WP/gate IDs and issue numbers; seed idempotently and never duplicate issues on rerun.

Example schema (illustrative, not executable configuration):

```yaml
id: G-01
requires_all: [WP-002]
requires_any:
  - [HOST-PC-QUALIFIED, HOST-SERVER-QUALIFIED]
completion: manual_selection_and_evidence
scope: baseline
```

A qualified alternative satisfies the OR condition, but an explicit selected-host record is required before preparing a host. Missing or deferred alternative branches are not mandatory blockers. Reject missing references, cycles (including potential OR edges), duplicate IDs and inconsistent completion evidence. For gates G-08, G-09 and G-10 especially, record per-workload applicability and freshness; other gates may also be scoped. Gates have owner and reason; close only on evidence. Reopen or invalidate when conditions change. The dependency engine uses current valid completion, not merely closed issue count: a closed task with an invalid prerequisite becomes **needs review** and must not unlock further tasks until revalidated. It never rolls back actual infrastructure.

### 8.2 State model

| State | Color | Meaning |
| --- | --- | --- |
| Complete | Green | Closed as completed with evidence and prerequisites valid |
| Ready | Yellow | Selected scope; all dependency groups and applicable gates satisfied |
| In progress | Blue | Owner actively working on a ready task |
| Blocked | Red | Missing prerequisite, hardware, licensing, capacity or validation |
| Deferred / not applicable | Grey | Optional unselected branch or inapplicable alternative; not a completed prerequisite |
| Needs review | Orange | Previously completed or active item has invalidated prerequisite or inconsistent evidence |

Use text labels as well as color. Explicitly distinguish closed-not-planned from completed. A human selects in-progress/deferred or approves completion; automation derives readiness and blocker reasons. No fabricated progress; use live issue data. Show the count of complete baseline packages separately from required later maturity and selected enhancements. Optional/unselected tasks are listed outside denominator. New scope changes are recorded explicitly; reopening a prerequisite can legitimately reduce verified completion. No time tracking.

```mermaid
flowchart TD
    event["Issue closed, reopened or updated"] --> engine["Hosted Python evaluator"]
    manifest["Reviewed dependency schema"] --> engine
    engine --> valid{"Graph and evidence valid?"}
    valid -->|No| error["Fail safely; report inconsistency"]
    valid -->|Yes| eval["Evaluate AND / OR and gate state"] --> label["Update derived issue labels"]
    eval --> graph["Generate Mermaid + progress counts"]
    label --> dashboard["Root README: generated dashboard"]
    graph --> dashboard
    classDef compute fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef failure fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    class engine,eval compute
    class error failure
```

### 8.3 Workflow and repository layout

Add files incrementally during WP-001 (not supplied or deployed by this document):

```text
README.md                                  # Manual overview + generated tracker section
executable-infrastructure/implementation-tracker/
  README.md                                # Usage and manual fallback
  dependencies.yml                         # Reviewed IDs, edge semantics and scope
  update_implementation.py                 # Pure evaluator + GitHub adapter
  tests/                                   # Graph, event and README update fixtures
.github/workflows/
  implementation-tracker.yml               # Hosted repository-metadata workflow
```

The root README is the sole generated dashboard destination. Reserve exactly one ordered pair of standalone HTML comment markers:

```markdown
<!-- BEGIN IMPLEMENTATION TRACKER -->
Tracker not yet implemented (WP-001 pending).
<!-- END IMPLEMENTATION TRACKER -->
```

Only replace the contents between these markers; preserve the markers and all text outside them byte-for-byte, including manually maintained navigation and introductions. Reject missing, repeated, reversed or malformed markers without modifying the README; report the failure in the workflow. Generate sanitized output using reviewed identifiers and bounded status fields, not arbitrary issue Markdown. Show baseline, required-later and selected optional progress separately, clear ready/blocked reasons and last successful dashboard publication (UTC). Keep a concise homepage overview; provide links to issue details rather than duplicating the implementation plan. Full graph detail may be rendered in the marked section as appropriate. The README is presentation, not authoritative state. Do not overwrite newer human edits: detect a concurrent change and retry from the current approved revision or fail safely; do not force-push. Repeated refreshes of unchanged inputs must not create unnecessary commits (refresh timestamp changes only on a changed publication or explicitly requested regeneration). No tracker code or workflow is supplied by this design revision.

Use a GitHub-hosted runner, trusted default-branch script/configuration, pinned reviewed dependencies and narrowly scoped repository permissions. No infrastructure secrets, API tokens for Proxmox, restricted inventory fields or privileged runner connectivity. Read issue state, write only derived labels and the generated README section where approved. Separate read-only validation from write operations when practical. Use concurrency control and idempotent writes; avoid loops caused by generated labels or commits. Handle event-driven updates (close/reopen, relevant edits), manual refresh and initial seeding; ensure dependency changes trigger regeneration or manual refresh. Do not execute commands or render unsanitized content from public issue text. Use approved repository write path/branch protection (e.g. generated PR if direct write disallowed); test under actual account features. A failed refresh must not silently claim current data; display last successful refresh and error visibility. Preserve manual operation if API/workflow unavailable. This planning-only workflow does not constitute privileged infrastructure CI/CD.

### 8.4 Tracker acceptance scenarios

| Scenario | Expected result |
| --- | --- |
| Close prerequisite as completed | Its eligible dependents turn yellow; unrelated branches unchanged |
| One alternative host qualified | Host-selection gate can be approved without acquiring other host |
| Hardware gate missing | Only dependent branch blocked with explicit reason |
| Per-workload capacity gate passes | Only that workload unlocks |
| Reopen prerequisite | Dependents needing review flagged; no infrastructure action |
| Closed as not planned | Not counted as successful completion |
| Invalid graph or API failure | No false readiness; error surfaced, last valid dashboard identifiable |
| Repeated refresh | No duplicate issues, no uncontrolled write loops or unnecessary README commits |
| Valid README markers and manually maintained content | Only marked dashboard body changes; markers and outside text remain byte-identical |
| Missing, repeated, reversed or malformed markers | Fail safely; README unchanged and error surfaced |
| Concurrent manual README edit | Preserve newer edits; retry from current revision or fail safely, never force-push |
| Public contribution or unsafe text | No execution of contributor code or disclosure of private data |

These are required tracker acceptance scenarios; Document 07 will assign test references and evidence format. Work-package IDs in this plan are not GitHub issue numbers.

### 8.5 Repository and as-built documentation during delivery

Use the Document 04 Section 13 public monorepo layout. Formal Documents 01–07 live in `engineering/`. Keep the tracker manifest, Python code, tests and user guidance together in `executable-infrastructure/implementation-tracker/`; its generated dashboard is part of the root README. `.github/` stays at root. Templates are colocated with corresponding records. No separate planning, decision or engineering-history directory; Git and issues record history and design rationale lives in the relevant engineering documents.

Public by default, restricted by necessity. Reviewed actual RFC 1918 infrastructure addresses, VLANs, role hostnames, infrastructure hardware/VM/service inventory, port-role mappings, non-sensitive desired configuration and sanitized evidence may be published. Exclude credentials, recovery codes, private keys, state/plan files, raw backups, personal identifiers (including client MACs and serial numbers), sensitive account/tenant identifiers, live WAN endpoints and sensitive ingress details, unredacted logs and exploit-enabling unresolved weaknesses. Review combinations of otherwise innocuous data; never rely on address secrecy as an access control. Store restricted material outside the public repository in appropriate protected storage; create a private repository only for a demonstrated need for restricted version-controlled material.

On each work package, update relevant living inventory (`inventory/ipam.md`, `hardware.md`, `virtual-machines.md`, `switch-ports.md`, `services.md`) and `systems/` records for changed infrastructure, linking rather than copying code and inventory. Write or revise a runbook when a repeatable operation/recovery needs it. Record actual acceptance results in `operations/verification/` or a linked issue for small tasks; significant incidents go in `operations/incidents/`. Record material design deviations and rationale in the relevant engineering documents and existing LLD change register; link the issue and commit. Use `.github/ISSUE_TEMPLATE/work-package.md` for completion evidence. WP-001 needs the tracker README, dependency manifest, code/tests, root README dashboard, issue template, verification record and fallback instructions; no IPAM entry unless resources are actually allocated. Review public content, commit and close only after applicable Document 07 tests pass. No separate documentation work package or changed gate sequence is required.

## 9. Future enhancement policy

Required later work remains required even if absent from the initial baseline. Optional enhancements become selected when justified. Off-site protection (WP-027) is required later; temporary acceptance of site-level loss is not permanent waiver. Other security and learning opportunities are intentionally conditional.

| Enhancement | Trigger | Delivery package |
| --- | --- | --- |
| Expanded compute / cluster | Measured contention, qualified node, quorum plan if clustered | WP-025 |
| Replacement primary | Qualified server acquired after initial deployment | WP-026 |
| Encrypted off-site recovery | Suitable independent target and keys | WP-027 |
| PAW-style administrative VM | Capacity, licensing and trusted host/access | WP-029 |
| Physical PBS | Qualified spare host and separate storage | WP-030 |
| Private internal apps / Grafana LDAP or similar | Useful service, scoped directory access and capacity | WP-031 |
| Intune / advanced Entra policies | Justified licensing | WP-032 |
| Kubernetes and self-service | Automation maturity and safe isolated capacity | WP-033–034 |
| Physical firewall / UPS | Measured availability or power concern | WP-035 |
| Isolated LDAP learning | Disposable test resources and isolation | WP-036 |
| Alternative hypervisor lab | Valid entitlement and spare compute | WP-037 |
| Enhanced dependency scanning / secret platform | Operational scale and justified need | Extend WP-024 through new issues |

The graph may evolve through reviewed changes. Do not change requirements or technical design silently just to make a task ready. Reassess recovery objectives, residual risks and scope when moving workloads or changing dependencies.

## 10. Traceability and lifecycle handoff

Each work package above references requirement and risk IDs. FR-011 remains retired. NFRs apply across work packages as relevant; no package closure by itself constitutes full requirement satisfaction. Document 07 will define verification mapping, method, preconditions, expected result, evidence and acceptance decision. In particular, FR-010 is fully accepted only after local and authenticated remote playback and isolation are demonstrated; FR-013 includes later off-site protection; FR-022 includes logs and independent external detection; FR-028 includes both supported user synchronization and hybrid device identity. FR-032 remains optional. New test IDs are reserved for Document 07, not assumed passed.

| Ready-to-build review input | Required status |
| --- | --- |
| Charter, requirements, HLD, LLD and risk assessment | Approved versions and reconciled scope |
| Implementation plan | Approved baseline, gates and dependency logic |
| Verification & Acceptance Plan | Test definitions and acceptance responsibilities approved |
| Open qualification items | Recorded as capability-specific gates, not assumed resolved |
| Risk acceptance | Owner explicitly approves temporary limitations and activation conditions |

**Progress.** Use the [tracker](../README.md#implementation-progress) and linked issues for current status and evidence.

---

**Revision history**

| Version | Date | Change |
| --- | --- | --- |
| 1.4 | January 1, 2027 | Align management migration, guest restore and both media phases with the LLD. |
| 1.3 | January 1, 2027 | Link original authorization and distinguish relocation from replacement. |
| 1.2 | December 2, 2026 | CR-024: integrate the root README dashboard, colocate tracker files, reconcile engineering paths and define safe README update tests. |
| 1.1 | December 2, 2026 | CR-023: align documentation completion, inventory and tracker paths; preserve work packages and gates. |
| 1.0 | December 2, 2026 | Establish dependency-driven delivery, progressive automation, conditional hardware and migration paths, capability gates and tracker bootstrap. |

### December 8, 2026 — approved WP-004 staging clarification

The owner approved temporary management restriction through a persistent host firewall allowlist on the existing LAN. Verify authorized access, denial from a separate source, local-console recovery and persistence after reboot. Physical switch preparation and dedicated segmentation remain assigned to WP-007–009. This clarification resolves the early staging dependency without claiming that the shared LAN is a dedicated management VLAN.
