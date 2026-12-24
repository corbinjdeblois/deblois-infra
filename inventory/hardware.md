# Hardware Inventory

Updated: 2026-12-24

Equipment currently installed or available for consideration. Available hardware is not necessarily part of the final design.

## Servers

### Acer Nitro N50-600 (HW-001)

Current Proxmox host.

- CPU: Intel Core i7-8700 (6 cores / 12 threads)
- GPU: Dedicated GPU, model unknown; Intel UHD 630 integrated graphics
- RAM: 16 GB DDR4-2666 (2 × 8 GB Kingston ACR26D4U9S8ME-8); 4 slots, reported maximum 64 GB
- SSD: None detected
- HDD (HW-002): Toshiba DT01ACA200, 2 TB SATA
- Networking: 1 × Realtek Gigabit Ethernet; Intel Wi-Fi
- Expansion: PCIe x16 occupied, PCIe x1 available; M.2 occupancy unclear
- PSU: Unknown

### Dell workstation

- Model: Likely Precision 5820 Tower (unconfirmed)
- CPU: Unknown
- GPU: Unknown
- RAM: Unknown
- SSD: 256 GB (reported)
- HDD: None reported
- Role: Undecided

## Available upgrades

Reported equipment or options; installation and compatibility not yet confirmed.

| Component | Available / candidate |
| --- | --- |
| RAM | 64 GB (4 × 16 GB); Micron DDR4 UDIMM candidates: MTA16ATF2G64AZ-3G2J1 and MTA16ATF2G64AZ-2G3E1 |
| SSD | 2 TB total reported; interfaces and individual capacities TBD |
| HDD | Additional 1 TB |
| GPU | NVIDIA RTX 4000 candidate; exact variant TBD |
| Storage controller | RAID/HBA candidate; model TBD |

## Networking

| Equipment | Details |
| --- | --- |
| Cisco switch 1 (HW-003) | Catalyst 2960 SI PoE-24; 24 copper ports, 2 dual-purpose uplinks; exact PID and speeds TBD |
| Cisco switch 2 (HW-004) | Catalyst 3850 12S; 12 SFP ports, empty network module slot; exact PID/license TBD |
| ISP ONT (HW-005) | Nokia; fiber to Ethernet |
| ISP router (HW-006) | FibreOP-branded; Ethernet WAN, 4 LAN ports, Wi-Fi |

Note: These are existing equipment options, not final selections. ISP equipment may change after relocation.

## Other equipment

- Independent backup drive: Not confirmed
- Additional wired NIC: Not confirmed
- Dedicated VLAN-capable access point: Not available
- UPS: Not qualified

## Verification

The Acer's original HDD-backed configuration was qualified for the initial foundation. New hardware and networking options still require applicable compatibility and acceptance checks. Reused equipment must be authorized and sanitized.

- [Hardware verification (WP-002)](../operations/verification/WP-002-hardware.md)
- [HDD foundation verification](../operations/verification/acer-hdd-foundation.md)
- [Storage verification (WP-005)](../operations/verification/WP-005-storage.md)
- [Inventory revision history](https://github.com/corbinjdeblois/deblois-infra/commits/main/inventory/hardware.md)
