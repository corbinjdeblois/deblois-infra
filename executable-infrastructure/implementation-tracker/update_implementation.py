
"""Deblois Tech implementation tracker."""

from pathlib import Path

import yaml
from dataclasses import dataclass
import argparse
import json
import re
import subprocess
import time
from datetime import datetime, timezone
from html import escape
import os
import tempfile
import stat
from urllib.parse import quote

MANIFEST_PATH = Path(__file__).with_name("dependencies.yml")


class ManifestError(ValueError):
    """Raised when the dependency manifest is invalid."""


class UniqueKeyLoader(yaml.SafeLoader):
    """Reject duplicate YAML mapping keys."""

    def construct_mapping(self, node, deep=False):
        self.flatten_mapping(node)
        mapping = {}

        for key_node, value_node in node.value:
            key = self.construct_object(key_node, deep=deep)

            if not isinstance(key, str):
                raise ManifestError("YAML mapping keys must be strings")

            if key in mapping:
                raise ManifestError(f"Duplicate YAML key: {key}")

            mapping[key] = self.construct_object(
                value_node, deep=deep
            )

        return mapping


def validate_id_list(values, context):
    """Validate a list of dependency identifiers."""

    if not isinstance(values, list):
        raise ManifestError(f"{context} must be a list")

    if any(not isinstance(value, str) or not value.strip()
           for value in values):
        raise ManifestError(f"Invalid identifier in {context}")

    if len(values) != len(set(values)):
        raise ManifestError(f"Duplicate dependency in {context}")


def dependency_ids(node):
    """Return all possible dependencies, including OR alternatives."""

    dependencies = list(node.get("requires_all", []))

    for group in node.get("requires_any", []):
        dependencies.extend(group)

    return dependencies


def load_manifest(path=MANIFEST_PATH):
    """Load and normalize the dependency manifest."""

    with path.open("r", encoding="utf-8") as file:
        manifest = yaml.load(file, Loader=UniqueKeyLoader)

    if not isinstance(manifest, dict):
        raise ManifestError("Manifest must be a YAML mapping")

    if type(manifest.get("schema_version")) is not int:
        raise ManifestError("Invalid schema version")

    if manifest["schema_version"] != 1:
        raise ManifestError("Unsupported manifest schema version")

    milestones = manifest.get("milestones")

    if not isinstance(milestones, dict) or not milestones:
        raise ManifestError("Invalid milestone definitions")

    definitions = {}

    sections = {
        "gates": "gate",
        "alternatives": "alternative",
        "work_packages": "work_package",
    }

    for section, kind in sections.items():
        entries = manifest.get(section)

        if not isinstance(entries, list):
            raise ManifestError(f"{section} must be a list")

        for entry in entries:
            if not isinstance(entry, dict):
                raise ManifestError(f"Invalid entry in {section}")

            node_id = entry.get("id")
            name = entry.get("name")

            if not isinstance(node_id, str) or not node_id.strip():
                raise ManifestError("Missing or invalid identifier")

            if "/" in node_id:
                raise ManifestError(f"Invalid base identifier: {node_id}")

            if not isinstance(name, str) or not name.strip():
                raise ManifestError(f"Missing name for {node_id}")

            if node_id in definitions:
                raise ManifestError(f"Duplicate identifier: {node_id}")

            node = {
                **entry,
                "kind": kind,
                "requires_all": entry.get("requires_all", []),
                "requires_any": entry.get("requires_any", []),
            }

            validate_id_list(
                node["requires_all"], f"{node_id}.requires_all"
            )

            if not isinstance(node["requires_any"], list):
                raise ManifestError(f"Invalid OR groups: {node_id}")

            for group in node["requires_any"]:
                validate_id_list(group, f"{node_id}.requires_any")

                if not group:
                    raise ManifestError(f"Empty OR group: {node_id}")

            if kind == "work_package":
                if node.get("scope") not in ("B", "L", "E"):
                    raise ManifestError(f"Invalid scope: {node_id}")

                if node.get("milestone") not in milestones:
                    raise ManifestError(f"Invalid milestone: {node_id}")

            if "scoped" in node:
                if kind != "gate" or type(node["scoped"]) is not bool:
                    raise ManifestError(f"Invalid scoped field: {node_id}")

            definitions[node_id] = node

    graph = {
        node_id: node
        for node_id, node in definitions.items()
        if not node.get("scoped", False)
    }

    # Expand referenced scoped gates into independent instances.
    for node_id, node in list(graph.items()):
        for dependency in dependency_ids(node):

            if "/" not in dependency:
                continue

            gate_id, scope_id = dependency.split("/", 1)
            gate = definitions.get(gate_id)

            if not gate or not gate.get("scoped", False):
                raise ManifestError(
                    f"Invalid scoped gate: {dependency}"
                )

            if node["kind"] != "work_package" or scope_id != node_id:
                raise ManifestError(
                    f"Invalid gate scope: {dependency}"
                )

            graph[dependency] = {
                **gate,
                "id": dependency,
                "gate_id": gate_id,
                "scope_id": scope_id,
                "scoped": False,
            }

    validate_graph(graph)

    return milestones, graph


def validate_graph(graph):
    """Reject missing references and circular dependencies."""

    for node_id, node in graph.items():
        for dependency in dependency_ids(node):
            if dependency not in graph:
                raise ManifestError(
                    f"{node_id} references missing prerequisite "
                    f"{dependency}"
                )

    visited = set()
    visiting = set()

    def visit(node_id, path):
        if node_id in visiting:
            cycle = " -> ".join(path + [node_id])
            raise ManifestError(f"Circular dependency: {cycle}")

        if node_id in visited:
            return

        visiting.add(node_id)

        for dependency in dependency_ids(graph[node_id]):
            visit(dependency, path + [node_id])

        visiting.remove(node_id)
        visited.add(node_id)

    for node_id in graph:
        visit(node_id, [])


@dataclass(frozen=True)
class IssueState:
    """Normalized GitHub issue state."""

    status: str = "open"
    evidence_valid: bool = False
    in_progress: bool = False
    selected: bool = False
    deferred: bool = False
    selected_host: str | None = None
    approved_at: datetime | None = None
    closed_at: datetime | None = None


