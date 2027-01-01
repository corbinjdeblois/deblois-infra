# Deblois Tech — Low-Level Infrastructure Design

**Document:** 04 — Detailed Technical Design  
**Version:** 1.4  
**Date:** January 1, 2027  
**Parent documents:** [Charter](01-definition-charter.md) · [Requirements](02-definition-requirements.md) · [HLD](03-design-high-level.md)  

---

## 1. Purpose and design status

This document defines the detailed target architecture for Deblois Tech, a personal and small-business infrastructure environment and a practical engineering portfolio. It translates the agreed requirements and HLD into component specifications, logical networks, workload allocations, identity boundaries, service dependencies, storage design, recovery targets and automation architecture.

The design supports real operational services while enabling controlled infrastructure experimentation. It is intentionally extensible: one primary host and zero or more additional eligible hosts, with no fixed number of VMs, applications or cluster members required.

This is a greenfield target, not an assessment of the current Proxmox configuration. The design is approved in principle, not a record of installed equipment or successful tests. Provisional allocations, licensing, hardware compatibility and external dependencies must be validated before implementation. Parent documents have been reconciled; Section 17 preserves the change history. Risk treatments are defined in [Document 05](05-design-security-risk.md).

This document does not prescribe the installation sequence, migration steps, command-by-command build, maintenance runbooks or detailed acceptance tests. Those belong in Documents 05–07 and operational documentation. Runtime startup and recovery dependencies are included because they are design properties.

### 1.1 Design objectives

- Operate a useful self-hosted media service, local identity infrastructure and existing cloud business services.
- Develop practical expertise in virtualization, networking, hybrid identity, security, observability, configuration management and platform engineering.
- Separate operational workloads from experiments, while recognizing shared physical and identity failure domains.
- Prefer reproducible configuration, explicit permissions, independent recovery and measurable resource usage over unnecessary complexity.
- Publish a technically credible, sanitized engineering portfolio without exposing operational credentials or sensitive infrastructure details.

### 1.2 Scope and classifications

| Classification | Purpose | Examples |
| --- | --- | --- |
| FOUNDATION (automation grouping) | Critical shared infrastructure | Hypervisor configuration, firewall, AD, identity synchronization |
| CORE | Operational personal and business services | Microsoft 365, operational AD, Jellyfin, private applications |
| SANDBOX | Experimental and disposable workloads | Test VMs, isolated domains when needed, containers, future Kubernetes |
| Shared management | Operational administration and tooling | Proxmox, monitoring, backup, CI/CD execution |

FOUNDATION is an IaC and recovery grouping, not a replacement for the CORE/SANDBOX operating model or a single network segment. MEDIA and DMZ are restricted network zones supporting an operational service; they are not experimental environments.

Photo management (Immich) is excluded from current scope. Intune, Kubernetes, advanced Entra policies, additional nodes, centralized secrets platforms and self-service provisioning are future capabilities, subject to resources and licensing. Off-site recovery for irreplaceable data is a required later maturity capability. Long-term mandatory learning capabilities do not imply simultaneous deployment.

## 2. Physical architecture and inventory

### 2.1 Known baseline and qualification requirements

| Item | Current understanding | Status |
| --- | --- | --- |
| Primary compute | Dedicated former desktop; Intel Core i7-8700, 6 cores / 12 threads | Identified |
| Memory | 16 GiB installed, approximately 15.5 GiB visible to Proxmox | Confirm at build |
| Bulk storage | Existing 2 TB HDD; reported SMART pass | Recheck disk health |
| System/VM storage | Existing 2 TB SATA HDD; optional SSD tier | Acer foundation selected; operational reuse subject to G-02 |
| Ethernet | `nic0` active, `nic1` inactive in prior screenshot; wireless interface unused | Physical ports, drivers and speeds unverified |
| Switching | Existing Cisco managed L2 and L3-capable switches | Confirm candidate models in inventory, port speeds, power and features |
| ISP gateway | Existing ISP equipment | Handoff, bridge/passthrough, public addressing and IPv6 TBD |
| Wi-Fi | VLAN-capable AP, separately powered | Model and power standard TBD |
| Backup | Independent external HDD | Not acquired / sized |
| Additional compute | Older laptops available for potential reuse; possible 64 GiB server with small SSD | Optional, not assumed |
| Cloud | Microsoft 365 Business Basic (no Teams), Entra ID Free, existing custom domain | Existing subscription; tenant settings not inspected |

No new hardware, public address, cluster, HA or subscription is assumed to exist. Qualify the selected system disk, NICs, switch, AP, backup capacity, and supported operating systems before relying on them. The primary computer is dedicated to bare-metal Proxmox; it is not also a normal workstation.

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

