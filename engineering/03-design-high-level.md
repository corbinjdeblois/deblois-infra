# Deblois Tech — High-Level Architecture Design

**Version:** 1.1
**Date:** December 2, 2026
**Parent:** [Requirements v0.6](02-definition-requirements.md)

* * *

## 1. Purpose

This document defines the high-level infrastructure architecture for Deblois Tech.

The architecture supports operational personal and business services alongside an isolated environment for infrastructure engineering, automation, and experimentation.

It establishes the major infrastructure components, their responsibilities, and their relationships. Detailed configurations, addressing and resource allocation are defined in Document 04; implementation procedures belong in Document 06 and operational runbooks.

## 2. Architecture Overview

Deblois Tech will use a hybrid infrastructure architecture comprising:

* **Microsoft Cloud:** Existing Microsoft 365 Business Basic (no Teams) and Entra ID Free.
* **CORE:** Operational systems providing personal and business services.
* **SANDBOX:** Experimental VMs and applications used for development and testing.
* **Shared Infrastructure:** Virtualization (including cluster management when enabled), physical networking, storage, backup, and monitoring.

The compute design consists of **one primary Proxmox host plus `n` optional additional hosts (`n ≥ 0`)**. Additional nodes may be repurposed laptops, mini PCs, or servers. A single host operates standalone; eligible hosts may be joined into one shared Proxmox VE cluster when cluster networking, quorum, and reliability have been designed.

The architecture does **not** prescribe a fixed number of nodes, VMs, containers, or hosted applications. Capacity, licensing, security, and operational requirements determine what is deployed at any given time.

CORE workloads will normally be placed on the primary host, and SANDBOX workloads on additional hosts when available. Workload placement is a preference, not an absolute host-to-environment mapping. **CORE and SANDBOX are separated through network and access policies**, not by cluster membership alone. In a shared cluster, all nodes participate in the same management and quorum domain.

### 2.1 Physical infrastructure — what plugs into what

The dedicated former desktop (16 GiB RAM) is the initial bare-metal Proxmox host. The primary gateway is an OPNsense VM on that host, with separate physical WAN and LAN interfaces. The diagram represents the target wiring, not installed or verified equipment.

```mermaid
flowchart TD
    cloud["Microsoft 365 and Entra ID"] -.- inet["Internet"]
    inet --- isp["ISP modem or ONT"]
    isp ---|WAN| wan["Dedicated WAN NIC"]
    subgraph main["Primary bare-metal Proxmox host"]
        wan --- wb["Isolated WAN bridge"]
        wb --- fw["OPNsense gateway VM"]
        fw --- lb["VLAN-aware LAN bridge"]
        lb --- lan["Dedicated LAN NIC"]
        lb --- guests["VMs in assigned zones"]
    end
    lan ---|802.1Q trunk| sw["Managed L2 switch"]
    sw --- desk["Wired residential devices"]
    sw --- ap["VLAN-aware Wi-Fi AP"]
    ap -.- wifi["Wireless clients"]
    sw -.- nodes["Optional hosts: 0 to n"]
    main -.- backup["Independent external backup HDD"]
```

- **Gateway.** OPNsense provides household internet, DHCP, routing and stateful inter-zone policy. Prefer ISP bridge/passthrough where supported; verify double NAT, public connectivity and IPv6 before exposing services. The WAN bridge has no host management address or unrelated guests. A dedicated physical firewall is an optional future reliability improvement.
- **Switches and hosts.** Start with one managed 802.1Q L2 switch. Existing L3-capable equipment may operate in L2 mode. Carry only required VLANs on each trunk. No initial inter-VLAN routing on the switch.
- **Wireless.** Use a VLAN-aware AP, with separate residential, IoT and guest SSIDs and restricted management. Power it through a supported adapter or compatible PoE source. Existing ISP Wi-Fi must not bypass segmentation.
- **Backup attachment.** Use independently recoverable external storage initially; a separate physical backup server is the target architecture.
- **Availability.** Host or gateway failure and host maintenance can interrupt household internet, VPN and local services. This initial dependency is accepted. Cloud services remain reachable via an independent internet connection. Retain local emergency management and a validated manual fallback to the original ISP router for basic household internet. Household members must be able to use offline instructions without infrastructure credentials. The fallback is independent of Proxmox and must not bridge protected VLANs into the temporary household network. Full infrastructure recovery remains separate.

