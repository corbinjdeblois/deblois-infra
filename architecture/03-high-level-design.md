# Deblois Tech — High-Level Architecture Design
Version: 0.3  
Date: November 29, 2026  
Parent: DTE-002 — Infrastructure Requirements Specification  

---

 1. Purpose
This document defines the high-level infrastructure architecture for Deblois Tech.

The architecture supports operational personal and business services alongside an isolated environment for infrastructure engineering, automation, and experimentation.

It establishes the major infrastructure components, their responsibilities, and their relationships. Detailed configurations, addressing, resource allocation, and implementation procedures will be defined during low-level design.

 2. Architecture Overview
Deblois Tech will use a hybrid infrastructure architecture consisting of:

Microsoft Cloud: Existing Microsoft 365 business identity, email, and productivity services.

CORE: Operational systems supporting real personal and business activities.

SANDBOX: Isolated systems for development, experimentation, and testing.

Shared Infrastructure: Physical networking, virtualization, storage, backup, monitoring, and management.

The initial architecture will use existing hardware where practical. Several older laptops are available as potential additional virtualization hosts. A separate laptop-based SANDBOX cluster is an optional expansion, not a prerequisite for CORE.

CORE and SANDBOX may share physical infrastructure but must maintain appropriate network and administrative separation.

 2.1 Physical Infrastructure Architecture
The proposed physical network connects residential devices, a primary Proxmox host (if available), and optional laptop nodes through managed switching. The diagram represents a target concept, not an inventory of equipment already installed.

Deblois Tech — Physical Network
Optional Old-Laptop Compute
VLAN Trunk
Tagged VLAN Trunk
VLAN Trunk
Residential Access Port
Residential Access Ports
Wired Ethernet / Lab Network
Wired Ethernet / Lab Network
Wired Ethernet / Lab Network
Controlled Backup Access
L3-Capable Managed Switch
Proposed Aggregation
L2 Access Switch
Proposed
Primary Bare-Metal PC / Server
Proxmox — Proposed CORE Host
Windows Gaming PC
If Kept Separate
Other Residential Devices
Independent Backup Storage
Planned
Laptop 1
Proxmox Candidate
Laptop 2
Proxmox Candidate
Laptop 3
Proxmox Candidate
Microsoft 365 Business Basic / Entra ID Free
Internet
Router / Firewall
VLAN Routing and Policy
Physical design considerations:

Proxmox installs directly on each selected physical computer; every laptop running Proxmox is its own host, or node.

The Windows gaming PC remains a residential workstation only if a separate machine is available for the primary Proxmox host. The known 32 GB gaming PC might instead be repurposed.

Additional laptop nodes connect by wired Ethernet. Wi-Fi is not the proposed cluster communication network.

L2 and L3 represent switch capabilities, not mandatory separate purchases. Existing equipment may combine these functions.

Inter-VLAN security enforcement will initially occur at the router/firewall; an L3-capable switch need not route between protected VLANs.

Independent backup storage must not depend solely on any Proxmox node or cluster datastore.

 2.2 Logical Virtualization Architecture
Proxmox VE is the proposed virtualization platform.

One primary host may initially run both operational and experimental workloads, separated using virtual networking and access controls. Additional laptop nodes can host SANDBOX workloads independently or, after assessment, as a separate lab cluster.

Bare-Metal Virtualization Server
Proxmox VE Hypervisor
CORE — Operational Network
SANDBOX — Experimental Network
Management VLAN
CORE VLAN
Future CORE VLAN
SANDBOX VLAN
SANDBOX VLAN
SANDBOX VLAN
Physical Network Interface
VLAN-Aware Virtual Bridge
Proxmox Management
Management VLAN
Optional Isolated Virtual Network
No Physical Uplink
Test Active Directory + DNS VM
Disposable Windows / Linux VMs
Automation and Container Labs
Linux VM / Docker
Jellyfin, Immich, Internal Apps
Operational AD DS
Future Licensed Deployment
Managed Switch
802.1Q VLAN Trunk
The diagram represents logical connectivity and workload placement. It does not define actual IP addressing, physical network interface counts, or resource allocations.

