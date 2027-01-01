# Deblois Tech — Verification & Acceptance Plan

**Document:** 07 — Delivery Planning  
**Version:** 1.2  
**Date:** January 1, 2027  
**Status:** Verification plan. Test results belong in [verification records](../operations/verification/) and linked issues.  
**Parents:** [Charter](01-definition-charter.md) · [Requirements](02-definition-requirements.md) · [HLD](03-design-high-level.md) · [LLD](04-design-low-level.md) · [Security & Risk](05-design-security-risk.md) · [Implementation Plan](06-delivery-implementation-plan.md)

## 1. Purpose

Define the minimum evidence required to demonstrate that each delivered capability meets the approved requirements, design and risk controls. This is a practical test catalogue, not another design, build manual, live issue tracker or completed test report. Document 06 is the delivery authority; Document 04 specifies the intended implementation. Use actual supported tools and versions during execution. Test commands, detailed fixtures, screenshots and raw evidence are developed during the corresponding work package; never record illustrative results as actual results.

## 2. Execution and acceptance

```mermaid
flowchart LR
    plan["WP and prerequisites: 06"] --> build["Build using 04 and 05"] --> verify["Execute applicable 07 tests"] --> result{"Pass and risk acceptable?"}
    result -->|No| fix["Fix, restrict or roll back"] --> build
    result -->|Yes| record["Record results and as-built"] --> close["Commit and close issue"] --> next["Tracker unlocks eligible work"]
```

- Before implementation, approve Documents 01–07 and record G-00. Before each test, verify prerequisites and safe staging, identify environment/version/commit, expected outcomes, allowed impact and rollback. Test destructive failures only on disposable or isolated targets; use approved local maintenance windows and verified recovery for operational tests. Do not run public exposure tests until pre-exposure controls pass; external tests are limited to owned systems.
- Methods: **I** inspection of configuration/evidence; **T** repeatable functional or negative test; **D** demonstration/exercise. A test ID can contain several mandatory assertions. Execute and record each separately (e.g. VT-009/a, /b). A package passes only when all applicable assertions pass; use more granular cases if useful without replacing stable parent IDs.
- Results: `NOT RUN`, `PASS`, `FAIL`, `BLOCKED`, `N/A` (only genuinely inapplicable branches with rationale). `N/A` is not a pass. A failed mandatory assertion blocks completion and dependent activation; a design change needs approved revision and retest, not a waived failure. Record defect/issue, fix or rollback, and retest. An optional deferred package is not a failure of initial baseline.
- Record actual test date, tester (owner), tested configuration/commit, method, expected versus actual result, pass/fail, evidence reference, defects, retest and acceptance decision. Owner self-review is appropriate; do not claim independent audit. Public evidence is reviewed; retain restricted logs, secrets, keys, state, WAN details and raw backups outside public Git. No secret values in test fixtures. Use approved internal IPAM where non-sensitive.
- Update `inventory/` and `systems/` for actual changes; add/update runbooks for repeatable operations and recovery. Use `operations/verification/template-verification.md` to create `operations/verification/WP-NNN-short-name.md` for significant work packages; small cases may use linked issue evidence. Link code, inventory, runbook, evidence and commit rather than duplicate them. Significant incidents belong in `operations/incidents/`. Material changes are reconciled in `engineering/` and the existing LLD change register. No separate decision or planning directory.
- Before closing an issue, confirm WP tasks and valid prerequisites, applicable tests, documentation and publication review, recovery where relevant, and residual-risk decision per Document 05. Medium risk needs documented justification; high risk explicit review and mitigation or justified acceptance; critical risk resolved before affected activation. Projected residual scores are not actual results. Reopen or mark needs review when evidence becomes invalid; repeat affected tests after material change, recovery, migration or relevant dependency update.

## 3. Work-package test catalogue

One row per stable work-package ID; prerequisite definitions remain in Document 06 §§4–5. `B` = initial baseline, `L` = required later, `E` = optional/conditional. The following table specifies minimum assertions and evidence, not a command checklist. Additional service-specific tests may be required by the LLD and security gates. All results start NOT RUN.

