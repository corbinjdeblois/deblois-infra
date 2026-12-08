# Acer HDD foundation progress

December 7, 2026. Owner selected continued use of the existing Acer and requested a migration plan. This record supplements the dated [host preparation record](WP-003-host-preparation.md).

| Check | Actual result | Disposition |
| --- | --- | --- |
| Selected storage | Existing 2 TB Toshiba SATA disk. Prior short self-test passed. Current root free space 82 GiB, thin-pool data 2.49% and metadata 0.23%. | Continue WP-004. G-02 extended test started, estimated duration 244 minutes. Check the completed result before WP-005 acceptance. |
| VM operation | Debian VM 501 booted from local-lvm. Proxmox reported 314 MiB memory and 46.38% of one vCPU at 19 seconds. | Startup sample only. [VM inventory](../../inventory/virtual-machines.md) |
| Update channels | PVE and Ceph enterprise returned HTTP 401. No subscription or Ceph cluster configuration detected. Backed up both original source definitions on the host, disabled the enterprise entries, enabled the official signed PVE no-subscription feed for trixie. Strict apt metadata refresh succeeded. | Resolved metadata failure. Simulated upgrade proposed 287 upgrades, 17 installations and one removal (libzfs6linux); pve-manager 9.1.1 to 9.3.1. Installation and reboot require separate recorded outcomes. |
| Management and recovery | Prior physical-console evidence recorded under WP-003. Current management uses the existing LAN bridge. | Isolated staging management, permitted/denied access tests and patch verification remain open under VT-004. |

## WP-004 post-cleanup verification — December 7, 2026

The Acer installation was retained. All six legacy guest destruction tasks succeeded after owner approval, including removal of the legacy bulk volume. The only guest is Debian VM 501. The thin pool listed its 3 GiB disk and no container volumes.

| Observation | Result |
| --- | --- |
| Installed manager and updates | pve-manager 9.3.1. The node Updates view reported no available updates after the successful package database refresh. `dpkg --audit` produced no findings. |
| Boot state | EFI Secure Boot. Running kernel 6.17.2-1-pve. Newer image 7.0.14-32-pve installed. Reboot into the updated kernel and verification remain pending. The extended disk self-test was in progress at this inspection. |
| Clean staging baseline | Node used 16.0% memory and 0.3% of 12 logical CPUs. Root had 79 GiB available. The UI reported local-lvm at 0.1%. VM 501 used 30.5% of 1 GiB and 0.5% of one vCPU after 36 minutes of uptime. Single observation under light load. |
| Access tests | Existing authenticated management session verified from the admin workstation. The current LAN bridge is active and the Proxmox firewall reported disabled. Fresh local authentication and permitted/denied tests after isolation remain open. |

**VT-004 remains open.** The host and guest baseline is recorded. Owner acceptance follows the remaining checks.

## WP-004 staging management access test — December 7, 2026

The host enforces an IPv4 source and ingress-interface allowlist for SSH, the SPICE proxy and the web UI (TCP 22, 3128 and 8006). Loopback is permitted. Other inbound network sources, including IPv6, are rejected for these ports. The admin workstation still uses the existing LAN bridge. This is a host access restriction on a shared LAN. A dedicated management subnet/VLAN has not been deployed.

| Test | Observed result |
| --- | --- |
| Independent staging source | A temporary Linux network namespace with its own IP stack and virtual Ethernet link reached the actual host management address on all three ports before enforcement. After enforcement all three TCP connections failed and the reject counter incremented three times. Repeated successfully after loading the service rules. Removed the test namespace. |
| Admin workstation | A newly opened Proxmox web tab loaded live node and VM 501 data with the existing authenticated session. The source allow counter increased. Credential re-entry and positive SSH/SPICE client tests were not performed. |
| Persistence and recovery | The dedicated nftables table is managed by the active, enabled systemd unit `wp004-staging.service`. Unit verification passed. Timed rollback was armed before enforcement and cancelled after access verification. Boot persistence awaits the next reboot. To recover from a changed workstation address, use the physical console to correct the source in `/etc/wp004-staging/management.nft`, check it with `nft -c -f`, then reload the unit. |

## December 8 console and storage follow-up

Owner supplied a photograph of a successful physical-console root login followed by `hostname` returning `pve01`. Independent local credential login is verified. The owner corrected the current physical topology to the Acer and admin PC connected directly to black-router ports 1 and 2. Which device occupies each port remains unconfirmed. The Cisco switches are outside this reported path.

A live SMART self-test log inspection on December 8 showed the extended offline test completed without error, 0% remaining, at 9043 power-on hours. The prior short test also completed without error. The running kernel was still 6.17.2-1-pve. Updated-kernel boot verification and dedicated staging network placement remain open. The completed extended test supplies evidence for G-02 and removes the earlier disk-test reason for postponing a reboot.

## Router inspection — December 8, 2026

The owner label and authenticated management UI identify the current gateway as FibreOP R3000, firmware 33.162L.16. Both computers were reported connected to ports 1/2. The inspected Advanced Setup menu and LAN IP/DHCP page expose one LAN subnet and DHCP pool. No wired per-port VLAN or separate management LAN configuration was exposed in those inspected controls. No router settings were changed. Dedicated staging isolation remains pending selection and qualification of the available managed switch and review of its current configuration. Credentials, client identifiers and public network details are excluded from this record.

## December 8 post-reboot VT-004 result

**Technical result: pass under the approved temporary staging criteria.**

| Document 06 WP-004 task | Document 04 LLD and live result |
| --- | --- |
| Retain a supported host | §§2–4. The qualified Acer runs Proxmox VE 9.3.1 on the existing 2 TB HDD. The six retired guests and their disks were removed. Local and local-lvm storage were active after reboot. |
| Restrict management | §5. The approved host allowlist is active and enabled after reboot. A new web console connected from the permitted workstation. Three independent staging probes against TCP 22, 3128 and 8006 incremented the reject counter from zero to three. The temporary test namespace was removed. The designated management VLAN is delivered in WP-007–009. |
| Patch and secure the host | Updated the signed feeds and installed patches. Rebooted from 6.17.2-1-pve into 7.0.14-32-pve. The web proxy was active after reboot. |
| Verify console and hardware | §§2 and 5. WP-003 mapped the boot disk and active NIC. The owner's direct local login returned pve01. |
| Boot the test guest | §§3–4. Manually started VM 501. Its serial console reached Debian 13 first-boot setup. Allocation: 1 vCPU, 1 GiB RAM and a 3 GiB virtual disk. Graceful shutdown had timed out before the reboot, requiring a stop of the disposable VM. |

After VM start, the host reported 13,875 MiB available of 15,915 MiB RAM. Thin-pool data was 0.06% used and metadata 0.15%. Guest data persistence belongs to WP-005. Formal owner acceptance is tracked in [issue #46](https://github.com/corbinjdeblois/deblois-infra/issues/46).

## Owner acceptance — December 8, 2026

The owner accepted the verified Proxmox foundation and authorized closure of [WP-004, issue #46](https://github.com/corbinjdeblois/deblois-infra/issues/46). All five implementation steps and VT-004 passed under the approved staging criteria. Physical switching and dedicated management VLAN delivery remain assigned to WP-007–009.
