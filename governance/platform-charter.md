# Deblois Tech — Infrastructure & Platform Charter

**Version:** 0.2  
**Date:** November 28, 2026  
**Owner:** Deblois Tech

---

## 1. Purpose

Deblois Tech will develop and maintain a secure, documented, and increasingly automated IT environment serving two purposes:

- **Engineering Lab (LAB):** A place to learn, experiment, develop, and test infrastructure technologies using real-world engineering practices.
- **Business Infrastructure (BIZ-PROD):** Reliable technology services supporting Deblois Tech's internal business operations.

The objective is to build useful infrastructure while developing practical skills in systems administration, networking, automation, cloud infrastructure, and platform engineering.

## 2. Objectives

Deblois Tech aims to:

1. **Build useful infrastructure:** Host applications and services such as Jellyfin, Immich, network storage, and internal business tools.
2. **Develop enterprise infrastructure skills:** Work with virtualization, Windows Server, Active Directory, Linux, networking, and cloud services.
3. **Automate infrastructure:** Use PowerShell, Python, Ansible, Terraform, and CI/CD to reduce repetitive administration.
4. **Build toward platform engineering:** Develop standardized deployments, configuration management, monitoring, and eventually self-service infrastructure.
5. **Operate responsibly:** Apply appropriate security, documentation, backup, and recovery practices.
6. **Maintain an extensible environment:** Design systems that can evolve as requirements, hardware, and experience change.

## 3. Operating Environments

### Engineering Lab — LAB

The LAB environment is intended for development, experimentation, and learning.

Systems may be rebuilt, modified, or intentionally disrupted for testing.

Experimental services must not unintentionally affect business operations or the home network.

### Business Infrastructure — BIZ-PROD

BIZ-PROD supports actual Deblois Tech operations, including:

- Business domain and DNS.
- Microsoft 365 and Microsoft Entra ID.
- Business email.
- Future internal business applications and websites.

Business services require appropriate security, access controls, and recovery procedures.

LAB and BIZ-PROD will remain logically separated. Production systems must not depend on experimental infrastructure without an intentional design decision.

Personal services containing valuable data, such as photo libraries, require appropriate protection even when hosted in LAB.

## 4. Scope and Constraints

### In Scope

Virtualization, networking, operating systems, identity management, application hosting, storage, automation, monitoring, security, backups, and selected cloud integrations.

### Out of Scope

External customer infrastructure, managed services for third parties, guaranteed high availability, and unnecessary hardware purchases.

### Current Constraints

- One existing gaming PC with approximately 32 GB RAM.
- Residential internet and networking equipment.
- Limited initial hardware budget.
- Upcoming relocation.
- Existing Microsoft business tenant and domain.
- One person responsible for engineering and operations.

Infrastructure will be designed around available resources, with expansion driven by actual requirements.

## 5. Engineering Standards

Deblois Tech will follow these principles:

1. **Document important decisions:** Maintain architecture diagrams, technical documentation, and Architecture Decision Records (ADRs) when warranted.
2. **Use version control:** Store infrastructure code and relevant documentation in Git.
3. **Automate repeatable work:** Prefer configuration management and infrastructure as code over repetitive manual administration.
4. **Design for security:** Apply least privilege, protect credentials, and maintain appropriate network and identity separation.
5. **Test changes:** Validate configurations and deployments before relying on them.
6. **Plan for failure:** Maintain backups and tested recovery procedures for important systems and data.
7. **Keep documentation accurate:** Update technical documentation alongside meaningful infrastructure changes.
8. **Avoid unnecessary complexity:** Introduce technologies when they provide learning value or solve an actual problem.

## 6. Success Criteria

Deblois Tech will be considered successful as its infrastructure evolves when:

- Systems and their dependencies are documented and understood.
- Infrastructure can be deployed and configured repeatably.
- LAB experiments do not unintentionally disrupt business operations.
- Important data can be recovered following a failure.
- Infrastructure health can be monitored and problems investigated.
- Changes are traceable through version control.
- The environment remains maintainable and can grow without unnecessary redesign.

Success will be demonstrated through working infrastructure, documented configurations, tested automation, and verified recovery procedures.

---

**Document Maintenance**

This charter defines the long-term purpose and operating principles of Deblois Tech. It should be reviewed annually or when the business scope or operating model materially changes.

Detailed architecture, technical requirements, implementation tasks, and project progress are maintained separately.

---

*End of DTE-001 v0.2