A single host is the initial design. Proxmox, its storage, and OPNsense are shared failure dependencies. Planned hypervisor maintenance or failure can interrupt household internet, local services and remote administration; this is explicitly accepted rather than hidden by an availability claim. Microsoft cloud services remain independently hosted and accessible through another internet connection. The original ISP router provides the manual basic household continuity path described in Section 5.7. Network infrastructure and its physical host dependency are critical for availability.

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

The table is an extensible target inventory, not a requirement to run every VM on the initial host. Disk sizes are logical OS disk capacities, not total physical use. Sizing is preliminary and must be measured. All memory allocations below are GiB.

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

**Final-review adjustment:** The originally discussed 2 GiB firewall allocation is increased to 4 GiB because OPNsense's virtual-installation documentation specifies at least 3 GB. This is a conservative provisional allocation, not a throughput guarantee. Microsoft's Cloud Sync agent requires at least 4 GB RAM on a supported domain-joined Windows Server and does not support Server Core. The synchronization VM therefore uses a supported full installation. Windows Server OS and guest workloads may need more resources than these estimates. See Section 19.

Monitoring data, ISO/template storage, snapshots, media disks, host overhead and future applications are additional capacity consumers. Reserve 2 GiB for the hypervisor as an initial budgeting assumption; actual host needs must be measured. Avoid deliberate RAM overcommit, reserve operating headroom near 20% where practical, and prioritize FOUNDATION/CORE over SANDBOX.

| Concurrent resource scenario | Guest RAM + 2 GiB host reserve | Assessment |
| --- | ---: | --- |
| Firewall and AD | 10 GiB | Fits nominally on 16 GiB |
| Firewall, AD and media | 14 GiB | 1.5 GiB remaining at 15.5 GiB usable (~10%). Below preferred headroom. Apply G-09 before admission. |
| All listed guests | 39 GiB | Not feasible on 16 or 32 GiB without reducing concurrency |
| All listed guests on possible 64 GiB host | 39 GiB | 25 GiB nominal remaining, subject to actual overhead and host qualification |

The actual reported usable memory is closer to 15.5 GiB. The 16 GiB design is not a promise that all required services can run simultaneously. Restrict concurrent workloads, use another qualified host or upgrade based on evidence; do not reduce a component below supported requirements. The detailed rollout schedule belongs in Document 06.

Initial CPU allocation guardrail: approximately two guest vCPUs per physical core (12 vCPUs on the current six-core host) for concurrent workloads until measured. vCPU assignment is not CPU reservation; 23 target vCPUs is an inventory total, not approved simultaneous load. Monitor sustained contention, host swapping, disk latency and service responsiveness. Investigate sustained CPU/RAM utilization above roughly 80%, storage pool usage at 70%, and service degradation. Storage data and metadata thresholds are detailed in Section 4. These are provisional investigation thresholds, not automatic purchasing triggers.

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

Shut down dependents before foundations; stop firewall last. Graceful guest shutdown is preferred. Startup delays are not health checks; actual dependencies, readiness and failure behavior must be tested. A running application may still be unhealthy. These numbers govern runtime VM lifecycle, not installation order.

### 3.5 Snapshots and rollback

Use short-lived snapshots before appropriate significant changes, normally 24–72 hours, and monitor thin-pool growth. Avoid indefinite retention. Snapshots are not backups. For AD, use supported application-aware/system-state recovery; do not treat arbitrary old hypervisor snapshots as routine rollback. For a virtualized DC, validate VM-Generation ID behavior and Microsoft's supported recovery conditions. Directory restore must account for changed passwords, computer trust, directory replication and synchronized cloud identities.

## 4. Storage architecture

### 4.1 Media placement

```mermaid
flowchart TD
    ssd["Acer HDD or qualified server system disk"] --> root["Proxmox root - ext4"]
    ssd --> thin["LVM-thin pool"]
    thin --> os["VM OS and service disks"]
    os --> state["AD database, media metadata and configs"]
    thin --> disk
    hdd["Optional separate bulk HDD"] --> bulk["bulk-local directory storage"]
    bulk --> disk["Separate raw virtual disk"]
    disk --> mount["media-01: /srv/media"]
    mount --> jelly["Jellyfin: /media read-only"]
    os -.-> backup["Independent backup drive"]
```

The Acer retains its existing EFI, root and LVM-thin layout. Guest OS and bulk-media virtual disks may share the HDD. Separate media by virtual disk and backup policy. Retain space for all existing volumes and growth. Qualify independent backup storage before protected use. The following sizing example applies only to a future tiered configuration.

