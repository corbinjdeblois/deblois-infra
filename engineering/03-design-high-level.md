# Deblois Tech — High-Level Architecture Design

**Version:** 1.2  
**Date:** December 27, 2026  
**Parents:** [Charter v0.5](01-definition-charter.md) · [Requirements v0.9](02-definition-requirements.md)  
**Status:** Documentation revision of the approved architectural direction; no new readiness or capability acceptance claimed.

## 1. Purpose and scope

Provide a recoverable personal and small-business infrastructure platform that also supports practical infrastructure and platform engineering. Preserve existing Microsoft 365 business services, protect operational workloads and allow controlled experimentation. Design for one administrator, limited expenditure and unattended operation; prefer recoverable, maintainable components over complexity without demonstrated benefit.

| Classification | Purpose |
| --- | --- |
| CORE | Operational identity, endpoints, personal/business applications, media and protected data; includes existing Microsoft cloud services. |
| SANDBOX | Disposable development, automation and testing workloads. |
| Shared infrastructure | Physical network, virtualization, storage, recovery and management supporting both classifications. |

CORE and SANDBOX may share hardware, but must have appropriate network, privilege and resource separation. A shared hypervisor or cluster remains a common administrative and failure domain. FOUNDATION is the automation classification for shared critical infrastructure, not an additional workload environment.

Photo management is out of scope. Numeric network assignments, specific VM allocations, configuration and recovery thresholds are in [Document 04](04-design-low-level.md); actual assets are in [inventory](../inventory/).

## 2. Architecture overview

### 2.1 Initial baseline and evolution

The initial deployment uses one qualified standalone Proxmox host, virtualized OPNsense and independent backup media. Additional hardware is not a prerequisite unless the selected baseline cannot meet its qualification or capacity gates.

| Initial baseline | Required later maturity | Optional / future |
| --- | --- | --- |
| Virtualization, persistent storage, independent local backup | Encrypted off-site recovery | Separate physical Proxmox Backup Server; additional hosts, optional clustering |
| Segmented home network, local emergency management and household internet fallback | Public authenticated media ingress | Dedicated physical firewall and power resilience |
| Operational AD, managed Windows endpoints, local Jellyfin and remote administration | Hybrid Entra identity and hybrid Windows join | Internal applications, Intune, advanced Entra controls, dedicated administrative VM |
| Basic health checks, documented changes and recovery | Central metrics/logs, independent alerting, templates, IaC, configuration automation and controlled CI/CD | Kubernetes, self-service provisioning and alternative hypervisor experiments |

[Document 06](06-delivery-implementation-plan.md) owns delivery scope, work packages and sequence. This is design intent, not an as-built view or a claim of implementation.

### 2.2 Physical architecture — initial target

```mermaid
flowchart TD
    internet["Internet"] --- isp["ISP modem / ONT"]
    isp ---|WAN| wan["Dedicated WAN NIC"]
    subgraph host["Qualified standalone Proxmox host"]
        wan --- wb["Isolated WAN bridge"]
        wb --- fw["OPNsense VM"]
        fw --- lb["VLAN-aware LAN bridge"]
        lb --- lan["Dedicated LAN NIC"]
        lb --- guests["CORE and SANDBOX VMs"]
    end
    lan ---|802.1Q trunk| sw["Managed L2 switch"]
    sw --- clients["Wired endpoints"]
    sw --- ap["VLAN-aware AP"]
    ap --- wifi["Wireless endpoints"]
    host -.- backup["Independent external backup drive"]
```

Use one qualified managed switch (L3-capable equipment may operate in L2 mode) and a VLAN-aware AP with suitable power. WAN and LAN use separate physical interfaces; the WAN bridge has no host management address or unrelated guests. A separate physical firewall is an optional reliability improvement.

The current candidate Acer has 16 GiB RAM, a 2 TB HDD and one known wired NIC. Additional RAM, NVMe SSDs, GPU and a storage controller are listed as available but not qualified or installed. [Hardware inventory](../inventory/hardware.md) owns the actual parts and status. Confirm the second NIC, switching, AP and storage before relying on this topology; requalify the ISP handoff after relocation.

