# Deblois Tech — Low-Level Infrastructure Design

**Document:** 04 — Detailed Technical Design  
**Version:** 1.5  
**Date:** January 1, 2027  
**Parent documents:** [Charter](01-definition-charter.md) · [Requirements](02-definition-requirements.md) · [HLD](03-design-high-level.md)  

---

## 1. Purpose and design status

Use this specification to build a qualified Proxmox host and its services. Check [risks](05-design-security-risk.md), [work-package prerequisites](06-delivery-implementation-plan.md#3-dependency-architecture) and [acceptance tests](07-plan-verification-acceptance.md#3-work-package-test-catalogue) before activation. The [inventory](../inventory/) and [verification records](../operations/verification/) describe actual installations.

| Build question | Specification |
| --- | --- |
| Can this guest run here? | [Compute](#3-virtualization-workloads-and-capacity) and [storage](#4-storage-architecture) |
| Which paths may it use? | [Network policy](#56-firewall-policy-and-required-traffic) and [remote administration](#9-remote-access) |
| What must survive failure? | [Recovery targets](#102-recovery-targets-and-retention) and [dependencies](#14-service-dependency-and-failure-boundaries) |
| Where is the evidence? | [Record ownership](#132-documentation-ownership-and-completion) and [requirements](#15-requirements-traceability-review) |

### 1.1 Scope and classifications

| Classification | Purpose | Examples |
| --- | --- | --- |
| FOUNDATION (automation grouping) | Critical shared infrastructure | Hypervisor configuration, firewall, AD, identity synchronization |
| CORE | Operational personal and business services | Microsoft 365, operational AD, Jellyfin, private applications |
| SANDBOX | Experimental and disposable workloads | Test VMs, isolated domains when needed, containers, future Kubernetes |
| Shared management | Operational administration and tooling | Proxmox, monitoring, backup, CI/CD execution |

Each resource has one provisioning owner. For example, dc-01 serves CORE on VLAN 20 but belongs to FOUNDATION state. Never import it into both roots. MEDIA and DMZ support CORE services in separate network zones.

Photo management is excluded. [Document 06 §2](06-delivery-implementation-plan.md#2-delivery-milestones-and-scope) defines initial, later and optional delivery.

## 2. Physical architecture and inventory

### 2.1 Known baseline and qualification requirements

| Boundary | Selected design | Release condition |
| --- | --- | --- |
| Host | Dedicated Acer HW-001, i7-8700, 6 cores / 12 threads, 16 GiB installed | G-01 for host selection. Recheck concurrency for every workload (§3). |
| Storage | One 2 TB SATA HDD (HW-002) for root, guests and media | G-02 before persistent use. Independent recovery media under G-03. |
| Network | Two physical Ethernet interfaces, managed L2 switch, VLAN-aware AP with compatible power | [WP-002](../operations/verification/WP-002-hardware.md) detected one wired controller. Verify both ports, switch, AP and power under G-04–06. |
| ISP | Qualified handoff and independent router fallback | G-07 before cutover. G-10 separately for VPN and public media. |
| Cloud | Existing Microsoft 365 Business Basic (no Teams), Entra ID Free | Validate licensing, matching and tenant features before expanding scope (§7). |

Use the [hardware inventory](../inventory/hardware.md) for candidate upgrades. Count only installed, qualified resources.

### 2.2 Physical connectivity

```mermaid
flowchart TD
    inet["Internet"] --- isp["ISP modem / ONT"]
    isp --- wan["Dedicated physical WAN NIC"]
    subgraph host["Primary Proxmox host"]
        wan --- wb["WAN bridge - no host IP"]
        wb --- fw["OPNsense VM"]
        fw --- lb["VLAN-aware LAN bridge"]
        lb --- lan["Dedicated physical LAN NIC"]
        lb --- guests["VMs in assigned VLANs"]
        hostdisk["Qualified system/VM disk"] --- guests
    end
    lan ---|"802.1Q trunk"| sw["Managed L2 switch"]
    sw --- pc["Wired clients"]
    sw --- ap["VLAN-aware Wi-Fi AP"]
    ap -.- clients["Wireless clients"]
    sw -.- nodes["Optional additional hosts"]
    host -.- backup["Independent external backup HDD"]
    inet -.- cloud["Microsoft 365 / Entra ID"]
```

OPNsense is the primary residential and infrastructure router. Prefer an ISP bridge or passthrough configuration; if unavailable, evaluate double NAT, address overlap, inbound connectivity and a supported alternative. Existing ISP Wi-Fi is not an uncontrolled parallel route into the managed LAN. Use a managed L2 switch; a qualified L3-capable switch can operate in L2 mode. No inter-VLAN routing is delegated to the switch initially.

The AP bridges SSIDs onto VLANs and is powered by its supported adapter or a compatible PoE injector. Reuse existing equipment if it meets requirements; measure idle consumption before buying a replacement purely for energy savings.

### 2.3 Availability and expansion

The host and its disk are single points of failure for routing, VPN and guests. Use [household fallback](#58-household-continuity-path) during extended outages. Microsoft 365 remains accessible over another working connection.

Additional hosts are optional. Prefer CORE on reliable primary compute and SANDBOX on additional qualified compute where practical; placement is not the security boundary. A larger server may replace or supplement the desktop after qualification. Start standalone; a two-node cluster needs an independent quorum strategy (such as a QDevice) or should remain standalone. Three or more nodes still require majority quorum, qualified wired networking and suitable storage/recovery. Do not assume HA, Ceph, shared storage, live migration or automatic failover. Destructive cluster experiments belong in separate disposable infrastructure.

## 3. Virtualization, workloads and capacity

### 3.1 Host and guest standards

Proxmox VE runs directly on the host. Do not install general applications on the hypervisor. Use KVM VMs for security boundaries and Windows; run Docker/Compose inside Linux VMs, separated by role and network. Use supported stable OS releases, appropriate virtual hardware/drivers, QEMU guest agent where supported, and documented OS licensing. Ubuntu Server LTS is the proposed Linux baseline; exact release and Windows Server edition/version remain qualification items.

VM identity is independent of physical placement. Names use role plus sequence number (`dc-01`, `app-01`, `lab-win-01`). VM IDs are unique within the management domain; allocation ranges are conventions, not access controls.

| ID range | Classification |
| --- | --- |
| 100–199 | Foundation |
| 200–299 | Operational applications |
| 300–399 | DMZ services |
| 400–499 | Management and automation |
| 500–799 | SANDBOX |
| 900–999 | Templates |

### 3.2 Target VM specifications

These are proposed allocations. Count attached data volumes separately. VM IDs indicate role only. Check the [guest inventory](../inventory/virtual-machines.md) for collisions and existing disks.

| VM ID | Hostname | Network | vCPU | RAM | OS disk (GiB) | Availability class |
| ---: | --- | --- | ---: | ---: | ---: | --- |
| 100 | fw-01 | WAN + LAN trunk | 2 | 4 | 32 | Always on when gateway in service |
| 110 | dc-01 | CORE | 2 | 4 | 80 | Always on when AD in service |
| 120 | sync-01 | CORE, restricted control-plane access | 2 | 4 | 80 | Always on when hybrid sync enabled |
| 200 | media-01 | MEDIA | 2 | 4 | 40 | Operational when deployed |
| 210 | app-01 | CORE | 2 | 4 | 40 | Future private applications |
| 300 | proxy-01 | DMZ | 1 | 1 | 16 | Required for published media |
| 400 | mon-01 | MANAGEMENT | 2 | 4 | 64 | Operational when deployed |
| 410 | runner-01 | AUTOMATION | 2 | 2 | 32 | On demand / scheduled availability |
| 420 | paw-01 | Restricted MANAGEMENT | 2 | 4 | 64 | Future; on demand |
| 500 | lab-win-01 | SANDBOX | 4 | 4 | 64 | Manual |
| 510 | lab-docker-01 | SANDBOX | 2 | 2 | 32 | Manual |
| **Total** | | | **23** | **37** | **544** | All listed guests |

Use 4 GiB as the initial firewall budget and test actual throughput. For sync-01 qualify the agent against a supported domain-joined full Windows Server installation and increase memory if required (§19).

Reserve 2 GiB provisionally for the host. Include actual host overhead, templates, snapshots, logs and data disks in admission. Avoid RAM overcommit and preserve about 20% headroom where practical.

| Concurrent resource scenario | Guest RAM + 2 GiB host reserve | Assessment |
| --- | ---: | --- |
| Firewall and AD | 10 GiB | 5.5 GiB remaining at 15.5 GiB usable |
| Firewall, AD and media | 14 GiB | 1.5 GiB remaining at 15.5 GiB usable (~10%). Below preferred headroom. Apply G-09 before admission. |
| All listed guests | 39 GiB | Not feasible on 16 or 32 GiB without reducing concurrency |
| All listed guests on possible 64 GiB host | 39 GiB | 25 GiB nominal remaining, subject to actual overhead and host qualification |

**Admission rule.** Subtract measured host needs and concurrent guest commitments from usable RAM. At 15.5 GiB, a 20% reserve leaves 12.4 GiB for host and guests. The 14 GiB scenario exceeds that budget by 1.6 GiB. Stop discretionary workloads, reduce validated demand or qualify capacity. Record and approve any exception with scope, justification and retest trigger. Never go below supported minima.

Initially budget up to 12 concurrent guest vCPUs on six cores. Test under representative concurrent load. Investigate sustained CPU or RAM use above roughly 80%, swapping, disk latency or degraded service. Record the workload mix, duration, readings and pass or exception in G-09 where applicable. Reassess after changes.

### 3.3 Templates and cloning

Maintain minimal, versioned Linux and Windows base templates. Include the OS, necessary drivers, guest agent and cloud-init support where applicable. Generalize Windows with Sysprep and prepare unique Linux machine IDs and SSH host keys. Assign hostname, network configuration, credentials and service roles at provisioning/configuration time. No embedded passwords, private keys or domain-joined identities.

Use full independent clones for durable operational workloads where templating is appropriate. Install OPNsense independently or use an approved generalized base; never clone a configured domain controller or firewall as a generic template. Use linked clones for disposable SANDBOX and testing workloads on supported LVM-thin storage. Protect the base image while linked children depend on it. A full clone still shares the physical storage failure domain.

### 3.4 Runtime startup and shutdown dependencies

```mermaid
flowchart TD
    pve["Proxmox and local storage"] --> net["Linux bridges and virtual NICs"]
    net --> fw["OPNsense"]
    fw --> dc["AD and DNS"]
    fw --> media["Jellyfin backend"]
    dc --> sync["Entra synchronization"]
    media --> proxy["HTTPS reverse proxy"]
    fw --> mon["Monitoring"]
    net --> mgmt["Local management access"]
    fw -.-> lab["SANDBOX - manual"]
```

| VM | Runtime startup order | Provisional delay after start | Automatic start |
| --- | ---: | ---: | --- |
| fw-01 | 10 | 60 s | Yes |
| dc-01 | 20 | 90 s | Yes if deployed |
| sync-01 | 30 | 30 s | Yes if deployed |
| media-01 | 40 | 60 s | Yes if deployed |
| app-01 | 45 | 30 s | Yes if operational |
| proxy-01 | 50 | 0 s | Yes if published |
| mon-01 | 55 | 0 s | Yes if deployed |
| runner-01 / paw-01 / SANDBOX | 60+ | N/A | No by default |

Start only admitted guests. Delays sequence boot attempts. Verify routing and DNS before dependent transactions, AD discovery and time before sync, and the expected library mount and authenticated playback before enabling proxy traffic. Keep failing services out of rotation. Shut down dependents first and the firewall last.

### 3.5 Snapshots and rollback

Use short-lived snapshots before appropriate significant changes, normally 24–72 hours, and monitor thin-pool growth. Avoid indefinite retention. Snapshots are not backups. For AD, use supported application-aware/system-state recovery; do not treat arbitrary old hypervisor snapshots as routine rollback. For a virtualized DC, validate VM-Generation ID behavior and Microsoft's supported recovery conditions. Directory restore must account for changed passwords, computer trust, directory replication and synchronized cloud identities.

## 4. Storage architecture

### 4.1 Media placement

Retain the Acer EFI, ext4 root, swap, LVM-thin pool and free VG reserve. Guest OS and media disks share one physical failure domain. The [storage record](../systems/proxmox-storage.md) owns current sizes. The SSD example below applies only to a qualified tiered replacement.

| Storage layer | Technology / proposed allocation | Use |
| --- | --- | --- |
| SSD root | ext4, 80 GiB | Hypervisor OS and appropriate local data |
| SSD swap | 10 GiB | Emergency host paging; not capacity substitute |
| SSD VM pool | LVM-thin, approximately 800 GiB | Guest OS and performance-sensitive service disks |
| SSD remainder | Approximately 40 GiB nominal before partition/metadata overhead | Unallocated flexibility |
| Bulk HDD | ext4, separate Proxmox directory storage `bulk-local` | Replaceable media disk |
| Backup target | Separate external HDD, capacity/filesystem TBD | Protected recovery copies |

A decimal 1 TB SSD provides about 931 GiB before partitioning and metadata. Adjust the example to actual usable capacity. G-02 covers the selected system disk. G-03 covers independent recovery storage.

### 4.2 Capacity and disk ownership

Track virtual commitments separately from physical consumption. Subtract all assigned logical disks and planned growth reserve from pool capacity before allocating another disk. Count stopped guests. Do not count free VG space as pool capacity or assume thin allocation removes commitments.

| Higher of data or metadata usage | Response |
| --- | --- |
| Below 70% | Continue monitoring. Check projected growth before admission. |
| 70% to below 80% | Investigate growth and estimate time to exhaustion. |
| 80% to below 90% | Defer discretionary allocations and schedule remediation. |
| 90% or more | Treat as critical. Stop discretionary growth, protect active writes and verify recovery before intervention. |

Missing or invalid readings mean unknown capacity. Recheck before admission. [WP-005](../operations/verification/WP-005-storage.md) records the staged layout and threshold tests.

**WP-015 disk handoff.** The [VM record](../inventory/virtual-machines.md) identifies a prepared 1,024 GiB ext4 disk on VM 501. Do not allocate a second library or retire the fixture with that disk attached.

1. Verify the current owner, volume ID, filesystem UUID, expected contents and backup flags. Unmount the volume safely and stop both guests. Stop on any mismatch.
2. Reassign the existing disk to media-01 (target VM 200) using supported host controls. Preserve the filesystem. Verify a single owner, mount by UUID at `/srv/media` and expose `/media` read-only to Jellyfin.
3. Gate application start on the expected filesystem and readable content. A missing or wrong mount must prevent scans and writes to the underlying OS directory. Protect configuration, database and metadata separately. Exclude only replaceable library data (`backup=0`).
4. After reboot verify persistence, read-only access, backup scope and restoration of protected data. Update inventory and the system record before fixture retirement. On failure stop the service, unmount and restore the recorded single-owner mapping before retrying. Never format the disk to resolve an identity mismatch.

## 5. Network architecture

### 5.1 Physical and virtual interfaces

| Component | Proposed role |
| --- | --- |
| Verified WAN port → vmbr1 | Dedicated WAN bridge. No host IPv4 or IPv6 address, unrelated guests or LAN switch path. |
| Verified LAN port → vmbr0 | VLAN-aware bridge. Host management on tagged VLAN 10 after migration. |
| Firewall virtual NICs | Dedicated WAN attachment and LAN VLAN trunk |
| Other VM NICs | Access-equivalent attachment with assigned VLAN tag; no arbitrary trunk access |
| Wireless NIC | Unused by hypervisor |

**Staging to target.** WP-004 uses a persistent host allowlist on the existing LAN. Keep the ISP router serving the household. With console access confirmed, map actual ports by link tests, record the last working configuration and isolate staging DHCP. Do not attach a live WAN until G-05 passes. During WP-009 prove tagged management and emergency access, then remove temporary management access and retest after reboot. If access fails, isolate the new path and restore the previous bindings from console. Production cutover remains WP-011.

### 5.2 Logical address plan

The addresses below are illustrative RFC 1918 design allocations, not verified IPAM or a requirement to renumber. Record reviewed actual internal infrastructure addresses in `inventory/ipam.md` as they are assigned; a design example is never evidence of deployment. All gateway addresses are `.1` on the respective OPNsense interface. Validate overlaps with ISP, remote networks and VPN routes. `/24` is chosen for ease of administration and expansion rather than address conservation.

| VLAN | Zone | IPv4 subnet | Status |
| ---: | --- | --- | --- |
| 10 | MANAGEMENT | 10.77.10.0/24 | Required |
| 20 | CORE | 10.77.20.0/24 | Required |
| 30 | SANDBOX | 10.77.30.0/24 | Required |
| 40 | RESIDENTIAL | 10.77.40.0/24 | Required |
| 50 | IOT | 10.77.50.0/24 | Required design |
| 60 | GUEST | 10.77.60.0/24 | Required design |
| 70 | STORAGE | 10.77.70.0/24 | Reserved |
| 80 | CLUSTER | 10.77.80.0/24 | Reserved |
| 90 | DMZ | 10.77.90.0/24 | Required for public media |
| 110 | MEDIA | 10.77.110.0/24 | Restricted application backend |
| 120 | AUTOMATION | 10.77.120.0/24 | Restricted execution zone |
| N/A | VPN | 10.77.100.0/24 | Routed tunnel subnet, not a physical VLAN |

IPv6 is a qualification item. If enabled, implement equivalent default-deny and service controls for IPv6, including WAN management isolation and guest segmentation; if not implemented, prevent unintended IPv6 forwarding and advertisements rather than assuming IPv4 firewall rules cover it. An unused native VLAN and trunk/tagging policy are defined per supported equipment; no operational traffic on VLAN 1.

### 5.3 Address assignment and IPAM

Use static addresses for LAN gateway interfaces, hypervisors, switches, DCs and operational servers; WAN assignment depends on ISP. Use static or reserved addresses for APs, reservations for domain clients or approved admin endpoints where necessary, and dynamic DHCP for ordinary clients, guests and disposable VMs. An IP address is not proof of device identity.

| Host address range | Convention |
| --- | --- |
| .1 | Gateway |
| .2–.19 | Network infrastructure |
| .20–.49 | Foundational services |
| .50–.99 | Applications and explicit reservations |
| .100–.199 | Dynamic DHCP where required |
| .200–.254 | Reserved capacity |

Reserve MANAGEMENT .99 exclusively for emergency access. Do not allocate it to another endpoint. No DHCP pool on static-only zones.

| Zone | Proposed host addresses (last octet) |
| --- | --- |
| MANAGEMENT | sw-01 .2, pve-01 .10, mon-01 .50, emergency client .99 |
| CORE | dc-01 .20, sync-01 .21, app-01 .50 |
| DMZ / MEDIA / AUTOMATION | proxy-01 / media-01 / runner-01 each use .50 in their own subnet |

Check [IPAM](../inventory/ipam.md) before assignment. Record subnet, VLAN, hostname, address, assignment method and status there. Record physical port roles in [switch inventory](../inventory/switch-ports.md). Keep personal identifiers and sensitive recovery details private.

### 5.4 DNS, DHCP and time

OPNsense provides DHCP and general DNS via Unbound. AD-integrated DNS is authoritative for `ad.example.org`; domain members use only AD-capable DNS resolvers. AD forwards non-authoritative queries to OPNsense. Do not configure public DNS as a secondary resolver on domain members. Non-domain devices use OPNsense, avoiding dependency on AD for ordinary household internet.

Where Residential contains both types of clients, default DHCP options point to OPNsense; approved domain clients receive AD DNS via per-client policy or documented endpoint configuration. Validate the selected DHCP implementation's per-client options. Do not silently assign AD DNS to the whole household. Publish the internal media record on the local resolver and confirm that AD DNS clients resolve it through forwarding. Keep it outside the AD-authoritative zone or maintain an explicit matching AD record. Scope VPN DNS to approved names. Public authoritative DNS remains externally hosted; do not publish internal AD records. Avoid forwarding loops. Configure trusted external time for the domain PDC emulator and domain hierarchy for members; ensure foundational host/firewall time does not depend circularly on AD.

### 5.5 Switching and wireless

| Link | Port type / allowed network |
| --- | --- |
| Primary Proxmox LAN | Trunk, required VLANs only |
| Optional host | Trunk, role-required VLANs only |
| Residential wired client | Access VLAN 40 |
| Wired smart TV | Access VLAN 50 |
| AP uplink | Trunk for required SSID VLANs and approved management VLAN |
| Emergency access | Physically protected access port, VLAN 10 |
| Unused | Administratively disabled |

| Proposed SSID | Network | Client category |
| --- | --- | --- |
| Deblois | RESIDENTIAL | Trusted laptops and managed workstations |
| Deblois-IoT | IOT | Smart TV and other limited-trust devices |
| Deblois-Guest | GUEST | Visitors and internet-only personal devices |

Prefer WPA2/WPA3 as supported, guest client isolation, unique secure wireless credentials, and nonpublic AP administration. A guest VLAN alone does not block traffic between clients on that VLAN; AP and switch isolation controls must be validated. The AP uses a supported separate power supply/injector. No mandatory subscription is assumed.

### 5.6 Firewall policy and required traffic

OPNsense is the stateful gateway for inter-zone flows. Deny by default; permit explicitly approved initiators, destinations, ports and protocols. Established response traffic follows connection tracking. Intra-VLAN traffic may bypass routed policy: use endpoint firewalls, restricted service binding and separate zones where required. No broad CORE-to-SANDBOX or SANDBOX-to-CORE allow rules. Log denied and security-relevant flows at a rate appropriate to resources.

Use named aliases scoped by role, source and destination. Maintain actual membership in reviewed configuration. Omit inactive permits. Apply local service rules before broad internet access, restrict internet rules to external destinations and deny unlisted initiations. Enforce equivalent restrictions on same-zone hosts.

| Initiator | Destination | Allowed service / design constraint |
| --- | --- | --- |
| Approved admin device or VPN peer | Assigned host | Only approved management endpoints, e.g. Proxmox TCP 8006 or SSH TCP 22 where enabled. Require service authentication and supported MFA. |
| Approved domain client or scoped pilot | Designated DC | Required subset of the AD table below. Limit pilots by source and duration. |
| AD DNS | OPNsense resolver | TCP/UDP 53 for forwarded queries |
| DHCP clients | Local OPNsense interface | DHCPv4 UDP 68 → 67 including initial discovery on enabled segments |
| Non-domain LAN clients and non-domain servers | OPNsense resolver | TCP/UDP 53 for general DNS. Exclude domain members. |
| Approved VPN peers | Assigned internal resolver | TCP/UDP 53 for approved split DNS only. No general AD access. |
| PDC emulator, firewall and host | Approved independent time sources | UDP 123. Domain members follow AD time. |
| Residential | Internet | Household egress after local restrictions. No implicit access to protected zones. |
| Guest / IoT | Internet | Approved internet egress only. Block internal destinations except explicit services here. Isolate Guest clients. |
| Approved Residential playback devices | media-01 | WP-015 and private rollback only, local HTTPS TCP 8920 with a trusted certificate. No direct HTTP or WAN publication. |
| Approved Residential playback devices | proxy-01 | During WP-017 validate HTTPS TCP 443, then retire the direct rule before acceptance. No private Guest or IoT permit by default. |
| WAN | OPNsense | Approved WireGuard UDP listener after WP-016 qualification and required network control traffic only |
| WAN | proxy-01 | WP-017 only, TCP 443. Permit TCP 80 only for an approved redirect or certificate challenge. |
| proxy-01 | media-01 | Single approved upstream only. Prefer verified HTTPS TCP 8920. Document any restricted HTTP TCP 8096 exception and its exposure. |
| MEDIA / DMZ | AD or management interfaces | Deny. No operational directory dependency. Use scoped monitoring pulls instead of broad return access. |
| Sync agent | Microsoft cloud / designated DC | Documented outbound endpoints and AD dependencies only |
| Monitoring collector | Managed targets | Approved exporter/API/SNMP probes using scoped identities |
| Approved log sources | Dedicated ingestion endpoint | Authenticated protected transport on the selected port only. No access to administrative listeners. Use collection by pull if the exception cannot be isolated. |
| Automation runner | Assigned management targets | Scoped Proxmox API, SSH/WinRM and required endpoints; separate privilege boundaries |
| Operational servers | Internet | Required updates, certificates, metadata, sync and approved service egress only |
| SANDBOX | Internet | Approved outbound access; isolated test networks may have no external routing |
| Any other source | Any unlisted destination or service | Deny and log relevant failures |

Typical Windows AD port dependencies (verify for actual services and roles):

| Protocol | TCP | UDP |
| --- | --- | --- |
| DNS | 53 | 53 |
| Kerberos | 88 | 88 |
| NTP | — | 123 |
| RPC endpoint mapper | 135 | — |
| LDAP / DC discovery | 389 | 389 |
| SMB | 445 | — |
| Kerberos password change | 464 | 464 |
| Dynamic RPC (modern Windows defaults) | 49152–65535 | — |
| Additional role-dependent services | 636, 3268/3269, 9389 as applicable | As documented |

Restrict broad AD dynamic RPC ports by source/destination and verify the complete application dependency set. Do not use this abbreviated list as an exhaustive production ruleset. SANDBOX may access the operational DC only through approved pilot-client exceptions; destructive tests use a separate isolated environment.

### 5.7 Emergency management

Provide a physically secured switch access port in MANAGEMENT. Reserve a local static emergency address (proposed 10.77.10.99/24) outside dynamic allocation. Same-VLAN switching permits direct hypervisor access without routing, DHCP or DNS if the switch and host management plane still function. Use independent local credentials. If the network configuration or hypervisor is unavailable, use the physical console. A disabled emergency port must be locally recoverable; do not rely on a failed firewall to enable it. This is in-band break-glass, not true remote hardware out-of-band management.

### 5.8 Household continuity path

```mermaid
flowchart LR
    inet["Internet / ISP handoff"] --> router["Original ISP router"]
    router --> clients["Household devices only"]
    host["Failed or isolated Proxmox host"] -.-> protected["Protected VLANs remain isolated"]
```

Retain the original ISP router in a recoverable routing configuration. Label cables and keep an illustrated offline guide. Test DHCP, Wi-Fi and internet with a nontechnical participant and no privileged credentials. Keep protected VLANs disconnected. Target 15 minutes with a working ISP and router. Rehearse return to normal before cutover. Time full recovery separately.

## 6. Active Directory and endpoint identity

### 6.1 Domain configuration

| Parameter | Design |
| --- | --- |
| Forest / domain | ad.example.org |
| NetBIOS | DEBLOIS |
| Alternative user UPN suffix | example.org |
| DC | dc-01, VM 110, CORE |
| DNS | AD-integrated; internal zone private |
| DC count | One initially; future additional qualified DC optional |
| AD Sites and Services | One initial site, relevant subnet mappings maintained |
| Windows licensing | Supported, appropriately licensed production Server and applicable CALs; unresolved |

Treat example.org names as placeholders. Confirm control of the real namespace, verified UPN suffix and internal DNS delegation or resolution before promotion. One operational forest/domain is approved for everyday and low-risk pilot learning. OU scope is not an independent security boundary; domain administrators and domain-wide policies can affect the whole domain. Test only scoped changes on pilot objects. Schema, replication, trust, destructive GPO and identity-security experiments require a separate temporary isolated domain or nested lab with distinct credentials and no tenant sync. This satisfies the revised FR-003 design intent; the residual shared-domain exposure remains and must be tested.

### 6.2 Organizational units and policies

```mermaid
flowchart TD
    domain["AD domain"] --> org["Deblois Tech OU"]
    domain --> dc["Domain Controllers - built-in OU"]
    org --> users["Users"]
    org --> ws["Workstations"]
    org --> srv["Servers"]
    org --> grp["Groups"]
    org --> lab["Sandbox"]
    org --> disabled["Disabled Objects"]
    users --> std["Standard Users - sync scope"]
    users --> adm["Administrative Accounts"]
    users --> svc["Service Accounts"]
    ws --> win["Windows"]
    srv --> winserv["Windows"]
    srv --> linserv["Linux where applicable"]
    grp --> sg["Security Groups"]
    lab --> tu["Test Users"]
    lab --> tw["Test Workstations"]
    lab --> ts["Test Servers"]
```

Maintain modular GPOs for workstation/server security baseline, updates, controlled local administrator membership, Windows LAPS, audit logging and sandbox policy testing. Apply to appropriate OUs with validated security filters; keep DC policies distinct and tightly controlled. Avoid conflicting settings and broad domain-root links for experiments. Use supported Windows editions for AD domain join.

### 6.3 Authorization and privileged accounts

Use separate standard, administrative, service and emergency identities. Separate cloud privileged accounts from synchronized on-prem accounts. Use dedicated directory/control-plane administration for AD and sync services; member-server/workstation accounts must not automatically receive Domain Admin rights. Use dedicated administrative endpoints or appropriately isolated privileged sessions, local recovery credentials, MFA where supported and unique credentials.

Use AGDLP (accounts → global role groups → domain-local resource groups → permissions) for AD resource access. Candidate role groups: `GG-IT-Directory-Admins`, `GG-IT-Server-Admins`, `GG-IT-Workstation-Admins`, `GG-Engineering-Users`, `GG-Sandbox-Users`, `GG-Automation-Operators`; VPN group only if a future identity-integrated solution needs it. Explicitly delegate only required rights. Directory/admin groups are not automatically equivalent to built-in Domain Admins.

A future `paw-01` (VM 420) provides a dedicated Windows 11 Pro administrative environment, with 2 vCPU, 4 GiB RAM and a minimum 64 GiB OS disk, subject to valid licensing, supported platform requirements and measured capacity. Restrict access to trusted endpoints and approved management services; no everyday browsing, personal email or gaming. Use separate directory and member-system privilege scopes; retain independent local break-glass. This VM is not equivalent to a physically independent PAW and inherits hypervisor and endpoint compromise risk.

Service accounts are role-specific, noninteractive unless required, and minimally privileged. Prefer gMSAs where supported, secure credential storage, and restricted delegation. Windows LAPS protects individual local administrator passwords. Separate daily-use and privileged credentials, and maintain independent local emergency accounts on systems that must be recoverable when AD fails.

## 7. Microsoft cloud and hybrid identity

### 7.1 Source of authority and sync

```mermaid
flowchart LR
    std["AD standard users and approved devices"] --> agent["Entra Cloud Sync agent"]
    agent --> entra["Microsoft Entra ID"]
    entra --> m365["Microsoft 365 services"]
    admin["Independent cloud-only admins"] --> entra
    test["Lab / privileged / service identities"] -.-> excluded["Excluded by default"]
```

Start with one explicitly scoped, unlicensed pilot. After G-11 and pilot verification, admit only reviewed ordinary users from the operational Standard Users OU. AD owns those identities. Exclude privileged, service and disposable accounts. Scope groups and devices separately. Review removals before changing scope, enable available deletion safeguards and alert on drift. Keep writeback off initially. Destructive cloud tests require an isolated tenant.

Prefer Entra Cloud Sync with password hash synchronization on a supported, hardened domain member using the supported agent identity. Qualify device synchronization separately for hybrid join. Evaluate Entra Connect Sync if required. No public inbound AD or agent access. An outage delays changes while existing cloud credentials continue to work.

The existing paid mailbox is a protected operational dependency. Validate UPN, proxy addresses, source anchor/matching behavior and privilege status; do not create duplicate cloud accounts or overwrite the existing identity blindly. Keep independently managed cloud-only administrator and emergency access identities, preferably two independent emergency accounts where practical; apply Microsoft-recommended strong authentication and monitor their use. Secure access to tenant and public DNS management independently from the local domain.

### 7.2 Licensing and endpoints

Cloud identity synchronization and Microsoft 365 subscription assignment are separate. Standard users may have Entra Free identities without paid Microsoft 365 seats. Paid licences are assigned explicitly through Microsoft 365 administration when needed; no automatic purchase. Group-based licensing or Graph-based assignment is optional, subject to current licence prerequisites and available purchased seats. Confirm Windows Server core/CAL or other applicable licensing and supported Windows client editions before production use; evaluation editions are for permitted evaluation, not permanent production.

| Device capability | Design priority |
| --- | --- |
| AD domain join / Group Policy | Required for managed Windows clients |
| Entra hybrid device identity | Required long-term; validate agent and client prerequisites |
| Cloud-only Entra join | Distinct alternative for future use cases |
| Intune Windows, iOS/iPadOS and Android management | Optional, licence-dependent |
| Conditional Access / advanced Entra policies | Optional, licence-dependent |

Intune MDM/MAM is not assumed to be covered by Business Basic. Evaluate cost and management responsibility before enabling. Test mobile policies on authorized test devices; do not apply destructive enrollment or wipe policies to personal devices without consent. Distinguish hybrid join from Intune enrollment and avoid GPO/MDM conflicts.

## 8. Application and public service design

### 8.1 Jellyfin

Run Compose on media-01 in MEDIA. Pin a supported image, inject secrets privately and use a nonprivileged container with no Docker socket. Apply [disk ownership and mount checks](#42-capacity-and-disk-ownership). Use independent local Jellyfin accounts with unique credentials. Do not connect production Jellyfin to AD. Test directory integration in an isolated lab with disposable identities.

| Phase | Entry point | Required controls |
| --- | --- | --- |
| WP-015 local | Approved Residential clients → internal media name → media-01 TCP 8920 | Enable native HTTPS explicitly. Provision a matching certificate trusted by each client and test renewal. Use internal DNS only. Keep WAN ingress closed. |
| WP-017 published | Internet → firewall TCP 443 → proxy-01 in DMZ → single MEDIA upstream | Qualify G-10 separately. Use trusted public TLS, explicit proxy identity, forwarded headers, WebSockets, login throttling and redacted logs. Restrict egress and patch both VMs. |
| Transition | Approved local clients → proxy-01 TCP 443 through split DNS | Verify local playback before removing the direct client permit. Retest denial of direct access. Retain a tested local DNS and certificate configuration for rollback. |
| Rollback | Withdraw WAN forwarding first | Restore the scoped WP-015 path and local DNS, verify playback and check WAN denial. Keep publication disabled until retested. |

Use a controlled DNS name in place of `media.example.org`. If client trust or routing fails, keep that path disabled. Never publish native backend ports. Caddy is preferred, NGINX is an alternative. If inbound service is unavailable, keep media local. Prefer direct play. Measure upload and transcoding under expected concurrency before relying on GPU acceleration.

### 8.2 Future application platform

Private applications and Docker services reside in CORE or additional restricted zones as justified. Use independent VMs for incompatible trust levels, OS dependencies or availability needs. Develop Kubernetes and self-service provisioning in SANDBOX; the Kubernetes topology, distribution and platform portal are not yet selected. Do not use experimental orchestration as a dependency of critical operational services until separately validated. Promote configuration and artifacts, not disposable stateful guests.

## 9. Remote access

WireGuard on OPNsense is the preferred remote administrative access. The VPN uses a separate routed address range (10.77.100.0/24) with split tunneling; only approved internal destinations route through the home connection. Ordinary internet browsing uses the remote client's local network. Use `vpn.example.org` and dynamic DNS if needed. Listener port is a private configuration item.

```mermaid
flowchart TD
    laptop["Remote admin device"] -->|"Encrypted split tunnel"| fw["WireGuard / OPNsense"]
    laptop -->|"Ordinary browsing"| internet["Public internet"]
    fw -->|"Explicit permissions"| management["Management and approved hosts"]
    fw -.-> deny["Other networks denied by default"]
```

Assign unique device keys and a distinct tunnel address per peer. Restrict peer source addresses on the gateway. On clients route only assigned internal destinations, including approved DNS if needed. Firewall rules must still deny other destinations when a client adds routes. Use scoped DNS for approved names. Test external access, key revocation and local recovery (VT-016). WireGuard keys provide device authentication. Require separate service authentication, MFA wherever supported and controls for lost devices. Keep management off WAN. Review relay trust separately if inbound access fails. Host or gateway loss requires local recovery.

## 10. Backup and recovery architecture

### 10.1 Backup target and scope

An independent external HDD is the baseline. It is physically separate from primary disks, but when attached shares host, power, location and possible compromise risks. A physical Proxmox Backup Server (PBS) is optional. WP-027 requires encrypted off-site recovery for irreplaceable data whether or not PBS is deployed (3-2-1 target). Initial site-loss risk is accepted. Protect AD recovery data, service configuration, source and state recovery copies and independent decryption material; exclude replaceable media and disposable guests. Do not host the sole backup datastore on the same disk or VM infrastructure it is intended to recover.

```mermaid
flowchart LR
    primary["Primary Proxmox and guests"] --> usb["Independent external backup HDD"]
    primary -.-> pbs["Optional independent PBS"]
    primary -.->|WP-027| offsite["Required later · encrypted off-site copy"]
    offsite -.-> recovery
    git["Reviewed Git and protected remote IaC state"] -.-> recovery["Independent configuration recovery"]
    usb --> recovery
```

Back up VM OS/service state, relevant Proxmox configuration (including network and storage definitions), OPNsense protected configuration export, application data, AD-supported system-state recovery material and IaC state versions. Do not assume a VM snapshot constitutes application-consistent recovery. Protect access to backup data and independent credentials; encryption keys and recovery instructions must be retrievable even when AD or Proxmox is unavailable. Document recovery material in private storage. If a removable drive is disconnected, an automated daily backup cannot succeed without access to an appropriate target; the RPO requires a workable attachment/rotation strategy and failed-backup alerting. A single attached drive is not ransomware-resistant or site-disaster protection.

### 10.2 Recovery targets and retention

RPO measures allowable data loss. RTO measures time from disruption to restored function, including dependent systems. Record resource assumptions and any excluded waiting time. [Document 07 §6](07-plan-verification-acceptance.md#6-recovery-verification-and-operational-admission) defines evidence.

| Component | Design backup frequency | Retention target | RPO | RTO |
| --- | --- | --- | --- | --- |
| Active Directory | Daily; supported application-aware method | 14 daily | 24 h | 1 week |
| Proxmox configuration | Daily + significant changes | 14 daily | 24 h | 1 week |
| OPNsense configuration | Daily + significant changes | 14 daily | 24 h | 24 h |
| Basic household internet via ISP fallback | Preserve independent router recovery instructions | Current tested guide | N/A | 15 min target, conditional on working ISP/router |
| Jellyfin config and persistent metadata | Daily | 7 daily | 7 days | 1 week |
| Automation configuration | Approved changes in Git | Version history | Last approved change | 1 week |
| Terraform state | Each successful state write | Versioned protected backend | Last successful write | 24 h |
| Replaceable movie files | None | None | Data loss accepted | 1 week best effort, not a guarantee |
| Proxy, monitoring, sync, runner and future private app data | Config in Git plus appropriate VM/service backup | Set per service before reliance | Define before operational acceptance | Define before operational acceptance |

**Restore order.** Retrieve independent keys and backups → restore compute, storage and management → validate firewall isolation → recover AD/DNS where needed → restore dependent services and check transactions. The 24-hour gateway target includes the minimum host rebuild despite the one-week full configuration target. Report a miss if compute is unavailable. ISP fallback does not stop the gateway clock.

Size backups against protected bytes, change rate and retention. If VM 501 is the restore fixture, place proof data on its included OS disk. Verify library exclusion in the backup manifest. A restore of scsi0 proves nothing about scsi1. Never attach the live library to a rehearsal clone.

## 11. Monitoring and observability

### 11.1 Architecture

Use an internal dedicated monitoring VM with Prometheus (metrics), Grafana (dashboards), Loki (logs), Grafana Alloy (log/telemetry collection) and Alertmanager (alerts). Collect via supported Node Exporter, Windows Exporter, SNMP Exporter, Proxmox API exporter, Blackbox Exporter and selected functional scripts. Exact exporter implementations, versions and supported permissions are qualification details. Use restricted credentials, protected network access and secure transport where supported. Monitoring is not a domain-admin identity or a general-purpose automation runner.

```mermaid
flowchart TD
    targets["Proxmox / Windows / Linux / network devices"] --> metrics["Exporters and API metrics"]
    targets --> logs["Log collectors"]
    probes["Black-box and functional probes"] --> prom["Prometheus"]
    metrics --> prom
    logs --> loki["Loki"]
    prom --> graf["Grafana"]
    loki --> graf
    prom --> alert["Alertmanager"]
    alert --> notify["Notifications"]
    alert -.->|Periodic check-in| external["External heartbeat monitor"]
    external --> independent["Independent notification path"]
```

Monitor both internal signals and user-visible transactions. Have an external service detect missed heartbeats and notify independently of the host, site and AD. Test loss and recovery. Missing telemetry cannot diagnose a specific outage. Redact authentication URLs, secrets and personal data.

| Layer / service | Design signals |
| --- | --- |
| Physical and switching | SMART, temperatures where available, link errors, throughput, reachability |
| Proxmox | Host/guest health, CPU contention, RAM/swap, storage data and metadata, API |
| OPNsense | WAN availability, gateway, DNS, service health, firewall events |
| AD | Internal DNS/SRV, LDAP and scoped authentication checks, directory events |
| Cloud sync | Last successful synchronization, errors and unexpected scope changes |
| Jellyfin | HTTPS, storage mount, API and sample playback/functionality |
| Proxy | TLS expiry, response status/latency, upstream availability |
| VPN | External connectivity where feasible, tunnel health |
| Backup | Last successful backup, verification and restore evidence |
| Automation | Failed runs, drift, state/backend availability |

Before WP-019/020 acceptance record polling intervals, alert thresholds, escalation, log volume, retention, disk limits and recovery scope. Keep baseline checks under WP-028 until the central path is proven.

## 12. Automation and platform engineering

### 12.1 Responsibilities and authoritative state

| Tool | Responsibility |
| --- | --- |
| Git repositories | Public authoritative design, reviewed inventory and non-sensitive desired configuration; restricted inputs and evidence only as needed |
| Terraform / OpenTofu | Provisioning, resource lifecycle and drift planning |
| Ansible | Idempotent OS, service and configuration management |
| Cloud-init | Linux first-boot identity and settings |
| PowerShell | AD, Windows and Microsoft administration |
| Python / Bash | Focused scripts, tooling and integrations |
| Docker Compose | Declarative application definitions |
| GitHub Actions | CI/CD orchestration |
| Monitoring | Health verification and feedback |

The desired state in Git differs from recorded IaC state and actual infrastructure. Use a compatible supported Proxmox provider and pin versions; exact IaC engine/provider remains a qualification detail. Prefer declarative, idempotent operations and clear component ownership. Normal changes originate in version-controlled source: reviewed reusable definitions and non-sensitive live desired values in public Git, restricted inputs outside public Git. Manual troubleshooting, emergencies and SANDBOX experiments are permitted; approved durable changes are reconciled to Git and IaC state before subsequent apply. Do not automatically apply a drift correction that could undo a necessary emergency change.

### 12.2 IaC environment separation and state

```mermaid
flowchart TD
    repo["Public reusable code - reviewed versions"] --> modules["Reviewed environment roots consume modules"]
    modules --> foundation["FOUNDATION root"]
    modules --> core["CORE root"]
    modules --> lab["SANDBOX root"]
    foundation --> sf["Protected foundation state"]
    core --> sc["Protected CORE state"]
    lab --> sl["Protected SANDBOX state"]
    foundation --> pf["Restricted critical infrastructure credentials"]
    core --> pc["CORE application credentials"]
    lab --> pl["SANDBOX-only credentials"]
```

Use distinct root configurations and state for FOUNDATION, CORE and SANDBOX; shared versioned modules may be reused. FOUNDATION further limits destruction of critical network/identity infrastructure when application environments change. State separation alone is not access control: use scoped API permissions, independent credentials and separate approvals. Protect critical resources from unintended destructive operations with suitable lifecycle guards and change review; safeguards do not replace backups or human review. Avoid Terraform managing its own only recovery path without an independent bootstrap method.

Use a protected remote state backend independent of runner VM storage, with encryption, access control, locking, version recovery and recoverable credentials. HCP Terraform in local execution mode is a candidate; exact backend selection depends on cost and compatibility. Terraform execution remains inside the trusted network. Do not commit state files or potentially sensitive plan output to public/private Git. If state is lost, restore a previous state version or reconcile/import existing resources before applying; do not blindly recreate infrastructure.

### 12.3 CI/CD runner and trust model

| Context | Allowed work | Boundary |
| --- | --- | --- |
| Public hosted jobs | Lint, syntax and safe tests | No privileged credentials or private network access. |
| Authorized local session | Plan and apply a reviewed, pinned revision | Inject scoped inputs locally. Record approval, inspect changes and verify service health. |
| Optional dedicated runner | Isolated Linux VM in AUTOMATION for trusted jobs | Never register to the public repository or run its workflows. Use a protected private workflow only when needed. Separate lab and operational privileges. |

Do not permit direct inbound administration. Prefer short-lived credentials. Verify that unapproved revisions cannot deploy and that each context can access only its own state and targets.

Automated dependency update detection may use Renovate or Dependabot where supported. Pin third-party Actions to reviewed full commit hashes, review provider lock files and container versions/digests, scan for known vulnerabilities, and validate changes before explicit operational approval. Security patches receive timely review; pinning does not replace maintenance.

CORE, FOUNDATION, MANAGEMENT and DMZ changes require reviewed plans and explicit authorization; SANDBOX may be more flexible within its isolated permissions. The architecture supports Git branch/change, validation, plan, review, approved apply and verification; detailed procedural order, pipeline implementation and runbooks belong in later documents.

### 12.4 Secrets management

Use appropriate local secret storage and Ansible Vault, or protected GitHub Actions Secrets in an isolated trusted execution context where required. Keep sensitive material out of public Git even when encrypted by default; any restricted encrypted Git storage requires explicit review and independent key management. Never commit plaintext secrets, private keys, recovery codes, state, sensitive outputs or decryption keys. Separate API tokens by purpose/environment; do not use hypervisor root or domain admin credentials for routine automation. Avoid secrets in workflow logs, command histories, templates, exported firewall configs or public examples. Independently retain recovery credentials. Centralized Vault/OpenBao or a suitable cloud service is optional future development.

## 13. Repository and professional portfolio

Keep reviewed material in one public monorepo. Colocate templates with their records. Put infrastructure code under `executable-infrastructure/` and hosted workflows under `.github/workflows/`. The [tracker guide](../executable-infrastructure/implementation-tracker/README.md) covers the dependency manifest, evaluator, tests and fallback. Only the marked dashboard in the root README is generated (Document 06 §8).

### 13.1 Publication and execution boundary

Public by default, restricted by necessity. Reviewed actual RFC 1918 infrastructure addresses, VLANs, role hostnames, infrastructure hardware/VM/service inventory, port-role mappings, non-sensitive desired configuration and sanitized evidence may be published. Exclude credentials, recovery codes, private keys, state/plan files, raw backups, personal identifiers (including client MACs and serial numbers), sensitive account/tenant identifiers, live WAN endpoints and sensitive ingress details, unredacted logs and exploit-enabling unresolved weaknesses. Review combinations of otherwise innocuous data; never rely on address secrecy as an access control. Store restricted material outside the public repository in appropriate protected storage; create a private repository only for a demonstrated need for restricted version-controlled material.

Public source is not public access: enforce authentication, authorization, segmentation, patching and verified ingress policy. Public Git and hosted validation must never have privileged infrastructure connectivity. Use local execution of a reviewed revision and protected runtime inputs, or an isolated trusted workflow as specified in Section 12. A private `deblois-infra-ops` repository is conditional, not required; do not commit secrets/state to it. Rotate/revoke leaked credentials and address Git history, caches and clones; deleting a file does not undo disclosure. Review before committing/pushing and distinguish verified results from plans.

### 13.2 Documentation ownership and completion

| Record | Authoritative location | When updated |
| --- | --- | --- |
| Design intent | `engineering/` (Documents 01–07) | Material design/requirement/risk changes |
| Actual internal networks and assignments | `inventory/ipam.md` | Reservation, activation, change, retirement |
| Hardware, VM, switch and service records | `inventory/` | Resource/dependency changes |
| As-built system design and configuration rationale | `systems/` | Deployment and configuration change; link inventory and executable code |
| Operational procedure | `operations/runbooks/` | Repeatable maintenance or recovery; validate before relying |
| Actual acceptance evidence | `operations/verification/` or linked issue for small tasks | Test execution/retest |
| Significant failures and actions | `operations/incidents/` | Incident and postmortem |
| Design decisions | Relevant engineering section and decision index (§16) | Record rationale and affected requirements with material changes |
| Live implementation readiness | GitHub Issues + `executable-infrastructure/implementation-tracker/dependencies.yml` | Issue state or approved dependency change; root README is generated presentation |
| Implementation history | GitHub Issues and Git commits | Work package completion |
| Desired configuration | `executable-infrastructure/` | Reviewed code changes |

Update the relevant records, verify changes and review disclosures before closing work. Link evidence instead of duplicating live values.

## 14. Service dependency and failure boundaries

| Failure or dependency | Expected impact | Design mitigation / limitation |
| --- | --- | --- |
| Primary host or system disk failure | All local VMs on host, home routing and VPN may stop | Independent backups, local console; manual ISP fallback restores household internet only after validation; spare compute not guaranteed |
| OPNsense failure | Routed access, household internet, DHCP/DNS and remote access | Same-VLAN break-glass, protected config, independent ISP-router continuity path |
| Managed switch / AP failure | Wired/wireless connectivity affected | Physical console; no redundant switch/AP initially |
| DC failure | Local AD, domain DNS, Group Policy and sync operations | AD-aware backup; non-domain clients use OPNsense; cloud PHS continues independently |
| Sync VM or ISP outage | Delayed cloud provisioning and password changes | Cloud authentication independent; alert on missed sync; cloud-only admins |
| Media disk failure | Movie files unavailable | Accept replaceable-media loss, protect application config separately |
| Reverse proxy failure | Published and proxy-dependent local playback fail | Withdraw ingress and restore scoped local access (§8.1). |
| Monitoring VM failure | Internal visibility or alerts lost | External heartbeat and independent notification |
| Runner failure | Automated change execution unavailable | Rebuild from versioned definition; remote state and independent credentials |
| Shared cluster misconfiguration | Potential cross-workload impact | Limit shared control-plane access; destructive tests in isolated lab |
| Cloud backend/Git outage | Automation unavailable; live local services should continue | No runtime dependency for ordinary services; protected recovery exports |
| Site disaster | Local host and backup may both be lost | Encrypted off-site recovery required later. Initial site-loss risk accepted. |

**Relocation (NFR-013).** A change of site or ISP can invalidate the handoff, addressing, inbound access and household fallback even if the same host moves. Requalify affected paths before reliance. Use WP-026 only for host replacement.

## 15. Requirements traceability review

This map follows [Document 02](02-definition-requirements.md). "Designed" means architectural coverage, not an implemented or tested result. "Future" means retained capability with unresolved detailed implementation.

| Requirement | Design coverage / status | LLD section |
| --- | --- | --- |
| FR-001 | Windows/Linux guests; capacity conditional | 2–3 |
| FR-002 | VLANs, stateful routing, service-specific flows | 5 |
| FR-003 | Default-deny network isolation, approved pilot AD/DNS exceptions and destructive-test isolation | 5–6 |
| FR-004 | Reviewed IPAM, hardware/VM/service inventory | 5, 13 |
| FR-005 | Split-tunnel authenticated VPN, local break-glass | 5, 9 |
| FR-006 | AD DS, DNS, OUs, groups, GPOs | 5–6 |
| FR-007 | PowerShell and controlled AD automation | 6, 12 |
| FR-008 | Standard/admin/service/emergency accounts | 6–7 |
| FR-009 | Independent cloud auth via PHS, cloud-only recovery | 7, 14 |
| FR-010 | Local and published Jellyfin with independent accounts | 4–5, 8 |
| FR-011 | Retired; photo management excluded | 1 |
| FR-012 | Separate persistent VM/app/media storage | 4, 8 |
| FR-013 | Independent local backup, required later off-site recovery and media exclusions | 10 |
| FR-014 | Private application VM and future hosting | 8 |
| FR-015 | Minimal templates, Ansible and repeatable configuration | 3, 12 |
| FR-016 | Separate IaC configurations, remote state | 12 |
| FR-017 | Public monorepo; reviewed desired values; protected execution and restricted inputs | 12–13 |
| FR-018 | Static/functional validation, dependency review and approved CI/CD | 11–12 |
| FR-019 | Docker Compose in isolated Linux VMs | 3, 8, 12 |
| FR-020 | Future isolated Kubernetes; detailed design deferred | 8 |
| FR-021 | Future self-service; detailed design deferred | 8, 12 |
| FR-022 | Metrics, logs, functional checks and independent outage notification | 11 |
| FR-023 | Change review, snapshots, drift and approved apply; procedures deferred | 3, 12 |
| FR-024 | Recovery targets and backup architecture; runbooks deferred | 10, 14 |
| FR-025 | One operational AD | 6 |
| FR-026 | Managed Windows workstations | 6–7 |
| FR-027 | Optional Intune Windows/mobile evaluation | 7 |
| FR-028 | Required long-term hybrid integration | 7 |
| FR-029 | Pilot OU for low-risk testing; isolated temporary domain for destructive work | 6–7 |
| FR-030 | Existing tenant retained; explicit licensing and access administration | 7 |
| FR-031 | Advanced Entra policies future, licence-dependent | 7 |
| FR-032 | Optional hosts and conditional centralized cluster management | 2–3 |
| NFR-001 | SANDBOX isolation and explicitly managed shared-host/domain risks; verify | 2, 5–6, 14 |
| NFR-002 | Least privilege, role groups, runner permissions | 5–7, 12 |
| NFR-003 | Protected secrets and state, publication review | 12–13 |
| NFR-004 | No public management interfaces | 5, 9 |
| NFR-005 | MFA where supported; VPN key-only limitation documented | 6–7, 9 |
| NFR-006 | Recovery targets, provisional household continuity objective and outstanding service-specific values | 10 |
| NFR-007 | Independent restore required for each protected service | 10 |
| NFR-008 | Controlled experiments, isolation, capacity limits and tested ISP fallback | 2–3, 5–6, 12 |
| NFR-009 | Idempotent configuration and repeatable templates | 3, 12 |
| NFR-010 | Git/change history, approved changes | 12–13 |
| NFR-011 | Design, reviewed inventory, as-built and recovery/runbook requirements | 10, 13 |
| NFR-012 | Capacity budgets and conditional concurrency | 3–4 |
| NFR-013 | Independent recovery, portable configuration and reacceptance after relocation | 4, 10, 12–14 |
| NFR-014 | Reuse hardware, capacity-based expansion, conditional subscriptions | 2–3, 7 |

## 16. Consolidated engineering decision register

These IDs preserve the original decisions. Use §§1–14 for the current specification and §18 for qualification.

<details>
<summary>Decision index · DD-001 through DD-091</summary>

| ID | Selected decision |
| --- | --- |
| DD-001 | Dedicated bare-metal primary Proxmox host. |
| DD-002 | One permanent operational AD domain. |
| DD-003 | Hybrid VM and container workload model. |
| DD-004 | Acer HDD for initial system/VM state and separate media volume. Tier on replacement hardware when qualified. |
| DD-005 | Thin VM storage without deliberate initial storage oversubscription. |
| DD-006 | Controlled CPU allocation; measure contention. |
| DD-007 | No intentional RAM overcommit; host reserve and headroom. |
| DD-008 | Independent backup storage required. |
| DD-009 | OU-based pilot testing for low-risk AD changes. |
| DD-010 | ext4 root/bulk storage and LVM-thin VM pool; no initial ZFS/RAID/distributed storage. |
| DD-011 | Proxmox-managed local bulk media disk, future NAS optional. |
| DD-012 | Provisional 1 TB SSD allocation layout. |
| DD-013 | Service-specific RPO/RTO. |
| DD-014 | Replaceable movie library excluded from backup. |
| DD-015 | Stateful firewall-based inter-VLAN routing. |
| DD-016 | Virtualized firewall initially; dedicated appliance optional. |
| DD-017 | Entire residential network behind virtual firewall; availability trade-off accepted. |
| DD-018 | Separate WAN and LAN physical NICs, conditional on verified ports. |
| DD-019 | OPNsense firewall. |
| DD-020 | Expanded VLAN segmentation and addressing convention. |
| DD-021 | Authenticated internet-accessible Jellyfin. |
| DD-022 | Restricted DMZ reverse proxy for public media. |
| DD-023 | Default-deny inter-VLAN routing. |
| DD-024 | Service-specific firewall permissions. |
| DD-025 | Named firewall aliases. |
| DD-026 | Separate public/private DNS namespaces. |
| DD-027 | AD DNS for domain members, OPNsense DNS for others. |
| DD-028 | Centralized DHCP through OPNsense. |
| DD-029 | Standardized IP address allocation. |
| DD-030 | Static foundational infrastructure addresses. |
| DD-031 | Git-based IPAM inventory; publication refined by DD-089. |
| DD-032 | Restricted switch-port and VLAN trunk standards. |
| DD-033 | Local break-glass management and console fallback. |
| DD-034 | VLAN-aware AP. |
| DD-035 | Independent AP power. |
| DD-036 | Dependency-based VM startup and reverse shutdown. |
| DD-037 | Manual SANDBOX startup by default. |
| DD-038 | Capacity-based expansion; implementation phases deferred. |
| DD-039 | Role-based VM naming and ID ranges. |
| DD-040 | Capacity investigation thresholds, refine in planning. |
| DD-041 | Minimal standardized VM templates. |
| DD-042 | Automated configuration management. |
| DD-043 | Separate provisioning and configuration responsibilities. |
| DD-044 | Full clones for durable workloads, linked clones for disposable workloads. |
| DD-045 | Short-lived snapshot policy, AD-specific recovery safeguards. |
| DD-046 | Single forest/domain detailed configuration. |
| DD-047 | Functional OU hierarchy. |
| DD-048 | Privileged account separation. |
| DD-049 | Group-based authorization (AGDLP). |
| DD-050 | Dedicated service identities. |
| DD-051 | Modular Group Policy design. |
| DD-052 | AD authority for synchronized users. |
| DD-053 | Scoped synchronization after pilot acceptance. |
| DD-054 | Explicit Microsoft 365 licence assignment. |
| DD-055 | Password hash synchronization. |
| DD-056 | Independent cloud-only privileged identities. |
| DD-057 | Entra Cloud Sync preferred, subject to compatibility. |
| DD-058 | Group-based licensing automation optional, licence-dependent. |
| DD-059 | Hybrid AD and Entra endpoint identity. |
| DD-060 | Intune Windows/mobile optional future capability. |
| DD-061 | VPN-based remote administration. |
| DD-062 | WireGuard on OPNsense, ISP-dependent. |
| DD-063 | Split-tunnel VPN routing. |
| DD-064 | Prometheus, Grafana, Loki, Alertmanager. |
| DD-065 | White-box and black-box monitoring. |
| DD-066 | Functional service health checks. |
| DD-067 | Dedicated internal monitoring VM. |
| DD-068 | Independent external heartbeat monitoring. |
| DD-069 | Git authoritative desired state. |
| DD-070 | Controlled manual changes and drift reconciliation. |
| DD-071 | Protected Terraform state. |
| DD-072 | Explicit production CI/CD approval. |
| DD-073 | Hosted validation with local execution or an isolated runner. |
| DD-074 | Dedicated automation VM if a runner is adopted. |
| DD-075 | Protected CI/CD secrets and Ansible Vault. |
| DD-076 | One authoritative public LLD and reusable code; publication and execution refined by DD-089–091. |
| DD-077 | Independent protected remote IaC state, provider TBD. |
| DD-078 | Separate CORE and SANDBOX configurations/state; FOUNDATION split as refinement. |
| DD-079 | External HDD baseline, optional PBS and required later off-site recovery. |
| DD-080 | Backup retention and recovery objectives. |
| DD-081 | Dedicated Jellyfin VM separate from private application workloads. |
| DD-082 | Restricted MEDIA and AUTOMATION zones. |
| DD-083 | Preliminary VM resource allocations, corrected by final vendor check for OPNsense. |
| DD-084 | Manual ISP-router household continuity; nontechnical recovery guide, conditional 15-minute target. |
| DD-085 | Independent local authentication for operational Jellyfin; isolated LDAP learning. |
| DD-086 | Future dedicated privileged administrative VM, subject to qualification. |
| DD-087 | Automated dependency detection and testing; explicit operational deployment approval. |
| DD-088 | Initial site-loss risk accepted; encrypted off-site recovery required as later maturity capability. |
| DD-089 | Public-first reviewed actual infrastructure inventory and documentation; restrict sensitive fields. |
| DD-090 | One monorepo, colocated documentation templates and grouped executable-infrastructure directory. |
| DD-091 | Public hosted validation only; privileged local execution or isolated trusted workflow with minimal private repository only if needed. |

</details>

## 17. Parent document change register

Historical changes describe how the design evolved. The linked parent documents govern current scope.

<details>
<summary>Change history · CR-001 through CR-024</summary>

| ID | Required revision | Affected documents |
| --- | --- | --- |
| CR-001 | Correct hardware baseline from 32 GiB to 16 GiB. | Requirements, HLD |
| CR-002 | Confirm desktop dedicated to bare-metal Proxmox, not dual-purpose. | HLD |
| CR-003 | Remove photo management/Immich from scope, retire FR-011. | Charter, Requirements, HLD |
| CR-004 | Replace separate permanent lab/operational AD architecture with one operational domain. | Requirements, HLD |
| CR-005 | Make operational AD a required capability rather than future optional (FR-025; align FR-026). | Requirements, HLD |
| CR-006 | Make hybrid identity a required long-term capability (FR-028); distinguish hybrid join and optional Intune including mobile. | Requirements, HLD |
| CR-007 | Make authorized media streaming a required operational capability (FR-010). | Requirements |
| CR-008 | Clarify required long-term automation, monitoring, provisioning/testing and platform engineering goals (FR-015–022 as relevant); Kubernetes/self-service remain future maturity capabilities. | Requirements, HLD |
| CR-009 | Explicitly distinguish capability priority from implementation timing. | Requirements |
| CR-010 | Use scoped pilot OUs for controlled AD/GPO testing; update FR-029 approach. | Requirements, HLD |
| CR-011 | Use isolated temporary domains for destructive tests only when needed. | Requirements, HLD |
| CR-012 | Revise FR-003 identity/DNS isolation to controlled pilot exceptions and distinct destructive-test boundary; acknowledge shared-domain risk. | Requirements, HLD |
| CR-013 | Replace external physical gateway baseline with virtualized OPNsense; physical firewall optional. | HLD |
| CR-014 | Accept residential dependence on Proxmox/firewall for maintenance/failure; preserve isolation objective for SANDBOX and cloud independence; revise NFR-001/NFR-008 wording as appropriate. | Requirements, HLD |
| CR-015 | Add IoT and Guest network segments. | HLD |
| CR-016 | Revise FR-010 to authenticated internet-accessible media and public-facing service isolation. | Requirements, HLD |
| CR-017 | Add professional engineering portfolio as explicit project objective. | Charter |
| CR-018 | One authoritative public engineering documentation set and reusable code; private operational values and privileged workflows when needed. | Requirements, HLD, LLD |
| CR-019 | Add dedicated MEDIA and AUTOMATION network zones. | HLD |
| CR-020 | Independent ISP-router fallback, nontechnical offline recovery guide and provisional household RTO. | Requirements, HLD, LLD |
| CR-021 | Independent local media authentication; isolate AD from public service. | Requirements, HLD, LLD |
| CR-022 | Progressive dedicated privileged administrative VM and trust constraints. | HLD, LLD |
| CR-023 | Public-first monorepo, reviewed actual inventory, colocated templates, grouped executable code and isolated privileged execution. | Charter, Requirements, HLD, LLD, Security, Implementation |
| CR-024 | Rename engineering baseline directory to `engineering/`; remove separate decision and planning directories; colocate tracker files in `executable-infrastructure/implementation-tracker/` and generate only the marked root README dashboard. Preserve the publication and execution boundary. | HLD, LLD, Implementation; README and repository guide; carry forward to Document 07 |

</details>

## 18. Remaining qualification gates and lifecycle handoff

Use the work-package gates in [Document 06 §5](06-delivery-implementation-plan.md#5-hardware-capacity-and-licensing-gates). Check current evidence for each affected capability.

| Gate | Required resolution before affected capability is relied upon |
| --- | --- |
| Hardware | Verify physical NIC mapping, switches/AP features, power, selected disk health and external backup availability; qualify optional 64 GiB server only if acquired. |
| Capacity | Validate supported guest minima, actual usable RAM/CPU/storage, workload concurrency and media transcoding. No unsupported undersizing. |
| ISP | Confirm handoff, bridge mode/double NAT, public IPv4 or approved alternative, IPv6 policy, upload bandwidth and ISP terms. |
| Windows | Select supported server/client versions, valid production licences and required CALs. |
| Entra | Verify tenant/agent compatibility, current features, sync scope and safe existing-account matching; verify cloud-only recovery. |
| Security | Apply Document 05 capability-specific gates; verify WAN isolation, public media security, endpoint and privileged access model, runner trust and publication checks. |
| Backup | Acquire/size independent media; validate daily target accessibility, encrypted recovery material, application-aware AD restore, firewall fallback and new service RPO/RTO. |
| Automation | Select Terraform/OpenTofu provider and remote backend, verify state locking and restore, approval enforcement and runner privilege boundaries. |
| Monitoring | Choose supported exporters/agents and external heartbeat service, size retention and verify notifications. |
| Public portfolio | Confirm repository visibility, inspect history and sanitize each release; allow reviewed non-sensitive internal infrastructure details; never publish restricted material or credentials. |
| Documentation | See the [G-00 decision](https://github.com/corbinjdeblois/deblois-infra/issues/2) for the original authorization. Record material changes and repeat affected checks. |

Record gate outcomes in the tracker. A design revision alone cannot close a gate.

## 19. Design references

Verify version-specific prerequisites against the selected release before implementation.

- [OPNsense virtual installation](https://docs.opnsense.org/manual/virtuals.html) — minimum virtual-installation memory guidance.
- [OPNsense hardware sizing](https://docs.opnsense.org/manual/hardware.html) — workload/throughput qualification.
- [Microsoft Entra Cloud Sync prerequisites](https://learn.microsoft.com/en-us/entra/identity/hybrid/cloud-sync/how-to-prerequisites) — supported agent environment and hardening.
- [Microsoft Entra Cloud Sync device synchronization](https://learn.microsoft.com/en-us/entra/identity/hybrid/cloud-sync/device-sync) — hybrid device support and scope.
- [Microsoft AD firewall requirements](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/config-firewall-for-ad-domains-and-trusts) — protocol/port dependencies.
- [Jellyfin networking](https://jellyfin.org/docs/general/post-install/networking/) and [reverse proxy](https://jellyfin.org/docs/general/post-install/networking/reverse-proxy/) — external access, TLS, proxy trust and logging.
- [Jellyfin hardware selection](https://jellyfin.org/docs/general/administration/hardware-selection/) — storage and performance considerations.
- [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use) — self-hosted runner trust restrictions.
- [Terraform state](https://developer.hashicorp.com/terraform/language/state), [backend locking](https://developer.hashicorp.com/terraform/language/state/backends), and [HCP Terraform workspace state](https://developer.hashicorp.com/terraform/cloud-docs/workspaces/state) — protected state architecture and local execution.

---

**Decision update, December 7, 2026.** The owner selected the Acer HDD as the initial build platform. Workload performance, recovery readiness and single-disk failure exposure remain acceptance considerations. See Document 06 §6 for the transition to the replacement server.

**Revision history**

| Version | Date | Change |
| --- | --- | --- |
| 1.5 | January 1, 2027 | Define storage handoff, staging, media paths, admission and restore boundaries. |
| 1.4 | January 1, 2027 | Align capacity, relocation and independent off-site recovery with the HLD. |
| 1.3 | December 2, 2026 | CR-024: reconcile five-directory layout, documentation ownership and integrated README tracker. |
| 1.2 | December 2, 2026 | CR-023: public-first inventory, monorepo layout, colocated templates, executable paths and execution boundary. |
| 1.1 | December 1, 2026 | Reconcile parents and sole public LLD; incorporate approved risk treatments, future administrative VM sizing, dependency controls and illustrative addressing. |
| 1.0 | November 30, 2026 | Initial approved detailed design baseline. |

**Document maintenance:** Review when requirements, security boundaries, hardware assumptions or major architecture decisions change. Maintain one authoritative public design, with restricted operational values and evidence separately. Annual review is the minimum governance cadence; material changes trigger earlier review.