@dataclass(frozen=True)
class Evaluation:
    """Derived tracker state and explanatory reasons."""

    state: str
    reasons: tuple[str, ...] = ()


def is_optional(node):
    """Determine whether a work package is optional."""

    return (
        node["kind"] == "work_package"
        and node.get("scope") == "E"
    )


def active_nodes(graph, issue_states):
    """Identify selected work and its applicable prerequisites."""

    active = set()

    def activate(node_id):
        if node_id in active:
            return

        node = graph[node_id]
        issue = issue_states[node_id]

        if is_optional(node) and not issue.selected:
            return

        active.add(node_id)

        for dependency in dependency_ids(node):
            activate(dependency)

    for node_id, node in graph.items():
        if node["kind"] == "work_package":
            activate(node_id)

    return active


def has_acceptance_timestamps(issue):
    """Verify that acceptance timestamps are available."""

    return all(
        isinstance(value, datetime)
        and value.utcoffset() is not None
        for value in (issue.approved_at, issue.closed_at)
    )


def acceptance_time(issue):
    """Return when approval and closure were both satisfied."""

    return max(issue.approved_at, issue.closed_at)


def evidence_freshness_blockers(
    node, issue, issue_states, evaluate
):
    """Detect acceptance evidence older than prerequisites."""

    if not has_acceptance_timestamps(issue):
        return ["Missing or invalid acceptance timestamps"]

    blockers = []

    def fresh(dependency):
        return (
            evaluate(dependency).state == "Complete"
            and acceptance_time(issue_states[dependency])
            < issue.approved_at
        )

    # All mandatory prerequisites must predate approval.
    for dependency in node["requires_all"]:

        if evaluate(dependency).state == "Complete":

            if not fresh(dependency):
                blockers.append(
                    f"Stale evidence: {dependency} "
                    "accepted after or at approval time"
                )

    # Host selection depends on the selected alternative only.
    if node.get("completion") == "manual_selection_and_evidence":

        selected = issue.selected_host

        if selected in issue_states:

            if evaluate(selected).state == "Complete":

                if not fresh(selected):
                    blockers.append(
                        f"Stale evidence: selected host {selected} "
                        "requires revalidation"
                    )

    else:

        for group in node["requires_any"]:

            qualified = [
                dependency
                for dependency in group
                if evaluate(dependency).state == "Complete"
            ]

            if qualified and not any(
                fresh(dependency)
                for dependency in qualified
            ):
                blockers.append(
                    "Stale alternative evidence: "
                    + " OR ".join(group)
                )

    return blockers

def evaluate_graph(graph, issue_states):
    """Evaluate current readiness without contacting GitHub."""

    validate_graph(graph)

    missing = set(graph) - set(issue_states)

    if missing:
        raise ManifestError(
            "Missing issue states: " + ", ".join(sorted(missing))
        )

    for node_id in graph:
        issue = issue_states[node_id]

        if not isinstance(issue, IssueState):
            raise ManifestError(f"Invalid issue state: {node_id}")

        if issue.status not in (
            "open", "completed", "not_planned", "absent"
        ):
            raise ManifestError(f"Invalid issue status: {node_id}")

        if (
            issue.status == "absent"
            and graph[node_id]["kind"] != "alternative"
        ):
            raise ManifestError(f"Required issue absent: {node_id}")

        for field in (
            "evidence_valid", "in_progress", "selected", "deferred"
        ):
            if type(getattr(issue, field)) is not bool:
                raise ManifestError(f"Invalid {field}: {node_id}")

    active = active_nodes(graph, issue_states)
    results = {}

    def evaluate(node_id):
        if node_id in results:
            return results[node_id]

        node = graph[node_id]
        issue = issue_states[node_id]

        def result(state, reasons=()):
            evaluation = Evaluation(state, tuple(reasons))
            results[node_id] = evaluation
            return evaluation

        if node_id not in active:
            return result("Deferred", ["Scope not selected"])

        if node["kind"] == "alternative" and (
            issue.deferred
            or issue.status in ("not_planned", "absent")
        ):
            return result("Deferred", ["Alternative not pursued"])

        blockers = []

        # Every AND prerequisite must be complete.
        for dependency in node["requires_all"]:
            if evaluate(dependency).state != "Complete":
                blockers.append(
                    f"Prerequisite incomplete: {dependency}"
                )

        # At least one member of every OR group must be complete.
        for group in node["requires_any"]:
            if not any(
                evaluate(dependency).state == "Complete"
                for dependency in group
            ):
                blockers.append(
                    "No qualified alternative: " + " OR ".join(group)
                )

        # A closed issue must have valid acceptance evidence.
        if issue.status == "completed":
            if not issue.evidence_valid:
                blockers.append("Missing or invalid completion evidence")

            # Host qualification alone does not establish selection.
            if node.get("completion") == "manual_selection_and_evidence":
                groups = node["requires_any"]

                if len(groups) != 1:
                    raise ManifestError(
                        f"Invalid host selection definition: {node_id}"
                    )

                selected = issue.selected_host

                if selected not in groups[0]:
                    blockers.append("No valid host selection")

                elif evaluate(selected).state != "Complete":
                    blockers.append("Selected host is not qualified")

            if issue.evidence_valid:
                blockers.extend(
                    evidence_freshness_blockers(
                        node,
                        issue,
                        issue_states,
                        evaluate,
                    )
                )

            if blockers:
                return result("Needs review", blockers)

            return result("Complete")

        # Closed-not-planned is never successful completion.
        if issue.status == "not_planned":
            return result("Blocked", ["Issue closed as not planned"])

        # Previously active work with invalid prerequisites
        # requires review rather than silently continuing.
        if blockers:
            if issue.in_progress:
                return result("Needs review", blockers)

            return result("Blocked", blockers)

        if issue.in_progress:
            return result("In progress")

        return result("Ready")

    for node_id in graph:
        evaluate(node_id)

    return results


REPOSITORY = "corbinjdeblois/deblois-infra"


class GitHubError(RuntimeError):
    """Raised when GitHub integration fails."""