### 2.3 Logical architecture — baseline and approved extensions

```mermaid
flowchart LR
    remote["Authorized remote admin"] -->|Encrypted VPN| fw["OPNsense: routing and policy"]
    net["Internet"] --- fw
    fw --- mgmt["Management"]
    fw --- res["Residential"]
    fw --- iot["IoT"]
    fw --- guest["Guest"]
    fw --- core["CORE: AD and private services"]
    fw --- lab["SANDBOX"]
    fw --- media["MEDIA: local Jellyfin"]
    fw -.->|Later HTTPS ingress| dmz["DMZ: reverse proxy"]
    dmz -.->|Restricted backend via firewall| media
    fw -.-> runner["AUTOMATION: later restricted execution"]
    core -.->|Later scoped sync| cloud["Existing Entra ID / Microsoft 365"]
    net --- cloud
    subgraph isolated["Isolated experiments"]
        bridge["No-uplink virtual network"] --- guests["Destructive test guests"]
    end
```

Solid paths represent baseline network attachments; dotted paths represent later capabilities or restricted logical dependencies. Connections are not blanket firewall permissions. Existing Microsoft 365 remains independently accessible from any authorized device with internet connectivity; local AD synchronization is a later capability, not a runtime authentication dependency.

## 3. Network and security architecture

### 3.1 Network zones

OPNsense owns inter-VLAN routing and stateful default-deny policy. Managed switches provide L2 transport; Proxmox connects each guest to its assigned VLAN or isolated virtual network. Carry only required VLANs on each trunk. Any future L3 routing must preserve equivalent policy enforcement.

| Zone | Responsibility |
| --- | --- |
| Management | Hypervisor, switch, AP and monitoring administration |
| CORE | Operational directory and private services |
| SANDBOX | Controlled experimentation, isolated from CORE by default |
| Residential | Personal workstations and household devices |
| IoT | Restricted smart and media devices |
| Guest | Internet-only clients with client isolation |
| MEDIA | Dedicated Jellyfin backend |
| DMZ | Later public HTTPS reverse proxy |
| AUTOMATION | Later privileged, restricted execution |
| VPN | Routed authenticated remote administration; not a physical VLAN |
| Storage / Cluster | Reserved if dedicated storage or cluster traffic becomes necessary |
| Isolated Lab | No-uplink virtual network for destructive testing |

### 3.2 Principal trust boundaries

| Source | Approved purpose | Boundary |
| --- | --- | --- |
| Authorized local admin / VPN | Manage approved systems | Scoped routes, device and administrative identities |
| Residential clients | Internet and approved services | No blanket infrastructure access |
| Authorized domain clients and SANDBOX pilots | Operational AD/DNS and scoped policy testing | Approved clients and service flows only; no general CORE access from SANDBOX |
| IoT / Guest | Internet and approved IoT services | Guest cannot access private networks; prevent ISP Wi-Fi bypass |
| Internet | Administrative VPN; later authenticated media | Only approved VPN/public HTTPS ingress; HTTPS terminates in DMZ; no direct management or CORE exposure |
| DMZ | Media proxy to Jellyfin | Approved backend only; no operational directory access |
| AUTOMATION | Validate and deploy approved configuration | Scoped targets, permissions and trusted execution only |

Same-VLAN traffic does not pass through the routed firewall; separate additional trust zones or apply host controls where necessary. Prevent experimental DHCP/DNS leakage and hypervisor/cluster administration from guest workloads. Numeric VLANs, addresses, allowed flows and IPv6 enforcement are specified in Document 04.

OPNsense supplies household DHCP and general DNS; domain members use AD-integrated DNS, which forwards non-authoritative queries to OPNsense. Ordinary household clients do not require AD.

### 3.3 Remote access and administration

Use WireGuard on OPNsense with per-device keys, split tunnelling and restricted management routes. WireGuard authenticates devices, not native user MFA; require MFA at supported administrative and business services and document the residual limitation. No direct public management interfaces. Media ingress is a separate access path, not a management VPN.

