# Service Inventory

**Last reviewed:** 2026-12-08
**Scope:** Observed current services and existing subscriptions; target services are not represented as operational.

| Service ID | Service / purpose | Host or VM ID | Environment | Access classification | Depends on service IDs | Criticality | Backup / monitoring status | Lifecycle status | System record |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SVC-001 | Proxmox VE virtualization | HW-001 | Shared / existing | TBD | HW-001 / local storage | Infrastructure | Unverified | Active | VE 9.3.1, running kernel 7.0.14-32-pve. [WP-004 verification](../operations/verification/acer-hdd-foundation.md) |
| SVC-002 | Existing household internet gateway | HW-005 / HW-006 | Residential | TBD | ISP service | Household critical | Unverified | Active | Current site only; fallback qualification outstanding |
| SVC-003 | Microsoft 365 Business Basic (no Teams) / Entra ID Free | Cloud | CORE | cloud-managed | Internet / provider | Business | Unverified | Active | Existing subscription per design baseline; entitlement/settings not reinspected |

Existing legacy VM and container roles are summarized in [VM inventory](virtual-machines.md). Running guest state does not establish application health, public reachability, access controls or backup status. Review dependencies and important data before changes, including any existing remote-access path; sensitive ingress details are not published. No existing workloads were stopped or changed for WP-002.

Access classification: internal / authorized remote / public authenticated / cloud-managed. Lifecycle status: Planned / Staged / Active / Retired. Use stable IDs and refer to IPAM for addresses. Record recovery targets in the system record or LLD, not as competing copies. Hardware identifiers in dependency fields are physical dependencies, not additional service IDs.

Publication review: omit credentials, account identifiers, WAN endpoints, sensitive ingress details, personal device details, unredacted logs and backups. Unknowns are TBD.