| Test ID | WP / scope | Method | Procedure | Pass criteria | Evidence |
| --- | --- | --- | --- | --- | --- |
| VT-001 | WP-001 (B) — Bootstrap implementation tracker | T | Exercise the tracker scenarios in §4 on fixtures and the actual hosted workflow. | All applicable cases pass, generated README and issue labels match live state, and tracker has no infrastructure access. | Test output, workflow links, issue transitions, README diff and fallback instructions. |
| VT-002 | WP-002 (B) — Hardware inventory and qualification | I,D | Inspect available host(s), disks, NICs, switches and entitlements; run non-destructive health and virtualization checks. | At least one eligible host candidate; actual limitations and missing equipment recorded; public inventory reviewed. | Hardware inventory, health summaries and host selection evidence. |
| VT-003 | WP-003 (B) — Primary host preparation | I,D | Inspect selected host, backup of existing important data, boot media, storage/controller and NIC mapping; test local console. | Selected host matches G-01; recoverable data preserved; supported boot path and console available; no unauthorized data loss. | Host preparation record, inventory and backup/recovery reference. |
| VT-004 | WP-004 (B) — Proxmox foundation | I,T,D | Inspect supported Proxmox version and patches; test authorized local management and unauthorized access from staging; boot a disposable Linux VM and check resource readings. | Local console and permitted management work; unauthorized network sources are denied management access; guest boots and operates; capacity baseline recorded. For WP-004, a persistent host firewall allowlist on the existing LAN is acceptable when permitted and denied access tests pass and independent local-console recovery is verified. Dedicated management VLAN delivery remains with WP-007–009. Windows guest proof is additionally required at WP-013/014 or WP-021 as applicable for FR-001. | Version, test guest output, access checks and resource readings. |
| VT-005 | WP-005 (B) — Persistent storage | I,T | Inspect disk health, ext4/LVM-thin roles, data and metadata thresholds; write a test file to a disposable guest volume, reboot and read it. | Qualified system disk and logically separate bulk volume match the selected single-disk or tiered layout; test data persists; pool monitoring works; no unsafe oversubscription. | Storage layout, SMART summary, persistence and capacity readings. |
| VT-006 | WP-006 (B) — Independent backup and recovery | I,T,D | Back up host configuration and representative guest to independent media; retrieve recovery material without AD/primary host; verify the archive includes the test volume and excludes any attached replaceable library, restore to an isolated target and compare included data and service health; exercise failed-backup notification. | Independent target and credentials work; restored guest/data usable; failure is noticed; actual recovery point and elapsed time compared with §6 targets; backup schedule/retention documented. | Backup job and restore evidence, measured RPO/RTO, recovery runbook. |
| VT-007 | WP-007 (B) — Physical network preparation | I,T | Inspect switch support and port mapping; stage allowed trunk/access VLANs and management restriction; test permitted tagged/untagged connectivity and deny unintended management. | Qualified hardware, correct port roles and restricted management; configuration preserved; cabling labeled. | Switch inventory, reviewed configuration summary and connectivity tests. |
| VT-008 | WP-008 (B) — OPNsense staging deployment | I,T | Stage OPNsense behind ISP router; inspect WAN and LAN attachments; test DHCP, DNS, egress and WAN-to-host management denial; export protected config. | Isolated staging works; WAN bridge has no host management or unrelated guests; household unaffected; recoverable export exists. | Staging diagram, DHCP/DNS results, denied tests and protected export reference. |
| VT-009 | WP-009 (B) — VLAN and segmentation policy | T,I | After reboot verify tagged management, independent emergency access and denial of the former staging path. Exercise permitted and prohibited flows per LLD §5 from each deployed zone; check DHCP/DNS, native/trunk behavior, rogue DHCP containment and IPv6 decision. | All approved flows work and all prohibited flows fail with corroborating policy/log evidence; default deny and pilot exceptions scoped; IPv6 equivalent controls or unintended forwarding prevented. | Zone test matrix with source/destination/protocol, expected/actual outcome and redacted logs. |
| VT-010 | WP-010 (B) — Wireless infrastructure | T,I | Connect test client to each SSID; inspect assigned VLAN/subnet and DNS; test guest peer isolation, management denial and coverage at intended locations. | SSID mappings match design, DHCP works, isolation enforced, usable coverage, supported power. | Wireless test results, AP inventory and coverage observations. |
| VT-011 | WP-011 (B) — Residential network cutover | T,D | During approved cutover verify household wired/wireless DHCP, DNS and internet; rerun protected-zone denial tests; verify local management, known-good config and available rollback. | Household functions; no unexpected route into protected zones; WP-012 already accepted; rollback available; otherwise revert. | Cutover checklist, connectivity matrix and change/rollback record. |
| VT-012 | WP-012 (B) — Emergency household recovery | D,T | In controlled window simulate unavailable gateway/host; have nontechnical participant follow offline guide to reconnect original ISP router; test internet and check protected networks remain isolated; measure time. | Basic internet restored without privileged credentials or Proxmox, no protected VLAN bridged; compare with conditional 15-minute target; record deviations and review before reliance. | Timed exercise, guide reference and fallback/return-to-normal results. |
| VT-013 | WP-013 (B) — Operational Active Directory | I,T,D | Inspect licensed supported DC, AD DS/DNS/time, OUs/groups, separate privileges and audit; test DNS SRV, scoped authentication and denial; perform supported AD restore in isolated recovery environment. | One operational domain, AD and DNS work, least privilege and audit demonstrated, supported recovery works; existing cloud authentication remains independent. | AD health and auth output, role checks, restore record and system documentation. |
| VT-014 | WP-014 (B) — Windows endpoints and pilot management | T,D | Join pilot Windows client; test user authentication, GPO application, scoped group access, supported LAPS and PowerShell admin on approved objects; test operational workstation after approval. | Expected policies and access applied, unauthorized actions denied, pilot scope preserved; operational workstation functional and rollback documented. | Client health, GPO summary, script output and support procedure. |
| VT-015 | WP-015 (B) — Local Jellyfin | T,I | Verify single disk owner, expected UUID after reboot and read-only container access. Simulate absent and wrong mounts safely. Test trusted local HTTPS with 1–2 intended streams, denied clients, and an isolated restore. | Approved Residential playback meets declared load. Unauthenticated playback fails. Guest, IoT, WAN and unauthorized clients have no direct access. No AD access. Wrong or absent volume prevents scans and OS fallback writes. Verify the archive excludes the library. Restore configuration and metadata against isolated test content. | Owner and mount record, certificate trust, playback metrics, denial matrix, backup manifest and restore evidence. |
| VT-016 | WP-016 (B) — Secure remote administration | T,D | From external authorized device test encrypted split tunnel, approved management access and split DNS as applicable; deny unapproved routes; revoke a test key and retry; test local recovery. | Only approved routes/services reachable; revoked key fails; management not directly public; independent local recovery and MFA at supported services verified. | External connectivity, revocation and recovery results. |
| VT-017 | WP-017 (L) — Public media access | T,I | Stage TLS and proxy controls. Prove local proxy playback, remove direct client access, verify denial and rehearse local-only rollback. Reapply the approved configuration; from external network test authorized playback, unauthorized access, direct backend and management denial; verify MEDIA/DMZ cannot reach AD or other prohibited paths; review patches/egress. | Only approved public HTTPS path available; authentication and playback at intended quality work; denied paths fail; backend not directly exposed; rollback available. | TLS/ingress results, negative-path matrix, bandwidth and playback observations. |
| VT-018 | WP-018 (L) — Hybrid Microsoft identity | I,T,D | Verify supported tenant/agent and cloud-only MFA recovery first; use scoped unlicensed pilot to test sync, matching, monitored deletion/scope changes and exclusions; test PHS cloud auth during local outage; verify hybrid Windows device identity; only then approve matching real account. | Existing tenant preserved, only approved accounts sync, pilot outcomes expected, cloud auth independent, supported hybrid device join proven; no unexpected objects/licenses. | Redacted sync results, pilot scope, cloud recovery and device status; approval record. |
| VT-019 | WP-019 (L) — Monitoring and independent alerting | T,D | Inspect resource limits/retention; test metrics, dashboards, functional probes, backup status, alert routing; simulate service failure and stop heartbeat in controlled exercise. | Expected signals available, alerts reach independent destination even when local stack unavailable; recovery clears alerts; limitations recorded. | Sample metrics, alert receipts and heartbeat test timings. |
| VT-020 | WP-020 (L) — Centralized logging | T,I | Generate non-sensitive events from supported sources; query in Loki, test collector loss/recovery and unauthorized access; inspect retention and redaction. | Events searchable and attributable, failure visible, access restricted, secrets not logged and retention bounded. | Redacted query output, access checks and retention settings. |
| VT-021 | WP-021 (L) — Reusable VM templates | T,I | Clone minimal Linux template twice; test unique host/machine identity and keys, boot and guest agent; for licensed Windows branch generalize and test distinct identities; inspect absence of embedded credentials. | Clean repeatable clones, no embedded secrets/domain identity, supported images and version record; Windows branch gated by G-08 and not claimed if deferred. | Template versions, clone checks and sanitized test output. |
| VT-022 | WP-022 (L) — Infrastructure as Code in SANDBOX | T,I | Validate and plan a disposable SANDBOX resource, apply, replan, destroy; exercise backend locking and state version recovery on disposable state; attempt unauthorized CORE/FOUNDATION action with scoped identity. | Expected resource created and removed; unchanged plan stable; state protected/locked/recoverable; out-of-scope action denied; no operational changes. | Plan summary without raw state, test output, access and recovery evidence. |
| VT-023 | WP-023 (L) — Configuration automation in SANDBOX | T,D | Apply reviewed Ansible role to clean lab host, repeat unchanged run, compare intended config; execute scoped PowerShell AD task with pilot or isolated identities and denied out-of-scope action. | Repeatable configuration and idempotence for intended operations; authorized identity task works, unauthorized action denied, secrets protected. | Sanitized run summaries, diff and role/script tests. |
| VT-024 | WP-024 (L) — Controlled CI/CD and operational adoption | T,I,D | Run hosted validation on safe change and failing fixture; inspect pins and permissions; simulate untrusted PR and unapproved deploy, then approved scoped deployment and rollback; test dependency-update proposal and drift reconciliation. | Validation gates work; untrusted/unapproved jobs cannot access privileged context; approved execution only, state/credentials scoped, rollback and update review proven; operational adoption limited to approved resources. | CI links, approval and denial evidence, rollback result, dependency proposal. |
| VT-025 | WP-025 (E) — Additional host deployment | I,T | Qualify additional node, place test workloads; inspect wired networking and resource contention; if clustered test agreed quorum and safe management/recovery in controlled lab/window. | Extra host usable and isolated as designed; quorum tested if applicable; no unsupported HA claim; documented capacity and recovery. | Inventory, placement and quorum results or standalone justification. |
| VT-026 | WP-026 (E) — Primary server migration | I,T,D | Verify destination, independent restore, known-good source and fallback. Rehearse with an isolated guest and verify persistence on an included disk; migrate in approved window; rerun all affected service, network and recovery tests; assess actual downtime. | All affected services reaccepted before source retirement; rollback path usable; actual inventory and configuration reconciled. | Migration checklist, before/after evidence, downtime and reacceptance links. |
| VT-027 | WP-027 (L) — Encrypted off-site recovery | I,T | Inspect encrypted independent off-site copies and key access; retrieve a representative critical dataset from off-site and restore without relying on primary host/site. | Usable restored data; 3-2-1 target demonstrated for identified irreplaceable scope; R-011 reviewed; recovery objectives checked. | Redacted copy/restore proof, scope and measured recovery results. |
| VT-028 | WP-028 (B) — Baseline operational health and change controls | I,T,D | Exercise basic CPU/RAM/storage and service checks, backup failure awareness; review change/rollback example, supported updates and per-service recovery targets. | Baseline checks and manual alerting limitations recorded; backup failure noticed; change records and recovery targets present before reliance; not full FR-022 acceptance. | Health snapshots, failed-backup test and change/runbook reference. |
| VT-029 | WP-029 (E) — Dedicated administrative VM | I,T | Verify licensing and capacity; inspect hardened PAW-style VM; test restricted administrative access, denied routine/unapproved use and independent local recovery. | Separate administrative context works, access restricted, shared-host trust limitation explicit; no claim of physical PAW equivalence. | Configuration review and access test record. |
| VT-030 | WP-030 (E) — Dedicated physical backup server | I,T | Inspect separate PBS hardware/target, restricted access, retention and verification; restore representative guest or service data. | Independent PBS backup and usable restore demonstrated; retention/permissions verified; not proof of off-site protection. | Backup and restore evidence, inventory and retention review. |
| VT-031 | WP-031 (E) — Internal applications and directory integration | T,I | Deploy selected private application; test functionality, scoped directory integration over supported protected transport, role allow/deny and local emergency admin; restore persistent config. | Private service and scoped roles work; independent recovery works; no public media dependency on operational AD. | App test results, access/restore evidence and service record. |
| VT-032 | WP-032 (E) — Intune and advanced Entra controls | I,T | Inspect actual licenses and scoped pilot; test selected enrollment/compliance and/or advanced identity policy, excluded identities, independent cloud admin recovery. | Only licensed selected branch accepted; pilot works without business lockout; no untested policy applied to real users. | Redacted device/policy results and scope approval. |
| VT-033 | WP-033 (E) — Kubernetes laboratory | T,D | Provision isolated lab cluster; deploy disposable app, test service behavior/recovery and teardown; test network boundaries and capacity. | Reproducible isolated orchestration; app recovers as designed and teardown leaves CORE unaffected. | Cluster/app test output and lessons. |
| VT-034 | WP-034 (E) — Self-service provisioning | T,D | Request catalog resource with authorized and unauthorized identities; test quota and approval, deploy and teardown within approved scope. | Authorized approved request creates correct resource; unauthorized/excess requests denied; teardown works; no out-of-scope changes. | Request, approval, denial and lifecycle test record. |
| VT-035 | WP-035 (E) — Physical firewall and power resilience | I,T,D | For selected appliance/UPS, measure need and qualify hardware; stage migration or safely simulate power loss as appropriate; retest fallback and affected services. | Selected improvement meets agreed measured objective; network remains secure; recovery demonstrated; no implied untested redundancy. | Measurements, equipment record and reacceptance evidence. |
| VT-036 | WP-036 (E) — Isolated identity application experiments | T,I | Create isolated temporary identity lab; test LDAP integration and allowed/denied role mapping, confirm no operational directory/tenant connectivity; tear down. | Test identity integration works within lab; operational identity unaffected; teardown complete. | Isolation and role tests, teardown record. |
| VT-037 | WP-037 (E) — Alternative hypervisor laboratory | I,T | Verify entitlement and spare compute; build isolated alternate hypervisor lab, exercise guest/network lifecycle and teardown. | Supported isolated experiment with no change to primary Proxmox architecture. | License qualification summary, guest test and comparison. |