Qualify ISP bridge/passthrough, NAT, inbound connectivity, upload bandwidth and IPv6 policy before reliance; evaluate approved alternatives if direct inbound access is unavailable. Retain physical console and secured same-VLAN emergency management with independent local credentials; neither can require AD or functioning gateway routing. Separate standard, privileged and service identities; a dedicated hardened administrative VM is optional.

## 4. Compute and storage

### 4.1 Virtualization and capacity

Proxmox VE runs Windows/Linux workloads; Docker Compose runs inside role-separated Linux VMs, not on the hypervisor. Use separate VMs where privilege, operating system, maintenance or recovery boundaries differ. Persistent application state lives outside disposable containers.

- Start standalone; add eligible hosts only when measured capacity, resilience, or a learning objective justifies them.
- Prefer primary-host placement for CORE and additional hosts for SANDBOX where available. Placement alone is not isolation.
- Reserve host and FOUNDATION/CORE resources; limit or stop discretionary SANDBOX workloads first. Admit each workload only against approved concurrent CPU, RAM, disk and service-health thresholds, or a documented approved exception; avoid intentional RAM overcommit.
- Qualify upgrades, GPU acceleration and new hosts before assuming capacity. Measure contention, storage latency and service performance; use a separate failure domain for destructive host or network experiments.
- Document expected operational or learning benefit, acquisition and recurring cost before buying hardware, software or subscriptions. Reassess capacity and risk when demand or equipment changes.

### 4.2 Optional clustering

A shared cluster provides common management, not automatic availability. Two-node clustering requires an explicit quorum strategy (potentially an independent QDevice); three or more voting members still require a surviving majority and qualified networks. Qualify virtualization, CPU/storage, wired cluster communications, cooling and continuous power behaviour. Keep unqualified or independent hosts standalone.

Local VM storage is acceptable initially. No HA, live migration, failover, RAID, Ceph or shared storage is assumed; each requires separate qualification or design. Surviving cluster quorum does not recover a failed host's guests without independent recovery or suitable HA configuration. Additional nodes do not replace independent backups.

### 4.3 Storage

Use qualified local storage: initial ext4 host filesystem and LVM-thin VM pool on the existing HDD; prefer SSD system/VM storage and separate bulk media capacity when qualified. The original 16 GiB resource budget is tight for concurrent baseline workloads; the LLD sizing and measured admission gates determine which workloads can run together. Do not assume the available upgrades solve this until qualified. Monitor thin-pool capacity and avoid deliberate overprovisioning. Media files live on a separate data volume, with read-only playback access where practical. A future NAS is optional; protect application configuration and metadata independently of replaceable media.

## 5. Identity and application architecture

### 5.1 Identity and endpoints

| Component | Design |
| --- | --- |
| Microsoft 365 / Entra ID | Retain existing tenant, domain, Business Basic (no Teams) and Entra ID Free. Manage existing accounts in cloud during initial deployment. |
| Operational AD DS | One permanent domain/forest in CORE; initially one DC with AD-integrated DNS. Support managed Windows clients, OUs, groups, GPOs and PowerShell administration. |
| Identity pilots | Scoped OUs, test accounts and computers for low-risk AD/GPO changes. OUs are administrative boundaries, not security or failure isolation. Destructive/domain-wide tests use isolated temporary domains and separate credentials; no synchronization to the real tenant. |
| Hybrid identity (required later) | AD authoritative for scoped synchronized ordinary users; Entra authoritative for cloud-only identities. Password Hash Synchronization supports independent cloud authentication. Exclude privileged, service and test identities by default; assign paid licenses deliberately. |
| Sync technology | Prefer Entra Cloud Sync subject to supported agent, user and hybrid device capabilities; evaluate supported alternative if unsuitable. Qualify tenant account matching and scoped unlicensed pilot before operational synchronization. |
| Device identity | AD domain join for local management; hybrid AD/Entra identity required later. Entra join is distinct. Intune enrollment and advanced policies remain optional and licence-dependent. |

Cloud-only privileged and emergency accounts remain independent of AD and sync; do not use the operational cloud tenant for destructive tests. Local infrastructure outages must not prevent ordinary Microsoft 365 authentication or business email access over a working independent internet connection. Windows licensing and CALs require qualification before permanent operational use.