### 2.1.1 Emergency household connectivity

```mermaid
flowchart LR
    isp["ISP service"] --> router["Original ISP router in routing mode"]
    router --> clients["Household devices"]
    host["Proxmox / OPNsense unavailable"] -.-> isolated["Protected infrastructure remains isolated"]
```

This is a manual continuity path, not redundant routing or automatic failover. Verify router mode, ISP handoff, DHCP and Wi-Fi before relying on it. Basic household internet has a provisional 15-minute restoration target under working ISP/router conditions.

### 2.2 Logical architecture — what runs where

Network zones restrict access independently of host placement. The firewall VM is the initial inter-zone routing and enforcement point. The diagram shows logical relationships, not a fixed guest count or complete firewall rule set.

```mermaid
flowchart TB
    internet["Internet"] --> fw["OPNsense gateway and VPN"]
    fw --> mgmt["Management: hypervisor and monitoring"]
    fw --> core["CORE: operational AD and private applications"]
    fw --> sandbox["SANDBOX: test VMs and containers"]
    fw --> res["Residential clients"]
    fw --> iot["IoT devices"]
    fw --> guest["Guest clients"]
    fw --> dmz["DMZ: HTTPS reverse proxy"]
    fw --> media["MEDIA: dedicated Jellyfin VM"]
    fw --> auto["AUTOMATION: restricted runner"]
    dmz -.->|Approved backend flow via firewall| media
    core -.-> cloud["Microsoft Entra ID and Microsoft 365"]
    subgraph isolated["Optional isolated lab"]
        br["No-uplink virtual bridge"] --- test["Destructive test workloads"]
    end
```

**Placement and access.** CORE and SANDBOX are workload classifications, not physical hosts. MEDIA and DMZ are restricted operational zones, and AUTOMATION is a privileged infrastructure zone. All routed access is default-deny with explicit service exceptions. Controlled SANDBOX pilot clients may use operational AD/DNS only through approved paths; destructive identity and network tests use isolated infrastructure. Storage and cluster zones may be reserved for future use. Numeric IDs, addressing, allowed flows and VM placements belong in Document 04.

### 2.3 Cluster Operations and Failure Boundaries

A shared cluster is an **optional scaling mode**, not a prerequisite for running CORE services. CORE and SANDBOX remain separate workload and network classifications, but cluster members share a management and configuration boundary.

* **One host (`n = 0`):** Operate Proxmox standalone. CORE and SANDBOX can share the host with network, access, and resource separation.
* **Two hosts (`n = 1`):** A cluster requires an explicit quorum strategy, potentially an independent QDevice. Otherwise, keep hosts standalone until justified.
* **Three or more hosts (`n ≥ 2`):** A shared cluster is practical when hosts and network are qualified. Quorum depends on the number of voting members and a majority remaining available; node count alone does not guarantee workload availability.
* **Host failure:** Services on a failed host may stop even while the cluster retains quorum. VM recovery or migration requires suitable compute, storage, networking, and (for automatic recovery) HA configuration.
* **Cluster experiments:** Destructive Corosync, quorum, and management-plane testing belongs in a nested or separate disposable lab, not on a shared cluster hosting CORE.

Shared/distributed storage (including Ceph), automatic HA, and host failover are not assumed for the initial build. Additional nodes do not replace independent backups.

## 3. Network Architecture

### 3.1 Network Segmentation

| Zone | Purpose |
| --- | --- |
| Management | Hypervisor, network equipment and monitoring administration |
| CORE | Operational identity and private services |
| SANDBOX | Development, testing and experimental workloads |
| Residential | Personal workstations and household clients |
| IoT | Restricted smart devices and media clients |
| Guest | Internet-only guest devices, with client isolation |
| DMZ | Internet-facing HTTPS reverse proxy |
| MEDIA | Dedicated Jellyfin backend, separated from private applications |
| AUTOMATION | Restricted CI/CD and automation execution |
| Storage / Cluster | Reserved for future dedicated traffic if required |
| VPN | Routed remote-administration access, not a physical VLAN |
| Isolated Lab | Destructive experiments on a no-uplink virtual network |

The firewall routes between deployed VLAN-backed zones under a default-deny policy. Storage and Cluster are optional reserved zones. No VPN or public-service access implies unrestricted access to internal networks.

### 3.2 Switching and Routing

