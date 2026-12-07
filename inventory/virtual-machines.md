# Virtual Machine Inventory

**Last reviewed:** 2026-12-06
**Scope:** Observed pre-existing Proxmox guests, not the target LLD inventory. Host asset HW-001; retain until dependency/data review under WP-003. No guest changes made.

| VM ID | Role hostname | Environment / zone | Host asset ID | OS / version | vCPU | RAM (GiB) | OS disk (GiB) | Other storage | Startup class | Status | System / evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 101 | docker-host-01 | Legacy / TBD | HW-001 | TBD | TBD | 2 | 32 | TBD | TBD | Active | Running, qm list |
| 104 | media-app | Legacy / TBD | HW-001 | TBD | TBD | 4 | 20 | TBD | TBD | Staged | Stopped, qm list; existing guest, not accepted target |
| 105 | media-downloader | Legacy / TBD | HW-001 | TBD | TBD | 2 | 20 | TBD | TBD | Staged | Stopped, qm list; existing guest, not accepted target |

## Existing containers

Three pre-existing LXC containers were observed: one running and two stopped. Exact identities, allocations, network roles, dependencies and data requirements require review before host preparation. Sensitive remote connectivity details are omitted from public inventory. Existing allocations are not proof of available headroom; no target VM IDs have been allocated by WP-002.

Use Planned / Staged / Active / Retired; record actual allocation separately from design assumptions. IP addresses belong in [IPAM](ipam.md). Service dependencies belong in [service inventory](services.md). Do not claim capacity from target allocations alone.

Publication review: sanitized guest summary; no credentials, sensitive ingress details, WAN endpoints, unredacted logs or backups. Unknowns are TBD.