| Storage layer | Technology / proposed allocation | Use |
| --- | --- | --- |
| SSD root | ext4, 80 GiB | Hypervisor OS and appropriate local data |
| SSD swap | 10 GiB | Emergency host paging; not capacity substitute |
| SSD VM pool | LVM-thin, approximately 800 GiB | Guest OS and performance-sensitive service disks |
| SSD remainder | Approximately 40 GiB nominal before partition/metadata overhead | Unallocated flexibility |
| Bulk HDD | ext4, separate Proxmox directory storage `bulk-local` | Replaceable media disk |
| Backup target | Separate external HDD, capacity/filesystem TBD | Protected recovery copies |

A decimal 1 TB SSD is approximately 931 GiB; final partitioning must allow for boot partitions, LVM metadata, actual disk size and installer constraints. The 800 GiB target is provisional. Do not assume RAID, ZFS or distributed storage. G-02 qualifies the selected disk for persistent storage. G-03 qualifies independent recovery storage. Validate SMART and storage performance before operational use.

Use thin provisioning for guest disks but avoid intentional oversubscription initially. Track both data and metadata utilization in the thin pool. Proposed investigation/action/critical thresholds: 70% / 80% / 90%. Maintain safe reserve for snapshot and write growth.

The media VM has a separate raw virtual disk on the shared HDD pool or qualified bulk storage, formatted ext4 in the guest. Mount at `/srv/media`; Jellyfin reads the library through `/media` with read-only container access. Keep config, database, metadata and appropriate cache on a protected VM disk; prefer SSD on a suitably equipped server. Size the media disk from actual available capacity and keep filesystem headroom; exclude replaceable media disk from VM backup while protecting all required config. Application start must fail safely or report unhealthy when the media mount is absent; do not scan an empty fallback directory or write media onto the OS filesystem. A future NAS may supply a controlled NFS/SMB mount without changing the container-facing media path.

## 5. Network architecture

### 5.1 Physical and virtual interfaces

| Component | Proposed role |
| --- | --- |
| nic1 | Dedicated physical WAN (confirm physical mapping) |
| vmbr1 | WAN bridge, no host management IP or IPv6 exposure, firewall VM only |
| nic0 | Dedicated physical LAN (confirm physical mapping) |
| vmbr0 | VLAN-aware LAN bridge; host management on tagged MANAGEMENT VLAN |
| Firewall virtual NICs | Dedicated WAN attachment and LAN VLAN trunk |
| Other VM NICs | Access-equivalent attachment with assigned VLAN tag; no arbitrary trunk access |
| Wireless NIC | Unused by hypervisor |

Do not attach general workloads to the WAN bridge. Enforce switch and bridge VLAN restrictions and host management binding. The WAN link never traverses the trusted LAN switch in the selected dual-NIC design. Confirm the specific NIC mapping before relying on interface names.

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

```mermaid
flowchart TD
    wan["WAN"] --> fw["OPNsense - default deny between zones"]
    fw --> mgmt["Management"]
    fw --> core["CORE"]
    fw --> lab["SANDBOX"]
    fw --> home["Residential"]
    fw --> iot["IoT"]
    fw --> guest["Guest"]
    fw --> dmz["DMZ"]
    fw --> media["MEDIA"]
    fw --> auto["Automation"]
    fw -.-> vpn["VPN clients"]
    fw -.-> future["Future storage / cluster zones"]
```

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

The standard is adapted per network. No DHCP pool is necessary on a static-only zone; the emergency address must never overlap with a reservation or dynamic pool. Illustrative initial design addresses: `sw-01` 10.77.10.2, `pve-01` 10.77.10.10, `dc-01` 10.77.20.20, `sync-01` 10.77.20.21, `media-01` 10.77.110.50, `app-01` 10.77.20.50, `proxy-01` 10.77.90.50, `mon-01` 10.77.10.50, `runner-01` 10.77.120.50. All listed addresses are illustrative; reviewed actual assignments are maintained in `inventory/ipam.md`.

Maintain reviewed `inventory/ipam.md` with subnet, VLAN, address, role hostname, assignment type and status. Publish infrastructure port-role mappings in `inventory/switch-ports.md` after review; exclude personal client identities, MAC addresses, serials and sensitive management/recovery details. Store necessary restricted fields separately. Future NetBox may replace the Markdown source of truth; do not maintain competing authoritative records.

### 5.4 DNS, DHCP and time

OPNsense provides DHCP and general DNS via Unbound. AD-integrated DNS is authoritative for `ad.example.org`; domain members use only AD-capable DNS resolvers. AD forwards non-authoritative queries to OPNsense. Do not configure public DNS as a secondary resolver on domain members. Non-domain devices use OPNsense, avoiding dependency on AD for ordinary household internet.

Where Residential contains both types of clients, default DHCP options point to OPNsense; approved domain clients receive AD DNS via per-client policy or documented endpoint configuration. Validate the selected DHCP implementation's per-client options. Do not silently assign AD DNS to the whole household. Use internal DNS records and split DNS for local media and approved VPN lookups where supported. Public authoritative DNS remains externally hosted; do not publish internal AD records. Avoid forwarding loops. Configure trusted external time for the domain PDC emulator and domain hierarchy for members; ensure foundational host/firewall time does not depend circularly on AD.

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

