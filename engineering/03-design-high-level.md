# Deblois Tech — High-level design

**Document 03 · v1.3 · January 1, 2027**  
[Charter](01-definition-charter.md) · [Requirements](02-definition-requirements.md) · [Detailed design](04-design-low-level.md) · [Risk](05-design-security-risk.md) · [Delivery](06-delivery-implementation-plan.md) · [Verification](07-plan-verification-acceptance.md)

## 1. Purpose and scope

Run household and business services alongside an engineering lab that one person can operate and rebuild. Reuse one Proxmox host initially. Its failure takes down local services, routing and remote administration together. The ISP router is the fallback for basic household internet, and Microsoft 365 remains accessible over another working internet connection.

| Boundary | What belongs here | Isolation rule |
| --- | --- | --- |
| CORE | Operational identity, managed endpoints, private apps, media and business cloud services | Protect state and privileged access. CORE workloads can occupy different network zones. |
| SANDBOX | Disposable development, testing and automation experiments | Deny access to CORE by default. Allow only scoped identity pilots into CORE. |
| Shared infrastructure | Network, compute, storage, management and recovery | Reserve resources for critical services. FOUNDATION identifies shared infrastructure in automation. |

Personal photo management is excluded. [Hardware inventory](../inventory/hardware.md) records what exists. The [tracker](../README.md#implementation-progress) records progress. This document describes the target.

## 2. Architecture overview

### 2.1 Delivery boundaries

| Stage | Capabilities |
| --- | --- |
| Initial · WP-001–016 and WP-028 | Standalone host, persistent storage, independent local recovery, segmented network, household fallback, AD and Windows management, local Jellyfin, VPN administration, health checks and change records |
| Required later · WP-017–024 and WP-027 | Public media, hybrid identity, central monitoring and logs, independent alerts, VM templates, infrastructure as code, configuration automation, controlled deployment and encrypted off-site recovery |
| Conditional · WP-025–026 and WP-029–037 | Additional or replacement hosts, dedicated admin VM, physical backup server, private apps, advanced identity, Kubernetes, self-service, physical resilience and isolated experiments |

[Delivery §3](06-delivery-implementation-plan.md#3-dependency-architecture) defines prerequisites. Package numbers do not determine order. For example, prove household fallback (WP-012) before cutover (WP-011).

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

The WAN bridge carries only firewall traffic and has no host management address. Use separate wired WAN and LAN interfaces, one qualified switch in L2 mode and a VLAN-aware AP with suitable power.

The Acer inventory lists one wired NIC. During staging on the existing LAN, restrict management with a persistent host firewall allowlist. Test allowed and denied sources, console recovery and reboot persistence. Dedicated management isolation and the second interface remain separate qualification steps.

### 2.3 Logical architecture

```mermaid
flowchart TD
    admin["Remote administrator"] -->|WireGuard| fw["OPNsense"]
    home["Residential clients"] --> fw
    fw -->|Approved services| core["CORE · AD and private apps"]
    fw -->|Local playback| media["MEDIA · Jellyfin"]
    fw -->|Scoped administration| mgmt["Management"]
    lab["SANDBOX"] -->|Approved pilots only| fw
    publicUsers["Internet viewers"] -.->|Later HTTPS| fw
    fw -.-> proxy["DMZ · reverse proxy"]
    proxy -.->|Through firewall| media
    core -.->|Later scoped sync| cloud["Entra ID"]
```

Arrows show selected requests. Return traffic follows stateful policy. Dotted paths arrive later. Isolated experiments have no uplink. The table below covers all zones.

## 3. Network and security architecture

### 3.1 Zones and trust boundaries

OPNsense routes between VLANs and denies unapproved traffic by default. Limit trunk VLANs to those required. Enforce same-zone isolation at endpoints, switches or APs, or split the zone. Apply the policy to IPv6 as well as IPv4. [LLD §5](04-design-low-level.md#5-network-architecture) defines the addressing and flow rules.

| Zone | Permitted purpose and limits |
| --- | --- |
| Management | Authorized administration of hosts, network devices and monitoring. Deny guest workloads access to management interfaces. |
| VPN | Routed admin peers with per-device permissions. No general LAN access. |
| CORE | Operational AD, DNS and private services. Permit only required flows from approved clients. |
| Residential | Internet and approved applications. Only authorized endpoints use domain services. |
| IoT | Restricted device services and approved egress. Prevent bypass through ISP Wi-Fi. |
| Guest | Internet only, with client isolation. |
| SANDBOX | Scoped pilots only into CORE. Contain experimental DHCP, DNS and identity. |
| Isolated Lab | No-uplink network for destructive guest tests. Use independent hardware for destructive host or network tests. |
| MEDIA | Local playback and later proxy requests. No operational directory access. |
| DMZ | Later public HTTPS termination. Restrict backend access to Jellyfin through the firewall. |
| AUTOMATION | Later privileged execution limited to approved targets and operations. |
| Storage / Cluster | Reserved for qualified dedicated traffic. |

OPNsense provides household DHCP and DNS. Domain members use AD DNS, which forwards external queries to OPNsense. An AD outage affects domain clients while ordinary household DNS can continue.

### 3.2 Administration

Use WireGuard on OPNsense. Assign each device a revocable key and scoped address. Route only approved internal destinations through the tunnel. Ordinary internet traffic exits locally at the client. Enforce access at the firewall even if client routes change.

WireGuard authenticates the device. Require separate service authentication, MFA wherever supported and documented controls for exceptions. Separate standard, privileged and service accounts. Keep management interfaces off the public internet. If inbound access fails qualification, review the trust and access model before adopting any relay or overlay.

Keep physical console access and a secured management port with static addressing and local credentials. Recovery must work without AD, DHCP or gateway routing. A hardened admin VM is optional.

## 4. Compute and storage

### 4.1 Workload admission

Proxmox VE hosts Windows and Linux VMs. Separate guests when privilege, patching or recovery needs differ. Run Docker Compose in role-specific Linux guests. Persist application data outside containers.

The [LLD capacity model](04-design-low-level.md#3-virtualization-workloads-and-capacity) budgets **14 GiB** for the firewall, AD, media and host reserve. At roughly 15.5 GiB usable, only 1.5 GiB remains (about 10%). This falls short of the preferred 20% headroom before additional workloads.

Measure concurrent CPU, usable RAM, disk latency, pool data and metadata, and service health. Reserve FOUNDATION and CORE capacity. Stop discretionary lab workloads first. If limits still fail, reduce concurrency, qualify more capacity or record an approved exception before admission. Avoid deliberate memory overcommit and disk oversubscription. Justify purchases with expected benefit and total cost.

### 4.2 Expansion

Prefer CORE on the primary host and SANDBOX on additional qualified hosts. Placement alone provides no security boundary. Keep hosts standalone unless centralized management justifies shared administrative risk. Qualify CPU, storage, wired communications, cooling and power. Two nodes need a quorum strategy such as an independent QDevice. Larger clusters still need a surviving majority.

Quorum permits cluster decisions. Recovering guests from a lost host also requires accessible data and compute. HA, live migration, shared storage, RAID and Ceph each require separate design and qualification.

### 4.3 Storage

Retain the Acer’s 2 TB HDD with ext4 root and LVM-thin guest storage subject to G-02. Give media a separate virtual data disk and read-only playback access where practical. Both disks can share one physical failure domain. Prefer qualified SSD storage for guests and separate bulk media when available. A NAS is optional.

## 5. Identity and application architecture

### 5.1 Identity and endpoints

| Component | Design |
| --- | --- |
| Microsoft 365 / Entra ID | Retain existing tenant, domain, Business Basic (no Teams) and Entra ID Free. Manage existing accounts in cloud during initial deployment. |
| Operational AD DS | One permanent domain/forest in CORE. Initially one DC with AD-integrated DNS. Support managed Windows clients, OUs, groups, GPOs and PowerShell administration. |
| Identity pilots | Scoped OUs, test accounts and computers for low-risk AD/GPO changes. OUs limit administrative scope. They share domain failure risk. Destructive/domain-wide tests use isolated temporary domains and separate credentials. No synchronization to the real tenant. |
| Hybrid identity (required later) | AD authoritative for scoped synchronized ordinary users. Entra authoritative for cloud-only identities. Password Hash Synchronization supports independent cloud authentication. Exclude privileged, service and test identities by default. Assign paid licenses deliberately. |
| Sync technology | Prefer Entra Cloud Sync subject to supported agent, user and hybrid device capabilities. Evaluate supported alternative if unsuitable. Enable and test device sync separately. Qualify tenant account matching and scoped unlicensed pilot before operational synchronization. |
| Device identity | AD domain join for local management. Hybrid AD/Entra identity required later. Entra join is distinct. Intune enrollment and advanced policies remain optional and licence-dependent. |

Cloud-only privileged and emergency accounts remain independent of AD and sync. Do not use the operational cloud tenant for destructive tests. Local infrastructure outages must not prevent ordinary Microsoft 365 authentication or business email access over a working independent internet connection. Windows licensing and CALs require qualification before permanent operational use.

### 5.2 Applications

| Capability | Selected design |
| --- | --- |
| Local media | Jellyfin in dedicated Linux VM in MEDIA |
| Remote media (required later) | Internet → firewall → HTTPS reverse proxy in DMZ → restricted MEDIA backend |
| Private applications (should) | Separate operational Linux/Windows workloads in CORE |
| Container hosting | Docker Compose inside role-separated Linux VMs |
| Business email and productivity | Existing Microsoft 365 cloud services |

Use independent Jellyfin accounts. Block operational AD access and prohibit directory credential reuse. Trusted private or isolated SANDBOX applications may be used for LDAP/SSO learning. Public media requires verified ISP reachability, TLS, security and sufficient media/upload performance. Prefer direct play on constrained hardware. Qualify transcoding and GPU use before reliance.


## 6. Availability and recovery

| Failure | Impact | Independent response |
| --- | --- | --- |
| Host, system disk or gateway | Loss of routing, VPN and possibly all guests | Restore household internet separately. Use console access and protected configuration. Replacement compute is not guaranteed. |
| Switch or AP | Attached clients lose service | Use physical access and the independent router. No spare assumed. |
| DC or sync agent | Domain services or cloud updates fail | Use supported AD recovery, monitor missed sync and retain cloud-only recovery accounts. |
| WAN | Remote access and local cloud access fail | Use another internet connection for cloud access. Router fallback requires a working ISP. |
| Proxy or library disk | Remote playback or media unavailable | Withdraw ingress or rebuild the library. Restore metadata separately. |
| Monitoring or site | Local alerts may disappear | Independent heartbeat detects silence later. Site loss can destroy local backups until off-site recovery is proven. |
| Git, runner or state backend | Automated changes stop | Keep running services independent. Recover state and reconcile before resuming changes. |

### 6.1 Household continuity

Before cutover, have a nontechnical household member use offline instructions to restore basic internet with the original ISP router in routing mode. Verify cabling, DHCP, Wi-Fi and isolation from protected networks. Target **15 minutes** with a working ISP and router, without privileged credentials. Test return to normal. Remote administration may require on-site help to restore.

### 6.2 Service recovery

1. Retrieve offline instructions, credentials, keys and independent backup media without the host or AD. Qualify replacement hardware if needed.
2. Restore the host, storage and management access. Recover firewall policy and validate segmentation before reconnecting dependent networks.
3. Recover AD and DNS using supported directory recovery procedures. Restore service data, configuration and metadata. Validate identity scope before resuming synchronization.
4. Test functionality and prohibited paths. Compare actual data loss and elapsed recovery time with [LLD §10](04-design-low-level.md#10-backup-and-recovery-architecture). Record misses separately from household fallback.

Protect host and firewall exports, VM and application state, AD recovery material and automation state on independent external storage. Exclude replaceable movies. Snapshots and extra nodes cannot substitute for tested restores. Rotate or disconnect media where recovery objectives permit. A separate physical Proxmox Backup Server is optional. Initial site-loss risk remains accepted until encrypted off-site copies of irreplaceable data meet the 3-2-1 target and pass an independent restore.

After relocation, requalify changed equipment and ISP paths, then reaccept affected services against their recovery targets even when the host stays the same.

## 7. Automation and observability

### 7.1 Change path

1. **Develop in SANDBOX.** Use Terraform or OpenTofu for provisioning and teardown, Ansible for configuration, PowerShell for AD and Windows, and Python or Bash for integration. Package container workloads with Compose.
2. **Validate publicly.** GitHub Actions checks safe inputs without privileged access. Pin dependencies, detect and review updates, and test repeat runs for unintended changes. Validate isolation and recovery before promotion.
3. **Deploy privately.** Approve a pinned revision and rollback reference. Apply reviewed artifacts separately to CORE from an authorized local session or isolated trusted workflow. Never attach a privileged runner to the public repository or promote disposable VMs.
4. **Verify and reconcile.** Record the affected configuration, approval, results and rollback reference in Git or a change record. Reconcile emergency changes and update inventory, IPAM, service dependencies and runbooks.

Separate FOUNDATION, CORE and SANDBOX configuration, credentials, permissions and state. Require encrypted remote state with locking and recoverable history. Backend selection remains open. Publish reviewed designs, code and non-sensitive internal IPAM in the public monorepo. Review combined disclosures and history. Keep secrets, live WAN endpoints, sensitive identifiers and logs, privileged inputs, plans, state and recovery material private.

### 7.2 Observability

Start with service and backup checks under WP-028. Later, use Prometheus, Grafana, Loki and Alertmanager on qualified capacity with supported exporters and functional probes. Track headroom, DNS, authentication, applications, synchronization and backup outcomes. An external service must detect missed heartbeats and notify independently of local monitoring, AD and site connectivity. A missed heartbeat identifies a communication failure without establishing its cause.

Keep Kubernetes and self-service experiments in SANDBOX until separately approved.

## 8. Architecture decisions and review

### 8.1 Why these choices

| Decision | Benefit | Cost or condition for review |
| --- | --- | --- |
| Standalone Proxmox and local disk | Reuses available equipment | Host or disk loss interrupts service. Revisit when measured demand or recovery needs justify expansion. |
| Virtual OPNsense and L2 switching | One policy enforcement point | Host maintenance disrupts routing. Revisit physical separation if fallback proves insufficient. |
| Role-specific VMs with Compose | Independent maintenance and privilege boundaries | Guest overhead limits concurrency. |
| One operational domain and scoped pilots | Real endpoint management with one administrator | Shared domain risk limits experiments. |
| Password hash synchronization | Cloud authentication survives local outages | Requires careful matching, exclusion and device testing. |
| Proxy and independent media accounts | Limits exposure of private identity | Adds TLS maintenance and a second service to recover. |
| Public Git and private execution | Reproducible portfolio with restricted access | Requires publication review and state recovery. |
| External heartbeat | Detects complete site silence | Depends on an independent notification service. |

### 8.2 When to stop

| Before | Required decision or evidence |
| --- | --- |
| Relying on local services | Qualify host and disk, prove independent restore, establish health checks and measure each workload (G-01–03, G-09 where applicable, WP-028). |
| Moving household traffic | Qualify switch, NICs, AP and ISP. Pass VT-012 before VT-011 (G-04–07). |
| Enabling inbound access | Qualify ISP terms, NAT, IPv6, reachability and bandwidth separately for VPN and media (G-10, VT-016/017). Test revoked keys and blocked backend access respectively. |
| Joining or synchronizing identities | Verify Windows and CAL entitlements, tenant compatibility, account matching, hybrid join and independent cloud recovery (G-08, G-11, VT-018). |
| Relying on later controls | Prove external alerts, state recovery, scoped deployment and off-site restore for their respective capabilities (G-12–14, G-17). |

Document 04 owns specifications, 05 risk treatment, 06 sequencing and 07 acceptance. Review annually and after material changes in scope, capacity, location or risk.

### 8.3 Requirements coverage

| Requirement IDs | Architectural coverage |
| --- | --- |
| FR-001, FR-032 | §2, §4 — virtualization and optional common management |
| FR-002, FR-003, FR-005 | §2–3 — segmentation, pilots, isolation and remote administration |
| FR-004 | §1, §7 — authoritative as-built inventory, IPAM and service dependencies |
| FR-006–009, FR-025–031 | §3, §5 — AD, endpoints, hybrid/cloud identity, privilege separation and optional advanced policies |
| FR-010, FR-012–014 | §3–6 — media, persistent data, backup and private applications |
| FR-011 | §1 — retired, photo management excluded |
| FR-015–019 | §4, §7 — repeatable configuration/provisioning, protected Git/CI/CD and containers |
| FR-020–021 | §7 — future Kubernetes and self-service |
| FR-022–024 | §6–7 — monitoring, controlled changes and restoration |
| NFR-001–005 | §2–5, §7 — isolation, privileges, secrets and approved authentication |
| NFR-006–008 | §6 — independent recovery, measured targets and household fallback |
| NFR-009–011 | §7 — idempotence, change records and reviewed documentation |
| NFR-012–014 | §1–2, §4, §6, §8 — capacity admission, rebuild/relocation and justified expenditure |
| CON-001–003, CON-008–010 | §2–4, §6, §8 — qualify available hardware, limited expenditure, no assumed redundancy, relocation and media exclusion |
| CON-004–007 | §1, §5, §6, §8 — existing tenant/license, Windows entitlement and single-operator constraints |

See the [acceptance matrix](07-plan-verification-acceptance.md#7-requirements-traceability) for individual assertions and evidence. Architectural coverage alone does not establish readiness.