### 5.2 Applications

| Capability | Selected design |
| --- | --- |
| Local media | Jellyfin in dedicated Linux VM in MEDIA |
| Remote media (required later) | Internet → firewall → HTTPS reverse proxy in DMZ → restricted MEDIA backend |
| Private applications (should) | Separate operational Linux/Windows workloads in CORE |
| Container hosting | Docker Compose inside role-separated Linux VMs |
| Business email and productivity | Existing Microsoft 365 cloud services |

Use independent Jellyfin application accounts, no operational AD connectivity or reused directory credentials. Trusted private or isolated SANDBOX applications may be used for LDAP/SSO learning. Public media requires verified ISP reachability, TLS, security and sufficient media/upload performance. Prefer direct play on constrained hardware; qualify transcoding and GPU use before reliance.

## 6. Availability and recovery

No initial physical redundancy or automatic failover is assumed.

| Failure | Impact | Mitigation / accepted limitation |
| --- | --- | --- |
| Primary host or system disk | Local workloads, routing and VPN unavailable | Independent backups, physical console; emergency router restores household internet only; compatible recovery compute not guaranteed |
| OPNsense | Routed access and household DNS/DHCP/internet | Local break-glass and protected firewall configuration; manual household fallback |
| Switch / AP | Wired / wireless connectivity affected | Physical access; no initial device redundancy |
| Operational DC | Local AD, domain DNS and GPO; sync affected | Supported AD recovery; household general DNS and cloud authentication remain independent |
| Sync agent / WAN | Directory updates delayed; internet-dependent services may be unreachable locally | Previously synchronized cloud authentication remains independent of local identity; cloud-only recovery accounts, missed-sync alerts |
| Reverse proxy / media disk | Remote media / library unavailable | Restore protected metadata/config; replaceable movies excluded from backup |
| Local monitoring failure | Internal visibility / alerts lost | Later independent heartbeat and notification |
| Site loss | Local compute and attached backups may both be lost | Initial site-loss risk accepted; required later encrypted off-site recovery |
| Git / runner / state service | Automated changes unavailable | Running services continue; rebuild tooling and reconcile from protected state/config |

### 6.1 Emergency household continuity

```mermaid
flowchart LR
    isp["Working ISP connection"] --> router["Original ISP router in routing mode"]
    router --> household["Basic household internet"]
    protected["Protected infrastructure"] -.->|Remains isolated| host["Unavailable Proxmox / OPNsense"]
```

This is manual continuity, not redundant routing. Before cutover, validate original router mode, cabling, DHCP/Wi-Fi and isolation; target basic internet restoration in 15 minutes under working ISP/router conditions. Provide offline instructions usable by a nontechnical household member without privileged credentials. Full infrastructure recovery remains separate. If the host, gateway or ISP is unavailable, remote administration may also be unavailable; on-site intervention may be required. No remote hardware management or unattended failover is assumed.

### 6.2 Backup architecture

Use independent external backup storage initially; separate physical Proxmox Backup Server is the preferred optional enhancement. Add encrypted off-site copies of irreplaceable data in required later maturity (3-2-1 target).

Protect VM and application state, metadata, supported AD recovery material, host/firewall configuration and automation state. Replaceable movies are excluded. Snapshots and extra cluster nodes are not backups. A connected external drive does not protect against all ransomware or site loss; disconnect/rotate where practical without violating recovery objectives.

Each protected service needs RPO/RTO, independent recovery instructions, credentials/keys accessible without Proxmox or AD, and demonstrated restoration before reliance. Document 04 defines targets (conditional on recovery resources) and retention; Document 07 defines verification evidence. Rebuild on qualified hardware from reviewed configuration and independent recovery data; reaccept affected capabilities after relocation against approved recovery targets.

## 7. Automation and observability

### 7.1 Automation architecture

