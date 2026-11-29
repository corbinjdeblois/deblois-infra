# Deblois Tech — High-Level Architecture Design

**Version:** 0.5**Date:** November 29, 2026**Parent:** DTE-002 — Infrastructure Requirements Specification

* * *

## 1. Purpose

This document defines the high-level infrastructure architecture for Deblois Tech.

The architecture supports operational personal and business services alongside an isolated environment for infrastructure engineering, automation, and experimentation.

It establishes the major infrastructure components, their responsibilities, and their relationships. Detailed configurations, addressing, resource allocation, and implementation procedures will be defined during low-level design.

## 2. Architecture Overview

Deblois Tech will use a hybrid infrastructure architecture comprising:

* **Microsoft Cloud:** Existing Microsoft 365 Business Basic (no Teams) and Entra ID Free.
* **CORE:** Operational systems providing personal and business services.
* **SANDBOX:** Experimental VMs and applications used for development and testing.
* **Shared Infrastructure:** Virtualization (including cluster management when enabled), physical networking, storage, backup, and monitoring.

The compute design consists of **one primary Proxmox host plus `n` optional additional hosts (`n ≥ 0`)**. Additional nodes may be repurposed laptops, mini PCs, or servers. A single host operates standalone; eligible hosts may be joined into one shared Proxmox VE cluster when cluster networking, quorum, and reliability have been designed.

The architecture does **not** prescribe a fixed number of nodes, VMs, containers, or hosted applications. Capacity, licensing, security, and operational requirements determine what is deployed at any given time.

CORE workloads will normally be placed on the primary host, and SANDBOX workloads on additional hosts when available. Workload placement is a preference, not an absolute host-to-environment mapping. **CORE and SANDBOX are separated through network and access policies**, not by cluster membership alone. In a shared cluster, all nodes participate in the same management and quorum domain.

### 2.1 Physical Infrastructure Architecture

    flowchart TB
        CLOUD["Microsoft 365 Business BasicEntra ID Free"]
        INTERNET["Internet"]
        FW["Router / FirewallInter-VLAN Routing and Security"]
    
        subgraph HOME["Deblois Tech — Physical Infrastructure (Proposed)"]
            L3["L3-Capable Managed SwitchVLAN Aggregation"]
            L2["L2 Access Switch"]
            MAIN["Primary Bare-Metal PC / ServerProxmox pve-01"]
            NODES["Optional Additional Bare-Metal Hostsn nodes: laptops / mini PCs / serversEach runs Proxmox if deployed"]
            GAME["Windows Gaming WorkstationIf retained separately"]
            DEV["Other Residential Devices"]
            BACKUP["Independent Backup StoragePlanned"]
        end
    
        INTERNET --- CLOUD
        INTERNET --> FW
        FW -->|"VLAN Trunk"| L3
        L3 -->|"Tagged VLAN Trunk"| MAIN
        L3 -->|"VLAN Trunk"| L2
        L2 -.->|"Wired Ethernet; VLANs per node"| NODES
        L2 -.->|"Residential Access Port"| GAME
        L2 -->|"Residential Access Ports"| DEV
        L3 -->|"Controlled Backup Access"| BACKUP

**Physical design notes:**

* Every Proxmox node is a separate bare-metal computer. The **additional-host box represents zero or more computers**, not one combined machine.
* The existing approximately 32 GB gaming PC may become `pve-01`. A separate Windows gaming workstation is shown only as a possible endpoint, not a confirmed second computer.
* The currently available older laptops are candidate additional hosts; future node types and the total node count remain open.
* Cluster-capable nodes require qualified hardware, stable wired networking, adequate cooling, reliable power, and suitable storage.
* L2 and L3 describe switching capabilities; separate switches are not mandatory if existing equipment supports the required functions. The firewall is the proposed inter-VLAN security enforcement point.
* Backup data must be independently recoverable from the primary virtualization and storage infrastructure.

### 2.2 Logical Proxmox Environment and Workloads

    flowchart TB
        NET["Managed NetworkManagement / Cluster + Workload VLANs"]
    
        subgraph PVE["Proxmox Environment — Standalone or Shared Cluster"]
            subgraph MAIN["Primary Host — pve-01"]
                MHOST["Proxmox VE"]
                MCORE["CORE WorkloadsVariable VMs / application guests"]
                MLAB["SANDBOX WorkloadsIf capacity permits"]
                MHOST --> MCORE
                MHOST -.-> MLAB
            end
    
            subgraph EXTRA["Optional Additional Hosts — n ≥ 0"]
                NHOST["pve-02 ... pve-(n+1)Independent Proxmox Hosts"]
                NLAB["SANDBOX WorkloadsVariable VMs / containers"]
                NCORE["Approved CORE WorkloadsIf appropriate"]
                NHOST --> NLAB
                NHOST -.-> NCORE
            end
    
            CLMGMT["Shared Management / QuorumOnly when clustering is enabled"]
            MHOST -.-> CLMGMT
            NHOST -.-> CLMGMT
        end
    
        NET --> MHOST
        NET -.-> NHOST

