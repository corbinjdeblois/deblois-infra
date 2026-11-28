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

## 4. Future Expansion

Deblois Tech is intended to be an evolving technology environment. New services, systems, and technologies may be introduced as practical needs, learning interests, and available resources change.

Potential areas of expansion include:

- **Home automation and IoT:** Home Assistant, smart devices, sensors, and automation workflows.
- **Additional self-hosted services:** File management, collaboration tools, databases, and other personal or business applications.
- **Infrastructure expansion:** Additional servers, network equipment, storage systems, and cloud resources.
- **Advanced engineering capabilities:** Container orchestration, infrastructure automation, observability, and internally developed platform services.
- **Emerging technologies:** Exploration of new tools, architectures, and technologies relevant to personal interests or business needs.

These examples are illustrative rather than fixed commitments.

New capabilities will be evaluated based on their purpose, technical requirements, security implications, and operational value. Services may begin in SANDBOX and transition to CORE when appropriate.

Individual additions do not require amendments to this charter unless they materially change the overall mission, scope, or operating model of Deblois Tech.

---

**Document Maintenance**

This charter defines the long-term purpose, scope, and engineering principles of Deblois Tech.

It will be reviewed annually or following material changes to the operating model or scope.

Detailed requirements, architecture, implementation tasks, and project progress are maintained separately.