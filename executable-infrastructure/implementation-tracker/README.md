# Implementation Tracker

The tracker manages implementation readiness, not infrastructure deployment. GitHub Issues hold live state and acceptance decisions; the reviewed dependency manifest defines AND/OR dependencies and scoped gates. The root README is derived presentation.

## Daily workflow

1. Synchronize your local checkout: `git pull --ff-only origin main`. If branches diverge, inspect the commits and reconcile without force-pushing.
2. Open the [dashboard](../../README.md) and choose a Ready work package. Check its issue, prerequisites, [delivery plan](../../engineering/06-delivery-implementation-plan.md), [HLD](../../engineering/03-design-high-level.md), [LLD](../../engineering/04-design-low-level.md), [risk assessment](../../engineering/05-design-security-risk.md) and [acceptance plan](../../engineering/07-plan-verification-acceptance.md).
3. Add `tracker:in-progress` to the issue. Check off implementation tasks as they are completed.
4. Build and verify the capability. Update relevant inventory, systems and runbooks only where actual changes warrant it. Record evidence using the existing [verification template](../../operations/verification/template-verification.md); link the tested revision and results. Do not publish credentials, restricted logs or sensitive infrastructure details.
5. Commit and push the evidence before acceptance. Once all applicable mandatory tests pass and risks are reviewed, add a new owner-authored issue comment:

       - Decision: APPROVED
       - Evidence: operations/verification/WP-NNN-example.md

   Replace the example with the actual committed evidence path. For G-01, include exactly one additional line: `- Selected host: HOST-PC-QUALIFIED` or `- Selected host: HOST-SERVER-QUALIFIED`, as appropriate. Qualify the relevant host first.
6. Close as completed. Remove the manual in-progress label when work is finished. The hosted workflow recalculates status labels and the dashboard; check the [Actions history](https://github.com/corbinjdeblois/deblois-infra/actions) if the display has not updated.

Do not close a prerequisite merely to unlock work. A gate is approval of a condition, not acceptance of the dependent service. If a prerequisite or accepted configuration changes, reopen the relevant issue or post a new owner comment containing `- Decision: INVALIDATED`. Revalidate affected work and post a fresh approval, rather than editing an old approval. Approval must follow reopening and the effective acceptance (approval and closure) of each required prerequisite. Allow for GitHub's one-second timestamp resolution. Do not delete decision history.

## States and scope

| State | Meaning |
| --- | --- |
| Complete | Closed as completed, valid owner attestation, current prerequisites |
| Ready | Applicable work with satisfied prerequisites |
| In progress | Ready work marked active by the owner |
| Blocked | Required conditions unsatisfied or closed not planned |
| Deferred | Unselected optional scope or unused alternative |
| Needs review | Accepted or active work with invalid prerequisites or inconsistent evidence |

Manual inputs: `tracker:in-progress` marks active work; `tracker:selected` opts an enhancement into scope; `tracker:deferred` defers an unused host alternative. To remove an optional enhancement from scope, remove its selected label and record the decision. Do not manually maintain the six derived `status:*` labels.

Scope B (17 initial baseline packages), L (9 required later maturity packages) and E (11 available optional enhancements) are reported separately; only selected enhancements contribute to their denominator. Gates and alternatives are not work packages. Issue numbers are independent of engineering identifiers. The catalogue currently contains 79 tracker issues and 115 unconditional native links.

## Files and maintenance

| File | Purpose |
| --- | --- |
| dependencies.yml | Reviewed graph, stable IDs, milestones and scope |
| update_implementation.py | Manifest validation, evaluator, GitHub adapter, label and README publication |
| requirements.txt | Pinned Python dependency |
| tests/ | Evaluator, adapter, publication and isolated integration fixtures |
| ../../.github/workflows/implementation-tracker.yml | Hosted metadata refresh |
| ../../operations/verification/WP-001-tracker.md | Acceptance record |

Native issue links represent only unconditional AND prerequisites. Each OR group is evaluated by Python; host selection requires a valid explicit selection. Scoped gates are independent. Change graph definitions only with corresponding approved engineering changes. Do not duplicate or repurpose stable IDs.

The workflow runs from trusted main on GitHub-hosted Ubuntu, with contents/issues write permissions, serialized runs, owner event filtering, manual dispatch and hourly scheduled reconciliation. It runs tests before writes, updates only managed labels, and publishes only changes to the reserved README section. It uses an ordinary non-force push; a conflict fails safely. No infrastructure access, PAT or private runner is required. A scheduled run is a fallback, not a guaranteed refresh deadline. The dashboard timestamp records changed publication, not every successful check.

## Local commands

From this tracker directory, using the existing PowerShell virtual environment:

```powershell
$python = "$env:TEMP\deblois-tracker-venv\Scripts\python.exe"
& $python -m unittest discover -s tests -v
& $python update_implementation.py --live-status
```

For a new environment, run `py -m venv "$env:TEMP\deblois-tracker-venv"` and install `requirements.txt` using that environment's Python. Authenticate GitHub CLI using `gh auth login` for live operations. Tests do not need GitHub credentials.

| Command option | Effect |
| --- | --- |
| none | Validate manifest and print counts |
| --github-preview | Read-only seed preview |
| --seed ID / all | Create missing tracker issues, owner only |
| --dependency-preview ID / all | Inspect native AND links |
| --link-dependencies ID / all | Add missing native AND links, owner only |
| --live-status | Read-only readiness evaluation |
| --dashboard-preview | Print generated Markdown |
| --label-preview | Preview derived label changes |
| --sync-labels | Apply derived labels |
| --update-readme | Update local root README only |

Unexpected dependencies or invalid markers require investigation, not automatic removal. Run only one manual writer at a time.

## Manual fallback and recovery

If the workflow fails, inspect its failed step using Actions or `gh run view --log-failed`. The last valid README remains identifiable by its publication timestamp. If the API is unavailable, maintain issue/task evidence manually where possible and do not infer completion from stale output.

For a controlled manual refresh while GitHub API access is available:

```powershell
gh workflow disable implementation-tracker.yml
gh workflow list --all
gh run list --workflow implementation-tracker.yml
```

Confirm disabled and no active runs. Pull current main; stop if divergent. From the tracker directory:

```powershell
& $python update_implementation.py --live-status
& $python update_implementation.py --label-preview
& $python update_implementation.py --sync-labels
& $python update_implementation.py --update-readme
git diff -- ../../README.md
```

Review that only the generated section changed. If there is a change, stage only the root README, commit and push normally. If rejected, preserve local work, fetch and regenerate from the newer approved revision; never force-push a stale dashboard. Resume automation:

```powershell
gh workflow enable implementation-tracker.yml
gh workflow run implementation-tracker.yml --ref main
```

Verify the run, labels, dashboard and blocker reasons, then pull the updated main. If manual changes were made to issue state, restore the true state, not merely the display.

## Boundaries

Owner attestation is not independent verification of evidence contents. Keep decision comments immutable and retain history. A deleted historical decision cannot always be reconstructed from current comments; an active item whose prerequisite has been reaccepted may require a manual review before continuing. Public tracker-marker impersonation fails closed and requires owner investigation. The API reads are not a transaction; subsequent refreshes reconcile intervening issue changes. These limitations do not authorize unverified acceptance or automated infrastructure action.

See the [verification record](../../operations/verification/WP-001-tracker.md) for executed checks, evidence and owner acceptance status.