## 4. WP-001 tracker acceptance cases

These are mandatory subcases of VT-001, derived from Document 06 §8. Use unit tests for pure logic and malformed-input cases, a safe fixture repository or test issues for GitHub integration, and verify the actual intended workflow on the default branch. Code and fixtures live in `executable-infrastructure/implementation-tracker/`; use `README.md` for usage and fallback, `dependencies.yml` for dependency definitions, `update_implementation.py` and `tests/` for implementation. Root `README.md` has exactly one marked dashboard body; `.github/workflows/implementation-tracker.yml` is the hosted workflow. Record results in `operations/verification/WP-001-tracker.md`. No IPAM update unless real resources are allocated.

| Case | Scenario | Exercise | Expected outcome |
| --- | --- | --- | --- |
| VT-001-01 | AND dependency | Close one of two mandatory prerequisites, then the other; compare unrelated branch. | Blocked until both valid; then Ready; unrelated states unchanged. |
| VT-001-02 | OR alternative and selected host | Qualify one host alternative, defer other; then explicitly select qualified host. | Alternative satisfies OR; selection still required; no dependency on unselected host. |
| VT-001-03 | Hardware and scoped gates | Leave hardware gate open; pass G-09 for one workload only. | Only dependent branch blocked with reason; capacity pass unlocks only its scope. |
| VT-001-04 | Reopen and invalidation | Reopen completed prerequisite or invalidate gate; inspect downstream previously completed and ready items. | Needs review/Blocked as applicable; no downstream false unlock or infrastructure action; revalidation required. |
| VT-001-05 | Completion semantics | Close issue as not planned, close completed without valid evidence, and exercise deferred branch. | None treated as successful prerequisite; counts reflect valid completed scope only. |
| VT-001-06 | Graph and API failures | Use fixtures with cycle, duplicate ID, missing reference, inconsistent evidence; simulate API error. | Failure visible, no false readiness; last valid publication identifiable; no malformed dashboard write. |
| VT-001-07 | Seeding and refresh | Run seed and refresh twice, test close/reopen/edit and manual refresh on hosted workflow. | Stable issue mapping, no duplicates/loops or unnecessary commits; correct labels and generated output; scoped progress separate. |
| VT-001-08 | README preservation | With exactly one valid ordered marker pair and manual content before/after, generate updated dashboard; compare bytes. | Only interior changes; markers and all outside bytes unchanged; output renders correctly on GitHub. |
| VT-001-09 | Invalid README markers | Test missing, duplicate, reversed and malformed markers independently. | Fail safely, README unchanged, explicit workflow error for each fixture. |
| VT-001-10 | Concurrent edits | Simulate human README change between read and write. | Newer content retained; retry using current approved revision or fail safely; never force-push. |
| VT-001-11 | Public trust boundary | Test untrusted issue text and PR fixture; inspect runner registration, token permissions and generated output. | No execution of untrusted content, no private network access or disclosure; only allowed metadata/README writes. |
| VT-001-12 | Fallback and presentation | Disable/fail workflow, use manual issue status and then reconcile; inspect progress, blocked reasons and last successful publication. | Manual process usable; failure visible; live status reconciles without fabricated counts; scope denominators and freshness clear. |