def github_api(endpoint, paginate=False, payload=None, method=None):
    """Execute an authenticated GitHub API request."""

    command = ["gh", "api", endpoint]

    if paginate:
        command.extend(["--paginate", "--slurp"])

    if method is not None:
        command.extend(["--method", method])
    elif payload is not None:
        command.extend(["--method", "POST"])

    if payload is not None:
        command.extend(["--input", "-"])

    try:
        result = subprocess.run(
            command,
            input=json.dumps(payload) if payload is not None else None,
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )

    except FileNotFoundError as error:
        raise GitHubError(
            "GitHub CLI is not installed or unavailable."
        ) from error

    except subprocess.CalledProcessError as error:
        raise GitHubError(
            f"GitHub API request failed: {error.stderr.strip()}"
        ) from error

    # Handle successful DELETE requests with no response body.
    if not result.stdout.strip():
        if method == "DELETE":
            return None

        raise GitHubError("Unexpected empty GitHub API response")

    try:
        data = json.loads(result.stdout)

    except json.JSONDecodeError as error:
        raise GitHubError(
            "GitHub returned invalid JSON."
        ) from error

    if paginate:
        if not isinstance(data, list) or any(
            not isinstance(page, list) for page in data
        ):
            raise GitHubError("Unexpected paginated response")

        return [
            item
            for page in data
            for item in page
        ]

    return data


def get_milestone_mapping(milestones):
    """Map engineering milestone IDs to GitHub numbers."""

    records = github_api(
        f"repos/{REPOSITORY}/milestones"
        "?state=all&per_page=100",
        paginate=True,
    )

    mapping = {}

    for milestone in records:
        match = re.match(r"^(M\d+)\b", milestone["title"])

        if not match:
            continue

        milestone_id = match.group(1)

        if milestone_id not in milestones:
            continue

        if milestone_id in mapping:
            raise GitHubError(
                f"Duplicate milestone: {milestone_id}"
            )

        mapping[milestone_id] = milestone["number"]

    missing = set(milestones) - set(mapping)

    if missing:
        raise GitHubError(
            "Missing milestones: " + ", ".join(sorted(missing))
        )

    return mapping


def get_repository_issues():
    """Retrieve open and closed issues, excluding pull requests."""

    records = github_api(
        f"repos/{REPOSITORY}/issues"
        "?state=all&per_page=100",
        paginate=True,
    )

    return [
        issue for issue in records
        if "pull_request" not in issue
    ]


def get_issue_mapping(graph, issues):
    """Map stable engineering identifiers to GitHub issues."""

    mapping = {}

    for issue in issues:
        body = issue.get("body") or ""

        matches = re.findall(
            r"(?m)^<!-- tracker-id: ([A-Z0-9/-]+) -->\s*$",
            body,
        )

        if not matches:
            prefix = issue["title"].split(maxsplit=1)[0]

            if prefix in graph:
                raise GitHubError(
                    f"Issue #{issue['number']} has a reserved "
                    "identifier but no tracker marker."
                )

            continue

        if len(matches) != 1:
            raise GitHubError(
                f"Invalid tracker marker in issue #{issue['number']}"
            )
        
        if issue.get("user", {}).get("login", "").lower() != \
                REPOSITORY.split("/")[0].lower():
            raise GitHubError(
                f"Untrusted tracker marker in issue #{issue['number']}"
        )

        node_id = matches[0]

        if node_id not in graph:
            raise GitHubError(
                f"Unknown tracker identifier: {node_id}"
            )

        if node_id in mapping:
            raise GitHubError(
                f"Duplicate tracker issue: {node_id}"
            )

        mapping[node_id] = issue["number"]

    return mapping


def preview_seeding(milestones, graph):
    """Preview issue creation without modifying GitHub."""

    milestone_mapping = get_milestone_mapping(milestones)
    issues = get_repository_issues()
    issue_mapping = get_issue_mapping(graph, issues)

    print("\nGitHub milestone mapping:")

    for milestone_id, number in sorted(milestone_mapping.items()):
        print(f"  {milestone_id} -> GitHub milestone #{number}")

    print(f"\nExisting repository issues: {len(issues)}")
    print(f"Existing tracker issues: {len(issue_mapping)}")

    missing = sorted(set(graph) - set(issue_mapping))

    print("\nIssues proposed for creation:")

    for node_id in missing:
        print(f"  {node_id} - {graph[node_id]['name']}")

    print(f"\nTotal missing tracker issues: {len(missing)}")
    print("Preview complete. No GitHub changes made.")



REPO_ROOT = Path(__file__).resolve().parents[2]

PLAN_PATH = (
    REPO_ROOT
    / "engineering"
    / "06-delivery-implementation-plan.md"
)

PLAN_URL = (
    f"https://github.com/{REPOSITORY}/blob/main/"
    "engineering/06-delivery-implementation-plan.md"
)


def load_plan_details():
    """Extract work-package and gate details from Document 06."""

    plan = PLAN_PATH.read_text(encoding="utf-8-sig")

    if "### 4.1 Work package execution details" not in plan:
        raise ManifestError("Missing work-package execution section")

    if "\n## 5. Hardware" not in plan:
        raise ManifestError("Missing gate definitions section")

    package_section = plan.split(
        "### 4.1 Work package execution details", 1
    )[1].split("\n## 5. Hardware", 1)[0]

    blocks = re.split(
        r"(?m)^#### (WP-\d{3}) — (.+)$",
        package_section,
    )

    packages = {}

    for index in range(1, len(blocks), 3):
        node_id = blocks[index]
        title = blocks[index + 1].strip()
        content = blocks[index + 2].strip()

        if node_id in packages:
            raise ManifestError(
                f"Duplicate work package in plan: {node_id}"
            )

        traceability = re.search(
            r"(?m)^\*\*Traceability:\*\* (.+)$",
            content,
        )

        evidence = re.search(
            r"(?m)^\*\*Completion evidence:\*\* (.+)$",
            content,
        )

        tasks = re.findall(
            r"(?m)^- \[ \] .+$",
            content,
        )

        if not traceability or not evidence or not tasks:
            raise ManifestError(
                f"Incomplete plan details for {node_id}"
            )

        packages[node_id] = {
            "title": title,
            "traceability": traceability.group(1).strip(),
            "tasks": "\n".join(tasks),
            "evidence": evidence.group(1).strip(),
        }

    gate_section = plan.split(
        "\n## 5. Hardware", 1
    )[1].split("\n### 5.1", 1)[0]

    gates = {}

    for line in gate_section.splitlines():
        if not re.match(r"^\| G-\d{2} \|", line):
            continue

        fields = [
            field.strip()
            for field in line.strip("|").split("|")
        ]

        if len(fields) != 3:
            raise ManifestError(f"Invalid gate row: {line}")

        gate_id, condition, evidence = fields

        if gate_id in gates:
            raise ManifestError(
                f"Duplicate gate in plan: {gate_id}"
            )

        gates[gate_id] = {
            "condition": condition,
            "evidence": evidence,
        }

    return packages, gates


