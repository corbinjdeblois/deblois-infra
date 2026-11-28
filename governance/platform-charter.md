# Deblois Tech — Infrastructure & Platform Charter

**Version:** 0.1 
**Status:** DRAFT
**Date:** November 28, 2026  

---

## 1. Executive Summary

Deblois Tech will establish and operate a hybrid technology environment consisting of:

1. **An Engineering Laboratory:** A controlled environment for infrastructure engineering, software development, automation, systems administration, and technical experimentation.
2. **Internal Business Infrastructure:** Technology services supporting the actual operations of Deblois Tech.

The program will adopt professional infrastructure and platform engineering practices, including architecture governance, infrastructure as code, identity management, network security, automated testing, monitoring, change management, and disaster recovery.

The engineering laboratory will support learning, proof-of-concept development, and validation of technologies before their potential introduction into the business environment.

Initially, all business infrastructure will serve Deblois Tech's internal operations only. 

## 2. Mission

Design, build, secure, automate, and operate a reliable technology foundation for Deblois Tech while developing reusable infrastructure engineering capabilities and maintaining a controlled environment for technical experimentation.

## 3. Business Objectives

| ID | Objective |
|---|---|
| OBJ-001 | Establish a documented, secure infrastructure architecture supporting laboratory and business workloads. |
| OBJ-002 | Maintain dependable core business technology services, including domain, email, and identity. |
| OBJ-003 | Build a flexible virtualization and networking environment for experimentation. |
| OBJ-004 | Deploy useful internal and personal services, including Jellyfin, Immich, storage, and monitoring. |
| OBJ-005 | Develop enterprise infrastructure management skills using Windows, Linux, AD DS, PowerShell, and cloud services. |
| OBJ-006 | Implement reusable automation using Ansible, Terraform, Python, and CI/CD. |
| OBJ-007 | Introduce standardized, self-service infrastructure provisioning capabilities. |
| OBJ-008 | Establish security, operational readiness, backup, recovery, and change-control practices appropriate to each environment. |
| OBJ-009 | Maintain traceable technical documentation and version-controlled infrastructure definitions. |
| OBJ-010 | Develop a sustainable infrastructure platform that can evolve as business requirements change. |

## 4. Operating Model

### 4.1 Engineering Laboratory — LAB

The LAB environment supports experimentation, development, learning, and controlled failure testing.

Expected workloads include:

- Proxmox virtualization.
- Windows Server and Active Directory test domains.
- Linux administration.
- Docker and Kubernetes experiments.
- Jellyfin and personal media services.
- Immich proof-of-concept environments.
- Ansible, Terraform, Python, and PowerShell automation.
- Monitoring, networking, and storage experiments.
- Internal platform prototypes.

LAB systems are considered non-production unless formally reclassified.

Disruption, rebuilding, and controlled failures are acceptable when they do not affect protected business services, other home devices, or irreplaceable data.

### 4.2 Business Infrastructure — BIZ-PROD

BIZ-PROD supports the actual operations of Deblois Tech.

The initial scope includes:

- Business domain and DNS management.
- Existing Microsoft 365 business services.
- Microsoft Entra ID and business account administration.
- Business email and associated identity services.
- Future internal business applications and websites, subject to requirements approval.

BIZ-PROD must have appropriate access controls, change procedures, data protection, backup requirements, and operational documentation.

Business-critical services must not depend on experimental laboratory systems without an approved design and documented risk acceptance.

### 4.3 Environment Separation

LAB and BIZ-PROD will have separately documented security and administrative boundaries.

Where shared physical resources are unavoidable, risks and limitations must be explicitly documented.

Network segmentation, identity separation, access management, credential handling, and data flows will be specified during architecture design.

Production credentials, sensitive business information, and live business resources must not be exposed to uncontrolled laboratory automation.

## 5. Program Scope

**In scope:** Internal business infrastructure, virtualization, networking, identity, storage, application hosting, monitoring, automation, backup and recovery, infrastructure documentation, CI/CD, and selected cloud integrations.

