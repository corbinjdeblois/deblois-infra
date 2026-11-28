# Deblois Tech — Infrastructure & Platform Charter

**Version:** 0.3
**Date:** November 28, 2026  
**Owner:** Deblois Tech

---

## 1. Purpose

Deblois Tech is a personal and small-business technology environment designed to develop practical expertise in infrastructure, systems administration, cloud computing, automation, and platform engineering.

The environment will support actual business and personal services while also serving as an engineering laboratory for developing, testing, and improving infrastructure.

The goal is to apply professional engineering practices to real systems, gaining experience through their design, deployment, operation, automation, troubleshooting, and recovery.

## 2. Objectives

1. **Operate useful services:** Support business identity, email, managed devices, media, photo management, storage, and future internal applications.
2. **Develop infrastructure expertise:** Gain practical experience with networking, virtualization, Windows Server, Active Directory, Linux, storage, and cloud infrastructure.
3. **Automate operations:** Use PowerShell, Python, Ansible, Terraform, and CI/CD to manage infrastructure consistently and reduce repetitive work.
4. **Develop platform capabilities:** Build toward standardized deployments, monitoring, configuration management, and self-service provisioning.
5. **Apply professional engineering practices:** Maintain accurate architecture, version-controlled configurations, appropriate security, testing, and recovery procedures.
6. **Support growth and experimentation:** Allow the environment to evolve as technical interests, requirements, and resources change.

## 3. Operating Model

Deblois Tech will operate a unified infrastructure environment with two operational classifications.

### 3.1 CORE — Operational Services

CORE includes systems used for actual business or personal activities.

Examples include:

- Microsoft 365, Entra ID, business domain, and email.
- Operational Active Directory and managed workstations, when deployed.
- Endpoint management using Intune, when enabled.
- Business applications and internal tools.
- Jellyfin, Immich, and persistent personal storage.

CORE systems require safeguards appropriate to their importance, including access controls, tested changes, documented configurations, and recovery procedures.

A service becomes operational when it is relied upon for real use, regardless of whether it was originally developed as a learning project.

### 3.2 SANDBOX — Engineering and Testing

SANDBOX provides an environment for experimentation, development, and controlled failure testing.

Examples include:

- Disposable Windows and Linux VMs.
- Temporary Active Directory domains.
- Experimental Group Policies and PowerShell automation.
- Terraform, Ansible, Docker, and Kubernetes experiments.
- Development versions of applications.
- Network and security testing.

SANDBOX systems may be rebuilt or destroyed without disrupting operational services.

### 3.3 Environment Separation

CORE and SANDBOX may share physical hardware but must have appropriate logical, administrative, and network separation.

Experimental changes must not unintentionally affect operational systems, business accounts, personal devices, or important data.

A full duplicate production environment is not required. The degree of separation will depend on the risks associated with each workload.

## 4. Scope and Constraints

### In Scope

Virtualization, networking, identity, endpoint management, storage, application hosting, automation, cloud integration, monitoring, security, backups, and recovery.

### Out of Scope

External customer infrastructure, managed services for third parties, guaranteed high availability, and unnecessary hardware purchases.

### Current Constraints

- One existing gaming PC with approximately 32 GB RAM.
- Existing home network and internet connection.
- Existing Microsoft 365 business tenant and domain.
- Limited initial hardware budget and an upcoming relocation.
- One person responsible for engineering and operations.
- No redundant physical infrastructure.

The environment will grow based on practical requirements, learning objectives, and available resources.

## 5. Engineering Standards

Deblois Tech will:

1. Document system architecture, dependencies, and significant design decisions.
2. Maintain infrastructure code and technical documentation in Git.
3. Automate repeatable provisioning and configuration wherever practical.
4. Apply least privilege and protect credentials, systems, and data.
5. Test changes before applying them to systems relied upon for real use.
6. Separate destructive experimentation from operational services.
7. Maintain backup and recovery procedures appropriate to data importance.
8. Monitor important systems and document operational procedures.
9. Keep documentation aligned with deployed infrastructure.
10. Avoid complexity that does not provide meaningful engineering or operational value.

## 6. Success Criteria

Deblois Tech will demonstrate success through:

- Functioning business and personal services.
- Documented and understandable infrastructure architecture.
- Repeatable infrastructure provisioning and configuration.
- Safe experimentation without unintended operational disruption.
- Tested backup and recovery of important data.
- Centralized infrastructure monitoring and troubleshooting.
- Traceable configuration changes and engineering decisions.
- Practical experience with technologies and practices used in professional infrastructure and platform engineering.

---

**Document Maintenance**

This charter defines the long-term purpose, scope, and engineering principles of Deblois Tech.

It will be reviewed annually or following material changes to the operating model or scope.

Detailed requirements, architecture, implementation tasks, and project progress are maintained separately.