def render_dependencies(node):
    """Render human-readable AND and OR prerequisites."""

    lines = []

    for dependency in node["requires_all"]:
        lines.append(f"- Required: `{dependency}`")

    for group in node["requires_any"]:
        alternatives = " OR ".join(
            f"`{item}`" for item in group
        )

        lines.append(f"- At least one: {alternatives}")

    return "\n".join(lines) or "No prerequisites."


def build_issue_body(node, packages, gates):
    """Build an issue from reviewed engineering definitions."""

    node_id = node["id"]

    body = [
        f"<!-- tracker-id: {node_id} -->",
        "",
        "## Objective",
        node["name"],
        "",
        "## Dependencies",
        render_dependencies(node),
        "",
    ]

    if node["kind"] == "work_package":
        details = packages[node_id]

        verification_id = node_id.replace("WP-", "VT-")

        body.extend([
            "## Traceability",
            f"- Work package: `{node_id}`",
            f"- Milestone: `{node['milestone']}`",
            f"- Scope: `{node['scope']}`",
            f"- Requirements and risks: {details['traceability']}",
            f"- Acceptance test: `{verification_id}`",
            "",
            "## Implementation tasks",
            details["tasks"],
            "",
            "## Expected completion evidence",
            details["evidence"],
            "",
            "## Risks and rollback",
            "Review applicable Document 05 controls and "
            "Document 06 rollback requirements before implementation.",
            "",
            "## Definition of done",
            "- [ ] Mandatory implementation tasks complete",
            "- [ ] Applicable prerequisites remain valid",
            "- [ ] Acceptance tests passed",
            "- [ ] Evidence recorded and linked",
            "- [ ] Documentation updated",
            "- [ ] Risk and publication review complete",
            "- [ ] Owner acceptance recorded",
        ])

    elif node["kind"] == "gate":
        gate_id = node.get("gate_id", node_id)
        details = gates[gate_id]

        body.extend([
            "## Qualification condition",
            details["condition"],
            "",
            "## Required evidence",
            details["evidence"],
        ])

        if node.get("scope_id"):
            body.extend([
                "",
                "## Applicability",
                f"This qualification applies to `{node['scope_id']}` only.",
            ])

        body.extend([
            "",
            "## Qualification checklist",
            "- [ ] Qualification completed",
            "- [ ] Applicable scope confirmed",
            "- [ ] Evidence reviewed",
            "- [ ] Owner approval recorded",
        ])

    elif node["kind"] == "alternative":
        body.extend([
            "## Qualification",
            "Evaluate this candidate against WP-002 and "
            "Document 06 Section 5.1.",
            "",
            "Qualification of this alternative does not "
            "automatically establish host selection.",
            "",
            "## Required evidence",
            "- [ ] Candidate inspected",
            "- [ ] Hardware compatibility verified",
            "- [ ] Capacity and limitations documented",
            "- [ ] Qualification decision recorded",
        ])

    body.extend([
        "",
        "## Engineering reference",
        f"[Implementation Plan]({PLAN_URL})",
        "",
        "## Implementation notes",
        "",
        "## Verification results",
        "",
        "## Completion references",
        "",
    ])

    return "\n".join(body)


def build_seed_payloads(graph, milestone_mapping):
    """Prepare and validate every issue before writing to GitHub."""

    packages, gates = load_plan_details()

    expected_packages = {
        node_id
        for node_id, node in graph.items()
        if node["kind"] == "work_package"
    }

    expected_gates = {
        node.get("gate_id", node_id)
        for node_id, node in graph.items()
        if node["kind"] == "gate"
    }

    if set(packages) != expected_packages:
        raise ManifestError(
            "Work-package catalogue differs from manifest"
        )

    if set(gates) != expected_gates:
        raise ManifestError(
            "Gate catalogue differs from manifest"
        )

    payloads = {}

    for node_id, node in graph.items():

        payload = {
            "title": f"{node_id} — {node['name']}",
            "body": build_issue_body(node, packages, gates),
        }

        if node["kind"] == "work_package":
            payload["milestone"] = milestone_mapping[
                node["milestone"]
            ]

        elif node_id == "G-00":
            payload["milestone"] = milestone_mapping["M0"]

        payloads[node_id] = payload

    return payloads


def seed_issues(milestones, graph, target):
    """Create missing tracker issues without overwriting existing ones."""

    owner = REPOSITORY.split("/")[0]
    authenticated_user = github_api("user")["login"]

    if authenticated_user.lower() != owner.lower():
        raise GitHubError(
            "Issue seeding requires the repository owner account"
        )

    milestone_mapping = get_milestone_mapping(milestones)

    issues = get_repository_issues()
    mapping = get_issue_mapping(graph, issues)

    payloads = build_seed_payloads(
        graph,
        milestone_mapping,
    )

    if target == "all":
        selected = sorted(graph)

    elif target in graph:
        selected = [target]

    else:
        raise GitHubError(f"Unknown seed target: {target}")

    created = 0
    skipped = 0

    for node_id in selected:

        if node_id in mapping:
            print(
                f"SKIP {node_id}: "
                f"existing issue #{mapping[node_id]}"
            )

            skipped += 1
            continue

        result = github_api(
            f"repos/{REPOSITORY}/issues",
            payload=payloads[node_id],
        )

        number = result["number"]
        mapping[node_id] = number

        print(f"CREATED {node_id}: issue #{number}")

        created += 1

        # Avoid sending write requests in rapid succession.
        if target == "all":
            time.sleep(1.1)

    print("\nSeeding complete.")
    print(f"Created: {created}")
    print(f"Skipped: {skipped}")