Use named address/port aliases, including `DOMAIN_CLIENTS`, `AD_CONTROLLERS`, `ADMIN_DEVICES`, `PROXMOX_HOSTS`, `AD_TCP`, `AD_UDP`, `MEDIA_SERVERS`, `REVERSE_PROXIES`, and service-specific automation/monitoring aliases. The following is a design-level allowed-flow matrix; reviewed non-sensitive configuration and host mappings may be published in implementation records; raw exports and sensitive exceptions remain restricted.

| Initiator | Destination | Allowed service / design constraint |
| --- | --- | --- |
| Approved admin endpoint / VPN peer | Management | HTTPS management, SSH or other explicitly required admin ports; MFA where supported |
| Approved admin endpoint | Specific CORE, MEDIA, DMZ or SANDBOX host | Role-appropriate administration only |
| Approved domain client or pilot | AD controllers | DNS, Kerberos, LDAP, SMB, RPC and other validated AD dependencies |
| Domain DNS | OPNsense resolver | TCP/UDP 53 |
| Ordinary clients | OPNsense gateway | DHCP, DNS and required network services |
| Guest / IoT | Internet | Approved outbound internet; deny private/internal destinations by default |
| Residential / IoT / Guest | Published media proxy | HTTPS only as required; internal DNS or controlled hairpin; no general DMZ access |
| WAN | Firewall | VPN listener only, and strictly required network control traffic |
| WAN | DMZ reverse proxy | HTTPS 443 via explicit forwarding; HTTP 80 only if certificate/redirect method requires it |
| DMZ proxy | MEDIA backend | Specific Jellyfin upstream port, normally TCP 8096; no access to AD or unrelated services |
| MEDIA | CORE / MANAGEMENT | Deny initiation; no operational AD/DNS or management access. Only explicitly scoped non-identity monitoring/backup exceptions if required and reviewed |
| Sync agent | Microsoft cloud / designated DC | Documented outbound endpoints and AD dependencies only |
| Monitoring collector | Managed targets | Approved exporter/API/SNMP probes using scoped identities |
| Managed targets | Log collector | Authenticated protected log transport where supported |
| Automation runner | Assigned management targets | Scoped Proxmox API, SSH/WinRM and required endpoints; separate privilege boundaries |
| Operational servers | Internet | Required updates, certificates, metadata, sync and approved service egress only |
| SANDBOX | Internet | Approved outbound access; isolated test networks may have no external routing |
| Any unlisted inter-zone initiation | Any | Deny |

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

Retain the original ISP router as an independent manual fallback, subject to verified routing-mode recovery, ISP handoff, DHCP and Wi-Fi. No protected VLANs or infrastructure management interfaces are attached to the fallback household LAN. Provide an offline illustrated household runbook and labelled cabling so a nontechnical person can restore basic internet without privileged infrastructure credentials. Target 15 minutes under a functional ISP/router, subject to measured acceptance; full OPNsense and local-service restoration is separate. This design is not automatic failover. Exact cable changes and verification steps belong in Documents 06–07 and reviewed operational instructions; keep sensitive recovery details protected.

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

One operational forest/domain is approved for everyday and low-risk pilot learning. OU scope is not an independent security boundary; domain administrators and domain-wide policies can affect the whole domain. Test only scoped changes on pilot objects. Schema, replication, trust, destructive GPO and identity-security experiments require a separate temporary isolated domain or nested lab with distinct credentials and no tenant sync. This satisfies the revised FR-003 design intent; the residual shared-domain exposure remains and must be tested.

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

AD is authoritative for synchronized standard users. Automatically synchronize operational Standard Users OU; exclude privileged AD identities, service accounts and disposable test identities by default. Synchronize approved groups and operational devices as needed. Use explicit scope for an authorized unlicensed pilot identity in the existing tenant before affecting the existing mailbox. High-risk or destructive cloud identity tests require a separate isolated test tenant/environment if available, or remain deferred. Out-of-scope changes and deletions must be reviewed because sync may propagate deletions to the cloud. Enable available accidental-deletion protections and monitor sync errors. No general reverse provisioning or writeback is required initially.

Use Entra Cloud Sync with password hash synchronization (PHS), subject to actual tenant, supported agent version, server and feature compatibility. Microsoft documents Cloud Sync device synchronization for hybrid join (updated October 2026); it must be enabled and validated separately. Entra Connect Sync remains a fallback if selected functionality requires it. Use a dedicated hardened control-plane-class Windows VM with restricted access and the supported agent identity (gMSA). No inbound public connection to AD or the agent is required. AD passwords are managed locally; synchronized users authenticate to Entra using cloud-held password hash data. Local infrastructure failure interrupts updates to the cloud, not ordinary cloud authentication with already synchronized credentials.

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