**The workload boxes represent groups, not specific VM counts.** The number and type of VMs, containers, and applications can change without rewriting the architecture. For example, CORE might run media, photos, and internal tools; SANDBOX might run AD test domains, Windows/Linux VMs, and automation experiments. These are examples, not an exhaustive or fixed deployment list.

Each VM is assigned to an appropriate network zone. VLAN-aware Proxmox bridges and firewall policies enforce separation; particularly disruptive experiments may use isolated virtual networks with no physical uplink.

A shared cluster provides centralized management of distinct hosts. It does not combine all host RAM/CPU into one larger VM, automatically share storage, or provide failover without additional design.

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

The infrastructure will use logical network zones to separate systems according to their operational purpose and security requirements.

The proposed network zones are:

| Zone | Purpose |
| --- | --- |
| Management | Administration of Proxmox, switches, and infrastructure systems |
| CORE | Operational applications, servers, and identity services |
| SANDBOX | Development, testing, and experimental systems |
| Residential | Gaming PC, personal workstations, and household devices |
| Isolated Lab | High-risk network experiments without production connectivity |

Management, CORE, SANDBOX, and Residential are proposed VLAN-backed security zones.

The Isolated Lab may instead use an internal virtual network without a physical uplink.

### 3.2 Switching and Routing

The network architecture will distinguish between switching, routing, and firewall enforcement.

* **L2 switching:** Provides connectivity within VLANs and carries tagged VLANs between supported devices.
* **L3 switching:** Provides the capability to route between networks, if required in future designs.
* **Router/firewall:** Provides internet connectivity, inter-VLAN routing, and security policy enforcement.
* **Proxmox virtual networking:** Connects virtual machines to their assigned VLANs or isolated virtual networks.
* **Cluster network:** Carries low-latency Corosync communication between the wired Proxmox hosts; it is restricted to host management, not SANDBOX guest workloads.

The preferred initial design routes traffic between protected VLANs through the firewall.

This provides a consistent location for enforcing security policies.

If inter-VLAN routing is later moved to an L3 switch, equivalent security controls must be implemented to prevent unintended access between network zones.

### 3.3 Network Security

The following security principles will apply:

* SANDBOX must not have unrestricted access to CORE or Management.
* Experimental DNS and DHCP services must not affect operational or residential networks.
* Management interfaces must be accessible only from authorized devices and identities.
* Residential devices may access explicitly permitted CORE application services.
* Internet access for SANDBOX must be controlled according to testing requirements.
* Network experiments capable of disrupting shared infrastructure must use stronger isolation where necessary.
* Additional hosts must not bridge experimental DHCP or DNS traffic into the residential network.
* SANDBOX guest workloads must not gain access to Proxmox host or cluster administration; changes to shared management are treated as CORE-impacting changes.

Firewall rules, VLAN IDs, subnets, routing configurations, cluster-management access, and switch-port assignments will be defined in the low-level design.

### 3.4 Remote Access

Remote administration and access to private applications will use an authenticated, encrypted connection.

The preferred approach is VPN-based or an equivalent securely managed access solution.

Infrastructure management interfaces will not be exposed directly to the public internet.

Remote access technology and deployment details will be selected during detailed design.

## 4. Compute and Virtualization

### 4.1 Extensible Proxmox Environment

Proxmox VE is the proposed hypervisor for physical compute hosts. The environment starts with one primary host and can expand by adding eligible hosts as capacity and engineering needs change.

| Component | Role | Quantity |
| --- | --- | --- |
| Primary host (`pve-01`) | Initial compute and preferred CORE placement | 1   |
| Additional hosts | Extra compute, preferred SANDBOX placement, and optional cluster members | `n ≥ 0` |
| Virtual machines / containers | CORE and SANDBOX workloads | Variable, limited by available resources |
| Hosted applications / services | Personal, business, and experimental capabilities | Variable, driven by requirements |

The existing approximately 32 GB gaming PC is the current primary-host candidate. One or two older laptops with approximately 16 GB RAM and 500 GB–1 TB storage each may serve as early additional nodes, but **they do not impose a maximum node count**. Actual hardware eligibility remains unverified.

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

### 4.4 Environment Classification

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

The local infrastructure must not become a required dependency for normal Microsoft 365 authentication and email access.

Advanced Microsoft Entra licensing features and full Microsoft Intune management are not included in the current subscription.

These capabilities may be introduced later when justified.