def sync_dependencies(graph, target, apply=False):
    """Compare and synchronize native GitHub AND dependencies."""

    owner = REPOSITORY.split("/")[0]

    if apply:
        authenticated_user = github_api("user")["login"]

        if authenticated_user.lower() != owner.lower():
            raise GitHubError(
                "Dependency synchronization requires owner access"
            )

    issues = get_repository_issues()
    mapping = get_issue_mapping(graph, issues)

    missing = set(graph) - set(mapping)

    if missing:
        raise GitHubError(
            "Missing tracker issues: " + ", ".join(sorted(missing))
        )

    records = {
        issue["number"]: issue
        for issue in issues
    }

    database_ids = {
        node_id: records[number]["id"]
        for node_id, number in mapping.items()
    }

    if target == "all":
        selected = sorted(graph)

    elif target in graph:
        selected = [target]

    else:
        raise GitHubError(f"Unknown target: {target}")

    pending = []
    existing_count = 0

    # Inspect existing relationships before making any changes.
    for node_id in selected:

        number = mapping[node_id]

        endpoint = (
            f"repos/{REPOSITORY}/issues/{number}"
            "/dependencies/blocked_by"
        )

        existing = github_api(
            endpoint + "?per_page=100",
            paginate=True,
        )

        existing_ids = {
            issue["id"]
            for issue in existing
        }

        expected_ids = {
            database_ids[dependency]
            for dependency in graph[node_id]["requires_all"]
        }

        unexpected = existing_ids - expected_ids

        if unexpected:
            raise GitHubError(
                f"Unexpected native dependencies on {node_id}. "
                "Review manually before continuing."
            )

        for dependency in graph[node_id]["requires_all"]:

            dependency_id = database_ids[dependency]

            if dependency_id in existing_ids:
                existing_count += 1
                continue

            pending.append((
                node_id,
                dependency,
                endpoint,
                dependency_id,
            ))

    print(f"\nExisting dependency links: {existing_count}")
    print(f"Missing dependency links: {len(pending)}")

    if not apply:
        for node_id, dependency, _, _ in pending:
            print(f"PROPOSED: {node_id} blocked by {dependency}")

        print("\nPreview complete. No changes made.")
        return

    created = 0

    for node_id, dependency, endpoint, dependency_id in pending:

        github_api(
            endpoint,
            payload={"issue_id": dependency_id},
        )

        print(f"LINKED: {node_id} blocked by {dependency}")

        created += 1

        time.sleep(1.1)

    print("\nDependency synchronization complete.")
    print(f"Created: {created}")
    print(f"Existing: {existing_count}")

def parse_github_time(value):
    """Parse a GitHub UTC timestamp."""

    try:
        return datetime.strptime(
            value,
            "%Y-%m-%dT%H:%M:%SZ",
        ).replace(tzinfo=timezone.utc)

    except (TypeError, ValueError) as error:
        raise GitHubError(
            "Missing or invalid GitHub timestamp"
        ) from error

def get_owner_approval(issue_number):
    """Retrieve the latest trusted owner approval."""

    owner = REPOSITORY.split("/")[0].lower()

    comments = github_api(
        f"repos/{REPOSITORY}/issues/{issue_number}/comments"
        "?per_page=100",
        paginate=True,
    )

    events = github_api(
        f"repos/{REPOSITORY}/issues/{issue_number}/events"
        "?per_page=100",
        paginate=True,
    )

    latest_reopen = max(
        (
            event["created_at"]
            for event in events
            if event["event"] == "reopened"
        ),
        default="",
    )

    trusted_comments = [
        comment
        for comment in comments
        if (comment.get("user") or {}).get(
            "login", ""
        ).lower() == owner
    ]

    trusted_comments.sort(
        key=lambda comment: (
            comment["created_at"],
            comment["id"],
        ),
        reverse=True,
    )

    for comment in trusted_comments:

        body = comment.get("body") or ""

        decisions = re.findall(
            r"(?m)^- Decision: (APPROVED|INVALIDATED)[ \t]*$",
            body,
        )

        if not decisions:
            continue

        if decisions != ["APPROVED"]:
            return False, None, None

        # Require a fresh approval following any reopening.
        if comment["created_at"] <= latest_reopen:
            return False, None, None

        evidence = re.findall(
            r"(?m)^- Evidence: ([^\r\n]+)$",
            body,
        )

        if len(evidence) != 1 or not evidence[0].strip():
            return False, None, None

        if evidence[0].strip().upper() in ("TBD", "NONE", "N/A"):
            return False, None, None

        hosts = re.findall(
            r"(?m)^- Selected host: ([A-Z0-9-]+)[ \t]*$",
            body,
        )

        if len(hosts) > 1:
            return False, None, None

        selected_host = hosts[0] if hosts else None

        # Approval records must not be silently edited.
        if comment.get("updated_at") != comment["created_at"]:
            return False, None, None

        return (
            True,
            selected_host,
            parse_github_time(comment["created_at"]),
        )

    return False, None, None