| Technology | Responsibility |
| --- | --- |
| Git/GitHub | Reviewed authoritative desired configuration, history and change approvals |
| Terraform / OpenTofu | Repeatable provisioning and controlled teardown |
| Ansible | Idempotent configuration management |
| PowerShell; Python/Bash | AD/Windows administration; integration and specialized automation |
| Docker Compose | Application deployment definitions |
| GitHub Actions | Validation and controlled orchestration |

```mermaid
flowchart LR
    git["Public monorepo"] --> ci["GitHub-hosted validation"]
    git -->|Reviewed pinned revision| approved["Authorized local execution or isolated trusted workflow"]
    inputs["Protected inputs and credentials"] --> approved
    approved --> exec["Scoped execution context"]
    exec --> f["FOUNDATION"]
    exec --> c["CORE"]
    exec --> s["SANDBOX"]
    exec --> state["Protected remote state"]
```

Separate FOUNDATION, CORE and SANDBOX configurations, credentials, state and permissions; use independent protected remote state with locking, encryption and recoverable history (backend selection open). No privileged self-hosted runner registered to the public repository; only authorized local execution or an isolated trusted workflow may plan/deploy with protected inputs. A private execution repository is optional if needed. Pin/review dependencies, detect updates where supported, run automated infrastructure/configuration validation and idempotence checks, approve operational changes and retain rollback and reconciliation paths. Record affected configuration, approval and rollback reference in Git or the change record; reconcile emergency manual changes afterwards.

Promote reviewed configurations and release artifacts, not disposable experimental VMs: develop in SANDBOX → validate functionality, isolation and recovery → approve → deploy separately to CORE → verify → operate. Scoped AD pilots are the controlled exception; destructive identity experiments remain isolated.

Maintain authoritative as-built system inventory, IPAM and service dependencies alongside the design, system records, runbooks and recovery evidence. Publish reviewed non-sensitive design, inventory and code in one public monorepo; keep credentials, sensitive identifiers/logs, live WAN endpoints, protected configurations, state/plan files and recovery material outside public Git. Review combined disclosure and history; repository structure and execution controls are specified in Document 04.

### 7.2 Observability

Initial baseline includes health checks, documented changes and recovery. Required later maturity uses Prometheus metrics, Grafana dashboards, Loki logs and Alertmanager with supported agents/exporters and functional black-box checks. Monitor resource headroom, service/DNS/authentication availability, sync, backup status and application health. Use a dedicated internal monitoring VM when qualified and an external heartbeat/notification path independent of the local monitoring VM, local identity and site connectivity to detect loss of the local monitoring or site communication path. An alert does not by itself prove root cause.

Kubernetes and self-service provisioning are future learning objectives, initially in SANDBOX; neither is required for CORE operation.

## 8. Architecture decisions and review

### 8.1 Significant decisions and trade-offs

The following records the approved selections and compares plausible alternatives for review. It does not claim a formal comparative benchmark or new approval.

| Selected approach | Alternative / comparison | Rationale | Trade-off / condition |
| --- | --- | --- | --- |
| Dedicated standalone Proxmox; optional cluster | Immediate multi-host cluster or alternative hypervisor | Reuse existing foundation, integrated VM management and consistent automation interfaces; expand only when needed | Shared-host outage; cluster requires quorum and storage/network design; alternatives may be evaluated in SANDBOX |
| Virtualized OPNsense | Physical firewall or capable router | Reuse compute; centralized policy and network learning | Host outage affects internet; independent ISP-router fallback |
| VLAN routing at firewall | L3 switch routing | Consistent default-deny enforcement | Gateway throughput/dependency; preserve equivalent security if moved |
| Role-separated VMs and Docker inside guests | Containers on hypervisor, one shared application VM or VM-only application installs | Container packaging without conflating public/private/experimental privileges, maintenance and recovery | More guest resource overhead; admit against capacity |
| Local storage and independent backup | Immediate RAID/shared/distributed storage | Reuse qualified storage and prioritize independent recovery before complexity or availability enhancements | Single-disk failure accepted; backup/restore required |
| One operational AD domain with scoped pilots | Permanent duplicate lab domain | Practical real endpoint management and learning without full duplicate infrastructure | Shared-domain risk; isolate destructive tests |
| PHS-based hybrid identity | Cloud-only identity or local-dependent authentication | Meet hybrid learning and business-cloud independence requirements | Sync compatibility, matching and licensing must pass qualification |
| DMZ proxy and independent media accounts | Direct public backend / shared AD credentials | Limit public compromise blast radius | Extra component and TLS operations; public access gated |
| Public Git, protected private execution and separated state | Privileged public workflows / shared state | Portfolio transparency with controlled changes | Requires deliberate approvals, secret/state protection and drift reconciliation |
| Local observability plus independent heartbeat | Local-only monitoring | Detect complete local monitoring/site loss | External alert indicates loss of communication, not exact fault |