Jellyfin runs in Docker on dedicated Linux VM `media-01` in MEDIA. Private application workloads use separate `app-01` in CORE. Experimental containers run in SANDBOX. Persistent config/metadata are backed up; replaceable movie files are excluded. Docker Compose definitions are versioned; secrets are injected securely, not embedded. Use supported images, pinned or controlled versions, least privilege, limited mounts, and no privileged Docker containers or exposed Docker daemon unless separately justified. Media library mount is read-only to Jellyfin.

A dedicated DMZ VM `proxy-01` provides reverse proxy and TLS termination. Caddy is the preferred candidate for straightforward HTTPS; NGINX is an alternative; final selection remains a build qualification detail. The reverse proxy permits only the media application, not an arbitrary gateway into CORE. Authentication is application-level with independent local accounts, unique passwords not reused from AD and admin privileges restricted to administrative use. Production Jellyfin has no direct operational AD authentication or connectivity. Test LDAP integration only in an isolated SANDBOX with disposable directory identities, or use trusted internal applications such as Grafana with scoped LDAPS, role mapping and independent emergency access after review. This is authenticated access over the internet, not anonymous publishing.

```mermaid
flowchart LR
    user["Authorized remote user"] -->|"HTTPS"| fw["OPNsense"]
    fw -->|"443 forwarding"| proxy["DMZ reverse proxy"]
    proxy -->|"Restricted upstream"| media["MEDIA Jellyfin VM"]
    media --> lib["Read-only media library"]
    core["CORE and AD"] -.-> blocked["No direct public or proxy access"]
```

Use public DNS for `media.example.org`, a trusted certificate, correct reverse-proxy headers/WebSocket support, known-proxy restrictions, and rate-limiting or other appropriate login-abuse controls. Do not expose native Jellyfin ports to WAN. Sanitize request logs: authentication information can appear in URLs. Internal clients use split DNS or validated NAT reflection, preferably through the same HTTPS endpoint. Restrict proxy/backend egress and access to other networks. A reverse proxy does not eliminate application vulnerabilities; both VMs must be independently hardened and patched. Only lawful authorized content is hosted.

Internet reachability is conditional on public addressing, ISP terms, upload capacity, TLS issuance and security validation. If CGNAT or other constraints prevent approved exposure, keep Jellyfin private until a secure alternative is designed; do not bypass the security architecture. Direct play is preferred for the initial hardware; transcoding performance and optional iGPU passthrough/acceleration must be measured and qualified before use. No GPU or hardware acceleration is assumed.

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

Use unique key pairs per authorized device, scoped peer addresses, revocation capability and service-level MFA/authentication where supported. WireGuard does not natively offer interactive user MFA; risk assessment must address stolen-device/key compromise and any requirement for stronger VPN authentication. DNS is split for required internal names where supported. No public Proxmox, RDP, SSH, AD, SNMP or monitoring administration interfaces. If inbound connectivity is unavailable, evaluate a secure overlay or relay with explicit trust and access design. Remote VPN administration cannot recover a failed host/firewall; local break-glass is the initial fallback. No independent remote management hardware is assumed.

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

RPO is the maximum acceptable data loss measured in time; RTO is the target service restoration time after disruption, not a guaranteed SLA. Targets assume replacement or restoration resources and access to independent backups. The last three added operational dependencies are included explicitly; unmeasured targets are design objectives, not evidence of recoverability.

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

The firewall RTO is shorter than the generic host-configuration RTO because it serves the household. A host failure can make that target unattainable without compatible recovery hardware. Time household fallback separately. This is a dependency risk, not proof of a 24-hour recovery capability. Preserve independently retrievable configurations and verify the household fallback before gateway cutover. The fallback does not restore OPNsense or other local services. Determine disk capacity from protected data, change rates, compression and desired recovery points. Periodically verify backups by supported test restores; Document 07 defines acceptance evidence.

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
    alert -.-> external["External heartbeat monitor"]
    external --> notify
```

Use both white-box (resource and internal metrics/logs) and black-box (observable service behavior) monitoring. External heartbeat monitoring is independent of the host and detects missing communication or monitoring failure; it cannot uniquely diagnose power loss. External reachability tests are useful for published media and VPN where feasible. Logs are protected and redacted; do not log secrets, authentication URLs or personal data unnecessarily.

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

Monitoring storage needs explicit retention and capacity limits, including log rate/cardinality, data disk and backups. Exact retention, polling, thresholds and escalation design will be refined in delivery/operations documentation. The internal stack itself may be unavailable on host failure; use an external heartbeat service (provider TBD) to alert independently without exposing management endpoints.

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

```mermaid
flowchart TD
    public["Public portfolio repository"] --> validate["GitHub-hosted validation"]
    public -->|Reviewed pinned revision| approval["Authorized local execution or isolated trusted workflow"]
    inputs["Protected execution inputs"] --> approval
    approval --> runner["Dedicated internal runner VM"]
    runner --> api["Scoped Proxmox API"]
    runner --> os["Approved OS targets"]
    runner --> state["Protected remote state backend"]
    api --> verify["Health and change verification"]
    os --> verify
