# System - Acer Proxmox storage

**Status** Staged  
**Owner** Corbin de Blois  
**Work package** [WP-005](https://github.com/corbinjdeblois/deblois-infra/issues/47)  
**Last reviewed** 2026-12-12

## Purpose and scope

Provide persistent host, guest and media storage on HW-001 using the existing HW-002 Toshiba DT01ACA200. This implements Requirements FR-012/NFR-012, HLD section 7.1 and LLD section 4.1. [Design](../engineering/04-design-low-level.md#4-storage-architecture)

## As-built layout

| Component | Actual configuration | Purpose |
| --- | --- | --- |
| HW-002 / host /dev/sda | 2 TB SATA HDD, pve VG | One physical storage failure domain |
| EFI | 1 GiB FAT filesystem at /boot/efi | Existing boot path |
| pve/root | 96 GiB LV, ext4 at / | Host OS and local directory storage |
| pve/swap | 8 GiB | Existing emergency paging |
| pve/data | 1,709.99 GiB LVM-thin data capacity | local-lvm raw VM disks |
| VG reserve | Approximately 16.25 GiB free | Retained capacity outside the pool |
| vm-501-disk-0 | 3 GiB, VM 501 scsi0 | Disposable Debian OS and test evidence |
| vm-501-disk-1 | 1,024 GiB, VM 501 scsi1, backup=0, discard=on | Prepared separate media disk |
| Guest media filesystem | ext4, label media-data, /srv/media | Separate guest data mount |

The guest media UUID is ae5eaca2-e559-485b-9940-040008e895a9. Its fstab entry is `UUID=ae5eaca2-e559-485b-9940-040008e895a9 /srv/media ext4 defaults 0 2`. Device names identify observed mappings and must be checked before writes. The physical serial remains outside public Git.

The media disk is staged on isolated VM 501 until WP-015 provisions media-01. Preserve the disk when retiring the test VM and transfer it using supported Proxmox disk reassignment after checking ownership. The future media service must mount it at /srv/media and provide read-only container access. Independent recovery storage is qualified separately.

## Configuration and rationale

| Choice | Reason and authority |
| --- | --- |
| Retain existing host layout | LLD section 4.1 explicitly selects the Acer layout. The SSD sizing table applies to a future tiered host. |
| Separate raw thin virtual disk | Supports guest-local ext4 and distinct media backup policy within one physical HDD. Proxmox LVM-thin uses raw block volumes. |
| 1 TiB media capacity | Build-time sizing from measured 1,709.99 GiB pool capacity. Combined virtual disks total 1,027 GiB, leaving 682.99 GiB before future growth/snapshot reserve. |
| UUID mount | Keeps the filesystem identity stable if guest device enumeration changes. |
| backup=0 on media only | Implements exclusion of replaceable movies. Future service configuration and metadata require a protected OS/service disk. |
| discard=on | Allows the guest to pass discard requests through its virtual disk. Reclamation still depends on guest behavior and should be verified when used. |
| 70/80/90% data and metadata checks | Implements the LLD investigation/action/critical thresholds. Thin data and metadata are separately exhaustible. |
| Local systemd timer | Uses existing host tooling, checks two minutes after boot and every five minutes thereafter, with 15-second timer accuracy. |

Supporting references are the [Proxmox LVM-thin documentation](https://github.com/proxmox/pve-docs/blob/master/pve-storage-lvmthin.adoc), [virtual disk options](https://github.com/proxmox/pve-docs/blob/master/qm.adoc#hard-disk), [fstab manual](https://man7.org/linux/man-pages/man5/fstab.5.html), [LVM thin-pool manual](https://man7.org/linux/man-pages/man7/lvmthin.7.html) and [systemd timer documentation](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html).

## Monitoring and access

The root-owned script /usr/local/sbin/check-storage-capacity reads pve/data using lvs JSON, evaluates both percentages and sums logical volume sizes against pool capacity. Outputs go to /var/lib/storage-capacity/status.json and the journal. Exit codes are 0 healthy, 1 investigate, 2 action, 3 critical/oversubscribed, 4 unknown. Invalid or unavailable input fails visibly. The timer invokes one service instance at a time.

Operator review remains required. There is no external delivery of these local notifications. Inspect timestamp freshness and failed services as well as the reported status. Capacity reporting does not prevent Proxmox from accepting an oversized allocation, so check the budget before every disk or snapshot change.

VM 501 has no virtual NIC and is stopped with manual startup. Management uses the existing authorized host access path. The test unit was disabled after successful verification.

## Verification and recovery

[VT-005 evidence](../operations/verification/WP-005-storage.md) records guest reboot persistence, health, live capacity and synthetic threshold/error cases. [The runbook](../operations/runbooks/proxmox-storage.md) covers inspection, installation, actions and recovery.

G-03/WP-006 must deliver independent backup and representative restoration before protected workloads are relied on. All local volumes share one HDD. SMART and successful persistence tests establish current evidence, with workload performance reassessed at admission.