The issue tracker is authoritative for completion and the reviewed manifest for complex dependency definitions. The README is only presentation. If publication fails, keep last valid output identifiable and use manual issue tracking; never fabricate progress. WP-001 is not complete until actual integration and fallback are demonstrated.

## 5. Prerequisite-gate verification

Document 06 §5 remains authoritative for gate definitions. For each gate below, record the actual inspection/demo evidence, owner decision, scope and date in its issue; invalidate when conditions change. A gate approval is a prerequisite decision, not acceptance of its dependent service. Per-workload/service gates must be instantiated separately.

| Gate | Condition | Required evidence for approval |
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

## 6. Recovery verification and operational admission

**After relocation (NFR-013).** Record the new site assumptions and changed dependencies. Repeat affected hardware and storage checks, network isolation, fallback before cutover (VT-012 then VT-011), and external access tests for enabled services (VT-016/017). Verify independent recovery and compare each affected service with its RPO and RTO. Record results, inventory changes and any failed criteria in the change record. Keep failed paths disabled or revert until retested. Apply VT-026 only when replacing the host.

For every protected service, inspect backup frequency/retention, perform supported isolated restore, verify data/config integrity and actual functional behavior, and time the recovery. Record the last recoverable data timestamp relative to failure/test reference time (actual recovery point), elapsed restoration time including minimum host rebuild for the gateway, assumed replacement resources, and dependencies. A successful representative restore does not establish every service's RTO/RPO; compare measured results for each affected service. Simulated elapsed time excludes unavailable resources only if explicitly identified; do not claim a real-world SLA. LLD §10.2 is authoritative; the table below is its test reference, not revised targets.