```

GitHub-hosted runners handle linting, syntax checks and static validation without private network access. Privileged plans, applies, configuration and private tests execute via an authorized local process, or a dedicated internal Linux runner in AUTOMATION if qualified. Do not register that privileged runner to the public repository or execute public workflows on it, even manually dispatched ones. Initially pull a reviewed pinned revision into an approved local execution environment and inject scoped credentials and restricted inputs there. If hosted orchestration later requires a private execution repository, create a minimal one with protected workflow changes, explicit approval and least-privilege credentials/network permissions. No direct inbound management exposure. Verify approval enforcement; separate SANDBOX and operational privileges, and prefer short-lived credentials where supported.

Automated dependency update detection may use Renovate or Dependabot where supported. Pin third-party Actions to reviewed full commit hashes, review provider lock files and container versions/digests, scan for known vulnerabilities, and validate changes before explicit operational approval. Security patches receive timely review; pinning does not replace maintenance.

CORE, FOUNDATION, MANAGEMENT and DMZ changes require reviewed plans and explicit authorization; SANDBOX may be more flexible within its isolated permissions. The architecture supports Git branch/change, validation, plan, review, approved apply and verification; detailed procedural order, pipeline implementation and runbooks belong in later documents.

### 12.4 Secrets management

Use appropriate local secret storage and Ansible Vault, or protected GitHub Actions Secrets in an isolated trusted execution context where required. Keep sensitive material out of public Git even when encrypted by default; any restricted encrypted Git storage requires explicit review and independent key management. Never commit plaintext secrets, private keys, recovery codes, state, sensitive outputs or decryption keys. Separate API tokens by purpose/environment; do not use hypervisor root or domain admin credentials for routine automation. Avoid secrets in workflow logs, command histories, templates, exported firewall configs or public examples. Independently retain recovery credentials. Centralized Vault/OpenBao or a suitable cloud service is optional future development.

## 13. Repository and professional portfolio

`deblois-infra` is one public monorepo. Related documentation, inventories, infrastructure code and automation share version history. Keep templates beside their records; no top-level templates directory. Split a component only when an independent release lifecycle, ownership/access boundary or demonstrated reuse requires it. Do not create a private repository by default or duplicate the public LLD.

```text
deblois-infra/
├── README.md              # project overview + generated tracker section
├── LICENSE
├── SECURITY.md
├── .gitignore
├── engineering/
│   ├── 01-definition-charter.md
│   ├── 02-definition-requirements.md
│   ├── 03-design-high-level.md
│   ├── 04-design-low-level.md
│   ├── 05-design-security-risk.md
│   ├── 06-delivery-implementation-plan.md
│   └── 07-plan-verification-acceptance.md
├── inventory/
│   ├── ipam.md
│   ├── hardware.md
│   ├── virtual-machines.md
│   ├── switch-ports.md
│   └── services.md
├── systems/
│   └── template-systems.md
├── operations/
│   ├── runbooks/
│   │   └── template-runbooks.md
│   ├── verification/
│   │   └── template-verification.md
│   └── incidents/
│       └── template-incidents.md
├── executable-infrastructure/
│   ├── README.md
│   ├── implementation-tracker/
│   │   ├── README.md
│   │   ├── dependencies.yml
│   │   ├── update_implementation.py
│   │   └── tests/
│   ├── terraform/       # modules, roots, examples, tests
│   ├── ansible/         # roles, playbooks, non-sensitive inventory
│   ├── containers/      # Compose and service definitions
│   ├── scripts/         # python, powershell, bash
│   ├── monitoring/      # dashboards, alerts, exporters
│   ├── configurations/  # reviewed network/device config or templates
│   └── kubernetes/      # future
└── .github/
    ├── ISSUE_TEMPLATE/
    │   └── work-package.md
    └── workflows/       # hosted validation and tracker only