def load_live_issue_states(graph, include_mapping=False):
    """Normalize actual GitHub issues for the evaluator."""

    issues = get_repository_issues()
    mapping = get_issue_mapping(graph, issues)

    missing = set(graph) - set(mapping)

    if missing:
        raise GitHubError(
            "Missing tracker issues: "
            + ", ".join(sorted(missing))
        )

    records = {
        issue["number"]: issue
        for issue in issues
    }

    states = {}

    for node_id, number in mapping.items():

        issue = records[number]

        labels = {
            label["name"]
            for label in issue.get("labels", [])
        }

        evidence_valid = False
        selected_host = None
        evidence_valid = False
        selected_host = None
        approved_at = None
        closed_at = None

        if issue["state"] == "open":
            status = "open"

        elif issue["state"] == "closed":

            reason = issue.get("state_reason")

            if reason == "completed":
                status = "completed"

                evidence_valid, selected_host, approved_at = (
                    get_owner_approval(number)
                )

                closed_at = parse_github_time(
                    issue.get("closed_at")
                )

            elif reason == "not_planned":
                status = "not_planned"

            else:
                raise GitHubError(
                    f"Unsupported closure reason: {node_id}"
                )

        else:
            raise GitHubError(
                f"Unknown issue state: {node_id}"
            )

        states[node_id] = IssueState(
            status=status,
            evidence_valid=evidence_valid,
            in_progress="tracker:in-progress" in labels,
            selected="tracker:selected" in labels,
            deferred="tracker:deferred" in labels,
            selected_host=selected_host,
            approved_at=approved_at,
            closed_at=closed_at,
        )

    if include_mapping:
        return states, mapping

    return states


def show_live_status(graph):
    """Evaluate and display live implementation readiness."""

    states = load_live_issue_states(graph)

    results = evaluate_graph(graph, states)

    print("\nLIVE IMPLEMENTATION STATUS")
    print("=" * 60)

    for node_id, result in sorted(results.items()):

        print(
            f"{node_id}: {result.state}"
            f" - {graph[node_id]['name']}"
        )

        for reason in result.reasons:
            print(f"  {reason}")

    print("\nWORK-PACKAGE SUMMARY")
    print("=" * 60)

    for scope in ("B", "L", "E"):

        packages = [
            node_id
            for node_id, node in graph.items()
            if node["kind"] == "work_package"
            and node["scope"] == scope
            and (
                scope != "E"
                or states[node_id].selected
            )
        ]

        complete = sum(
            results[node_id].state == "Complete"
            for node_id in packages
        )

        print(
            f"Scope {scope}: "
            f"{complete}/{len(packages)} complete"
        )

    return results

STATE_STYLES = {
    "Complete": ("complete", "#dcfce7", "#16a34a", "#14532d"),
    "Ready": ("ready", "#fef9c3", "#ca8a04", "#713f12"),
    "In progress": ("active", "#dbeafe", "#2563eb", "#1e3a8a"),
    "Blocked": ("blocked", "#fee2e2", "#dc2626", "#7f1d1d"),
    "Deferred": ("deferred", "#f1f5f9", "#94a3b8", "#334155"),
    "Needs review": ("review", "#ffedd5", "#ea580c", "#7c2d12"),
}


def markdown_cell(value):
    """Escape text for generated Markdown table cells."""

    value = " ".join(str(value).split())
    value = escape(value, quote=False)

    for character in ("\\", "|", "`", "*", "_", "[", "]", "~"):
        value = value.replace(character, "\\" + character)

    return value


def mermaid_id(node_id):
    """Convert an engineering identifier to a safe Mermaid ID."""

    return "n_" + node_id.replace("-", "_").replace("/", "__")


def issue_link(node_id, mapping):
    """Generate a link to the associated GitHub issue."""

    number = mapping[node_id]

    if type(number) is not int or number < 1:
        raise GitHubError("Invalid GitHub issue number")

    return (
        f"[{node_id}]"
        f"(https://github.com/{REPOSITORY}/issues/{number})"
    )


def scope_packages(graph, states, scope):
    """Return the work packages applicable to a progress scope."""

    return sorted(
        node_id
        for node_id, node in graph.items()
        if node["kind"] == "work_package"
        and node["scope"] == scope
        and (
            scope != "E"
            or states[node_id].selected
        )
    )


def render_mermaid(graph, results):
    """Generate the baseline implementation dependency graph."""

    included = set()

    def include(node_id):
        if node_id in included:
            return

        included.add(node_id)

        for dependency in dependency_ids(graph[node_id]):
            include(dependency)

    # Keep the homepage graph focused on the initial baseline.
    for node_id, node in graph.items():
        if (
            node["kind"] == "work_package"
            and node["scope"] == "B"
        ):
            include(node_id)

    lines = [
        "```mermaid",
        "flowchart TD",
    ]

    for node_id in sorted(included):

        if not re.fullmatch(r"[A-Z0-9/-]+", node_id):
            raise ManifestError(
                f"Invalid dashboard identifier: {node_id}"
            )

        state = results[node_id].state
        style = STATE_STYLES[state][0]

        lines.append(
            f'    {mermaid_id(node_id)}'
            f'["{node_id}<br/>{state}"]:::{style}'
        )

    # Mandatory prerequisites.
    for node_id in sorted(included):
        for dependency in graph[node_id]["requires_all"]:
            lines.append(
                f"    {mermaid_id(dependency)}"
                f" --> {mermaid_id(node_id)}"
            )

    # Represent each alternative group explicitly.
    for node_id in sorted(included):
        for index, group in enumerate(
            graph[node_id]["requires_any"]
        ):
            group_id = f"{mermaid_id(node_id)}_or_{index}"

            lines.append(f'    {group_id}{{"OR"}}')

            for dependency in group:
                lines.append(
                    f"    {mermaid_id(dependency)}"
                    f" -.-> {group_id}"
                )

            lines.append(
                f"    {group_id} --> {mermaid_id(node_id)}"
            )

    for style, fill, stroke, color in STATE_STYLES.values():
        lines.append(
            f"    classDef {style} "
            f"fill:{fill},stroke:{stroke},color:{color}"
        )

    lines.append("```")

    return "\n".join(lines)