### 5.2 Active Directory Laboratory

An independent Active Directory Domain Services environment will initially be deployed in SANDBOX.

This environment will support:

* Domain controllers and DNS.
* Organizational units and security groups.
* Group Policy.
* Windows domain joins.
* User and computer administration.
* PowerShell automation.
* Identity troubleshooting and recovery.

The experimental domain will use separate accounts and administrative credentials from operational identity systems.

Temporary evaluation environments must comply with applicable Windows Server licensing terms.

### 5.3 Operational Active Directory

A separate operational Active Directory environment may be deployed later to manage real Windows workstations and access to local resources.

If implemented, operational AD will reside within CORE and use appropriately licensed software.

The operational domain will be independent of the experimental SANDBOX domain.

Test domain controllers will not be directly promoted into operational use.

### 5.4 Hybrid Identity

The architecture will support future evaluation of integration between Active Directory and Microsoft Entra ID.

Potential capabilities include directory synchronization and hybrid identity management.

Basic identity synchronization may be possible without premium Entra licensing; advanced capabilities will depend on their individual licensing requirements.

Integration with the real Microsoft tenant must be evaluated for operational risk before deployment.

Initial implementation will not synchronize experimental directory identities into the production Microsoft tenant.

### 5.5 Endpoint Management

Windows endpoint management will initially be explored through Active Directory and Group Policy in SANDBOX.

Operational endpoint management may later use appropriately licensed Active Directory, Microsoft Entra, or Intune capabilities.

Microsoft Entra join, Active Directory domain join, hybrid join, and Intune enrollment are distinct capabilities and will be evaluated separately.

Advanced endpoint management is not a dependency of the initial infrastructure.

## 6. Application Architecture

### 6.1 Operational Applications

CORE will support an extensible set of private applications used for actual personal and business activities. The services below are examples of intended initial capabilities, not a complete or fixed list.

| Capability | Proposed Technology | Environment |
| --- | --- | --- |
| Media streaming | Jellyfin | CORE |
| Photo backup and management | Immich | CORE |
| Internal applications | Linux or Windows workloads | CORE |
| Business email and productivity | Microsoft 365 | Cloud CORE |

The number of applications, application instances, and supporting VMs or containers will be driven by requirements and available capacity. Application selection will be finalized during detailed design.

### 6.2 Container Hosting

Docker is proposed as the initial container application platform.

Containerized applications will run within dedicated Linux virtual machines.

Production and experimental containers will be hosted in separate environments according to their operational classification.

Persistent application data will be stored independently of disposable container instances.

### 6.3 Future Application Platforms

Kubernetes, CI/CD platforms, and self-service application deployment will initially be developed within SANDBOX.

These technologies will not be required for the initial operation of CORE applications.

They may be adopted for operational services once their value, complexity, and maintenance requirements have been evaluated.

## 7. Storage and Backup Architecture

### 7.1 Storage

Infrastructure storage will be organized according to workload and data requirements.

The major storage categories are:

* Virtual machine operating systems and disks.
* Persistent application data.
* Media libraries.
* Personal photos and important business data.
* Backup and recovery data.

Storage technology, capacity, disk configuration, and performance requirements will be established during detailed design.

### 7.2 Backup and Recovery

Important CORE data must be recoverable independently of the primary virtualization host and storage.

The architecture will support:

* Backup of important application data.
* Backup of relevant VM and infrastructure configurations.
* Documented service restoration.
* Periodic restoration testing.
* Additional off-site protection for irreplaceable data, where justified.

Backups located exclusively on the same physical host or primary storage system are not considered independently recoverable. Additional Proxmox nodes do not themselves constitute backups; backup copies must remain recoverable after loss of the relevant host or cluster.

VM snapshots may assist with short-term rollback but do not replace independent backups.

Adding nodes or clustering does not eliminate the risk of a CORE host failure. Important data must remain recoverable even if a host or the shared cluster becomes unavailable.

## 8. Infrastructure Automation and Monitoring

### 8.1 Engineering Toolchain

Infrastructure configuration and administration will progressively adopt automation and version control.

| Technology | Responsibility |
| --- | --- |
| Git / GitHub | Version control and change tracking |
| Terraform | Infrastructure provisioning and teardown |
| Ansible | Server configuration management |
| PowerShell | Windows and Active Directory automation |
| Python | Scripting, tools, and integrations |
| CI/CD | Configuration validation and deployment workflows |

Automation will initially be developed and tested within SANDBOX.

Approved configurations and automation may then be deployed to operational systems.

Secrets and sensitive authentication material must remain outside version-controlled source files.

### 8.2 Monitoring

The architecture will support monitoring of:

* Host and virtual machine availability.
* CPU, memory, and storage utilization.
* Network and service availability.
* Important application health.
* Backup status and storage capacity.

Monitoring technology and alerting procedures will be selected during detailed design.

## 9. SANDBOX-to-CORE Service Promotion

SANDBOX provides an environment for safely developing and validating infrastructure capabilities before operational deployment.

The preferred approach is to promote **validated configurations, automation, and application releases**, rather than move experimental machines directly into CORE. This also applies to experiments hosted on optional additional nodes: operational instances are deployed separately into CORE, rather than reclassifying disposable SANDBOX VMs.

### 9.1 Service Promotion Process

    flowchart TD
        A["Approved Requirement or Change"]
        B["Develop and Deploy in SANDBOX"]
        C["Validate Functionality, Security and Recovery"]
        D{"Validation Passed?"}
        E["Deploy Approved Version to CORE"]
        F["Verify Operational Deployment"]
        G["Operate, Monitor and Maintain"]
    
        A --> B
        B --> C
        C --> D
    
        D -->|"No"| B
        D -->|"Yes"| E
    
        E --> F
        F --> G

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

An experimental Active Directory domain may be used to develop and validate:

* Organizational unit structures.
* Group Policy configurations.
* Security groups.
* PowerShell administration scripts.

When an operational AD environment is required, it will be established separately using the validated design and automation.

The experimental domain itself will not become the operational domain.

This provides separation between engineering activities and real identity systems.

## 10. Architecture Decisions and Constraints

### 10.1 Proposed Architecture Decisions

| Decision | Rationale |
| --- | --- |
| Proxmox VE as primary hypervisor | Supports Windows/Linux virtualization, automation, and optional clustering |
| One primary host plus `n` optional hosts | Allows incremental compute expansion without a fixed hardware count |
| Shared cluster only when justified | Enables centralized management while respecting quorum and reliability limits |
| Variable VM, container, and service counts | Scale workloads with requirements and available capacity |
| CORE preferred on primary host; SANDBOX preferred on additional hosts | Establishes predictable initial placement without making host location the security boundary |
| Shared cluster control plane treated as critical | Cluster/quorum changes can affect CORE even when VMs use separate VLANs |
| No automatic HA or Ceph initially | Avoids assuming storage resilience or failover that has not been designed |
| Separate CORE and SANDBOX networks | Restricts experimental access to operational services and data |
| Firewall-based inter-VLAN routing | Centralizes initial network policy enforcement |
| Separate experimental Active Directory | Protects operational identity from laboratory changes |
| Preserve Microsoft cloud identity | Keeps business email independent of local infrastructure |
| Defer premium Microsoft capabilities | Avoids unnecessary recurring licensing |
| Docker before Kubernetes | Builds operational fundamentals before orchestration |
| Independent backups | Protects important data even if a host or cluster fails |
| Git-based infrastructure automation | Supports repeatable, traceable changes |

Decisions remain proposed until hardware and network capabilities are verified.

### 10.2 Current Constraints

* One known physical gaming PC with approximately 32 GB RAM.
* One or two older laptops are currently candidate additional nodes (approximately 16 GB RAM and 500 GB–1 TB storage each); further nodes may be added later. Hardware qualification is pending, and laptop nodes are intended to remain powered on.
* Limited initial hardware budget.
* Existing residential networking infrastructure.
* Microsoft 365 Business Basic (no Teams) subscription.
* No confirmed Windows Server production licensing.
* Potential upcoming relocation.
* Single primary infrastructure administrator.
* No guaranteed physical redundancy.

## 11. Open Design Questions

1. **Primary computer:** Will the known 32 GB gaming PC be dedicated to `pve-01`, or is another physical host available?
2. **Additional hosts:** Which available laptops are eligible, and what future node types might be practical?
3. **Cluster readiness:** At what node count and with which quorum approach should standalone Proxmox hosts become a shared cluster?
4. **Networking:** Which existing router, firewall, and switches support VLANs and reliable cluster traffic?
5. **Storage and backups:** What independent storage will protect CORE, and what VM migration or recovery model is appropriate?
6. **Workload capacity:** What initial CORE/SANDBOX VM and service sizing is realistic? How will future capacity be monitored?
7. **Remote access:** Which authenticated and encrypted access solution should be adopted?
8. **Identity and monitoring:** What are the long-term needs for operational AD, licensing, service monitoring, and alerts?

These questions will be resolved during architecture review and low-level design. Physical inventory and running service counts are maintained separately from this HLD.

* * *

**Document Maintenance**

This document defines the high-level infrastructure architecture of Deblois Tech.

It will be reviewed annually and updated when requirements, infrastructure capabilities, or significant architectural decisions change.

Detailed configurations, implementation tasks, and operational procedures are maintained separately.