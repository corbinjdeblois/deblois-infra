
# Deblois Tech — High-Level Architecture Design

**Document ID:** DTE-003  
**Version:** 0.2  
**Date:** November 28, 2026  
**Status:** Draft  
**Parent:** DTE-002 — Infrastructure Requirements Specification

---

## 1. Purpose

This document defines the proposed high-level infrastructure architecture for Deblois Tech.

The architecture supports operational services, enterprise infrastructure learning, and controlled experimentation.

It establishes the major systems, their responsibilities, and their relationships. Detailed configurations will be defined during low-level design.

## 2. Architecture Overview

Deblois Tech will use a hybrid architecture consisting of:

- **Microsoft Cloud:** Existing business identity, email, and productivity services.
- **CORE:** Operational infrastructure supporting real personal and business services.
- **SANDBOX:** Isolated infrastructure for development, testing, and experimentation.
- **Shared Infrastructure:** Virtualization, networking, storage, backup, and management.

The initial deployment will use existing hardware where practical. CORE and SANDBOX may share physical resources while maintaining appropriate logical separation.

### 2.1 Logical Architecture

```mermaid
flowchart TB
    USER["Authorized Users and Devices"]

    subgraph CLOUD["Microsoft Cloud"]
        M365["Microsoft 365 Business Basic<br/>Exchange, OneDrive, SharePoint"]
        ENTRA["Microsoft Entra ID Free"]
        M365 --- ENTRA
    end

    subgraph LOCAL["Deblois Tech — Local Infrastructure"]
        FW["Router / Firewall"]

        subgraph HOST["Virtualization Host — Proposed Proxmox"]
            MGMT["Management Zone"]

            subgraph CORE["CORE"]
                APP["Media, Photos, Internal Apps"]
                AD["Operational AD DS<br/>Future Licensed Deployment"]
            end

            subgraph SANDBOX["SANDBOX"]
                LAB["Test AD, Windows/Linux VMs"]
                AUTO["Automation and Platform Testing"]
            end
        end

        BACKUP["Independent Backup Storage"]

        FW --> MGMT
        FW --> APP
        FW --> AD
        FW --> LAB
        LAB --- AUTO
        APP --> BACKUP
        AD --> BACKUP
    end

    USER --> M365
    USER --> FW
    AD -. "Future Controlled Identity Integration" .-> ENTRA
```

The diagram represents logical relationships rather than physical connections or finalized network routes.

## 3. Compute and Virtualization

Proxmox VE is the proposed virtualization platform, subject to confirmation of available host hardware and its intended use.

The platform will support:

- Windows and Linux virtual machines.
- CORE and SANDBOX workloads.
- Virtual networking and resource allocation.
- VM snapshots, backups, and recovery.
- Infrastructure provisioning through automation.

The initial architecture assumes one physical virtualization host.

CORE workloads will receive priority over experimental workloads when resources are constrained.

The single host represents an accepted availability limitation. Additional hardware may be introduced as operational needs grow.

## 4. Network Architecture

### 4.1 Logical Network Zones

| Zone | Purpose |
|---|---|
| Management | Hypervisor and infrastructure administration |
| CORE | Operational servers and applications |
| SANDBOX | Experimental systems and isolated testing |
| Residential | Existing personal devices and home network |

Remote administration will use an authenticated, controlled access method.

### 4.2 Network Separation

Network security will follow these principles:

- SANDBOX must not have unrestricted access to CORE or management systems.
- Experimental DNS and DHCP must not affect operational networks.
- Administrative access must be restricted to authorized identities and devices.
- Inter-zone connections must be explicitly permitted.
- Infrastructure management interfaces must not be directly exposed to the public internet.

VLANs and firewall policies are the preferred segmentation approach, subject to existing network equipment capabilities.

The detailed network topology will be defined during low-level design.

## 5. Identity and Endpoint Architecture

### 5.1 Microsoft Cloud

Deblois Tech currently uses Microsoft 365 Business Basic (no Teams).

The existing tenant will remain the operational cloud identity platform.

Current capabilities include:

- Microsoft Entra ID Free.
- Exchange Online business email.
- SharePoint and OneDrive.
- Cloud identity administration.
- Available multifactor authentication controls.