| Component | RPO | RTO | Applicable tests |
| --- | --- | --- | --- |
| Active Directory | 24 h | 1 week | VT-006, VT-013, VT-026 if selected |
| Proxmox configuration | 24 h | 1 week | VT-006, VT-026 if selected |
| OPNsense configuration | 24 h | 24 h | VT-008 export plus supported isolated config restore before reliance under VT-011; VT-012 is separate |
| Basic household internet | N/A | Conditional 15 min target | VT-012, VT-011; working ISP/router assumed |
| Jellyfin configuration and metadata | 7 days | 1 week | VT-015 |
| Automation configuration | Last approved change | 1 week | VT-022–024; recover approved revision |
| Terraform state | Last successful write | 24 h | VT-022, VT-024 |
| Replaceable movie files | Loss accepted | 1 week best effort | Not mandatory backup; record limitation |
| Proxy, monitoring, sync, runner, future private app data | Define before reliance | Define before reliance | VT-028 and service-specific tests (VT-017–020, VT-024, VT-031 as applicable) |

Before activation of each affected capability, apply Document 05 §6.5 and Document 06 §7. In addition to work-package tests, check the following cross-cutting controls on the actual configuration:

| Control | Acceptance evidence |
| --- | --- |
| Capacity | Record supported minimums and actual concurrent resource readings; test sustained intended workload without unacceptable pressure; compare with LLD §§3–4 thresholds, including near 20% headroom where practical and storage data/metadata thresholds. G-09 per workload; qualify exceptions rather than silently undersize. |
| Network isolation | For each deployed allowed and denied path, record source zone, destination role, protocol, expected outcome and actual outcome; verify both permit and deny, distinguish DNS failure from transport denial and inspect policy/logs. Include same-VLAN endpoint restrictions where required and IPv6 behavior. |
| Identity and recovery | Separate admin/service/user identities; verify permissions, MFA where supported, approved test scopes and cloud/local break-glass without sharing credentials. Test AD restore using supported methods, not arbitrary DC snapshots. |
| Changes and recovery | Capture known-good configuration, rollback trigger, approved revision, and post-rollback checks. Retest after affected change; maintain independent backups and tested recovery runbook. |
| Publication | Inspect staged diff, generated output and Git history for secrets/restricted information; verify access/state separation and sanitized evidence. Reviewed non-sensitive internal IPAM permitted. Never publish live WAN endpoints, sensitive identifiers, raw state/logs/backups or exploitable unresolved weaknesses. |
| New operational service | Define functional acceptance, backup/RPO/RTO, health check, access policy, dependency and capacity evidence before reliance. If initial health checks are manual, record limitation; full observability remains later. |