The network architecture will distinguish between switching, routing, and firewall enforcement.

* **L2 switching:** Provides connectivity within VLANs and carries tagged VLANs between supported devices.
* **L3 switching:** Provides the capability to route between networks, if required in future designs.
* **Router/firewall:** Provides internet connectivity, inter-VLAN routing, and security policy enforcement.
* **Proxmox virtual networking:** Connects virtual machines to their assigned VLANs or isolated virtual networks.
* **Cluster network:** Carries low-latency Corosync communication between the wired Proxmox hosts; it is restricted to host management, not SANDBOX guest workloads.

The initial design routes traffic between protected VLANs through the virtualized OPNsense firewall. Same-VLAN traffic is not subject to routed firewall policy; use host controls and separate security zones where isolation is required.

This provides a consistent location for enforcing security policies.

If inter-VLAN routing is later moved to an L3 switch, equivalent security controls must be implemented to prevent unintended access between network zones.

### 3.3 Network Security

The following security principles will apply:

* SANDBOX must not have unrestricted access to CORE or Management; approved pilot AD/DNS flows are limited exceptions.
* Guest devices cannot reach private networks. IoT devices may reach only explicitly approved services.
* Public HTTPS terminates at the DMZ reverse proxy; only approved backend traffic reaches MEDIA. No direct public access to CORE, Management, or automation.
* Automation identities and network access are scoped to approved targets; restricted deployment runners do not execute untrusted public workflows.
* Experimental DNS and DHCP services must not affect operational or residential networks.
* Management interfaces must be accessible only from authorized devices and identities.
* Residential devices may access explicitly permitted CORE application services.
* Internet access for SANDBOX must be controlled according to testing requirements.
* Network experiments capable of disrupting shared infrastructure must use stronger isolation where necessary.
* Additional hosts must not bridge experimental DHCP or DNS traffic into the residential network.
* SANDBOX guest workloads must not gain access to Proxmox host or cluster administration; changes to shared management are treated as CORE-impacting changes.

Firewall rules, VLAN IDs, subnets, routing configurations, cluster-management access, and switch-port assignments will be defined in the low-level design.

### 3.4 Remote Access

Remote infrastructure administration uses WireGuard on OPNsense with per-device credentials, split tunneling and restricted routes, subject to ISP reachability. Infrastructure management interfaces are not directly exposed to the public internet. Public authenticated media access uses a separate HTTPS path, not administrative VPN access.

WireGuard keys provide device authentication, not native user MFA. Use MFA at supported administrative and business services; review the VPN authentication limitation in the security assessment. Local emergency management must remain possible without the gateway or AD. If direct inbound VPN is unavailable, evaluate an approved alternative before deployment.

## 4. Compute and Virtualization

### 4.1 Extensible Proxmox Environment

Proxmox VE is the proposed hypervisor for physical compute hosts. The environment starts with one primary host and can expand by adding eligible hosts as capacity and engineering needs change.

| Component | Role | Quantity |
| --- | --- | --- |
| Primary host (`pve-01`) | Initial compute and preferred CORE placement | 1   |
| Additional hosts | Extra compute, preferred SANDBOX placement, and optional cluster members | `n ≥ 0` |
| Virtual machines / containers | CORE and SANDBOX workloads | Variable, limited by available resources |
| Hosted applications / services | Personal, business, and experimental capabilities | Variable, driven by requirements |

The dedicated former desktop has 16 GiB RAM, six physical cores / twelve threads and an existing 2 TB HDD. The Acer starts with the existing HDD for system and VM storage. An SSD is an optional performance upgrade. Independent backup storage is required before protected use. Older laptops and a potential larger server are optional; neither is assumed available for initial capacity. Hardware and network qualification remains required.

The environment may remain standalone until cluster membership is beneficial and technically sound. If clustering is enabled, host names, quorum design, and membership will be documented in low-level design and inventory rather than fixed by this HLD.

### 4.2 Additional Node Qualification

Before joining the cluster, each additional computer must be evaluated for:

* Hardware virtualization support, CPU compatibility, memory, and storage health.
* Reliable wired Ethernet and stable, low-latency cluster communication.
* Safe continuous operation, cooling, power restoration, and disabled sleep/hibernation.
* Compatible Proxmox releases and sufficient capacity for assigned workloads.

Laptops are intended to remain powered on, but that operating assumption must be validated. Adding any node requires reviewing cluster quorum and shared operational risk.

