# Runbook - Proxmox storage operation

**Scope** HW-001 / HW-002, pve/data and staged media disk  
**Last verified** 2026-12-12  
**Related work** [WP-005 evidence](../verification/WP-005-storage.md), [system record](../../systems/proxmox-storage.md)

## Inspect before allocating

Use the authorized Proxmox host shell. Run the service through systemd to serialize executions.

```sh
systemctl start storage-capacity.service
cat /var/lib/storage-capacity/status.json
systemctl status storage-capacity.timer --no-pager
journalctl -u storage-capacity.service -n 10 --no-pager
lvs -o lv_name,lv_size,pool_lv,data_percent,metadata_percent pve
vgs
pvesm status
df -h /
smartctl -H -A -l selftest /dev/sda
```

Check the timestamp, command exit status, both utilization percentages, virtual allocation and actual free space. Device /dev/sda is the observed HW-002 mapping. Reidentify it if hardware changes. Before provisioning, include proposed disks, snapshots and growth in the budget. Keep all virtual capacity within the physical pool and retain working reserve. A future 1 TiB disk resize needs a new capacity review.

| Status | Operator action |
| --- | --- |
| OK, below 70% | Review trends and proposed allocation before adding storage. |
| INVESTIGATE, either metric at 70% | Inspect growth and snapshots, plan capacity action. |
| ACTION, either metric at 80% | Pause new allocations and unnecessary writes; resolve growth with reviewed cleanup or qualified capacity. |
| CRITICAL, either metric at 90%, or virtual oversubscription | Urgently restrict write growth, stop disposable workloads when appropriate, and remediate before admitting more work. |
| UNKNOWN or stale output | Inspect failed service and lvs access/errors. Restore monitoring before relying on the capacity result. |

These are the LLD thresholds. Actual pool fullness is dangerous even if a guest filesystem still reports free space. Thin-pool data and metadata must both remain available. [LVM guidance](https://man7.org/linux/man-pages/man7/lvmthin.7.html)

## Install or restore the capacity check

Run from a reviewed checkout on the Proxmox host. First inspect existing destination files and preserve any changed version before replacement.

```sh
install -m 0755 executable-infrastructure/proxmox/storage/check-storage-capacity /usr/local/sbin/check-storage-capacity
install -m 0644 executable-infrastructure/proxmox/storage/storage-capacity.service /etc/systemd/system/storage-capacity.service
install -m 0644 executable-infrastructure/proxmox/storage/storage-capacity.timer /etc/systemd/system/storage-capacity.timer
systemd-analyze verify /etc/systemd/system/storage-capacity.service /etc/systemd/system/storage-capacity.timer
systemctl daemon-reload
systemctl enable --now storage-capacity.timer
systemctl start storage-capacity.service
cat /var/lib/storage-capacity/status.json
```

The timer schedules two minutes after boot and every five minutes after activation. A oneshot service exits between runs, allowing repeated invocation. Status codes 1-4 produce a visible service failure requiring review. This local mechanism requires manual inspection until downstream alert delivery is implemented. [systemd timer behavior](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html)

Run the offline threshold/error regression checks from the reviewed checkout with `python3 executable-infrastructure/proxmox/storage/test_capacity.py`. Tests use synthetic readings and a temporary output directory.

## Media disk and mount

WP-005 used `qm set 501 --scsi1 local-lvm:1024,backup=0,discard=on`. It verified the newly created volume had no filesystem signatures and a size of 1,099,511,627,776 bytes, then formatted it with `mkfs.ext4 -L media-data`. Formatting is a one-time operation on a verified blank volume. Existing media reuse starts with inspection and mounting.

The current disk is local-lvm:vm-501-disk-1. It is attached to stopped VM 501 and prepared for later transfer to media-01 during WP-015. Preserve this disk before retiring VM 501. Never attach a writable filesystem to two running VMs.

The guest mount entry is recorded in the system document. UUID addressing follows the filesystem across device-name changes. After editing fstab on a running guest, run `systemctl daemon-reload`, mount the volume, and verify with `findmnt /srv/media`. The entry has no nofail option, so a missing required disk can put boot into recovery. Use the guest console to restore the correct disk or mount configuration. [fstab behavior](https://man7.org/linux/man-pages/man5/fstab.5.html)

Before WP-015 activation, add the actual application unit's `RequiresMountsFor=/srv/media` and an explicit mountpoint check, then test missing-media behavior. Mount the library read-only into Jellyfin and keep required configuration on the protected OS/service disk. The WP-005 test service exercised these mount dependencies on its successful path. [systemd mount dependencies](https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html#RequiresMountsFor=)

## Repeat persistence verification

Use the isolated disposable guest with both disks attached and available capacity. Keep payloads limited to the two 8 MiB test files.

1. Confirm the VM is stopped before any host-side guest-filesystem inspection. Never mount its filesystem on the host while the VM is running.
2. Install the linked test script and unit into the guest. For this fixture, the existing root partition started at sector 262144 with 6027264 sectors of 512 bytes. Those observed values allowed an offline loop mount with offset 134217728 and sizelimit 3085959168. Re-read the partition table before reuse.
3. Ensure /srv/media is present in guest fstab and the two disks are correctly mapped. Archive any prior /var/lib/wp005 directory before a fresh run, so the previous manifest cannot be mistaken for a new test.
4. Enable wp005-persistence-test.service in the guest, unmount all host inspection mounts, then start VM 501.
5. The first boot writes random data and checksums, syncs and requests a guest reboot. The next boot requires a different boot ID, checks both hashes, records PASS and powers off.
6. With the guest stopped, read /var/lib/wp005/result.txt and SHA256SUMS. Disable the test service afterward to prevent automatic shutdown on subsequent starts. Preserve evidence and unmount host inspection mounts.

The test script and unit are in [the storage source folder](../../executable-infrastructure/proxmox/storage/). The successful December 12 run is recorded in VT-005. This verifies normal guest reboot persistence. Backup restore is tested separately in WP-006.

## Rollback and recovery

For a monitoring fault, restore the prior reviewed script/unit version, reload systemd, restart the timer and run a check. If a faulty new timer must be stopped during repair, use `systemctl disable --now storage-capacity.timer` and perform manual lvs checks until service is restored.

For a mount configuration fault, stop the test VM, inspect the saved guest /etc/fstab.wp005-before and correct the media entry through an offline mount or guest console. Confirm all host mounts are released before booting.

Retain the media volume and its contents during configuration rollback. Remove or format it only after checking ownership, current contents, recoverability and explicit destructive-change authorization. Host root, EFI, swap and pool layout were retained in WP-005.

A physical HW-002 failure loses host, guest and media volumes together. Recover protected state from independent media once G-03/WP-006 establish and verify that recovery path. Replaceable media can be reacquired. Follow the [server migration runbook](acer-to-server.md) when adopting new hardware, and repeat disk qualification and persistence checks.
