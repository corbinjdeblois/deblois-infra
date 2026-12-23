# Hardware Inventory

**Last reviewed:** 2026-12-12 (WP-005 storage implementation)
**Scope:** WP-002 initial standalone host qualification. Actual equipment and observations are distinguished from design targets. See [VT-002](../operations/verification/WP-002-hardware.md).

| Asset ID | Role | Vendor / model | CPU | RAM (GiB) | Storage / controller | NIC capabilities | Status | Qualification evidence / notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HW-001 | Initial virtualization host | Acer Nitro N50-600 | Intel Core i7-8700; 6 cores / 12 threads | 16 installed; ~15 usable | 2 TB SATA HDD; no SSD detected | One Realtek RTL8111/8168-family wired GbE; Intel wireless | Qualified | Existing Proxmox/KVM functional; selected for the initial HDD-backed foundation. The system disk passed G-02. Admit each workload against measured performance. |
| HW-002 | Existing host disk / future bulk media candidate | Toshiba DT01ACA200 | — | — | 2 TB SATA HDD | — | Active | Owner approved this disk for the Acer system and VM storage on December 9 under [G-02](https://github.com/corbinjdeblois/deblois-infra/issues/4). Protected state requires independent recovery and a verified restore. |
| HW-003 | Managed switch candidate | Cisco Catalyst 2960 SI PoE-24 (exact PID TBD) | — | — | — | 24 copper ports; two dual-purpose uplinks; PoE; likely Fast Ethernet access / Gigabit uplinks, confirm PID | Candidate | Owner reports functional. Suitable for staging if qualified; production throughput and supported management TBD. |
| HW-004 | Managed fiber switch candidate | Cisco Catalyst 3850 12S (exact PID/license TBD) | — | — | — | 12 SFP ports; optional network module slot blank | Candidate | Owner reports functional. Optics, speeds, features and safe management TBD; no production assignment. |
| HW-005 | ISP optical termination | Nokia ONT (model TBD) | — | — | — | Fiber input / Ethernet handoff observed | Active | Existing site equipment; exact ISP handoff requirements TBD. |
| HW-006 | Existing household gateway / fallback candidate | FibreOP-branded router (model TBD) | — | — | — | Ethernet WAN, four LAN ports, dual-band Wi-Fi indicated | Active | Existing site equipment; fallback and ISP compatibility not tested. Requalify after relocation. |

## Qualification records

| Asset ID | Check | Expected | Actual finding | Result | Date / evidence |
| --- | --- | --- | --- | --- | --- |
| HW-001 | Architecture and virtualization | x86-64, hardware virtualization and functioning KVM | i7-8700, VT-x, /dev/kvm present, kvm and kvm_intel loaded; existing VM running | Pass | 2026-12-06; lscpu, ls, lsmod, qm list |
| HW-001 | Memory | Measured capacity and expansion constraints | 2 × 8 GiB Kingston ACR26D4U9S8ME-8 DDR4-2666; two empty slots; SMBIOS reports maximum 64 GB; free -h reports 15 GiB total, 3.8 GiB used, 11 GiB available, 8 GiB unused swap | Pass for candidate | 2026-12-06; dmidecode, free |
| HW-001 | Expansion | Identify candidate SSD/NIC upgrade paths | Firmware reports PCIe x16 in use, PCIe x1 available, M.2 2280 and 2230 in use; no internal SSD detected. Physical clearance, actual M.2 occupancy/protocol and RAM compatibility unverified | Conditional | 2026-12-06; dmidecode, lsblk |
| HW-001 | Wired network | Working Ethernet | nic0, r8169, 1000 Mbps full duplex, link up, autonegotiation enabled; only one wired physical controller detected | Pass for candidate; G-05 open | 2026-12-06; lspci, lsusb, ethtool, interface list |
| HW-001 | Power / cooling | No known stability issue; actual limits documented | Owner-reported stable; no measured power draw, thermal stress test or UPS qualification | Owner observation; measurements deferred | 2026-12-06 |
| HW-001 | Current storage | Identify active pools | local directory 93.9 GiB, 7.94% used; local-lvm thin pool ~1.67 TiB, 2.48% used | Pass for inventory | 2026-12-06; pvesm status |
| HW-002 | Disk health | No obvious SMART degradation; non-destructive diagnostic | SMART PASSED; reallocated/pending/offline uncorrectable/CRC/spin retry counts zero; 37 °C; 9,024 power-on hours; short offline self-test completed without error (00% remaining) | Pass, preliminary | 2026-12-06; smartctl -H -A, -t short, -l selftest |
| HW-002 | G-02 system and VM storage | Extended SMART pass, root and thin-pool headroom, successful guest boot | Dec 7 root free 79 GiB. Dec 8 extended self-test completed without error at 9,043 power-on hours. After host reboot, VM 501 reached Debian setup from local-lvm. Thin-pool data 0.06% used and metadata 0.15% used. | Pass for WP-005 | Owner accepted 2026-12-09. [Verification record](../operations/verification/acer-hdd-foundation.md) | 
| HW-003 / HW-004 | Switch identification and condition | Identify available equipment and limitations | Front markings inspected; both owner-reported functional; exact PIDs, software, power, supported features and safe management not tested | Candidate; G-04 open | 2026-12-06; photographs and owner confirmation |
| HW-005 / HW-006 | ISP equipment | Identify current handoff and fallback candidate | Separate ONT and Ethernet WAN router observed; no configuration or failover tests | Candidate for fallback; G-07 open | 2026-12-06; photographs |

## WP-005 storage follow-up - December 12, 2026

HW-002 remains the single system and VM disk. SMART PASSED with zero reallocated, pending, offline-uncorrectable, CRC and spin-retry counts at 9,161 power-on hours and 37 °C. The retained 1,709.99 GiB thin pool now holds 1,027 GiB of virtual disk capacity, including a separate 1 TiB media disk. Data/metadata usage measured 0.12%/0.15%. A scheduled capacity check and guest reboot persistence passed VT-005. [System record](../systems/proxmox-storage.md) · [Evidence](../operations/verification/WP-005-storage.md)

## Deferred equipment and acquisition decisions

- Owner selects only the Acer for now. Older laptops are excluded from current implementation; replacement server anticipated in roughly two weeks but not acquired or qualified. Reassess compute on arrival and decide between migration, clustering and independent hosts; no fixed outcome or purchase assumed.
- Defer Acer-specific RAM, SSD and NIC purchases until replacement-host availability is clearer. No internal SSD detected; independent backup medium and additional wired NIC not established as available. Dedicated VLAN-capable AP absent. UPS not qualified; optional resilience scope.
- Reuse existing Cisco equipment if suitable; a fanless managed Gigabit copper switch is a potential later improvement, not an approved purchase. Exact switch and AP compatibility, power and port mapping are deferred to relevant gates.
- Windows Server entitlement possibly available but unverified; VMware not selected. No production Windows or alternative hypervisor deployment is authorized by this record.

Use status Candidate / Qualified / Active / Spare / Retired. Qualification here is limited to candidate eligibility, not operational service acceptance. Publication review: sanitized model, capability and health summaries only; no serials, corporate asset labels, purchase identifiers, credentials, WAN endpoints, raw logs or personal device identifiers. Unknowns remain TBD.

## Requalification — December 23, 2026 (pending)

Historical qualification above is retained; it is not evidence of the upgraded configuration. The host is powered off and no new hardware has been verified or installed by this review.

| Item | Reported / proposed | Verification required |
| --- | --- | --- |
| Acer discrete GPU | Present per owner; exact model unknown | PCI vendor/device ID, model, VRAM, driver and slot |
| Acer integrated graphics | i7-8700 includes UHD 630; enabled state unknown | Firmware and PCI enumeration |
| Memory | Target 64 GB; candidate Micron DDR4 UDIMMs | Exact installed modules, negotiated speed, capacity and memory test |
| SSD | 2 TB reported available, not installed/qualified | Per-drive model, interface, capacity, SMART and mounting |
| HDD | Additional 1 TB reported available | Model, interface, health and intended role |
| RTX 4000 | Candidate only; exact variant unknown | Model, power, clearance, cooling and workload need |
| RAID/HBA | Candidate only | Model, firmware, mode, cables and PCIe compatibility |
| Dell host | Owner reports acquired; configuration unverified | Model, CPU, memory, disks, controllers, power and role decision |

Capture motherboard, BIOS version, CPU, DIMM part numbers and slots, all PCI devices, disk/controller topology, NICs, PSU rating/connectors, physical bays and cooling. Record unknowns explicitly. Keep raw evidence private; publish only reviewed summaries without serials, MACs, asset tags, host identifiers or credentials. Verify authorization and sanitization of reused equipment. Requalify affected storage and workload gates after changes; preserve previous evidence. No architecture change or purchase approved by this entry.