## 7. Requirements traceability

The mapping lists evidence necessary for full requirement acceptance, not current satisfaction. Shared NFRs apply to every relevant work package, even when a representative test is listed. Requirements with later or optional scope are not claimed complete simply because initial services work. FR-011 is retired.

| Requirement | Test references | Acceptance interpretation |
| --- | --- | --- |
| FR-001 | VT-004, VT-013, VT-014, VT-021 | Demonstrate both Windows and Linux guests; not merely hypervisor installation. |
| FR-002 | VT-007, VT-008, VT-009, VT-010, VT-011 | Controlled network paths and correct segmentation. |
| FR-003 | VT-009, VT-014, VT-036 | Default deny and scoped pilot; destructive isolation demonstrated safely; optional application experiment itself is not mandatory. |
| FR-004 | VT-002, VT-003, VT-007, VT-009, VT-013, VT-015, VT-026 | Maintain actual reviewed inventory continuously; migration test if selected. |
| FR-005 | VT-016 | Approved encrypted remote admin and denied/revoked paths. |
| FR-006 | VT-013, VT-014 | AD DS/DNS/OUs/groups/GPO functional. |
| FR-007 | VT-014, VT-023 | Scoped PowerShell administration works. |
| FR-008 | VT-013, VT-014, VT-018 | Separate users and privileged identities; cloud separation as applicable. |
| FR-009 | VT-013, VT-018 | Existing Microsoft 365 independent during local outage, including after sync. |
| FR-010 | VT-015, VT-017 | Both local and authorized remote playback and isolation required. |
| FR-011 | N/A | Retired; no test required. |
| FR-012 | VT-005, VT-015 | Persistent data survives restart; service-specific persistence checks also apply. |
| FR-013 | VT-006, VT-013, VT-015, VT-027, VT-030 | Independent backups and supported restore; off-site required later; PBS optional. |
| FR-014 | VT-031 | Should capability; private internal app functional when selected. |
| FR-015 | VT-021, VT-023, VT-024 | Repeatable templates/configuration and approved adoption. |
| FR-016 | VT-022, VT-024 | Isolated roots/state, controlled provision and teardown. |
| FR-017 | VT-001, VT-022, VT-023, VT-024 | Versioned desired state and reusable code; protected execution/inputs. |
| FR-018 | VT-024 | Automated validation and controlled deployment including dependency updates. |
| FR-019 | VT-015, VT-023 | Container deployment and persistent configuration in separated environment. |
| FR-020 | VT-033 | Future isolated Kubernetes capability. |
| FR-021 | VT-034 | Future controlled self-service. |
| FR-022 | VT-019, VT-020, VT-028 | Full metrics, functional probes, logs, backups and independent site alerts; baseline checks alone insufficient. |
| FR-023 | VT-028, VT-024 | Controlled updates and rollback; apply to each operational service. |
| FR-024 | VT-006, VT-012, VT-013, VT-015, VT-028, VT-026 | Document and exercise service recovery; migration if selected. |
| FR-025 | VT-013, VT-014 | Permanent operational AD and real workstation. |
| FR-026 | VT-014 | Authentication, policies and centralized permissions. |
| FR-027 | VT-032 | Future licensed Intune evaluation. |
| FR-028 | VT-018 | Both scoped user sync and hybrid device identity; cloud independence. |
| FR-029 | VT-014, VT-018, VT-036 | Scoped pilots and containment; isolated destructive-test boundary demonstrated when such experiments performed. |
| FR-030 | VT-018 | Existing cloud user/access administration, MFA and license assignment review; verify permitted tenant administration even before sync. |
| FR-031 | VT-032 | Future licensed advanced policy evaluation. |
| FR-032 | VT-025 | Optional expansion; centralized management if adopted. |
| NFR-001 | VT-009, VT-010, VT-013, VT-014, VT-017, VT-036 | Isolation, scoped exceptions and contention controls across relevant services. |
| NFR-002 | VT-013, VT-014, VT-016, VT-020, VT-022, VT-024 | Least privilege through all admin/service identities. |
| NFR-003 | VT-001, VT-020, VT-022, VT-023, VT-024 | No secrets in Git; review history and outputs for every publication. |
| NFR-004 | VT-004, VT-008, VT-009, VT-016, VT-017 | Management never directly public; approved encrypted access. |
| NFR-005 | VT-013, VT-018, VT-016 | MFA for supported business/admin services; VPN limitation acknowledged. |
| NFR-006 | VT-006, VT-012, VT-013, VT-015, VT-028, VT-027 | Define and measure recovery expectations per §6. |
| NFR-007 | VT-006, VT-013, VT-015, VT-027, VT-030 | Successful restore for protected data; optional PBS not mandatory. |
| NFR-008 | VT-009, VT-012, VT-011, VT-028, VT-026 | Minimize disruption, verified conditional basic internet fallback. |
| NFR-009 | VT-021, VT-022, VT-023, VT-024 | Repeat runs do not introduce unintended changes. |
| NFR-010 | VT-001, VT-024, VT-028 | Trace changes using Git and issue records. |
| NFR-011 | VT-001, VT-002, VT-028 | Authoritative design/as-built/recovery evidence and public review at each WP. |
| NFR-012 | VT-002, VT-004, VT-005, VT-015, VT-019, VT-028 | Measured capacity and admission per workload; not a global pass. |
| NFR-013 | §6, VT-006, VT-022, VT-024, VT-026 if applicable | Rebuild from reviewed configuration and independent data. Reaccept affected services after relocation. |
| NFR-014 | VT-002, VT-025, VT-035, VT-037 | Document value before acquisition; optional purchases not required. |