def render_dashboard(graph, states, results, mapping):
    """Generate deterministic Markdown dashboard content."""

    for node_id in graph:
        if not re.fullmatch(r"[A-Z0-9/-]+", node_id):
            raise ManifestError(
                f"Invalid dashboard identifier: {node_id}"
            )

    lines = [
        "## Implementation progress",
        "",
        "Generated from GitHub issue states and the "
        "reviewed dependency manifest.",
        "",
        "### Progress summary",
        "",
        "| Scope | Complete | Total | Progress |",
        "| --- | ---: | ---: | ---: |",
    ]

    scopes = {
        "B": "Initial baseline",
        "L": "Required later maturity",
        "E": "Selected enhancements",
    }

    for scope, name in scopes.items():

        packages = scope_packages(graph, states, scope)

        complete = sum(
            results[node_id].state == "Complete"
            for node_id in packages
        )

        total = len(packages)

        percentage = (
            f"{complete / total:.0%}"
            if total else "N/A"
        )

        lines.append(
            f"| {name} | {complete} | "
            f"{total} | {percentage} |"
        )

    lines.extend([
        "",
        "### Baseline dependency graph",
        "",
        "Solid arrows represent mandatory prerequisites. "
        "Dotted arrows entering OR groups represent "
        "alternative prerequisites.",
        "",
        render_mermaid(graph, results),
        "",
        "### Ready to implement",
        "",
    ])

    ready = [
        node_id
        for node_id in sorted(graph)
        if graph[node_id]["kind"] == "work_package"
        and results[node_id].state == "Ready"
    ]

    if ready:
        for node_id in ready:
            lines.append(
                f"- {issue_link(node_id, mapping)} — "
                f"{markdown_cell(graph[node_id]['name'])}"
            )
    else:
        lines.append("No work packages currently ready.")

    lines.extend([
        "",
        "### Work-package status",
        "",
    ])

    for scope, name in scopes.items():

        lines.extend([
            f"#### {name}",
            "",
            "| Work package | Name | State | Reason |",
            "| --- | --- | --- | --- |",
        ])

        packages = sorted(
            node_id
            for node_id, node in graph.items()
            if node["kind"] == "work_package"
            and node["scope"] == scope
        )

        for node_id in packages:

            result = results[node_id]

            reasons = markdown_cell(
                "; ".join(result.reasons)
            ) or "—"

            lines.append(
                f"| {issue_link(node_id, mapping)} "
                f"| {markdown_cell(graph[node_id]['name'])} "
                f"| {result.state} "
                f"| {reasons} |"
            )

        lines.append("")

    lines.extend([
        "Unselected enhancements do not contribute "
        "to the progress denominator.",
        "",
        "[Implementation plan](engineering/"
        "06-delivery-implementation-plan.md)",
        "",
        "[Verification and acceptance plan](engineering/"
        "07-plan-verification-acceptance.md)",
    ])

    return "\n".join(lines) + "\n"


def dashboard_preview(graph):
    """Generate a dashboard preview without modifying files."""

    states, mapping = load_live_issue_states(
        graph,
        include_mapping=True,
    )

    results = evaluate_graph(graph, states)

    print(render_dashboard(
        graph,
        states,
        results,
        mapping,
    ))


README_PATH = REPO_ROOT / "README.md"

BEGIN_MARKER = b"<!-- BEGIN IMPLEMENTATION TRACKER -->"
END_MARKER = b"<!-- END IMPLEMENTATION TRACKER -->"


class PublicationError(RuntimeError):
    """Raised when safe dashboard publication is not possible."""


def locate_tracker_section(content):
    """Locate exactly one valid pair of standalone markers."""

    begin = []
    end = []
    offset = 0

    for line in content.splitlines(keepends=True):

        stripped = line.rstrip(b"\r\n")

        if stripped == BEGIN_MARKER:
            begin.append(offset + len(line))

        elif stripped == END_MARKER:
            end.append(offset)

        elif re.search(
            rb"(BEGIN|END)\s+IMPLEMENTATION\s+TRACKER",
            line,
            re.IGNORECASE,
        ):
            raise PublicationError(
                "Malformed implementation tracker marker"
            )

        offset += len(line)

    if len(begin) != 1 or len(end) != 1:
        raise PublicationError(
            "README must contain exactly one begin and one end marker"
        )

    if begin[0] > end[0]:
        raise PublicationError(
            "Implementation tracker markers are reversed"
        )

    return begin[0], end[0]


def replace_tracker_section(content, dashboard):
    """Replace only the generated dashboard body."""

    start, end = locate_tracker_section(content)

    existing = content[start:end]

    # Match the line endings used by the opening marker.
    newline = (
        b"\r\n"
        if content[:start].endswith(b"\r\n")
        else b"\n"
    )

    dashboard = dashboard.rstrip("\r\n")
    dashboard = dashboard.replace("\r\n", "\n")

    dashboard_bytes = dashboard.encode("utf-8")
    dashboard_bytes = dashboard_bytes.replace(b"\n", newline)

    if (
        BEGIN_MARKER in dashboard_bytes
        or END_MARKER in dashboard_bytes
    ):
        raise PublicationError(
            "Generated dashboard contains reserved markers"
        )

    # Preserve the existing publication timestamp when
    # the generated dashboard has not changed.
    previous_timestamp = re.match(
        rb"Last successful dashboard publication \(UTC\): "
        rb"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z"
        rb"\r?\n\r?\n",
        existing,
    )

    if previous_timestamp:

        previous_dashboard = existing[
            previous_timestamp.end():
        ]

        if previous_dashboard == dashboard_bytes + newline:
            return content

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ"
    )

    publication = (
        f"Last successful dashboard publication (UTC): "
        f"{timestamp}"
    ).encode("utf-8")

    replacement = (
        publication
        + newline
        + newline
        + dashboard_bytes
        + newline
    )

    updated = (
        content[:start]
        + replacement
        + content[end:]
    )

    # Validate the resulting marker structure before writing.
    locate_tracker_section(updated)

    return updated


def write_readme_safely(path, original, updated):
    """Replace the local README using a temporary file."""

    if original == updated:
        return False

    temporary_path = None

    try:
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=path.parent,
            delete=False,
        ) as temporary:

            temporary_path = Path(temporary.name)

            temporary.write(updated)
            temporary.flush()

            os.fsync(temporary.fileno())

        os.chmod(
            temporary_path,
            stat.S_IMODE(path.stat().st_mode),
        )

        # Detect changes made since the initial read.
        if path.read_bytes() != original:
            raise PublicationError(
                "README changed during generation; "
                "publication aborted"
            )

        os.replace(temporary_path, path)

        return True

    finally:

        if temporary_path and temporary_path.exists():
            temporary_path.unlink()


