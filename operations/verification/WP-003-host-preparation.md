# Verification — Primary host preparation

**Work package** [WP-003, issue #45](https://github.com/corbinjdeblois/deblois-infra/issues/45)  
**Inspection date** December 6, 2026  
**Tester** Assistant using the owner's authenticated Proxmox session. The owner supplied the data retention decision.  
**Decision** VT-003 partially verified. Physical recovery-console test outstanding.

## Scope and preconditions

The [accepted hardware qualification](WP-002-hardware.md) and G-01 select the existing Acer. The [implementation plan](../../engineering/06-delivery-implementation-plan.md#wp-003--primary-host-preparation) assigns host preparation to WP-003. FR-004 requires a live inventory. NFR-013 calls for rebuildability. FR-001 supplies the virtualization objective. See the [requirements](../../engineering/02-definition-requirements.md), [HLD §§4 and 7](../../engineering/03-design-high-level.md), [LLD §§2–5 and recovery access](../../engineering/04-design-low-level.md), [risks R-001 and R-009](../../engineering/05-design-security-risk.md), and [VT-003](../../engineering/07-plan-verification-acceptance.md#L37).

## VT-003 results

| Check | Actual result | Status |
| --- | --- | --- |
| Host selection | Existing Acer Nitro N50-600, Proxmox VE 9.1.1. Replacement-host disk transfer does not apply. | Pass |
| Preservation decision | Reviewed hardware or resources for each of three VMs and three containers. One VM and one container were running. All six guest root/system disks were on local-lvm. One stopped container also has a 1,000 GiB virtual volume at /mnt/storage with backup inclusion enabled. The owner indicated that no current workload data was important to retain and preferred a fresh baseline. No guest archive was made. Existing host configuration needed to understand the boot and management paths is summarized below. No destructive action taken. | Pass for legacy workload disposition |
| Boot and storage | Node summary showed EFI (Secure Boot). The 2 TB Toshiba SATA disk uses AHCI and GPT, with BIOS boot, EFI system, and LVM partitions. The second partition is mounted at /boot/efi. Root resolves to the pve-root logical volume. Proxmox reports active local directory and local-lvm thin storage. | Pass |
| Current management network | The active, auto-starting Linux bridge vmbr0 contains nic0. The r8169 interface reports 1,000 Mb/s at PCI 0000:02:00.0. An inactive nic1 row had no matching physical device link in sysfs. The active management uplink is identified. Qualification of another wired NIC for future WAN/LAN separation remains at G-05. | Pass for current host mapping |
| Install medium | Attached 7.74 GB USB, ISO9660 label PVE. Inspection in a private, read-only mount showed Proxmox VE release 9.1, ISO release 1, an x86-64 EFI bootloader, and installer/base payloads. A full read of the EFI loader and both squashfs payloads completed without an I/O error. Whole-image SHA-256 equivalence and an actual boot from this USB have not been established. | Media identified and inspected |
| Recovery console | The local tty1 getty was active and the virtual console screen contained a login prompt. Linux reported zero connected DRM display connectors and zero USB keyboard by-ID entries in the checks performed. No IPMI device node was found. These are OS observations. An end-to-end physical console login has not been demonstrated. | Blocked |

## Recovery and acceptance

Keep the existing configuration available until the local recovery path is demonstrated. Test with a directly attached monitor and keyboard or an existing independently controlled hardware console that presents the Acer's actual local screen and keyboard. Log in locally and verify the node identity. Record the result before VT-003 acceptance. The browser node shell uses the running host and its management network.

This inspection made no persistent Proxmox configuration changes, stopped no workloads, and did not reboot or reinstall the host. The operational storage gate G-02, independent backup gate G-03, and later per-workload recovery requirements remain separate. The owner’s retention decision applies to the legacy installation. No owner acceptance of VT-003 has been recorded.

Publication review completed for this record. Guest connectivity details, credentials, serials, raw logs and recovery secrets are omitted.