### 8.2 Qualification and lifecycle handoff

| Unresolved qualification | Required resolution before reliance |
| --- | --- |
| Hardware, capacity and storage | Qualify primary host, NICs, switch/AP, storage health, backups and concurrent workload thresholds; assess additional hosts/upgrades only if selected. (G-01–06, G-09, G-15/16/18 where applicable.) |
| ISP and continuity | Verify handoff, NAT/IPv6, VPN and public-media feasibility separately; validate household fallback and offline recovery instructions before cutover. (G-07, G-10.) |
| Identity and licensing | Verify Windows/CAL entitlements, tenant capabilities, synchronization/device matching and independent cloud recovery. (G-08, G-11.) |
| Security | Validate routed and same-zone controls, media isolation, VPN limitations, privileged execution and disclosure review. |
| Recovery | Size storage, verify protected credentials and supported restores; qualify encrypted off-site target before later maturity acceptance. (G-03, G-17.) |
| Automation and monitoring | Qualify provider/backend, lock/restore, scoped execution, dependency validation, exporters and independent alerts. (G-12–14.) |

Document 04 owns the detailed specifications; [Document 05](05-design-security-risk.md) owns risk treatment and acceptance; Document 06 owns delivery gates and sequencing; [Document 07](07-plan-verification-acceptance.md) owns acceptance criteria and evidence. Do not treat this HLD as proof of verified capacity, recovery or operational readiness.

### 8.3 Requirements coverage — v0.9

| Requirement IDs | Architectural coverage |
| --- | --- |
| FR-001, FR-032 | §2, §4 — virtualization and optional common management |
| FR-002, FR-003, FR-005 | §2–3 — segmentation, pilots, isolation and remote administration |
| FR-004 | §1, §7 — authoritative as-built inventory, IPAM and service dependencies |
| FR-006–009, FR-025–031 | §3, §5 — AD, endpoints, hybrid/cloud identity, privilege separation and optional advanced policies |
| FR-010, FR-012–014 | §3–6 — media, persistent data, backup and private applications |
| FR-011 | §1 — retired; photo management excluded |
| FR-015–019 | §4, §7 — repeatable configuration/provisioning, protected Git/CI/CD and containers |
| FR-020–021 | §7 — future Kubernetes and self-service |
| FR-022–024 | §6–7 — monitoring, controlled changes and restoration |
| NFR-001–005 | §2–5, §7 — isolation, privileges, secrets and approved authentication |
| NFR-006–008 | §6 — independent recovery, measured targets and household fallback |
| NFR-009–011 | §7 — idempotence, change records and reviewed documentation |
| NFR-012–014 | §1–2, §4, §6, §8 — capacity admission, rebuild/relocation and justified expenditure |
| CON-001–003, CON-008–010 | §2, §4, §6, §8 — qualify available hardware, limited expenditure, no assumed redundancy, relocation and media exclusion |
| CON-004–007 | §1, §5, §6, §8 — existing tenant/license, Windows entitlement and single-operator constraints |

Coverage is architectural, not evidence of acceptance. Requirement priorities and all applicable acceptance assertions remain governed by Documents 02 and 07; no requirement or risk acceptance is changed by this revision. Review annually or when requirements, major decisions, capacity, risk or relocation materially change. Git history records revisions.

**Revision:** 1.2 — December 27, 2026: consolidate HLD, distinguish baseline/later/future architecture, reconcile requirements v0.9 and current inventory, surface dependencies and trade-offs; preserve approved architectural intent.