```

This is a target layout; create directories as needed. Keep `.github/workflows/` and `.github/ISSUE_TEMPLATE/` at repository root for GitHub discovery. WP-001 keeps the dependency manifest, Python evaluator, tests and usage/fallback instructions together in `executable-infrastructure/implementation-tracker/`. The generated dashboard appears only inside a marked section of the root `README.md`; the remaining README is manually maintained. Document 06 Section 8 defines the marker contract, refresh behavior and tests. GitHub issue states and the reviewed manifest are the live tracker inputs; the rendered README is derived output, not a second source of truth. Keep code-relative paths, workflow working directories and links consistent. The existing Document 06 filename is retained.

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
| Material design decision | Relevant engineering document and existing change register (Section 17) | Record rationale and update affected design; no separate decision files |
| Live implementation readiness | GitHub Issues + `executable-infrastructure/implementation-tracker/dependencies.yml` | Issue state or approved dependency change; root README is generated presentation |
| Implementation history | GitHub Issues and Git commits | Work package completion |
| Desired configuration | `executable-infrastructure/` | Reviewed code changes |

Inventory files are living tables, not templates to copy per asset. Use colocated `template-*.md` for repeatable document types. Keep one authoritative copy of each fact; link inventory and code rather than repeating exact values. WP-001 technical and fallback instructions live in `executable-infrastructure/implementation-tracker/README.md`; no IPAM change unless infrastructure resources are allocated. Complete applicable tests, update actual records, review public content, commit and close the issue. A template or checkbox does not prove implementation.

## 14. Service dependency and failure boundaries

| Failure or dependency | Expected impact | Design mitigation / limitation |
| --- | --- | --- |
| Primary host or system disk failure | All local VMs on host, home routing and VPN may stop | Independent backups, local console; manual ISP fallback restores household internet only after validation; spare compute not guaranteed |
| OPNsense failure | Routed access, household internet, DHCP/DNS and remote access | Same-VLAN break-glass, protected config, independent ISP-router continuity path |
| Managed switch / AP failure | Wired/wireless connectivity affected | Physical console; no redundant switch/AP initially |
| DC failure | Local AD, domain DNS, Group Policy and sync operations | AD-aware backup; non-domain clients use OPNsense; cloud PHS continues independently |
| Sync VM or ISP outage | Delayed cloud provisioning and password changes | Cloud authentication independent; alert on missed sync; cloud-only admins |
| Media disk failure | Movie files unavailable | Accept replaceable-media loss, protect application config separately |
| Reverse proxy failure | Published media unavailable | Internal access/recovery design, independent config backup |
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
| FR-003 | Default-deny network isolation, approved pilot AD/DNS exceptions and destructive-test isolation | 5–6, 17 |
| FR-004 | Reviewed IPAM, hardware/VM/service inventory | 5, 13 |
| FR-005 | Split-tunnel authenticated VPN, local break-glass | 5, 9 |
| FR-006 | AD DS, DNS, OUs, groups, GPOs | 5–6 |
| FR-007 | PowerShell and controlled AD automation | 6, 12 |
| FR-008 | Standard/admin/service/emergency accounts | 6–7 |
| FR-009 | Independent cloud auth via PHS, cloud-only recovery | 7, 14 |
| FR-010 | Authenticated internet-accessible Jellyfin, isolated operational identity | 8–9, 17 |
| FR-011 | Retired; photo management excluded | 1, 17 |
| FR-012 | Separate persistent VM/app/media storage | 4, 8 |
| FR-013 | Independent local backup, required later off-site recovery and media exclusions | 10 |
| FR-014 | Private application VM and future hosting | 8 |
| FR-015 | Minimal templates, Ansible and repeatable configuration | 3, 12 |
| FR-016 | Separate IaC configurations, remote state | 12, 17 |
| FR-017 | Public monorepo; reviewed desired values; protected execution and restricted inputs | 12–13 |
| FR-018 | Static/functional validation, dependency review and approved CI/CD | 11–12, 17 |
| FR-019 | Docker Compose in isolated Linux VMs | 3, 8, 12 |
| FR-020 | Future isolated Kubernetes; detailed design deferred | 8 |
| FR-021 | Future self-service; detailed design deferred | 8, 12 |
| FR-022 | Metrics, logs, functional checks and independent outage notification | 11, 17 |
| FR-023 | Change review, snapshots, drift and approved apply; procedures deferred | 3, 12 |
| FR-024 | Recovery targets and backup architecture; runbooks deferred | 10, 14 |
| FR-025 | One operational AD | 6, 17 |
| FR-026 | Managed Windows workstations | 6–7, 17 |
| FR-027 | Optional Intune Windows/mobile evaluation | 7 |
| FR-028 | Required long-term hybrid integration | 7, 17 |
| FR-029 | Pilot OU for low-risk testing; isolated temporary domain for destructive work | 6–7 |
| FR-030 | Existing tenant retained; explicit licensing and access administration | 7 |
| FR-031 | Advanced Entra policies future, licence-dependent | 7 |
| FR-032 | Optional hosts and conditional centralized cluster management | 2–3 |
| NFR-001 | SANDBOX isolation and explicitly managed shared-host/domain risks; verify | 2, 5–6, 14, 17 |
| NFR-002 | Least privilege, role groups, runner permissions | 5–7, 12 |
| NFR-003 | Protected secrets and state, publication review | 12–13 |
| NFR-004 | No public management interfaces | 5, 9 |
| NFR-005 | MFA where supported; VPN key-only limitation documented | 6–7, 9 |
| NFR-006 | Recovery targets, provisional household continuity objective and outstanding service-specific values | 10 |
| NFR-007 | Restore verification required; no test performed | 10 |
| NFR-008 | Controlled experiments, isolation, capacity limits and tested ISP fallback | 2–3, 5–6, 12 |
| NFR-009 | Idempotent configuration and repeatable templates | 3, 12 |
| NFR-010 | Git/change history, approved changes | 12–13 |
| NFR-011 | Design, reviewed inventory, as-built and recovery/runbook requirements | 10, 13 |
| NFR-012 | Capacity budgets and conditional concurrency | 3–4 |
| NFR-013 | Independent recovery, portable configuration and reacceptance after relocation | 4, 10, 12–14 |
| NFR-014 | Reuse hardware, capacity-based expansion, conditional subscriptions | 2–3, 7 |

## 16. Consolidated engineering decision register

The following register consolidates the discussion decisions. Some early decisions were recorded as proposals during design and are carried forward as the adopted baseline where consistent with later approval; hardware/compatibility-dependent decisions remain conditional. Decision identifiers preserve the discussion history; later decisions refine earlier ones. All choices are subject to the remaining verification gates.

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
| DD-053 | Auto sync of standard operational users, scoped exceptions. |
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
| DD-073 | Hybrid hosted and internal runner architecture. |
| DD-074 | Dedicated automation VM. |
| DD-075 | Protected CI/CD secrets and Ansible Vault. |
| DD-076 | One authoritative public LLD and reusable code; publication and execution refined by DD-089–091. |
| DD-077 | Independent protected remote IaC state, provider TBD. |
| DD-078 | Separate CORE and SANDBOX configurations/state; FOUNDATION split as refinement. |
| DD-079 | External HDD baseline, independent PBS target, future off-site copies. |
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

## 17. Parent document change register

CR-001–019 were incorporated in Charter v0.4, Requirements v0.4 and HLD v0.8. CR-018 was refined to one authoritative public LLD. CR-020–022 and risk-treatment consistency refinements are incorporated in Requirements v0.5, HLD v0.9 and this revision. CR-023 supersedes earlier blanket-private inventory guidance and is incorporated in Documents 01–06. CR-024 simplifies the repository layout and integrates the tracker dashboard into the root README; it does not alter infrastructure requirements, security treatments or delivery dependencies. This is document reconciliation, not implementation or verification.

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

Additional consistency edits in the same revisions: distinguish target inventory from installed equipment; incorporate optional compute expansion, corrected firewall sizing and conditional concurrency; update recovery expectations for the gateway and newly introduced operational dependencies. These are elaborations of the tracked changes and existing NFR-006/NFR-012, not silently added user-approved requirements.

## 18. Remaining qualification gates and lifecycle handoff

Design discussions are complete for the selected scope. This document is not authorization to build or expose services. The following are unresolved physical, commercial or compatibility facts and final-review design refinements. Carry them into Security & Risk Assessment (05), Implementation Plan (06), and Verification & Acceptance Plan (07).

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

No actual configurations, purchases, licences, restore tests, throughput benchmarks or security validation have been completed by this design. The conditional baseline intentionally does not depend on unacquired hardware or unlicensed features. Follow-up architectural changes should be versioned; implementation tasks and operational procedures remain separate.

## 19. Design references

Historical inputs at initial review: `01-definition-charter.md` v0.4, `02-definition-requirements.md` v0.5, `03-design-high-level.md` v0.9. Risk treatments: `05-design-security-risk.md` v1.0. Design decisions derive from the engineering discussions and explicit final approval. Selected vendor references checked November 30, 2026:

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
| 1.3 | December 2, 2026 | CR-024: reconcile five-directory layout, documentation ownership and integrated README tracker. |
| 1.2 | December 2, 2026 | CR-023: public-first inventory, monorepo layout, colocated templates, executable paths and execution boundary. |
| 1.1 | December 1, 2026 | Reconcile parents and sole public LLD; incorporate approved risk treatments, future administrative VM sizing, dependency controls and illustrative addressing. |
| 1.0 | November 30, 2026 | Initial approved detailed design baseline. |

**Document maintenance:** Review when requirements, security boundaries, hardware assumptions or major architecture decisions change. Maintain one authoritative public design, with restricted operational values and evidence separately. Annual review is the minimum governance cadence; material changes trigger earlier review.