Virtualization principles:

Proxmox runs directly on the bare-metal computer.

Each VM operates as an independently managed virtual computer.

Multiple VMs may belong to the same network zone.

VLAN-aware virtual networking connects VMs to their designated networks.

CORE and SANDBOX share physical compute but remain logically separated.

Experimental networks requiring stronger isolation may be disconnected entirely from physical networking.

Administrative access to shared infrastructure must be controlled independently of ordinary VM access.

Sharing a hypervisor creates a common failure domain. A host failure or sufficiently privileged administrative error could affect both environments. This limitation is accepted for the initial single-host design.

 2.3 Optional Multi-Node SANDBOX Architecture
Older laptops may be repurposed as additional Proxmox nodes for distributed lab workloads. The preferred progression is standalone evaluation first, optional lab cluster second. CORE stays on a stable host that is outside the experimental cluster unless a later architecture decision explicitly approves otherwise.

Optional Proxmox SANDBOX Cluster
Corosync / Cluster Membership
Corosync / Cluster Membership
Corosync / Cluster Membership
Old Laptop Node 1
Test VMs
Old Laptop Node 2
Automation / Containers
Old Laptop Node 3
Test VMs / Cluster Member
Managed Wired Network
Management and SANDBOX VLANs
Primary Proxmox Host
CORE + Limited SANDBOX
Proposed / Hardware Unconfirmed
Three voting nodes are shown illustratively, not as confirmed suitable hardware. With fewer eligible hosts, the design can remain standalone; a two-node cluster requires special quorum planning and may use an independent external QDevice as a third vote. Cluster membership provides centralized management and placement of separate workloads across hosts; it does not combine multiple laptop CPUs or RAM into one larger VM.

A Proxmox cluster is a shared administrative and configuration boundary. Keeping the experimental laptop cluster separate from CORE avoids letting lab failures or configuration changes affect the operational Proxmox control plane. It also avoids requiring a laptop to remain powered on to preserve quorum for CORE.

 3. Network Architecture
 3.1 Network Segmentation
The infrastructure will use logical network zones to separate systems according to their operational purpose and security requirements.

The proposed network zones are:

Zone	Purpose
Management	Administration of Proxmox, switches, and infrastructure systems
CORE	Operational applications, servers, and identity services
SANDBOX	Development, testing, and experimental systems
Residential	Gaming PC, personal workstations, and household devices
Isolated Lab	High-risk network experiments without production connectivity
Management, CORE, SANDBOX, and Residential are proposed VLAN-backed security zones.

The Isolated Lab may instead use an internal virtual network without a physical uplink.

 3.2 Switching and Routing
The network architecture will distinguish between switching, routing, and firewall enforcement.

L2 switching: Provides connectivity within VLANs and carries tagged VLANs between supported devices.

L3 switching: Provides the capability to route between networks, if required in future designs.

Router/firewall: Provides internet connectivity, inter-VLAN routing, and security policy enforcement.

Proxmox virtual networking: Connects virtual machines to their assigned VLANs or isolated virtual networks.

Cluster network: If enabled, carries reliable, low-latency Proxmox cluster communication between wired hosts; management access is restricted to administrators.

The preferred initial design routes traffic between protected VLANs through the firewall.

This provides a consistent location for enforcing security policies.

If inter-VLAN routing is later moved to an L3 switch, equivalent security controls must be implemented to prevent unintended access between network zones.

 3.3 Network Security
The following security principles will apply:

SANDBOX must not have unrestricted access to CORE or Management.

Experimental DNS and DHCP services must not affect operational or residential networks.

Management interfaces must be accessible only from authorized devices and identities.

Residential devices may access explicitly permitted CORE application services.

Internet access for SANDBOX must be controlled according to testing requirements.

Network experiments capable of disrupting shared infrastructure must use stronger isolation where necessary.

Optional laptop hosts must not bridge experimental DHCP or DNS traffic into the residential network.

A SANDBOX cluster must not gain unrestricted administrative access to CORE virtualization management.

Firewall rules, VLAN IDs, subnets, routing configurations, and switch-port assignments will be defined in the low-level design.

 3.4 Remote Access
