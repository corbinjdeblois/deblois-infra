# Deblois Tech — High-Level Architecture Design

**Version:** 0.2  
**Date:** November 28, 2026  
**Parent:** Requirements 

---

## 1. Purpose

This document defines the high-level infrastructure architecture for Deblois Tech.

The architecture supports operational personal and business services alongside an isolated environment for infrastructure engineering, automation, and experimentation.

It establishes the major infrastructure components, their responsibilities, and their relationships. Detailed configurations, addressing, resource allocation, and implementation procedures will be defined during low-level design.

## 2. Architecture Overview

Deblois Tech will use a hybrid infrastructure architecture consisting of:

- **Microsoft Cloud:** Existing Microsoft 365 business identity, email, and productivity services.
- **CORE:** Operational systems supporting real personal and business activities.
- **SANDBOX:** Isolated systems for development, experimentation, and testing.
- **Shared Infrastructure:** Physical networking, virtualization, storage, backup, monitoring, and management.

The initial architecture will use existing hardware where practical, with expansion based on operational needs and available resources.

CORE and SANDBOX may share physical infrastructure but must maintain appropriate network and administrative separation.

### 2.1 Physical Infrastructure Architecture

The proposed physical architecture consists of an internet router/firewall, managed network switching, a bare-metal virtualization server, personal workstations, and independent backup storage.

```mermaid
flowchart TB
    CLOUD["Microsoft Cloud<br/>Microsoft 365 / Entra ID"]
    INTERNET["Internet"]
    FW["Router / Firewall<br/>Inter-VLAN Routing and Security"]

    subgraph HOME["Deblois Tech — Physical Infrastructure"]
        L3["L3-Capable Managed Switch<br/>VLAN Aggregation"]
        L2["L2 Access Switch"]

        SERVER["Bare-Metal Server<br/>Physical PC Running Proxmox"]
        GAMING["Gaming PC<br/>Windows Workstation"]
        DEVICES["Other Residential Devices"]
        BACKUP["Independent Backup Storage<br/>Planned"]
    end

    CLOUD --- INTERNET
    INTERNET --> FW
    FW -->|"VLAN Trunk"| L3

    L3 -->|"Tagged VLAN Trunk"| SERVER
    L3 -->|"VLAN Trunk"| L2

    L2 -->|"Residential Access Port"| GAMING
    L2 -->|"Residential Access Ports"| DEVICES

    L3 -->|"Controlled Network Access"| BACKUP
```

**Physical design considerations:**

- The Proxmox host is a physical computer running the hypervisor directly on bare metal.
- The gaming PC is represented as a separate Windows workstation, connected through a residential network access port.
- The L3-capable switch aggregates network connections and carries VLAN traffic.
- The L2 switch provides access connectivity for workstations and other devices.
- The router/firewall is the proposed initial inter-VLAN routing and security enforcement point.
- Backup storage must be recoverable independently of the Proxmox host.

The L3 switch is not required to perform inter-VLAN routing initially. Its routing capabilities may be evaluated for future requirements.

**Hardware assumption:** This diagram represents the proposed target layout, not confirmed existing equipment. The current 32 GB gaming PC may be repurposed as the Proxmox server or retained as a workstation with a separate server added later. Managed switching and backup hardware are also subject to inventory and design approval.

A separate L3 and L2 switch is not mandatory if existing equipment can provide the required connectivity and segmentation.

### 2.2 Logical Virtualization Architecture

Proxmox VE is the proposed virtualization platform.

A single physical server will initially host both operational and experimental workloads, separated using virtual networking and access controls.

```mermaid
flowchart TB
    SW["Managed Switch<br/>802.1Q VLAN Trunk"]

    subgraph SERVER["Bare-Metal Virtualization Server"]
        NIC["Physical Network Interface"]

        subgraph PVE["Proxmox VE Hypervisor"]
            BRIDGE["VLAN-Aware Virtual Bridge"]
            MGMT["Proxmox Management<br/>Management VLAN"]

            subgraph CORE["CORE — Operational Network"]
                APP["Linux VM / Docker<br/>Jellyfin, Immich, Internal Apps"]
                AD["Operational AD DS<br/>Future Licensed Deployment"]
            end

            subgraph SANDBOX["SANDBOX — Experimental Network"]
                TESTAD["Test Active Directory + DNS VM"]
                TESTVM["Disposable Windows / Linux VMs"]
                AUTO["Automation and Container Labs"]
            end

            ISOLATED["Optional Isolated Virtual Network<br/>No Physical Uplink"]
        end

        NIC --> BRIDGE
        BRIDGE -->|"Management VLAN"| MGMT
        BRIDGE -->|"CORE VLAN"| APP
        BRIDGE -.->|"Future CORE VLAN"| AD
        BRIDGE -->|"SANDBOX VLAN"| TESTAD
        BRIDGE -->|"SANDBOX VLAN"| TESTVM
        BRIDGE -->|"SANDBOX VLAN"| AUTO
    end

    SW --> NIC
```

The diagram represents logical connectivity and workload placement. It does not define actual IP addressing, physical network interface counts, or resource allocations.

**Virtualization principles:**