def update_readme(graph):
    """Generate and safely update the local README."""

    original = README_PATH.read_bytes()

    # Reject invalid markers before contacting GitHub.
    locate_tracker_section(original)

    states, mapping = load_live_issue_states(
        graph,
        include_mapping=True,
    )

    results = evaluate_graph(graph, states)

    dashboard = render_dashboard(
        graph,
        states,
        results,
        mapping,
    )

    updated = replace_tracker_section(
        original,
        dashboard,
    )

    changed = write_readme_safely(
        README_PATH,
        original,
        updated,
    )

    if changed:
        print("README tracker section updated.")
        print("Changes are local and not yet published to GitHub.")

    else:
        print("Dashboard unchanged. No README update required.")


STATUS_LABELS = {
    "Complete": ("status:complete", "16a34a"),
    "Ready": ("status:ready", "ca8a04"),
    "In progress": ("status:in-progress", "2563eb"),
    "Blocked": ("status:blocked", "dc2626"),
    "Deferred": ("status:deferred", "94a3b8"),
    "Needs review": ("status:needs-review", "ea580c"),
}


def ensure_status_labels():
    """Create missing tracker status labels."""

    existing = github_api(
        f"repos/{REPOSITORY}/labels?per_page=100",
        paginate=True,
    )

    names = {
        label["name"]
        for label in existing
    }

    for state, (name, color) in STATUS_LABELS.items():

        if name in names:
            continue

        github_api(
            f"repos/{REPOSITORY}/labels",
            payload={
                "name": name,
                "color": color,
                "description": f"Derived tracker state: {state}",
            },
        )

        print(f"CREATED LABEL: {name}")
        time.sleep(1.1)


def sync_status_labels(graph, apply=False):
    """Synchronize derived status labels with evaluated readiness."""

    states, mapping = load_live_issue_states(
        graph,
        include_mapping=True,
    )

    results = evaluate_graph(graph, states)

    issues = get_repository_issues()

    if get_issue_mapping(graph, issues) != mapping:
        raise GitHubError(
            "Issue mapping changed during evaluation"
        )

    records = {
        issue["number"]: issue
        for issue in issues
    }

    managed_labels = {
        name
        for name, _ in STATUS_LABELS.values()
    }

    pending = []

    for node_id in sorted(graph):

        number = mapping[node_id]
        desired = STATUS_LABELS[results[node_id].state][0]

        current = {
            label["name"]
            for label in records[number].get("labels", [])
        }

        current_managed = current & managed_labels

        if current_managed == {desired}:
            continue

        remove = sorted(current_managed - {desired})
        add = desired not in current_managed

        pending.append((node_id, number, desired, remove, add))

    print(f"\nIssues requiring label updates: {len(pending)}")

    if not apply:

        for node_id, number, desired, remove, add in pending:
            print(f"PROPOSED: {node_id} #{number} -> {desired}")

        print("Preview complete. No changes made.")
        return

    ensure_status_labels()

    for node_id, number, desired, remove, add in pending:

        endpoint = (
            f"repos/{REPOSITORY}/issues/{number}/labels"
        )

        for label in remove:

            github_api(
                f"{endpoint}/{quote(label, safe='')}",
                method="DELETE",
            )

            time.sleep(1.1)

        if add:

            github_api(
                endpoint,
                payload={"labels": [desired]},
            )

            time.sleep(1.1)

        print(f"UPDATED: {node_id} #{number} -> {desired}")

    print("\nStatus label synchronization complete.")
    print(f"Issues updated: {len(pending)}")


def main():
    """Implementation tracker command-line entry point."""

    parser = argparse.ArgumentParser(
        description="Deblois Tech implementation tracker"
    )

    parser.add_argument(
        "--github-preview",
        action="store_true",
        help="Preview GitHub issue seeding without making changes",
    )

    parser.add_argument(
        "--seed",
        metavar="ID",
        help="Create one tracker issue or use 'all'",
    )
    
    parser.add_argument(
        "--dependency-preview",
        metavar="ID",
        help="Preview native dependencies for one issue or all",
    )

    parser.add_argument(
        "--link-dependencies",
        metavar="ID",
        help="Create native dependencies for one issue or all",
    )

    parser.add_argument(
        "--live-status",
        action="store_true",
        help="Evaluate current GitHub implementation status",
    )

    parser.add_argument(
        "--dashboard-preview",
        action="store_true",
        help="Generate a read-only dashboard preview",
    )

    parser.add_argument(
        "--update-readme",
        action="store_true",
        help="Safely update the root README tracker section",
    )

    parser.add_argument(
        "--label-preview",
        action="store_true",
        help="Preview derived issue status labels",
    )

    parser.add_argument(
        "--sync-labels",
        action="store_true",
        help="Synchronize derived GitHub issue labels",
    )
    args = parser.parse_args()

    milestones, graph = load_manifest()

    work_packages = sum(
        node["kind"] == "work_package"
        for node in graph.values()
    )

    gates = sum(
        node["kind"] == "gate"
        for node in graph.values()
    )

    alternatives = sum(
        node["kind"] == "alternative"
        for node in graph.values()
    )

    print("Dependency manifest loaded successfully.")
    print(f"Milestones: {len(milestones)}")
    print(f"Work packages: {work_packages}")
    print(f"Gate instances: {gates}")
    print(f"Alternatives: {alternatives}")
    print(f"Total graph nodes: {len(graph)}")

    if args.github_preview:
        preview_seeding(milestones, graph)

    if args.seed:
        print(f"\nStarting issue seeder: {args.seed}")
        seed_issues(milestones, graph, args.seed)

    if args.dependency_preview:
        sync_dependencies(
            graph,
            args.dependency_preview,
        )

    if args.link_dependencies:
        sync_dependencies(
            graph,
            args.link_dependencies,
            apply=True,
        )
    
    if args.live_status:
        show_live_status(graph)
    
    if args.dashboard_preview:
        dashboard_preview(graph)

    if args.update_readme:
        update_readme(graph)

    if args.label_preview:
        sync_status_labels(graph)

    if args.sync_labels:
        sync_status_labels(graph, apply=True)


if __name__ == "__main__":
    main()