Remote administration and access to private applications will use an authenticated, encrypted connection.

The preferred approach is VPN-based or an equivalent securely managed access solution.

Infrastructure management interfaces will not be exposed directly to the public internet.

Remote access technology and deployment details will be selected during detailed design.

 4. Compute and Virtualization
 4.1 Primary Virtualization Host
Proxmox VE is proposed as the primary virtualization platform. It supports Windows and Linux VMs, virtual networking, backup integration, resource management, and automation interfaces.

One stable host is the preferred initial location for CORE. A dedicated server is desirable, but the decision to repurpose the known 32 GB gaming PC or use another computer remains open.

 4.2 Optional Laptop Compute and Clustering
Old laptops may extend aggregate compute capacity by hosting additional, separate workloads. Each laptop contributes its own usable CPU, RAM, and storage; resources are not pooled into a single larger VM.

Two deployment approaches are supported:

Approach	Use
Standalone Proxmox laptops	Evaluate hardware and run independent disposable SANDBOX workloads with minimal cluster dependencies.
Separate Proxmox SANDBOX cluster	Centrally manage eligible laptop hosts, practice quorum and migrations, and distribute lab workloads.
A separate three-node cluster is preferred if three suitable, consistently powered Ethernet-connected hosts are available. A two-node cluster needs explicit quorum planning and may use an independent QDevice. A cluster is not synonymous with high availability: host failover depends on quorum, compatible compute capacity, VM storage availability, and configured HA services.

Cluster design boundaries:

Evaluate hardware virtualization support, RAM, cooling, storage health, power behaviour, and Ethernet capability before adopting a laptop as a node.

Use stable wired networking and compatible Proxmox releases for cluster communication; disable automatic sleep, hibernation, and lid-close suspend while serving as a node.

Local disks are acceptable initially. Live migration and automated recovery cannot be assumed without appropriate storage and compatible CPU/network configurations; differing Intel/AMD CPU families may prevent reliable live migration.

Shared/distributed storage such as Ceph is not part of the initial laptop-cluster design; it would require separate capacity, resilience, and networking evaluation.

Do not treat aging laptop batteries as a substitute for a designed backup power solution. Check their physical condition and safety before extended use.

Keep critical CORE services off the experimental laptop cluster unless it is specifically redesigned and accepted for operational use.

 4.3 Resource Management
CORE workloads take priority over SANDBOX when resources are constrained. Experimental workloads may be suspended or removed. Initial VM sizing and laptop node eligibility will follow hardware inventory.

 4.4 Environment Classification
CORE and SANDBOX are classifications of workload purpose and security requirements, not a VM or a physical host. Multiple VMs can share a zone and a host. A cluster is an additional management arrangement and does not replace the CORE/SANDBOX separation.

 5. Identity and Endpoint Architecture
 5.1 Microsoft Cloud Identity
Deblois Tech currently uses Microsoft 365 Business Basic (no Teams).

The existing Microsoft tenant will remain the operational cloud identity environment.

Current licensed capabilities include:

Microsoft Entra ID Free.

Exchange Online business email.

Microsoft 365 web and mobile productivity services.

OneDrive and SharePoint.

Basic cloud identity and authentication administration.

Existing business accounts will remain cloud-managed during initial deployment.

The local infrastructure must not become a required dependency for normal Microsoft 365 authentication and email access.

Advanced Microsoft Entra licensing features and full Microsoft Intune management are not included in the current subscription.

These capabilities may be introduced later when justified.

 5.2 Active Directory Laboratory
An independent Active Directory Domain Services environment will initially be deployed in SANDBOX.

This environment will support:

Domain controllers and DNS.

Organizational units and security groups.

Group Policy.

Windows domain joins.

User and computer administration.

PowerShell automation.

Identity troubleshooting and recovery.

The experimental domain will use separate accounts and administrative credentials from operational identity systems.

Temporary evaluation environments must comply with applicable Windows Server licensing terms.

 5.3 Operational Active Directory
A separate operational Active Directory environment may be deployed later to manage real Windows workstations and access to local resources.

