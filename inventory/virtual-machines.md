# Virtual Machine Inventory

**Last reviewed:** 2026-12-07
**Scope:** Observed guests on HW-001, including the disposable HDD staging VM. Legacy workload disposition is recorded in [WP-003](../operations/verification/WP-003-host-preparation.md).

| VM ID | Role hostname | Environment / zone | Host asset ID | OS / version | vCPU | RAM (GiB) | OS disk (GiB) | Other storage | Startup class | Status | System / evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 501 | lab-linux-01 (Proxmox name) | SANDBOX / console only | HW-001 | Debian 13 amd64 | 1 | 1 | 3 | None | Manual | Staged | HDD boot verified at Debian first-boot prompt |

### HDD staging evidence

The Debian nocloud disk image passed its published SHA-512 checksum before import into local-lvm. The guest booted from scsi0 and displayed Debian’s interactive first-boot setup on its serial console. No virtual NIC was configured. Before provisioning, the host reported 11,902 MiB available memory and 2.43% local-lvm usage. These are host preflight readings. On December 7, the VM was manually started for a second observation. At 19 seconds of uptime Proxmox reported 314 MiB of memory and 46.38% of its single vCPU. The local-lvm pool was 2.49% used. This is a startup sample. Guest login and steady-state workload capacity remain unverified. This exercise uses the [G-02 disposable staging allowance](../engineering/06-delivery-implementation-plan.md#L638). Operational WP-004 acceptance remains pending.

## Existing containers

All three legacy containers and all three legacy VMs were retired on December 7, 2026 with owner approval. VM 501 is the only remaining guest. See the [post-cleanup verification](../operations/verification/acer-hdd-foundation.md).

Use Planned / Staged / Active / Retired; record actual allocation separately from design assumptions. IP addresses belong in [IPAM](ipam.md). Service dependencies belong in [service inventory](services.md). Do not claim capacity from target allocations alone.

Publication review: sanitized guest summary; no credentials, sensitive ingress details, WAN endpoints, unredacted logs or backups. Unknowns are TBD.