### 4.3 Workload Placement and Availability

CORE should normally run on the primary host, with additional nodes used predominantly for SANDBOX. If capacity, reliability, and security justify it, either environment may have workloads on other eligible hosts. **Network zones and access controls remain the actual separation boundaries**, regardless of placement.

The number of VMs or application instances is not predetermined. Placement and resource reservations will be based on live capacity, workload criticality, licensing, and the need to protect CORE from experimental contention.

A shared Proxmox cluster is one administrative failure domain. CORE-impacting changes to the cluster require controlled validation; destructive infrastructure experiments use a separate lab. Local VM storage is acceptable initially, and no HA, shared storage, Ceph, or live migration capability is assumed without design and verification.

### 4.4 Scaling decisions

| Observed need | Architecture response | Decision criteria |
| --- | --- | --- |
| A new service fits an existing VM | Add the application or container in its existing zone | Compatible privileges, maintenance windows, resource headroom, and recovery needs |
| A workload needs a separate OS, privilege boundary, or update schedule | Place a new VM on an eligible host | The guest fits after reserving resources for CORE and the hypervisor |
| Experimental load competes with operational services | Limit or stop experimental guests, then consider a qualified additional host | Measure memory pressure, CPU contention, disk latency, and free storage during normal CORE use |
| Several hosts need common administration | Evaluate clustering for eligible hosts | Review management connectivity, quorum, maintenance behaviour, and recovery |
| Media or persistent data growth exceeds disk capacity | Expand the appropriate storage tier and independently size protected data backups | Check growth rate, backup duration, and time to restore required data |

### 4.5 Environment Classification

CORE and SANDBOX classify workloads by purpose, data importance, and allowed access. They do not correspond to one fixed physical host, one VM, or a required VM count. Workloads can be added, removed, or promoted without changing this architecture, provided isolation, resource, and operational requirements remain satisfied.

## 5. Identity and Endpoint Architecture

### 5.1 Microsoft Cloud Identity

Deblois Tech currently uses **Microsoft 365 Business Basic (no Teams)**.

The existing Microsoft tenant will remain the operational cloud identity environment.

Current licensed capabilities include:

* Microsoft Entra ID Free.
* Exchange Online business email.
* Microsoft 365 web and mobile productivity services.
* OneDrive and SharePoint.
* Basic cloud identity and authentication administration.

Existing business accounts will remain cloud-managed during initial deployment.

The local infrastructure must not become a required dependency for normal Microsoft 365 authentication and email access. Cloud-only privileged and emergency accounts remain independent of local AD and synchronization.

Advanced Microsoft Entra licensing features and full Microsoft Intune management are not included in the current subscription.

These capabilities may be introduced later when justified.

Use separate daily-use and privileged accounts. Enable MFA for business access where supported and scope service accounts to their assigned tasks. Keep a cloud-managed administrative recovery path independent of the home lab. A dedicated hardened administrative VM is a progressive security improvement, subject to compute and licensing; trusted physical endpoints and hypervisor security remain necessary.

### 5.2 Operational Active Directory

One permanent operational AD DS forest and domain resides in CORE, initially with one domain controller and AD-integrated DNS. It supports managed Windows workstations, OUs, security groups, GPOs and PowerShell administration. Use separate standard, privileged and service identities, role-based group assignments and scoped delegation. Production Windows licensing and CAL requirements must be satisfied before operational use.

### 5.3 Identity Engineering and Testing

Routine identity and GPO experiments use dedicated pilot OUs, test users and test computers within the operational domain. Pilot permissions and policies are scoped to those objects; domain-wide changes remain privileged and require controlled review. OUs are administrative boundaries, not independent security or failure domains. Destructive directory, DNS or domain-wide tests use temporary isolated domains with separate credentials and no synchronization to the real cloud tenant. Shared-domain risk is explicitly accepted for controlled low-risk learning.

### 5.4 Hybrid Identity

Hybrid identity is a required long-term capability, not a prerequisite for every initial workload. Operational AD is authoritative for synchronized accounts; Microsoft Entra remains authoritative for cloud-only identities. Password Hash Synchronization supports cloud authentication during local outages. Synchronize eligible ordinary operational users from approved OUs; exclude privileged, service and test identities by default. Cloud-only emergency and administrator accounts must remain independent. Assign paid Microsoft 365 licenses deliberately, separately from identity creation.

