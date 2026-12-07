# Verification — Hardware inventory and qualification

**WP:** [WP-002](https://github.com/corbinjdeblois/deblois-infra/issues/44)  
**Date:** 2026-12-06  
**Tester:** Infrastructure owner (local commands, photographs and equipment observations); assistant (review and documentation).  
**Configuration:** Acer Nitro N50-600; Proxmox VE 9.1.1; kernel 6.17.2-1-pve.  
**Decision:** VT-002 pass for initial host candidate eligibility only; owner authorized recording and completing this scope in conversation. Formal tracker acceptance requires owner-authored approval and closure.

## Scope and preconditions

Document 07 VT-002, Document 06 WP-002 and §5.1, FR-004, NFR-012–014, R-013 and R-018. G-00 is closed and Complete. Non-destructive inspection only; SMART short test performed on existing disk. No service activation, purchases, migration, configuration changes or workload shutdown.

## Results

| Test ID | Method / expected | Actual result | Status | Evidence |
| --- | --- | --- | --- | --- |
| VT-002 | Inspect compute and virtualization; at least one eligible host | Acer i7-8700, six cores / twelve threads, VT-x, KVM device and modules present; running VM observed | Pass | Owner command outputs; [hardware inventory](../../inventory/hardware.md) |
| VT-002 | Inspect capacity and record limits | 16 GiB installed, ~15 GiB usable; 3.8 GiB used and 11 GiB available in existing workload snapshot; two free DIMM slots; no concurrent target workload test | Pass for candidate only | free, dmidecode, qm list, pct list |
| VT-002 | Non-destructive disk checks | 2 TB Toshiba HDD SMART passed, zero reallocated/pending/uncorrectable/CRC errors, 37 °C, 9,024 hours; short self-test completed without error, 00% remaining | Pass preliminary | smartctl outputs dated 2026-12-06 |
| VT-002 | Inspect Ethernet and expansion | One wired controller, 1 Gbps full duplex link; second wired NIC absent from detected devices; firmware reports PCIe x1 available, M.2 occupancy unclear | Pass for candidate; limitations recorded | lspci, lsusb, ethtool, dmidecode, lsblk |
| VT-002 | Inspect power and available network equipment | Owner reports host stable and both Cisco switches functional; separate ISP ONT/router observed; no dedicated VLAN AP; exact switch PIDs, physical expansion clearance, thermal and power measurements outstanding | Pass for inventory; later qualification outstanding | Owner observations and photographs |
| VT-002 | Review entitlements and candidate selection | Existing Proxmox and Microsoft 365 subscription identified; Windows entitlement unverified, VMware deferred. Acer selected; laptops excluded; replacement server not acquired | Pass for inventory | Owner decision; [hardware inventory](../../inventory/hardware.md) |
| VT-002 | Review public inventory and limitations | Reviewed sanitized [hardware](../../inventory/hardware.md), [VM](../../inventory/virtual-machines.md) and [service](../../inventory/services.md) records; no IPAM or switch port allocation established | Pass | Commits a7bef7f, b6699fb, 7d8f51f |

## Defects, limitations and retest

- G-02: no internal SSD detected; HDD-only disposable staging permitted, not operational baseline. Physical upgrade feasibility remains unverified.
- G-03: independent healthy backup medium not established; preserve existing guest data/configuration before destructive work.
- G-04: Cisco switches owner-reported functional; exact PID, required port speeds, VLAN features and safe management not qualified. No purchase mandated.
- G-05: one wired interface only; second supported wired interface and mapping outstanding.
- G-06: dedicated VLAN-capable AP and power absent.
- G-07: actual ISP handoff/authentication, router mode, DHCP/Wi-Fi and fallback feasibility outstanding; requalify at future site.
- G-08: Windows rights/CALs and supported OS remain unverified; scoped Windows gates remain open. VMware not selected.
- G-09: per-workload capacity admission outstanding; no concurrent CORE performance or resource reserve proven. No deliberate RAM overcommit; defer discretionary guests first.
- G-15/G-16: optional new server not acquired or qualified. Owner expects potential acquisition in roughly two weeks; no guarantee. Perform new compute assessment on arrival; select migration, clustering or standalone operation based on evidence.
- Existing VM/container dependencies and important data must be reviewed before host preparation. Full HDD self-test before operational reuse; actual power/thermal and platform support checks remain for dependent scope. No residual-risk reduction or operational service acceptance claimed.
- Physical RAM/SSD/NIC purchase compatibility not confirmed. Owner elected to defer upgrades pending possible replacement host. No design deviation required.

## Acceptance decision

VT-002 meets its limited acceptance criteria: at least one eligible host candidate, actual limitations and missing equipment recorded, public inventory reviewed. Select Acer as initial standalone host for preparation and disposable staging only. Qualification does not close SSD, backup, switch, NIC, wireless, ISP, licensing or per-workload admission gates. The owner directed this documentation and completion after reviewing findings in conversation; tracker approval must be recorded using the required fresh owner comment. Reassess if the host or scope changes.

Publication review: sanitized command-result summaries only; no raw screenshots, serials, corporate identifiers, credentials, sensitive ingress details, WAN endpoints or unredacted vulnerability reports.
