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