If implemented, operational AD will reside within CORE and use appropriately licensed software.

The operational domain will be independent of the experimental SANDBOX domain.

Test domain controllers will not be directly promoted into operational use.

 5.4 Hybrid Identity
The architecture will support future evaluation of integration between Active Directory and Microsoft Entra ID.

Potential capabilities include directory synchronization and hybrid identity management.

Basic identity synchronization may be possible without premium Entra licensing; advanced capabilities will depend on their individual licensing requirements.

Integration with the real Microsoft tenant must be evaluated for operational risk before deployment.

Initial implementation will not synchronize experimental directory identities into the production Microsoft tenant.

 5.5 Endpoint Management
Windows endpoint management will initially be explored through Active Directory and Group Policy in SANDBOX.

Operational endpoint management may later use appropriately licensed Active Directory, Microsoft Entra, or Intune capabilities.

Microsoft Entra join, Active Directory domain join, hybrid join, and Intune enrollment are distinct capabilities and will be evaluated separately.

Advanced endpoint management is not a dependency of the initial infrastructure.

 6. Application Architecture
 6.1 Operational Applications
CORE will support private applications used for actual personal and business activities.

Capability	Proposed Technology	Environment
Media streaming	Jellyfin	CORE
Photo backup and management	Immich	CORE
Internal applications	Linux or Windows workloads	CORE
Business email and productivity	Microsoft 365	Cloud CORE
Application selection will be finalized during detailed design.

 6.2 Container Hosting
Docker is proposed as the initial container application platform.

Containerized applications will run within dedicated Linux virtual machines.

Production and experimental containers will be hosted in separate environments according to their operational classification.

Persistent application data will be stored independently of disposable container instances.

 6.3 Future Application Platforms
Kubernetes, CI/CD platforms, and self-service application deployment will initially be developed within SANDBOX.

These technologies will not be required for the initial operation of CORE applications.

They may be adopted for operational services once their value, complexity, and maintenance requirements have been evaluated.

 7. Storage and Backup Architecture
 7.1 Storage
Infrastructure storage will be organized according to workload and data requirements.

The major storage categories are:

Virtual machine operating systems and disks.

Persistent application data.

Media libraries.

Personal photos and important business data.

Backup and recovery data.

Storage technology, capacity, disk configuration, and performance requirements will be established during detailed design.

 7.2 Backup and Recovery
Important CORE data must be recoverable independently of the primary virtualization host and storage.

The architecture will support:

Backup of important application data.

Backup of relevant VM and infrastructure configurations.

Documented service restoration.

Periodic restoration testing.

Additional off-site protection for irreplaceable data, where justified.

Backups located exclusively on the same physical host or primary storage system are not considered independently recoverable. Additional Proxmox nodes do not themselves constitute backups; backup copies must remain recoverable after loss of the relevant host or cluster.

VM snapshots may assist with short-term rollback but do not replace independent backups.

A single virtualization host is an accepted initial availability limitation, but loss of the host must not automatically result in permanent loss of important data.

 8. Infrastructure Automation and Monitoring
 8.1 Engineering Toolchain
Infrastructure configuration and administration will progressively adopt automation and version control.

Technology	Responsibility
Git / GitHub	Version control and change tracking
Terraform	Infrastructure provisioning and teardown
Ansible	Server configuration management
PowerShell	Windows and Active Directory automation
Python	Scripting, tools, and integrations
CI/CD	Configuration validation and deployment workflows
Automation will initially be developed and tested within SANDBOX.

Approved configurations and automation may then be deployed to operational systems.

Secrets and sensitive authentication material must remain outside version-controlled source files.

 8.2 Monitoring
The architecture will support monitoring of:

Host and virtual machine availability.

CPU, memory, and storage utilization.

Network and service availability.

Important application health.

Backup status and storage capacity.

Monitoring technology and alerting procedures will be selected during detailed design.

 9. SANDBOX-to-CORE Service Promotion
SANDBOX provides an environment for safely developing and validating infrastructure capabilities before operational deployment.