- Proxmox runs directly on the bare-metal computer.
- Each VM operates as an independently managed virtual computer.
- Multiple VMs may belong to the same network zone.
- VLAN-aware virtual networking connects VMs to their designated networks.
- CORE and SANDBOX share physical compute but remain logically separated.
- Experimental networks requiring stronger isolation may be disconnected entirely from physical networking.
- Administrative access to shared infrastructure must be controlled independently of ordinary VM access.

Sharing a hypervisor creates a common failure domain. A host failure or sufficiently privileged administrative error could affect both environments.

This limitation is accepted for the initial architecture.

## 3. Network Architecture

### 3.1 Network Segmentation

The infrastructure will use logical network zones to separate systems according to their operational purpose and security requirements.

The proposed network zones are:

| Zone | Purpose |
|---|---|
| Management | Administration of Proxmox, switches, and infrastructure systems |
| CORE | Operational applications, servers, and identity services |
| SANDBOX | Development, testing, and experimental systems |
| Residential | Gaming PC, personal workstations, and household devices |
| Isolated Lab | High-risk network experiments without production connectivity |

Management, CORE, SANDBOX, and Residential are proposed VLAN-backed security zones.

The Isolated Lab may instead use an internal virtual network without a physical uplink.

### 3.2 Switching and Routing

The network architecture will distinguish between switching, routing, and firewall enforcement.

- **L2 switching:** Provides connectivity within VLANs and carries tagged VLANs between supported devices.
- **L3 switching:** Provides the capability to route between networks, if required in future designs.
- **Router/firewall:** Provides internet connectivity, inter-VLAN routing, and security policy enforcement.
- **Proxmox virtual networking:** Connects virtual machines to their assigned VLANs or isolated virtual networks.

The preferred initial design routes traffic between protected VLANs through the firewall.

This provides a consistent location for enforcing security policies.

If inter-VLAN routing is later moved to an L3 switch, equivalent security controls must be implemented to prevent unintended access between network zones.

### 3.3 Network Security

The following security principles will apply:

- SANDBOX must not have unrestricted access to CORE or Management.
- Experimental DNS and DHCP services must not affect operational or residential networks.
- Management interfaces must be accessible only from authorized devices and identities.
- Residential devices may access explicitly permitted CORE application services.
- Internet access for SANDBOX must be controlled according to testing requirements.
- Network experiments capable of disrupting shared infrastructure must use stronger isolation where necessary.

Firewall rules, VLAN IDs, subnets, routing configurations, and switch-port assignments will be defined in the low-level design.

### 3.4 Remote Access

Remote administration and access to private applications will use an authenticated, encrypted connection.

The preferred approach is VPN-based or an equivalent securely managed access solution.

Infrastructure management interfaces will not be exposed directly to the public internet.

Remote access technology and deployment details will be selected during detailed design.

## 4. Compute and Virtualization

### 4.1 Virtualization Platform

Proxmox VE is proposed as the primary virtualization platform.

It will provide:

- Windows and Linux virtualization.
- Virtual machine provisioning and removal.
- Virtual networking and resource management.
- VM snapshots and backup integration.
- Infrastructure automation interfaces.

The initial architecture assumes a single host.

A dedicated Proxmox server is the preferred long-term arrangement, allowing the personal gaming workstation to remain independent from operational infrastructure.

### 4.2 Resource Management

CORE workloads will receive priority over SANDBOX workloads when compute resources are constrained.

Experimental workloads may be restricted, suspended, or removed to preserve operational capacity.

Initial VM sizing will be determined after the physical hardware inventory is complete.

### 4.3 Environment Classification

CORE and SANDBOX are operational classifications rather than individual machines.

A single physical Proxmox host may contain multiple CORE and SANDBOX VMs.

Each workload must be assigned to the appropriate security zone and managed according to its purpose.

Shared infrastructure components, including the hypervisor, networking, and backup systems, must be protected according to their potential impact on CORE.

## 5. Identity and Endpoint Architecture

### 5.1 Microsoft Cloud Identity

Deblois Tech currently uses **Microsoft 365 Business Basic (no Teams)**.

The existing Microsoft tenant will remain the operational cloud identity environment.

Current licensed capabilities include:

- Microsoft Entra ID Free.
- Exchange Online business email.
- Microsoft 365 web and mobile productivity services.
- OneDrive and SharePoint.
- Basic cloud identity and authentication administration.

Existing business accounts will remain cloud-managed during initial deployment.

The local infrastructure must not become a required dependency for normal Microsoft 365 authentication and email access.

Advanced Microsoft Entra licensing features and full Microsoft Intune management are not included in the current subscription.

These capabilities may be introduced later when justified.

### 5.2 Active Directory Laboratory

An independent Active Directory Domain Services environment will initially be deployed in SANDBOX.

This environment will support:

- Domain controllers and DNS.
- Organizational units and security groups.
- Group Policy.
- Windows domain joins.
- User and computer administration.
- PowerShell automation.
- Identity troubleshooting and recovery.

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

CORE will support private applications used for actual personal and business activities.

