# Verification - WP-005 persistent storage

**WP** [WP-005 / issue #47](https://github.com/corbinjdeblois/deblois-infra/issues/47)  
**Date** 2026-12-12  
**Execution** Codex acting under Corbin's instruction to implement WP-005  
**Configuration** Acer HW-001 / disk HW-002, retained Proxmox installation, Debian 13.8 disposable VM 501  
**Technical result** PASS for VT-005  
**Acceptance** Completion delegated by the owner on December 12. The issue decision records acceptance after publication.

## Scope and preconditions

Reviewed Requirements, HLD, LLD and Implementation Plan in order, followed by applicable risks R-009/R-013 and VT-005. G-02 and WP-004 were Complete before implementation. The authorized scope is persistent storage preparation and disposable testing. Independent backup qualification and restore remain G-03/WP-006 prerequisites for protected workloads.

The selected single-HDD path follows LLD section 4.1. Existing EFI, 96 GiB root, 8 GiB swap, thin pool and free VG reserve were retained. A 7.2 GiB installation USB was present and excluded from storage allocation. No additional bulk disk is available.

## Results

| Test | Requirement / risk | Expected | Actual | Result |
| --- | --- | --- | --- | --- |
| VT-005/a disk health | FR-012, R-009 | Qualified disk remains healthy | SMART PASSED, 37 °C, 9,161 power-on hours. Reallocated, pending, offline-uncorrectable, CRC and spin-retry counts zero. Extended self-test passed at 9,043 hours and short test at 9,024 hours. | PASS |
| VT-005/b layout | FR-012, NFR-012 | Selected ext4/LVM-thin roles and separate media volume | Host root ext4, pve/data thin pool, VM 501 scsi0 3 GiB, new scsi1 1,024 GiB raw thin volume. scsi1 formatted ext4, label media-data, UUID mount at /srv/media. | PASS |
| VT-005/c physical capacity | NFR-012, R-013 | No deliberate virtual oversubscription | Pool 1,836,090,130,432 bytes (~1,709.99 GiB). Total virtual allocation 1,102,732,853,248 bytes (1,027 GiB). Remaining virtual budget 733,357,277,184 bytes (~682.99 GiB), before future snapshot/write reserve. About 16.25 GiB VG space remains outside the pool. | PASS |
| VT-005/d data persistence | FR-012 | Guest writes survive reboot | Guest wrote separate 8 MiB random files to its OS volume and /srv/media, recorded SHA-256 hashes, synced, rebooted, then verified both hashes. Different kernel boot IDs were recorded. Both checksum checks returned OK. | PASS |
| VT-005/e mount persistence | FR-012 | Correct media filesystem returns after guest reboot | /srv/media mounted from guest /dev/sdb as ext4 on both boots using UUID in fstab. Test service required the mount and checked mountpoint before writes. | PASS |
| VT-005/f threshold logic | R-009, R-013 | Both data and metadata trigger 70/80/90 levels | Installed check tested independently for both metrics at 0, 69.99, 70, 79.99, 80, 89.99, 90 and 100%. Boundary equality and virtual oversubscription also tested. Invalid percentages rejected. | PASS |
| VT-005/g monitoring failures | R-013 | Missing/failed readings cannot appear healthy | Simulated lvs timeout, missing pool and empty report returned UNKNOWN / exit 4 using temporary output files. Production state stayed healthy. | PASS |
| VT-005/h scheduling and live result | R-013 | Persistent local check and inspectable results | systemd unit verification passed. Timer enabled and active. Repeated unattended executions continued through 21:43:54 America/Toronto on December 12 (02:43:54 UTC on December 13). Service exited 0 and journal/status JSON showed data 0.12%, metadata 0.15%, oversubscribed false. | PASS |
| VT-005/i final state | FR-004, NFR-012 | Resources and evidence accounted for | VM 501 stopped normally following successful test. Test unit disabled afterward, host inspection mount unmounted. Guest retains its OS, media disk and test evidence. No virtual NIC, manual startup. | PASS |

Root filesystem had 79 GiB available (13% used) during inspection. These are light-load readings, with no claim of sustained application performance.

## Persistence evidence

Guest timestamps were 21:46:32 UTC for the write and 21:46:50 UTC for the post-reboot verification on December 12.

| File | SHA-256 before reboot | After reboot |
| --- | --- | --- |
| /var/lib/wp005/os-test.bin | fb8be798eae9dcf4b0554628b9160240e4f545105ed239fec6232a3bea317a9e | OK |
| /srv/media/wp005-test.bin | 88d568fea09f8131036e9b94271b097ac5e12f84287fce540ed3ee2718a6fbae | OK |

The guest service was installed into the stopped VM through an offline mount, then ran inside the booted guest. Host-side file writes were limited to test setup. The guest generated and verified the payloads itself. The optional first-boot timezone/password prompts were skipped. Guest authentication remains unconfigured for routine use, and the guest has no network interface.

Detailed test output and manifests remain in the guest at /var/lib/wp005 and in the host's restricted /root/wp005-evidence/guest copy. The public record contains reviewed summaries and test-file hashes.

## Implementation choices and residual risk

The design delegates exact capacity and operational commands to implementation. The 1 TiB disk and five-minute local systemd check were execution choices. The thresholds, filesystem type, logical separation and backup exclusion follow the LLD. There was no architectural change.

The local checker writes /var/lib/storage-capacity/status.json and the system journal. An operator must inspect these results and systemd failures. Remote notifications and independent outage detection remain later monitoring scope. Host-reboot survival of this newly enabled timer was not exercised, although the persistent unit and enablement were verified.

Both disks share HW-002. Disk failure loses both. The existing R-009/R-013 controls permit disposable testing and replaceable media preparation. Independent recovery and a successful restore remain required before important state is relied upon. Full media, AD and firewall concurrency has not been admitted. Application-level absent-media behavior is still tested in WP-015.

## Configuration integrity

The deployed capacity script has SHA-256 35057e641b2409b737bee17a098ef9e88be450e7687e6ffebba453147597d7d1. Source is committed with this evidence. The guest test service was disabled so later starts do not automatically shut the VM down.

See the [storage system record](../../systems/proxmox-storage.md), [runbook](../runbooks/proxmox-storage.md), [VM inventory](../../inventory/virtual-machines.md) and [capacity check source](../../executable-infrastructure/proxmox/storage/check-storage-capacity).

Publication review completed. Credentials, physical serials, client identifiers, raw host logs and backup contents are excluded.