Microsoft Entra Cloud Sync is the preferred synchronization technology, subject to current supported features, agent requirements and compatibility with the required hybrid device identity. If it cannot meet the approved requirements, evaluate a supported alternative before deployment. Existing tenant account matching, UPNs, attributes and synchronization scope require careful validation using an explicitly scoped unlicensed pilot identity before operational integration. Destructive cloud identity tests must not use the operational tenant.

### 5.5 Endpoint Management

| Device relationship | Role in this design |
| --- | --- |
| AD domain join | Local Windows computer identity, authentication and GPOs; validate with controlled pilot objects. |
| Microsoft Entra join | Cloud directory device identity; distinct from local AD domain join. |
| Hybrid join | Operational Windows devices joined to AD and registered with Entra; required long-term, subject to compatibility. |
| Intune enrollment | Optional Windows and mobile management/compliance capability; evaluate licensing separately from device identity. |

Advanced Entra policies and Intune remain optional, licence-dependent future capabilities. Preserve the existing Microsoft 365 service and independent cloud recovery path.

## 6. Application Architecture

### 6.1 Operational Applications

| Capability | Selected or intended technology | Environment |
| --- | --- | --- |
| Authenticated media streaming | Jellyfin in a dedicated Linux VM | CORE / MEDIA |
| Public media ingress | HTTPS reverse proxy | DMZ |
| Internal applications | Separate private Linux or Windows workloads | CORE |
| Business email and productivity | Microsoft 365 | Cloud CORE |

Authorized local and internet users can access Jellyfin through controlled paths. The reverse proxy is the public HTTPS entry point, and its backend access is restricted to the media service. Jellyfin is isolated from private application and identity workloads; use independent local application accounts, no operational AD connectivity or reused directory credentials. LDAP/SSO learning is permitted in trusted internal applications or isolated SANDBOX services with test identities. Public reachability, TLS and media capacity depend on ISP connectivity and security validation. Photo management is outside current scope.

### 6.2 Container Hosting

Docker and Compose are the initial application platform, running within Linux VMs rather than directly on the hypervisor. Separate public-facing media, private operational containers and experimental containers by VM and network role. Persist application configuration and data outside disposable container instances. Media storage is a separate data volume with read-only access from the playback container where practical.

### 6.3 Future Application Platforms

Infrastructure provisioning, configuration automation, CI/CD and monitoring are required long-term capabilities. Kubernetes and self-service provisioning remain future maturity objectives, initially developed in SANDBOX. Neither is required for the initial operation of CORE applications. Workload counts and deployment timing depend on capacity, security and operational value.

## 7. Storage and Backup Architecture

### 7.1 Storage

On the Acer, host and guest volumes share the existing physical HDD. Keep replaceable media logically separate from protected state. On a qualified replacement server, prefer SSD system/VM storage and a bulk tier when available. Initial VM storage uses LVM-thin, with ext4 for host and bulk media filesystems. Avoid deliberate storage overprovisioning and monitor pool capacity. No RAID, Ceph, NAS, or shared-storage availability is assumed. A future NAS may replace local media storage if justified.

Persistent data is independent of disposable containers. Use a separate media virtual disk and guest filesystem rather than placing movie files inside the container image. Detailed capacities and mount specifications belong in Document 04.

### 7.2 Backup and Recovery

Use an independent external HDD initially, a separate physical Proxmox Backup Server as the target, and required later encrypted off-site copies for irreplaceable data (3-2-1 target). Initial site-level loss risk is accepted until that enhancement is delivered. Keep recovery material retrievable without the primary host or local identity infrastructure. The attached external drive is a separate storage medium, not complete protection against ransomware or site loss. Disconnect it when practical without compromising recovery targets.

Protect important VM and service configuration, application metadata, supported AD recovery material, firewall and Proxmox configuration, and automation state. Replaceable movie files are excluded from backups by agreement. Each operational service requires documented RPO/RTO targets and tested recovery; detailed retention and targets are in Document 04. A short firewall recovery target depends on replacement compute or a viable household fallback.

VM snapshots assist short-term rollback but do not replace backups. Additional cluster members do not themselves provide independent backup or automatic recovery. Documented restoration and acceptance evidence are required before relying on the affected services.

## 8. Infrastructure Automation and Monitoring