Existing business identities will remain cloud-managed during initial implementation.

Local infrastructure failures must not prevent normal Microsoft 365 authentication and email access.

### 5.2 Active Directory

An isolated Active Directory laboratory will be deployed within SANDBOX for:

- Domain Services and DNS.
- Organizational units and Group Policy.
- Windows domain joins and authentication.
- PowerShell administration.
- Identity automation and troubleshooting.

A separate operational Active Directory environment may be introduced later to manage real Windows devices.

Permanent operational deployment will require appropriate Windows Server licensing.

### 5.3 Hybrid Identity

Hybrid identity integration with Microsoft Entra ID is an optional engineering capability.

The design will support future evaluation of directory synchronization and hybrid device identity.

Initial implementation will not synchronize experimental Active Directory identities into the operational Microsoft 365 tenant.

Any production identity synchronization must be reviewed before deployment to protect existing business accounts.

### 5.4 Endpoint Management

Initial endpoint management will focus on Active Directory and Group Policy in appropriately licensed environments.

Full Microsoft Intune management, Conditional Access, advanced cloud device compliance, and related premium capabilities are deferred until suitable licensing is available.

These capabilities are not dependencies of the initial infrastructure.

## 6. Application and Storage Architecture

### 6.1 Applications

| Capability | Proposed Technology | Environment |
|---|---|---|
| Media streaming | Jellyfin | CORE |
| Photo management | Immich | CORE |
| Internal applications | Linux / Windows workloads | CORE or SANDBOX |
| Container hosting | Docker | CORE or SANDBOX |
| Kubernetes | To be selected | Future SANDBOX |

Docker-based applications will initially run within dedicated Linux workloads.

CORE applications must use persistent storage and appropriate backup arrangements.

### 6.2 Storage

The design will distinguish between:

- Virtual machine storage.
- Persistent application data.
- Media storage.
- Important personal and business data.
- Backup storage.

Backup data must be independently recoverable from the primary storage.

An off-site backup option will be evaluated for irreplaceable data.

## 7. Automation and Monitoring

### 7.1 Engineering Toolchain

| Technology | Responsibility |
|---|---|
| Git / GitHub | Version control and change tracking |
| Terraform | Infrastructure provisioning |
| Ansible | Server configuration management |
| PowerShell | Windows and Active Directory automation |
| Python | Infrastructure scripting and integrations |
| CI/CD | Automated validation and deployment |

Automation will be tested in SANDBOX before being applied to operational workloads.

### 7.2 Monitoring

The architecture will support monitoring of:

- Host and VM availability.
- CPU, memory, and storage utilization.
- Important application services.
- Backup health and capacity.

Monitoring tools will be selected during detailed design.

## 8. Architecture Decisions

| Decision | Rationale |
|---|---|
| Single host initially | Minimize cost and use existing hardware |
| Proxmox proposed | Flexible virtualization and automation support |
| CORE / SANDBOX separation | Protect operational services from experiments |
| Retain Entra ID Free | Use existing licensing without additional recurring costs |
| Independent test AD | Develop identity skills without affecting business accounts |
| Operational AD deferred | Avoid premature licensing and operational complexity |
| Intune / Entra premium deferred | Not included in current subscription |
| Docker before Kubernetes | Establish container fundamentals before orchestration |
| Independent backups | Protect important data from host or storage failure |

Decisions remain proposed until reviewed and confirmed.

## 9. Open Design Questions

1. Confirm virtualization host hardware and whether it can be dedicated to Proxmox.
2. Determine existing router and switch capabilities.
3. Design network segmentation and secure remote access.
4. Determine available storage and backup hardware.
5. Establish initial VM resource allocations.
6. Select a long-term operational Active Directory licensing approach, if required.
7. Evaluate hybrid identity integration after the independent environments are established.
8. Select monitoring and operational tooling.

---

**Document Maintenance**

This document defines the high-level infrastructure architecture of Deblois Tech.

It will be reviewed annually and updated when requirements or architectural decisions materially change.

Detailed configurations, implementation tasks, and operational procedures are maintained separately.