## 8. Risk-treatment traceability

Use Document 05 for scores, treatments and acceptance policy. This table points to representative evidence; a test pass does not by itself prove the projected residual risk. Reassess each affected risk before activation and after material change.

| Risk | Evidence references | Review focus |
| --- | --- | --- |
| R-001 | VT-006, VT-012, VT-026 | Independent recovery and household fallback; full local outage limitation remains. |
| R-002 | VT-004, VT-007, VT-012, VT-016 | Independent console and emergency management; revoke access. |
| R-003 | VT-015, VT-017 | Local accounts, media boundary, secure ingress and negative paths. |
| R-004 | VT-013, VT-014, VT-018, VT-029 | Privileged separation, scoped rights, audit and independent recovery; PAW optional. |
| R-005 | VT-018, VT-032 | Scoped matching and cloud independence; optional policy pilot. |
| R-006 | VT-022, VT-023, VT-024 | Scoped state, plans, approval, rollback and idempotence. |
| R-007 | VT-001, VT-024 | Public hosted jobs isolated from infrastructure; trusted execution only. |
| R-008 | VT-021, VT-024, VT-017 | Supported versions, reviewed pins and dependency updates. |
| R-009 | VT-005, VT-006, VT-026 | Disk health, independent restore, migration recovery. |
| R-010 | VT-006, VT-013, VT-015, VT-027, VT-030 | Independent access, usable restores, retention and protection. |
| R-011 | VT-027 | Temporary site-loss exposure remains until off-site recovery evidenced. |
| R-012 | VT-007, VT-008, VT-009, VT-011, VT-012 | Staging, approved paths and rollback/fallback before cutover. |
| R-013 | VT-002, VT-004, VT-005, VT-015, VT-019, VT-028 | Measured resource limits; per-workload admission. |
| R-014 | VT-009, VT-010, VT-015, VT-017 | Guest/IoT isolation and constrained service access. |
| R-015 | VT-001, VT-022, VT-024, VT-028 | Publication and history review, protected state and execution. |
| R-016 | VT-016, VT-012 | Remote key revocation and independent local recovery. |
| R-017 | VT-019, VT-020, VT-028 | Functional checks, backup awareness and independent notification. |
| R-018 | VT-002, VT-013, VT-018, VT-021, VT-032, VT-037 | Supported releases, licensing qualification per affected branch. |
| R-019 | VT-012, VT-006, VT-028 | Offline household guide, independent recovery and accessible procedures. |