### 8.1 Engineering Toolchain

| Technology | Responsibility |
| --- | --- |
| Git / GitHub | Authoritative desired configuration, version history and review |
| Terraform / OpenTofu | Infrastructure provisioning and controlled teardown |
| Ansible | Repeatable, idempotent configuration management |
| PowerShell | Windows and Active Directory automation |
| Python / Bash | Specialized scripting, integrations and tools |
| Docker Compose | Container application definitions |
| GitHub Actions | Validation and approved deployment orchestration |

Separate FOUNDATION, CORE and SANDBOX provisioning configurations, state, and permissions; FOUNDATION groups critical shared services and is not a third operational environment. Use protected independent remote state with locking, encryption and recovery history. Backend selection remains open. Git defines desired state; emergency manual changes are permitted with subsequent reconciliation.

```mermaid
flowchart TD
    public["Public monorepo: docs, inventory and code"] --> validate["GitHub-hosted validation"]
    public -->|Reviewed pinned revision| approve["Authorized local execution or isolated trusted workflow"]
    protected["Protected inputs and credentials"] --> approve
    approve --> runner["Restricted self-hosted Linux runner"]
    runner --> foundation["FOUNDATION"]
    runner --> core["CORE"]
    runner --> sandbox["SANDBOX"]
    runner --> state["Protected remote state"]
```

Cloud runners perform static validation; privileged plans and deployments execute only through an authorized local process or isolated trusted runner over approved internal paths. No public repository workflow runs on the privileged self-hosted runner. A private execution repository is optional only if needed for restricted GitHub workflow orchestration; otherwise use reviewed pinned code locally. Do not expose management; scope credentials and approvals. Validate repeatability, pin and review dependencies, detect updates automatically where supported, explicitly approve operational deployment and maintain rollback.

### 8.2 Monitoring

Use Prometheus for metrics, Grafana for dashboards, Loki for centralized logs, Alertmanager for alert delivery, and compatible exporters/agents. Monitor physical resources, hypervisor and guests, network equipment, DNS, authentication, synchronization, backups and applications. Combine internal metrics/logs with black-box functional checks, including media availability. Host the monitoring stack in a dedicated internal VM when capacity permits; use an independent external heartbeat monitor to detect loss of the local monitoring path. An alert indicates loss of service or communication, not necessarily the exact root cause. Retention, intervals and thresholds are detailed design or operational parameters.

### 8.3 Professional portfolio and repository architecture

Maintain one authoritative public monorepo, `deblois-infra`, with five main directories: `engineering/` for Documents 01–07; `inventory/` for reviewed actual infrastructure records; `systems/` for as-built technical documentation; `operations/` for runbooks, verification evidence and incident records; and `executable-infrastructure/` for code, configuration and engineering tools. GitHub workflow and issue-template files remain in root `.github/`. Keep reusable templates beside their corresponding records. Record significant design decisions in the relevant engineering documents and existing change register; use Git and issues for history rather than a separate decision directory. The root README introduces the project and contains the generated implementation dashboard, with links to technical documentation and measured outcomes. The tracker is a self-contained tool under `executable-infrastructure/implementation-tracker/`; it derives readiness from reviewed dependencies and GitHub issue states without access to live infrastructure. Embedded design diagrams stay in HLD and LLD.

Public by default, restricted by necessity. Reviewed actual RFC 1918 infrastructure addresses, VLANs, role hostnames, infrastructure hardware/VM/service inventory, port-role mappings, non-sensitive desired configuration and sanitized evidence may be published. Exclude credentials, recovery codes, private keys, state/plan files, raw backups, personal identifiers (including client MACs and serial numbers), sensitive account/tenant identifiers, live WAN endpoints and sensitive ingress details, unredacted logs and exploit-enabling unresolved weaknesses. Review combinations of otherwise innocuous data; never rely on address secrecy as an access control. Store restricted material outside the public repository in appropriate protected storage; create a private repository only for a demonstrated need for restricted version-controlled material.

Use the public monorepo for reviewed non-sensitive configuration; inject restricted inputs at execution. Keep hosted validation separate from privileged deployments. Do not split components into repositories unless independent releases, ownership, access boundaries or reuse justify it. The detailed layout and publication rules are in Document 04.

## 9. SANDBOX-to-CORE Service Promotion

SANDBOX provides an environment for safely developing and validating infrastructure capabilities before operational deployment.