| Capability | Proposed Technology | Environment |
|---|---|---|
| Media streaming | Jellyfin | CORE |
| Photo backup and management | Immich | CORE |
| Internal applications | Linux or Windows workloads | CORE |
| Business email and productivity | Microsoft 365 | Cloud CORE |

Application selection will be finalized during detailed design.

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

- Virtual machine operating systems and disks.
- Persistent application data.
- Media libraries.
- Personal photos and important business data.
- Backup and recovery data.

Storage technology, capacity, disk configuration, and performance requirements will be established during detailed design.

### 7.2 Backup and Recovery

Important CORE data must be recoverable independently of the primary virtualization host and storage.

The architecture will support:

- Backup of important application data.
- Backup of relevant VM and infrastructure configurations.
- Documented service restoration.
- Periodic restoration testing.
- Additional off-site protection for irreplaceable data, where justified.

Backups located exclusively on the same physical host or primary storage system are not considered independently recoverable.

VM snapshots may assist with short-term rollback but do not replace independent backups.

A single virtualization host is an accepted initial availability limitation, but loss of the host must not automatically result in permanent loss of important data.

## 8. Infrastructure Automation and Monitoring

### 8.1 Engineering Toolchain

Infrastructure configuration and administration will progressively adopt automation and version control.

| Technology | Responsibility |
|---|---|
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

- Host and virtual machine availability.
- CPU, memory, and storage utilization.
- Network and service availability.
- Important application health.
- Backup status and storage capacity.

Monitoring technology and alerting procedures will be selected during detailed design.

## 9. SANDBOX-to-CORE Service Promotion

SANDBOX provides an environment for safely developing and validating infrastructure capabilities before operational deployment.

The preferred approach is to promote **validated configurations, automation, and application releases**, rather than move experimental machines directly into CORE.

### 9.1 Service Promotion Process

```mermaid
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
```

### 9.2 Promotion Principles

Before a capability becomes operational:

- Required functionality must be verified.
- Security and access controls must be reviewed.
- Relevant configuration and dependencies must be documented.
- Important data must have an appropriate recovery method.
- Deployment and rollback procedures must be established where necessary.

### 9.3 Example — Application Promotion

A Jellyfin deployment may begin in SANDBOX using temporary test media.

Once validated, its approved application configuration can be deployed into a separate CORE environment with operational storage and access controls.

Experimental workloads will not receive unrestricted access to operational media or application data.

### 9.4 Example — Active Directory

An experimental Active Directory domain may be used to develop and validate:

- Organizational unit structures.
- Group Policy configurations.
- Security groups.
- PowerShell administration scripts.

When an operational AD environment is required, it will be established separately using the validated design and automation.

The experimental domain itself will not become the operational domain.

This provides separation between engineering activities and real identity systems.

## 10. Architecture Decisions and Constraints

### 10.1 Proposed Architecture Decisions

| Decision | Rationale |
|---|---|
| Proxmox as primary hypervisor | Supports flexible virtualization and automation |
| Single physical host initially | Minimizes cost and uses available resources |
| Separate CORE and SANDBOX zones | Protects operational workloads from experimentation |
| VLAN-based network segmentation | Provides logical isolation without dedicated physical networks |
| Firewall-based inter-VLAN routing | Centralizes initial network security enforcement |
| Separate experimental Active Directory | Prevents identity testing from affecting operational systems |
| Preserve Microsoft cloud identity | Keeps existing business services independent of local infrastructure |
| Defer premium Microsoft capabilities | Avoids unnecessary licensing expenses |
| Docker before Kubernetes | Reduces initial complexity while developing container skills |
| Independent backup storage | Reduces the risk of permanent data loss |
| Git-based infrastructure automation | Supports repeatability, traceability, and controlled changes |

These decisions remain subject to review before implementation.

### 10.2 Current Constraints

- One known physical gaming PC with approximately 32 GB RAM.
- Limited initial hardware budget.
- Existing residential networking infrastructure.
- Microsoft 365 Business Basic (no Teams) subscription.
- No confirmed Windows Server production licensing.
- Potential upcoming relocation.
- Single primary infrastructure administrator.
- No guaranteed physical redundancy.

## 11. Open Design Questions

The following decisions remain unresolved:

1. **Physical compute:** Will the existing gaming PC become the Proxmox host, or will a separate server be used?
2. **Networking:** What router, firewall, and managed switching capabilities are currently available?
3. **Segmentation:** Can the proposed VLANs and firewall policies be implemented on existing equipment?
4. **Storage:** What storage capacity and independent backup hardware are available?
5. **Compute sizing:** How should CPU, memory, and storage be allocated between CORE and SANDBOX?
6. **Remote access:** Which secure remote administration solution should be used?
7. **Identity:** Is permanent operational Active Directory necessary, and what licensing would it require?
8. **Monitoring:** Which monitoring and alerting tools best fit the environment?

These questions will be resolved during architecture review and detailed design.

---

**Document Maintenance**

This document defines the high-level infrastructure architecture of Deblois Tech.

It will be reviewed annually and updated when requirements, infrastructure capabilities, or significant architectural decisions change.

Detailed configurations, implementation tasks, and operational procedures are maintained separately.