## 9. Ready-to-build review and milestone acceptance

G-00 is the authorization to begin implementation, not an assertion that infrastructure is operational. Record the owner decision in the G-00 issue (or Markdown/issue comment before tracker seeding, then import/reference it). Complete the following review once:

- [ ] Confirm current approved Documents 01–07, publication policy and repository layout; no conflicting active baselines. Read Document 06 and understand WP-001 and G-00.
- [ ] Confirm work packages, dependencies, initial/required-later/optional scope and test/evidence mapping; record any unresolved qualification as applicable gate, not assumed pass.
- [ ] Confirm owner accepts documented initial limitations (shared host/gateway, temporary site-loss exposure) and security activation gates; no unmitigated critical risk authorized for affected activation.
- [ ] Confirm safe test approach, evidence protection, rollback and acceptance responsibilities; approve this test catalogue and record approval date/revision.

**Original decision.** The owner authorized implementation on December 3, 2026 ([G-00 decision](https://github.com/corbinjdeblois/deblois-infra/issues/2)). The checklist above is a review template. Subsequent revisions and individual service results require their own evidence.

| Milestone (06 §2) | Acceptance boundary |
| --- | --- |
| M0 | G-00 approved; VT-001 passed; tracker and manual fallback operational. |
| M1 | Applicable WP-002–006 and WP-028 accepted; representative recoverability and baseline health proven. |
| M2 | WP-007–012 accepted; staged controls, fallback and household cutover verified. |
| M3 | WP-013–016 accepted; operational AD/endpoints, local media and approved remote admin. |
| M4 | WP-017–018 accepted; remote media and hybrid user/device identity verified. |
| M5 | WP-019–020 accepted; functional metrics, logs and independent alerts proven. |
| M6 | WP-021–024 accepted; repeatable infrastructure and controlled execution proven. |
| M7 | WP-027 required later; selected optional packages WP-025–026 and WP-029–037 accepted separately when justified. |

Milestones are achievements, not strict ordering. Do not equate M3 with full project acceptance: remote media, hybrid identity, full observability, automation and off-site recovery are required later. Full Must requirement acceptance requires all relevant tests and controls, not a percentage of closed issues. Optional branches are reported separately. Operational acceptance remains scoped and subject to revalidation.

## 10. Minimal evidence record example

Illustrative blank record only; use the colocated verification template for actual work.

```markdown
# WP-NNN — Verification record
- Date / tester:
- Tested configuration / commit:
- Prerequisite gate evidence:

| Test ID / assertion | Expected | Actual | Result | Evidence link |
| --- | --- | --- | --- | --- |
| VT-NNN/a | | | NOT RUN | |

## Defects / retests
## Recovery and risk review (if applicable)
## Inventory / systems / runbook / change links
## Acceptance decision (pending / accepted / blocked)
```

After implementation, consult the root README tracker for ready work, the Implementation Plan for tasks, the LLD for technical design, and this catalogue for tests. Keep the seven documents current only for substantive changes; routine implementation records belong in their designated directories.

---

| Version | Date | Change |
| --- | --- | --- |
| 1.2 | January 1, 2027 | Add staging removal, disk ownership, restore scope and media transition checks. |
| 1.1 | January 1, 2027 | Link original decision and specify relocation checks independent of host migration. |
| 1.0 | December 2, 2026 | Initial verification and acceptance catalogue aligned with CR-023 and CR-024; no execution or acceptance claimed. |

### December 8, 2026 — approved WP-004 staging clarification

The owner approved temporary management restriction through a persistent host firewall allowlist on the existing LAN. Verify authorized access, denial from a separate source, local-console recovery and persistence after reboot. Physical switch preparation and dedicated segmentation remain assigned to WP-007–009. This clarification resolves the early staging dependency without claiming that the shared LAN is a dedicated management VLAN.