**Out of scope initially:** External customer services, production customer workloads, regulated client data processing, public access to infrastructure administration, guaranteed high availability, and unnecessary hardware acquisitions.

Future expansion will require review of security, operational, legal, and financial requirements.

## 6. Existing Technical Constraints

- One existing gaming PC with approximately 32 GB RAM.
- Residential networking and internet connectivity.
- Limited initial hardware expenditure.
- Upcoming physical relocation.
- Existing Microsoft business tenant and business domain.
- One engineer responsible for initial design, implementation, and operations.
- No assumption of redundant physical compute, networking, or storage.

Detailed inventory and capacity assessments remain outstanding.

## 7. Engineering Principles

Deblois Tech will adopt the following principles:

1. Security by design and least privilege.
2. Clear separation between development and business production environments.
3. Infrastructure as code for repeatable configurations.
4. Version-controlled architecture and documentation.
5. Risk-based change management and automated validation.
6. Standardized, maintainable deployment patterns.
7. Monitoring and operational ownership for deployed services.
8. Defined backup and recovery requirements for persistent data.
9. Traceability from requirement to design, implementation, and test evidence.
10. Incremental delivery with documented architectural decisions.

## 8. Success Criteria

Success will be assessed through demonstrable evidence, including:

- Approved, maintained architecture documents.
- Current infrastructure and service inventories.
- Documented service classification and ownership.
- Appropriate separation of laboratory and production operations.
- Version-controlled infrastructure definitions.
- Tested automated provisioning and configuration workflows.
- Monitoring and operational procedures for important services.
- Verified recovery procedures for protected data.
- Traceability between technical requirements and implemented controls.

Service-specific availability targets, recovery objectives, and security requirements will be established in DTE-002.

## 9. Key Risks

| ID | Risk | Treatment |
|---|---|---|
| RISK-001 | Single-host failure disrupts multiple services | Recovery design and independent backups |
| RISK-002 | Lab changes affect business operations | Explicit environment isolation |
| RISK-003 | Business credentials exposed during experimentation | Separate credentials, controlled secrets and permissions |
| RISK-004 | Loss of personal or business data | Data classification and tested recovery |
| RISK-005 | Capacity exhaustion | Resource allocation and monitoring |
| RISK-006 | Hardware relocation disrupts services | Portable design and relocation runbook |
| RISK-007 | Unnecessary technical complexity | Requirements-driven technology selection |

## 10. Governance and Change Management

Significant architecture decisions will be recorded in Architecture Decision Records.

Substantial proposed changes may require an RFC, security assessment, and implementation plan.

Infrastructure code and technical documentation will be maintained in version control.

LAB and BIZ-PROD changes will follow risk-appropriate validation, approval, implementation, and recovery procedures.

The project owner may approve changes but must not represent self-review as independent technical approval.

## 11. Delivery Strategy

The program will progress through:

**Phase 0:** Governance, requirements, asset discovery, architecture, and design.

**Phase 1:** Hypervisor, networking, security boundaries, and foundational operating systems.

**Phase 2:** Identity, storage, and useful applications.

**Phase 3:** Infrastructure automation and configuration management.

**Phase 4:** CI/CD, monitoring, internal platform services, and standardized deployment workflows.

**Phase 5:** Advanced orchestration, GitOps, resilience testing, and controlled business integration.

Implementation will be incremental and informed by operational priorities.

## 12. Approval Record

| Decision | Status |
|---|---|
| Hybrid engineering lab and internal business model | Confirmed November 28, 2026 |
| No external customer infrastructure initially | Confirmed November 28, 2026 |
| Detailed business service scope | Pending |
| Quantitative operational requirements | Pending DTE-002 |
| Final charter approval | Pending |

**Next deliverable:** DTE-002 — Infrastructure Requirements Specification.

---

*End of DTE-001, Draft v0.2*