The preferred approach is to promote **validated configurations, automation, and application releases**, rather than move experimental machines directly into CORE. This also applies to experiments hosted on optional additional nodes: operational instances are deployed separately into CORE, rather than reclassifying disposable SANDBOX VMs.

### 9.1 Service Promotion Process

```mermaid
flowchart TD
    IDEA["Approved Requirement or Change"]
    DEVELOP["Develop in SANDBOX"]
    VERIFY["Validate Functionality, Security, and Recovery"]
    GATE{"Validation Passed?"}
    DEPLOY["Deploy Approved Configuration into CORE"]
    CONFIRM["Verify Operational Deployment"]
    OPERATE["Monitor and Maintain"]

    IDEA --> DEVELOP
    DEVELOP --> VERIFY
    VERIFY --> GATE
    GATE -->|"No"| DEVELOP
    GATE -->|"Yes"| DEPLOY
    DEPLOY --> CONFIRM
    CONFIRM --> OPERATE
```

### 9.2 Promotion Principles

Before a capability becomes operational:

* Required functionality must be verified.
* Security and access controls must be reviewed.
* Relevant configuration and dependencies must be documented.
* Important data must have an appropriate recovery method.
* Deployment and rollback procedures must be established where necessary.

### 9.3 Example — Application Promotion

A Jellyfin deployment may begin in SANDBOX using temporary test media.

Once validated, its approved application configuration can be deployed into a separate CORE environment with operational storage and access controls.

Experimental workloads will not receive unrestricted access to operational media or application data.

### 9.4 Example — Active Directory

Low-risk GPO, group, OU and PowerShell changes are validated using scoped pilot objects in the operational AD domain. Promote reviewed policy and automation to the intended operational OUs only after validation. Domain-wide or destructive experiments require a separate temporary isolated domain and separate credentials; never promote disposable domain controllers into operational use. This approach balances practical identity engineering with acknowledged shared-domain risk.

## 10. Architecture Decisions and Constraints

### 10.1 Approved Architecture Decisions

| Decision | Rationale |
| --- | --- |
| Dedicated bare-metal Proxmox; one primary plus `n` optional hosts | Predictable base and scalable compute |
| Optional clustering with explicit quorum design; no HA or Ceph assumed | Avoid unsupported availability claims |
| CORE preferred on primary; SANDBOX preferred on optional hosts | Placement preference, not a security boundary |
| Shared management plane and constrained resources treated as critical | Limits experimentation impact on operational services |
| Virtualized OPNsense with dedicated WAN/LAN interfaces | Central policy enforcement using existing compute; accept household outage dependency |
| Default-deny VLAN routing with distinct DMZ, MEDIA and AUTOMATION zones | Reduce access and compromise blast radius |
| One operational AD domain with scoped pilots and optional isolated test domains | Practical identity engineering with explicitly managed shared-domain risk |
| Required hybrid identity with cloud authentication independence | Preserve Microsoft 365 and learn hybrid administration |
| VPN-only management; restricted HTTPS media ingress | Separate administrative and user-facing exposure |
| Qualified local storage, optional tiering, independent backups and future separate PBS | Match performance and recovery needs without assuming redundant hardware |
| Docker in role-separated Linux VMs; Kubernetes later | Establish application fundamentals with clear boundaries |
| Git-based desired state, separated IaC environments and protected remote state | Repeatable changes and reduced automation blast radius |
| Internal observability and external heartbeat | Detect both partial service failures and loss of the local monitoring path |
| One public monorepo with reviewed actual inventory; restricted fields only as needed | Demonstrate engineering work without exposing sensitive details |

These decisions are approved design intent. Hardware, ISP, licensing, capacity, security and compatibility qualification remain required before implementation. Detailed decision history is retained in Document 04.

### 10.2 Current Constraints

* One dedicated former desktop with 16 GiB RAM and an existing 2 TB HDD. SSD and backup disk are proposed, not verified acquisitions.
* Older laptops are available for assessment. Their usable capacity, wired connectivity, and suitability for continuous operation remain open.
* Limited initial hardware budget.
* Existing residential networking infrastructure; virtualized gateway creates a shared availability dependency.
* Microsoft 365 Business Basic (no Teams) subscription.
* No confirmed Windows Server production licensing.
* Potential upcoming relocation.
* Single primary infrastructure administrator.
* No guaranteed physical redundancy.