The preferred approach is to promote validated configurations, automation, and application releases, rather than move experimental machines directly into CORE. This also applies to experiments developed on the optional laptop cluster: production services are deployed separately on approved CORE infrastructure.

 9.1 Service Promotion Process
No
Yes
Approved Requirement or Change
Develop and Deploy in SANDBOX
Validate Functionality, Security and Recovery
Validation Passed?
Deploy Approved Version to CORE
Verify Operational Deployment
Operate, Monitor and Maintain
 9.2 Promotion Principles
Before a capability becomes operational:

Required functionality must be verified.

Security and access controls must be reviewed.

Relevant configuration and dependencies must be documented.

Important data must have an appropriate recovery method.

Deployment and rollback procedures must be established where necessary.

 9.3 Example — Application Promotion
A Jellyfin deployment may begin in SANDBOX using temporary test media.

Once validated, its approved application configuration can be deployed into a separate CORE environment with operational storage and access controls.

Experimental workloads will not receive unrestricted access to operational media or application data.

 9.4 Example — Active Directory
An experimental Active Directory domain may be used to develop and validate:

Organizational unit structures.

Group Policy configurations.

Security groups.

PowerShell administration scripts.

When an operational AD environment is required, it will be established separately using the validated design and automation.

The experimental domain itself will not become the operational domain.

This provides separation between engineering activities and real identity systems.

 10. Architecture Decisions and Constraints
 10.1 Proposed Architecture Decisions
Decision	Rationale
Proxmox as primary hypervisor	Supports flexible virtualization and automation
Stable primary host for CORE initially	Keeps personal services independent of experimental laptop nodes
Optional separate Proxmox laptop cluster	Reuses available compute to learn multi-node operations without making clustering mandatory
No laptop-cluster HA or Ceph initially	Avoids unreliable failover assumptions and disproportionate hardware/network complexity
Separate CORE and SANDBOX zones	Protects operational workloads from experimentation
VLAN-based network segmentation	Provides logical isolation without dedicated physical networks
Firewall-based inter-VLAN routing	Centralizes initial network security enforcement
Separate experimental Active Directory	Prevents identity testing from affecting operational systems
Preserve Microsoft cloud identity	Keeps existing business services independent of local infrastructure
Defer premium Microsoft capabilities	Avoids unnecessary licensing expenses
Docker before Kubernetes	Reduces initial complexity while developing container skills
Independent backup storage	Reduces the risk of permanent data loss
Git-based infrastructure automation	Supports repeatability, traceability, and controlled changes
These decisions remain subject to review before implementation.

 10.2 Current Constraints
One known physical gaming PC with approximately 32 GB RAM.

Several old laptops are available; model, CPU, RAM, disk health, Ethernet access, and power behaviour are not yet inventoried.

Limited initial hardware budget.

Existing residential networking infrastructure.

Microsoft 365 Business Basic (no Teams) subscription.

No confirmed Windows Server production licensing.

Potential upcoming relocation.

Single primary infrastructure administrator.

No guaranteed physical redundancy.

 11. Open Design Questions
The following decisions remain unresolved:

Physical compute: Will the existing gaming PC become the Proxmox host, or will a separate server be used?

Laptop inventory: Which laptops support hardware virtualization, have adequate RAM and healthy storage, and can remain powered on using wired Ethernet?

Clustering: Do enough suitable laptops exist for a separate three-node lab cluster, or should they remain standalone initially?

Networking: What router, firewall, and managed switching capabilities are currently available?

Segmentation: Can the proposed VLANs and firewall policies be implemented on existing equipment?

Storage: What storage capacity and independent backup hardware are available?

Compute sizing: How should CPU, memory, and storage be allocated between CORE and SANDBOX?

Remote access: Which secure remote administration solution should be used?

Identity: Is permanent operational Active Directory necessary, and what licensing would it require?

Monitoring: Which monitoring and alerting tools best fit the environment?

These questions will be resolved during architecture review and detailed design.

---

Document Maintenance

This document defines the high-level infrastructure architecture of Deblois Tech.

It will be reviewed annually and updated when requirements, infrastructure capabilities, or significant architectural decisions change.

Detailed configurations, implementation tasks, and operational procedures are maintained separately.