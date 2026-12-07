# Acer HDD foundation progress

December 7, 2026. Owner selected continued use of the existing Acer and requested a migration plan. This record supplements the dated [host preparation record](WP-003-host-preparation.md).

| Check | Actual result | Disposition |
| --- | --- | --- |
| Selected storage | Existing 2 TB Toshiba SATA disk. Prior short self-test passed. Current root free space 82 GiB, thin-pool data 2.49% and metadata 0.23%. | Continue WP-004. G-02 extended test started, estimated duration 244 minutes. Check the completed result before WP-005 acceptance. |
| VM operation | Debian VM 501 booted from local-lvm. Proxmox reported 314 MiB memory and 46.38% of one vCPU at 19 seconds. | Startup sample only. [VM inventory](../../inventory/virtual-machines.md) |
| Update channels | PVE and Ceph enterprise returned HTTP 401. No subscription or Ceph cluster configuration detected. Backed up both original source definitions on the host, disabled the enterprise entries, enabled the official signed PVE no-subscription feed for trixie. Strict apt metadata refresh succeeded. | Resolved metadata failure. Simulated upgrade proposed 287 upgrades, 17 installations and one removal (libzfs6linux); pve-manager 9.1.1 to 9.3.1. Installation and reboot require separate recorded outcomes. |
| Management and recovery | Prior physical-console evidence recorded under WP-003. Current management uses the existing LAN bridge. | Isolated staging management, permitted/denied access tests and patch verification remain open under VT-004. |