## 11. Remaining Qualification Gates

The high-level design has been reconciled with the approved detailed design. The following items are not confirmed implementation facts:

| Gate | Required resolution |
| --- | --- |
| Hardware and capacity | Confirm NIC mapping, switch/AP features, storage acquisition, supported guest sizing and workload concurrency. Qualify optional compute only if adopted. |
| ISP | Confirm handoff, bridge/passthrough, inbound reachability or approved alternative, IPv6 and upload capacity. |
| Identity and licensing | Verify supported Windows licensing/CALs, Entra sync and hybrid join compatibility, tenant matching, and recovery accounts. |
| Security | Review public media ingress, VPN authentication, shared-domain risk, network enforcement, and privileged runner trust. |
| Backup | Size/acquire independent storage, verify supported AD backup/restore and household gateway fallback. |
| Automation and monitoring | Select compatible IaC provider/backend and supported agents; validate approval enforcement and independent alerts. |
| Portfolio | Review public documents, code and history for disclosure; permit reviewed non-sensitive operational values; restrict sensitive fields. |

These are readiness conditions, not instructions to build. Detailed design specifications are in Document 04; Documents 05–07 will address risk, implementation and acceptance.

## 12. Requirements and design review

| Requirement IDs (Specification v0.5) | Architecture coverage |
| --- | --- |
| FR-001–005, FR-032 | Sections 2–4: compute placement, controlled access, inventory, pilot exceptions, remote administration and optional centralized management. |
| FR-006–009, FR-025–031 | Sections 5 and 9: operational AD, scoped pilots, hybrid identity, independent cloud access and optional endpoint capabilities. |
| FR-010, FR-012–014 | Sections 3, 6 and 7: authenticated media ingress, private applications, persistent data and independent recovery. |
| FR-011 | Retired; photo management excluded. |
| FR-015–019 | Sections 6 and 8: containers, repeatable provisioning, automation, validation and controlled CI/CD. |
| FR-020–021 | Future Kubernetes and self-service capability; detailed design deferred. |
| FR-022–024 | Sections 7–9: observability, recovery and controlled change. |
| NFR-001–005 | Sections 2, 3, 5 and 8: isolation, privileges, authentication, and secret handling. |
| NFR-006–011 | Sections 2, 4, 7–9: shared failure risks, recovery, restore testing, traceable automation and secure documentation. |
| NFR-012–014 | Sections 4, 7, 8 and 10: capacity, cost and relocation. |

Coverage is architectural, not verification evidence. Required capabilities may be delivered at different times. Optional and future capabilities are evaluated when they enter scope.

| Lifecycle document | Decisions or evidence to carry forward |
| --- | --- |
| 04 · Detailed Technical Design | Approved component specifications, reconciled parent references, sole public LLD policy and risk-treatment refinements. |
| 05 · Security & Risk Assessment | Documented risks, conditional residual targets, accepted limitations and capability-specific security gates. |
| 06 · Implementation Plan | Scope, dependency order, checkpoints and rollback. |
| 07 · Verification & Acceptance Plan | Map in-scope requirements to evidence for isolation, cloud independence, functional health, repeatability and timed restore. |

At the ready-to-build review, confirm requirements, detailed design, risks and acceptance criteria together. Implementation follows that review. Operations maintains inventory, monitors capacity, tests recovery, and feeds measured changes into the design.

* * *

**Revision History**

| Version | Date | Change |
| --- | --- | --- |
| 1.1 | December 2, 2026 | CR-024: simplify repository organization and integrate the implementation dashboard into the root README. |
| 1.0 | December 2, 2026 | Reconcile public-first architecture, colocated templates and isolated deployment execution. |
| 0.9 | December 1, 2026 | Incorporate risk treatments: independent ISP fallback, application identity isolation, progressive privileged administration, dependency review and long-term off-site recovery. |
| 0.8 | November 30, 2026 | Reconcile approved LLD decisions, update embedded diagrams, identity, gateway, network zones, storage, automation and public repository architecture. |
| 0.7 | November 29, 2026 | Previous high-level architecture baseline. |

**Document Maintenance**

This document defines the high-level infrastructure architecture of Deblois Tech.

It will be reviewed annually and updated when requirements, infrastructure capabilities, or significant architectural decisions change.

Detailed configurations, implementation tasks, and operational procedures are maintained separately.
