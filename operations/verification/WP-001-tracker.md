# Verification — Implementation tracker

**WP:** [WP-001](https://github.com/corbinjdeblois/deblois-infra/issues/1)  
**Date:** 2026-12-06  
**Tester:** Infrastructure owner (local and operational exercises); hosted CI (automated fixtures)  
**Configuration:** [Acceptance test revision 45302ec](https://github.com/corbinjdeblois/deblois-infra/commit/45302ec2f538b54d6cf12ce3e24158b30999f210); pinned PyYAML 6.0.4; GitHub-hosted Ubuntu; local Windows/Python 3.13.  
**Decision:** Owner acceptance pending. WP-001 remains open.

## Scope and preconditions

Document 06 §8 and Document 07 §4, VT-001-01–12; FR-017, NFR-010, NFR-011 and R-015. [G-00](https://github.com/corbinjdeblois/deblois-infra/issues/2) is closed and evaluated Complete. Owner approved design documents 01–07 on 2026-12-03. No physical infrastructure, IPAM allocations or infrastructure credentials are involved. Synthetic acceptance fixtures do not close real infrastructure issues.

## Results

| Test ID | Method and expected result | Actual result | Status | Evidence |
| --- | --- | --- | --- | --- |
| VT-001-01 | AND dependencies; all required, unrelated branch unchanged | Both ordering cases passed | PASS | TestReadiness.test_and_dependencies; test_and_dependency_branch_isolation |
| VT-001-02 | OR qualification, deferred alternative and explicit host selection | Valid host selection required; unused alternative not mandatory | PASS | test_or_and_host_selection; test_selected_host_evidence_freshness |
| VT-001-03 | Independent hardware and per-workload capacity gates | Only corresponding branch unlocked; reasons retained | PASS | test_scoped_gates; test_hardware_and_capacity_isolation |
| VT-001-04 | Reopen prerequisite, prevent stale completion, fresh revalidation | Downstream Needs review/Blocked; reaccepting prerequisite alone did not restore completion | PASS (fixtures) | test_reopened_prerequisite; test_active_work_invalidated; test_persistent_dependency_invalidation; TestApprovalEvidence; TestLifecycle |
| VT-001-05 | Invalid closure/evidence and deferred branch excluded from completion | Correct separate fixture counts: B 1/3, L 0/2, selected E 1/2 | PASS | TestProgressCounts; test_closed_not_planned; test_closed_without_evidence; test_optional_scope |
| VT-001-06 | Invalid graph, inconsistent evidence and API errors fail safely | Exceptions surfaced; last valid README retained | PASS | TestManifest; TestFailureHandling |
| VT-001-07 | Seed/refresh repeatability, correct labels and close/reopen/edit/manual refresh | Owner reported 79 issues, repeated seed skipped all, 115 native links with none missing, zero pending labels, successful manual refresh. Hosted issue edits and no-op refresh verified. Close/reopen evaluated through mocked GitHub adapter on hosted CI; actual GitHub close/reopen event delivery not independently exercised in a fixture repository. | PARTIAL | TestLifecycle; TestPublication; [run 21](https://github.com/corbinjdeblois/deblois-infra/actions/runs/47702566436); [run 22](https://github.com/corbinjdeblois/deblois-infra/actions/runs/47703438507); owner CLI results |
| VT-001-08 | Preserve marker and outside bytes, render dashboard | LF/CRLF byte comparisons, safe write and rendered root dashboard verified | PASS | TestPublication; [initial dashboard](https://github.com/corbinjdeblois/deblois-infra/commit/5bb7e3e450a8530692057b6a85b51ba2eb6a4907) |
| VT-001-09 | Missing, duplicate, reversed and malformed markers | All seven fixture cases rejected before API access; original file unchanged | PASS | test_invalid_readme_markers |
| VT-001-10 | Concurrent human edit preserved; non-force publication | Local intervening edit rejected; isolated bare Git remote rejected stale ordinary push and preserved newer README; same command used by hosted workflow | PASS (local and hosted fixture) | test_concurrent_readme_edit; TestRemotePublication; run 22 |
| VT-001-11 | Trusted main, hosted runner, narrow permissions, no untrusted execution | Owner settings inspection; PR excluded; impersonation and untrusted approval rejected; workflow inspection confirms no infrastructure access | PASS (inspection and fixtures) | TestTrustBoundary; TestApprovalEvidence; .github/workflows/implementation-tracker.yml |
| VT-001-12 | Manual fallback and reconciliation | First attempt encountered a non-fast-forward rejection; owner reconciled and repeated with workflow disabled. Manual Ready dashboard committed, workflow re-enabled and In progress restored; workflow active and run 21 successful. | PASS | [manual publication](https://github.com/corbinjdeblois/deblois-infra/commit/d935854cefbd470c5c78034055a9526cb37611c6); [restoration](https://github.com/corbinjdeblois/deblois-infra/commit/6cd413a67ebd7876c435f1952953b05325375805); run 21; owner confirmation |

All 38 automated tests passed on [hosted run 22](https://github.com/corbinjdeblois/deblois-infra/actions/runs/47703438507) (0.161 seconds). The same run reported zero required label updates and no dashboard commit. Prior local execution reported 35 passing tests. The additional three tests cover progress counts, adapter lifecycle and Git conflict protection. A duplicate publication test class was removed without reducing test coverage.

## Defects, limitations and retest

- Initial hosted import-path failure corrected in 92ec2c5; URL encoding import corrected in 6f4874c; approval return tuple corrected in 5af556f. Hosted run 18 and subsequent successful runs confirm recovery.
- Timestamp-based prerequisite freshness prevents tested stale downstream acceptance. Owner comments are attestations, not independent validation of referenced evidence; retain decision history and use fresh approvals after changes. Active work may need manual review after prerequisite reacceptance.
- Public marker impersonation fails closed rather than accepting an untrusted issue. Concurrent issue reads are reconciled on subsequent refresh; no force-push or infrastructure rollback occurs.
- VT-001-07 actual GitHub close/reopen event delivery remains to be exercised safely. Do not mark mandatory integration evidence as executed merely because mocked fixtures passed.

## Acceptance decision

Pending infrastructure owner review and final VT-001-07 integration evidence. The tracker is operational and the tested scope is documented. No new design deviation or resource allocation identified. Do not close WP-001 until the remaining mandatory check is satisfied. Owner to record a fresh approval comment linking this committed verification record and close as completed.

Publication review: this record contains sanitized test outcomes, public commit/run references and no credentials or restricted infrastructure details.
