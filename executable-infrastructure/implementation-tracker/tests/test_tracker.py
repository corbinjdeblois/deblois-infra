
"""Unit tests for the Deblois Tech implementation tracker."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from dataclasses import replace
from datetime import datetime, timezone, timedelta
from itertools import count
from unittest.mock import patch
import update_implementation as tracker
import yaml
import subprocess
import tempfile
from pathlib import Path

from update_implementation import (
    IssueState,
    ManifestError,
    load_manifest,
    validate_graph,
    evaluate_graph,
)


def node(node_id, requires_all=None, requires_any=None,
         kind="work_package", scope="B", **kwargs):
    """Create a synthetic graph node for testing."""

    return {
        "id": node_id,
        "name": node_id,
        "kind": kind,
        "scope": scope,
        "requires_all": requires_all or [],
        "requires_any": requires_any or [],
        **kwargs,
    }


def open_states(graph):
    return {
        node_id: IssueState()
        for node_id in graph
    }


TEST_CLOCK = count(1)


def completed():
    timestamp = (
        datetime(2026, 1, 1, tzinfo=timezone.utc)
        + timedelta(seconds=next(TEST_CLOCK))
    )

    return IssueState(
        status="completed",
        evidence_valid=True,
        approved_at=timestamp,
        closed_at=timestamp,
    )

class TestManifest(unittest.TestCase):

    def test_real_manifest(self):
        milestones, graph = load_manifest()

        self.assertEqual(len(milestones), 8)

        packages = [
            n for n in graph.values()
            if n["kind"] == "work_package"
        ]

        self.assertEqual(len(packages), 37)

        self.assertIn("G-00", graph)
        self.assertIn("G-09/WP-013", graph)
        self.assertIn("G-09/WP-015", graph)
        self.assertNotIn("G-09", graph)

    def test_missing_dependency(self):
        graph = {
            "A": node("A", requires_all=["MISSING"]),
        }

        with self.assertRaises(ManifestError):
            validate_graph(graph)

    def test_circular_dependency(self):
        graph = {
            "A": node("A", requires_all=["B"]),
            "B": node("B", requires_all=["A"]),
        }

        with self.assertRaises(ManifestError):
            validate_graph(graph)

    def test_circular_or_dependency(self):
        graph = {
            "A": node("A", requires_any=[["B", "C"]]),
            "B": node("B", requires_all=["A"]),
            "C": node("C"),
        }

        with self.assertRaises(ManifestError):
            validate_graph(graph)

    def test_duplicate_yaml_key(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "dependencies.yml"

            path.write_text(
                "schema_version: 1\nschema_version: 1\n",
                encoding="utf-8",
            )

            with self.assertRaises(ManifestError):
                load_manifest(path)

    def test_duplicate_identifier(self):
        manifest = {
            "schema_version": 1,
            "milestones": {"M0": "Test"},
            "gates": [
                {"id": "G-00", "name": "Gate"},
                {"id": "G-00", "name": "Duplicate"},
            ],
            "alternatives": [],
            "work_packages": [],
        }

        with TemporaryDirectory() as directory:
            path = Path(directory) / "dependencies.yml"

            path.write_text(
                yaml.safe_dump(manifest),
                encoding="utf-8",
            )

            with self.assertRaises(ManifestError):
                load_manifest(path)


class TestReadiness(unittest.TestCase):

    def test_and_dependencies(self):
        graph = {
            "A": node("A"),
            "B": node("B"),
            "C": node("C", requires_all=["A", "B"]),
            "D": node("D"),
        }

        states = open_states(graph)

        self.assertEqual(
            evaluate_graph(graph, states)["C"].state,
            "Blocked",
        )

        states["A"] = completed()

        self.assertEqual(
            evaluate_graph(graph, states)["C"].state,
            "Blocked",
        )

        states["B"] = completed()

        results = evaluate_graph(graph, states)

        self.assertEqual(results["C"].state, "Ready")
        self.assertEqual(results["D"].state, "Ready")

    
    def test_selected_host_evidence_freshness(self):
        """VT-001-04: Only the selected host affects acceptance."""

        graph = {
            "PC": node("PC", kind="alternative"),

            "SERVER": node("SERVER", kind="alternative"),

            "G-01": node(
                "G-01",
                kind="gate",
                requires_any=[["PC", "SERVER"]],
                completion="manual_selection_and_evidence",
            ),

            "WP-003": node(
                "WP-003",
                requires_all=["G-01"],
            ),
        }

        states = open_states(graph)

        states["PC"] = completed()

        states["G-01"] = replace(
            completed(),
            selected_host="PC",
        )

        initial = evaluate_graph(graph, states)

        self.assertEqual(initial["G-01"].state, "Complete")
        self.assertEqual(initial["WP-003"].state, "Ready")

        # Qualifying an unused host must not invalidate G-01.
        states["SERVER"] = completed()

        unused_host = evaluate_graph(graph, states)

        self.assertEqual(
            unused_host["G-01"].state,
            "Complete",
        )

        # Reaccepting the selected host invalidates G-01.
        states["PC"] = completed()

        changed_host = evaluate_graph(graph, states)

        self.assertEqual(
            changed_host["G-01"].state,
            "Needs review",
        )

        self.assertEqual(
            changed_host["WP-003"].state,
            "Blocked",
        )

        # Fresh host selection approval restores readiness.
        states["G-01"] = replace(
            completed(),
            selected_host="PC",
        )

        restored = evaluate_graph(graph, states)

        self.assertEqual(restored["G-01"].state, "Complete")
        self.assertEqual(restored["WP-003"].state, "Ready")

    def test_or_and_host_selection(self):
        graph = {
            "PC": node("PC", kind="alternative"),
            "SERVER": node("SERVER", kind="alternative"),
            "G-01": node(
                "G-01",
                kind="gate",
                requires_any=[["PC", "SERVER"]],
                completion="manual_selection_and_evidence",
            ),
            "WP-003": node(
                "WP-003",
                requires_all=["G-01"],
            ),
        }

        states = open_states(graph)

        states["PC"] = completed()
        states["SERVER"] = IssueState(deferred=True)

        results = evaluate_graph(graph, states)

        self.assertEqual(results["G-01"].state, "Ready")
        self.assertEqual(results["WP-003"].state, "Blocked")

        states["G-01"] = completed()

        self.assertEqual(
            evaluate_graph(graph, states)["G-01"].state,
            "Needs review",
        )

        states["G-01"] = replace(
            completed(),
            selected_host="SERVER",
        )

        self.assertEqual(
            evaluate_graph(graph, states)["G-01"].state,
            "Needs review",
        )

        states["G-01"] = replace(
            completed(),
            selected_host="PC",
        )

        results = evaluate_graph(graph, states)

        self.assertEqual(results["G-01"].state, "Complete")
        self.assertEqual(results["WP-003"].state, "Ready")
        self.assertEqual(results["SERVER"].state, "Deferred")

    def test_scoped_gates(self):
        graph = {
            "G-09/AD": node("G-09/AD", kind="gate"),
            "G-09/MEDIA": node("G-09/MEDIA", kind="gate"),
            "AD": node("AD", requires_all=["G-09/AD"]),
            "MEDIA": node(
                "MEDIA",
                requires_all=["G-09/MEDIA"],
            ),
        }

        states = open_states(graph)
        states["G-09/AD"] = completed()

        results = evaluate_graph(graph, states)

        self.assertEqual(results["AD"].state, "Ready")
        self.assertEqual(results["MEDIA"].state, "Blocked")

    def test_reopened_prerequisite(self):
        graph = {
            "A": node("A"),
            "B": node("B", requires_all=["A"]),
            "C": node("C", requires_all=["B"]),
        }

        states = {
            "A": completed(),
            "B": completed(),
            "C": IssueState(),
        }

        self.assertEqual(
            evaluate_graph(graph, states)["C"].state,
            "Ready",
        )

        states["A"] = IssueState()

        results = evaluate_graph(graph, states)

        self.assertEqual(results["B"].state, "Needs review")
        self.assertEqual(results["C"].state, "Blocked")

    def test_closed_without_evidence(self):
        graph = {
            "A": node("A"),
            "B": node("B", requires_all=["A"]),
        }

        states = open_states(graph)
        states["A"] = IssueState(status="completed")

        results = evaluate_graph(graph, states)

        self.assertEqual(results["A"].state, "Needs review")
        self.assertEqual(results["B"].state, "Blocked")

    def test_closed_not_planned(self):
        graph = {
            "A": node("A"),
            "B": node("B", requires_all=["A"]),
        }

        states = open_states(graph)
        states["A"] = IssueState(status="not_planned")

        results = evaluate_graph(graph, states)

        self.assertNotEqual(results["A"].state, "Complete")
        self.assertEqual(results["B"].state, "Blocked")

    def test_optional_scope(self):
        graph = {
            "A": node("A", scope="E"),
        }

        states = open_states(graph)

        self.assertEqual(
            evaluate_graph(graph, states)["A"].state,
            "Deferred",
        )

        states["A"] = IssueState(selected=True)

        self.assertEqual(
            evaluate_graph(graph, states)["A"].state,
            "Ready",
        )

    def test_active_work_invalidated(self):
        graph = {
            "A": node("A"),
            "B": node("B", requires_all=["A"]),
        }

        states = {
            "A": IssueState(),
            "B": IssueState(in_progress=True),
        }

        self.assertEqual(
            evaluate_graph(graph, states)["B"].state,
            "Needs review",
        )

    def test_missing_issue_state(self):
        graph = {
            "A": node("A"),
        }

        with self.assertRaises(ManifestError):
            evaluate_graph(graph, {})
    

    def test_and_dependency_branch_isolation(self):
        """VT-001-01: AND prerequisites and unrelated branches."""

        graph = {
            "A": node("A"),
            "B": node("B"),
            "C": node("C", requires_all=["A", "B"]),
            "D": node("D"),
            "E": node("E", requires_all=["D"]),
        }

        for first, second in [("A", "B"), ("B", "A")]:

            with self.subTest(first=first):

                states = open_states(graph)

                initial = evaluate_graph(graph, states)

                self.assertEqual(initial["C"].state, "Blocked")

                states[first] = completed()

                partial = evaluate_graph(graph, states)

                self.assertEqual(partial["C"].state, "Blocked")

                states[second] = completed()

                final = evaluate_graph(graph, states)

                self.assertEqual(final["C"].state, "Ready")

                for unrelated in ("D", "E"):
                    self.assertEqual(
                        initial[unrelated],
                        partial[unrelated],
                    )
                    self.assertEqual(
                        initial[unrelated],
                        final[unrelated],
                    )

    def test_hardware_and_capacity_isolation(self):
        """VT-001-03: Independent hardware and scoped gates."""

        graph = {
            "G-02": node("G-02", kind="gate"),
            "G-09/AD": node("G-09/AD", kind="gate"),
            "G-09/MEDIA": node("G-09/MEDIA", kind="gate"),

            "HOST": node(
                "HOST",
                requires_all=["G-02"],
            ),

            "AD": node(
                "AD",
                requires_all=["G-09/AD"],
            ),

            "MEDIA": node(
                "MEDIA",
                requires_all=["G-09/MEDIA"],
            ),

            "UNRELATED": node("UNRELATED"),
        }

        states = open_states(graph)

        initial = evaluate_graph(graph, states)

        for package in ("HOST", "AD", "MEDIA"):
            self.assertEqual(initial[package].state, "Blocked")

        # Qualify capacity for AD only.
        states["G-09/AD"] = completed()

        results = evaluate_graph(graph, states)

        self.assertEqual(results["AD"].state, "Ready")
        self.assertEqual(results["MEDIA"].state, "Blocked")
        self.assertEqual(results["HOST"].state, "Blocked")

        self.assertIn(
            "Prerequisite incomplete: G-02",
            results["HOST"].reasons,
        )

        self.assertIn(
            "Prerequisite incomplete: G-09/MEDIA",
            results["MEDIA"].reasons,
        )

        # Qualify hardware independently.
        states["G-02"] = completed()

        results = evaluate_graph(graph, states)

        self.assertEqual(results["HOST"].state, "Ready")
        self.assertEqual(results["AD"].state, "Ready")
        self.assertEqual(results["MEDIA"].state, "Blocked")

        self.assertEqual(
            initial["UNRELATED"],
            results["UNRELATED"],
        )


    def test_persistent_dependency_invalidation(self):
        """VT-001-04: Reacceptance must not restore stale evidence."""

        graph = {
            "A": node("A"),
            "B": node("B", requires_all=["A"]),
            "C": node("C", requires_all=["B"]),
            "D": node("D"),
            
        }

        states = {
            "A": completed(),
            "B": completed(),
            "C": IssueState(),
            "D": completed(),
        }

        # Initial accepted configuration.
        initial = evaluate_graph(graph, states)

        self.assertEqual(initial["B"].state, "Complete")
        self.assertEqual(initial["C"].state, "Ready")

        # Reopen the prerequisite.
        states["A"] = IssueState()

        reopened = evaluate_graph(graph, states)

        self.assertEqual(reopened["B"].state, "Needs review")
        self.assertEqual(reopened["C"].state, "Blocked")

        # Reaccept A without revalidating B.
        states["A"] = completed()

        restored = evaluate_graph(graph, states)

        self.assertEqual(restored["B"].state, "Needs review")
        self.assertEqual(restored["C"].state, "Blocked")

        # Unrelated work must remain unaffected.
        self.assertEqual(restored["D"], initial["D"])
    
            # Explicitly revalidate B with fresh evidence.
        states["B"] = completed()

        revalidated = evaluate_graph(graph, states)

        self.assertEqual(
            revalidated["B"].state,
            "Complete",
        )

        self.assertEqual(
            revalidated["C"].state,
            "Ready",
        )
    

class TestApprovalEvidence(unittest.TestCase):

    def approval_comment(self, **overrides):

        comment = {
            "id": 100,
            "user": {
                "login": tracker.REPOSITORY.split("/")[0]
            },
            "body": (
                "- Decision: APPROVED\n"
                "- Evidence: verification/test.md"
            ),
            "created_at": "2026-12-05T12:00:00Z",
            "updated_at": "2026-12-05T12:00:00Z",
        }

        comment.update(overrides)

        return comment

    def evaluate_approval(self, comments, events=None):

        with patch.object(
            tracker,
            "github_api",
            side_effect=[comments, events or []],
        ):
            return tracker.get_owner_approval(1)

    def test_valid_owner_approval(self):
        """Accept explicit, unedited owner approval."""

        valid, host, timestamp = self.evaluate_approval(
            [self.approval_comment()]
        )

        self.assertTrue(valid)
        self.assertIsNone(host)
        self.assertIsNotNone(timestamp)

    def test_untrusted_approval(self):
        """Reject approvals from unrelated GitHub users."""

        comment = self.approval_comment(
            user={"login": "untrusted-user"}
        )

        valid, _, _ = self.evaluate_approval([comment])

        self.assertFalse(valid)

    def test_invalid_approval_evidence(self):
        """Reject missing, placeholder or edited evidence."""

        fixtures = [
            self.approval_comment(
                body="- Decision: APPROVED"
            ),
            self.approval_comment(
                body=(
                    "- Decision: APPROVED\n"
                    "- Evidence: TBD"
                )
            ),
            self.approval_comment(
                updated_at="2026-12-05T13:00:00Z"
            ),
        ]

        for comment in fixtures:

            with self.subTest(comment=comment):

                valid, _, _ = self.evaluate_approval(
                    [comment]
                )

                self.assertFalse(valid)

    def test_reopened_issue_requires_fresh_approval(self):
        """Reject approval issued before reopening."""

        events = [
            {
                "event": "reopened",
                "created_at": "2026-12-05T13:00:00Z",
            }
        ]

        old = self.approval_comment()

        valid, _, _ = self.evaluate_approval(
            [old],
            events,
        )

        self.assertFalse(valid)

        fresh = self.approval_comment(
            id=101,
            created_at="2026-12-05T14:00:00Z",
            updated_at="2026-12-05T14:00:00Z",
        )

        valid, _, _ = self.evaluate_approval(
            [old, fresh],
            events,
        )

        self.assertTrue(valid)

    def test_explicit_evidence_invalidation(self):
        """A newer invalidation supersedes approval."""

        approved = self.approval_comment()

        invalidated = self.approval_comment(
            id=101,
            body="- Decision: INVALIDATED",
            created_at="2026-12-05T13:00:00Z",
            updated_at="2026-12-05T13:00:00Z",
        )

        valid, _, _ = self.evaluate_approval(
            [approved, invalidated]
        )

        self.assertFalse(valid)
    

class TestFailureHandling(unittest.TestCase):

    def test_github_api_failure(self):
        """VT-001-06: API failures must be visible."""

        error = subprocess.CalledProcessError(
            returncode=1,
            cmd=["gh", "api"],
            stderr="HTTP 503: Service unavailable",
        )

        with patch.object(
            tracker.subprocess,
            "run",
            side_effect=error,
        ):
            with self.assertRaisesRegex(
                tracker.GitHubError,
                "Service unavailable",
            ):
                tracker.github_api("user")

    def test_invalid_api_response(self):
        """VT-001-06: Reject malformed API responses."""

        response = subprocess.CompletedProcess(
            args=["gh", "api"],
            returncode=0,
            stdout="Invalid JSON response",
            stderr="",
        )

        with patch.object(
            tracker.subprocess,
            "run",
            return_value=response,
        ):
            with self.assertRaises(tracker.GitHubError):
                tracker.github_api("user")

    def test_inconsistent_approval_evidence(self):
        """VT-001-06: Reject contradictory approval decisions."""

        comment = {
            "id": 100,
            "user": {
                "login": tracker.REPOSITORY.split("/")[0]
            },
            "body": (
                "- Decision: APPROVED\n"
                "- Decision: INVALIDATED\n"
                "- Evidence: verification/test.md"
            ),
            "created_at": "2026-12-05T12:00:00Z",
            "updated_at": "2026-12-05T12:00:00Z",
        }

        with patch.object(
            tracker,
            "github_api",
            side_effect=[[comment], []],
        ):
            valid, host, timestamp = (
                tracker.get_owner_approval(1)
            )

        self.assertFalse(valid)
        self.assertIsNone(host)
        self.assertIsNone(timestamp)

    def test_api_failure_preserves_readme(self):
        """VT-001-06: Failed refresh preserves last valid output."""

        original = (
            b"# Deblois Tech\n\n"
            b"<!-- BEGIN IMPLEMENTATION TRACKER -->\n"
            b"Last successful dashboard publication (UTC): "
            b"2026-12-05T12:00:00Z\n\n"
            b"Last valid dashboard\n"
            b"<!-- END IMPLEMENTATION TRACKER -->\n"
            b"\nManual content\n"
        )

        with tempfile.TemporaryDirectory() as directory:

            readme = Path(directory) / "README.md"
            readme.write_bytes(original)

            with patch.object(
                tracker, "README_PATH", readme
            ), patch.object(
                tracker,
                "load_live_issue_states",
                side_effect=tracker.GitHubError(
                    "API unavailable"
                ),
            ):
                with self.assertRaises(tracker.GitHubError):
                    tracker.update_readme({})

            self.assertEqual(
                readme.read_bytes(),
                original,
            )

class TestPublication(unittest.TestCase):

    def valid_readme(self):
        return (
            b"# Deblois Tech\n\n"
            b"Manual introduction\n\n"
            b"<!-- BEGIN IMPLEMENTATION TRACKER -->\n"
            b"Previous dashboard\n"
            b"<!-- END IMPLEMENTATION TRACKER -->\n\n"
            b"Manual architecture documentation\n"
        )

    def test_readme_content_preservation(self):
        """VT-001-08: Preserve all bytes outside markers."""

        for newline in (b"\n", b"\r\n"):

            with self.subTest(newline=newline):

                original = self.valid_readme().replace(
                    b"\n", newline
                )

                updated = tracker.replace_tracker_section(
                    original,
                    "New dashboard\n",
                )

                old_start, old_end = (
                    tracker.locate_tracker_section(original)
                )

                new_start, new_end = (
                    tracker.locate_tracker_section(updated)
                )

                self.assertEqual(
                    original[:old_start],
                    updated[:new_start],
                )

                self.assertEqual(
                    original[old_end:],
                    updated[new_end:],
                )

                self.assertIn(
                    b"New dashboard",
                    updated[new_start:new_end],
                )

                self.assertNotEqual(original, updated)

    def test_unchanged_dashboard_is_idempotent(self):
        """VT-001-07/08: Identical output does not rewrite."""

        original = self.valid_readme()

        first = tracker.replace_tracker_section(
            original,
            "New dashboard\n",
        )

        second = tracker.replace_tracker_section(
            first,
            "New dashboard\n",
        )

        self.assertEqual(first, second)

    def test_invalid_readme_markers(self):
        """VT-001-09: Reject invalid marker structures."""

        begin = tracker.BEGIN_MARKER
        end = tracker.END_MARKER

        fixtures = {
            "missing_both": b"# README\n",

            "missing_begin":
                b"# README\n" + end + b"\n",

            "missing_end":
                begin + b"\nDashboard\n",

            "duplicate_begin":
                begin + b"\n" + begin + b"\n" + end,

            "duplicate_end":
                begin + b"\n" + end + b"\n" + end,

            "reversed":
                end + b"\n" + begin + b"\n",

            "malformed":
                b"<!-- BEGIN IMPLEMENTATION TRACKER --\n"
                + end + b"\n",
        }

        for name, original in fixtures.items():

            with self.subTest(case=name):

                with tempfile.TemporaryDirectory() as directory:

                    readme = Path(directory) / "README.md"
                    readme.write_bytes(original)

                    with patch.object(
                        tracker, "README_PATH", readme
                    ), patch.object(
                        tracker, "load_live_issue_states"
                    ) as api:

                        with self.assertRaises(
                            tracker.PublicationError
                        ):
                            tracker.update_readme({})

                        api.assert_not_called()

                    self.assertEqual(
                        readme.read_bytes(),
                        original,
                    )

    def test_concurrent_readme_edit(self):
        """VT-001-10: Preserve intervening human edits."""

        with tempfile.TemporaryDirectory() as directory:

            readme = Path(directory) / "README.md"

            original = self.valid_readme()
            readme.write_bytes(original)

            generated = tracker.replace_tracker_section(
                original,
                "New dashboard\n",
            )

            # Simulate an intervening human edit.
            human_edit = (
                original + b"\nNew manual documentation\n"
            )

            readme.write_bytes(human_edit)

            with self.assertRaises(
                tracker.PublicationError
            ):
                tracker.write_readme_safely(
                    readme,
                    original,
                    generated,
                )

            self.assertEqual(
                readme.read_bytes(),
                human_edit,
            )

    def test_successful_readme_write(self):
        """VT-001-08: Publish valid generated content."""

        with tempfile.TemporaryDirectory() as directory:

            readme = Path(directory) / "README.md"

            original = self.valid_readme()
            readme.write_bytes(original)

            updated = tracker.replace_tracker_section(
                original,
                "New dashboard\n",
            )

            changed = tracker.write_readme_safely(
                readme,
                original,
                updated,
            )

            self.assertTrue(changed)
            self.assertEqual(
                readme.read_bytes(),
                updated,
            )

            changed = tracker.write_readme_safely(
                readme,
                updated,
                updated,
            )

            self.assertFalse(changed)


class TestPublication(unittest.TestCase):

    def valid_readme(self):
        return (
            b"# Deblois Tech\n\n"
            b"Manual introduction\n\n"
            b"<!-- BEGIN IMPLEMENTATION TRACKER -->\n"
            b"Previous dashboard\n"
            b"<!-- END IMPLEMENTATION TRACKER -->\n\n"
            b"Manual architecture documentation\n"
        )

    def test_readme_content_preservation(self):
        """VT-001-08: Preserve all bytes outside markers."""

        for newline in (b"\n", b"\r\n"):

            with self.subTest(newline=newline):

                original = self.valid_readme().replace(
                    b"\n", newline
                )

                updated = tracker.replace_tracker_section(
                    original,
                    "New dashboard\n",
                )

                old_start, old_end = (
                    tracker.locate_tracker_section(original)
                )

                new_start, new_end = (
                    tracker.locate_tracker_section(updated)
                )

                self.assertEqual(
                    original[:old_start],
                    updated[:new_start],
                )

                self.assertEqual(
                    original[old_end:],
                    updated[new_end:],
                )

                self.assertIn(
                    b"New dashboard",
                    updated[new_start:new_end],
                )

                self.assertNotEqual(original, updated)

    def test_unchanged_dashboard_is_idempotent(self):
        """VT-001-07/08: Identical output does not rewrite."""

        original = self.valid_readme()

        first = tracker.replace_tracker_section(
            original,
            "New dashboard\n",
        )

        second = tracker.replace_tracker_section(
            first,
            "New dashboard\n",
        )

        self.assertEqual(first, second)

    def test_invalid_readme_markers(self):
        """VT-001-09: Reject invalid marker structures."""

        begin = tracker.BEGIN_MARKER
        end = tracker.END_MARKER

        fixtures = {
            "missing_both": b"# README\n",

            "missing_begin":
                b"# README\n" + end + b"\n",

            "missing_end":
                begin + b"\nDashboard\n",

            "duplicate_begin":
                begin + b"\n" + begin + b"\n" + end,

            "duplicate_end":
                begin + b"\n" + end + b"\n" + end,

            "reversed":
                end + b"\n" + begin + b"\n",

            "malformed":
                b"<!-- BEGIN IMPLEMENTATION TRACKER --\n"
                + end + b"\n",
        }

        for name, original in fixtures.items():

            with self.subTest(case=name):

                with tempfile.TemporaryDirectory() as directory:

                    readme = Path(directory) / "README.md"
                    readme.write_bytes(original)

                    with patch.object(
                        tracker, "README_PATH", readme
                    ), patch.object(
                        tracker, "load_live_issue_states"
                    ) as api:

                        with self.assertRaises(
                            tracker.PublicationError
                        ):
                            tracker.update_readme({})

                        api.assert_not_called()

                    self.assertEqual(
                        readme.read_bytes(),
                        original,
                    )

    def test_concurrent_readme_edit(self):
        """VT-001-10: Preserve intervening human edits."""

        with tempfile.TemporaryDirectory() as directory:

            readme = Path(directory) / "README.md"

            original = self.valid_readme()
            readme.write_bytes(original)

            generated = tracker.replace_tracker_section(
                original,
                "New dashboard\n",
            )

            # Simulate an intervening human edit.
            human_edit = (
                original + b"\nNew manual documentation\n"
            )

            readme.write_bytes(human_edit)

            with self.assertRaises(
                tracker.PublicationError
            ):
                tracker.write_readme_safely(
                    readme,
                    original,
                    generated,
                )

            self.assertEqual(
                readme.read_bytes(),
                human_edit,
            )

    def test_successful_readme_write(self):
        """VT-001-08: Publish valid generated content."""

        with tempfile.TemporaryDirectory() as directory:

            readme = Path(directory) / "README.md"

            original = self.valid_readme()
            readme.write_bytes(original)

            updated = tracker.replace_tracker_section(
                original,
                "New dashboard\n",
            )

            changed = tracker.write_readme_safely(
                readme,
                original,
                updated,
            )

            self.assertTrue(changed)
            self.assertEqual(
                readme.read_bytes(),
                updated,
            )

            changed = tracker.write_readme_safely(
                readme,
                updated,
                updated,
            )

            self.assertFalse(changed)

class TestTrustBoundary(unittest.TestCase):

    def test_pull_requests_excluded(self):
        """VT-001-11: Pull requests are not tracker issues."""

        records = [
            {
                "number": 1,
                "title": "Trusted issue",
            },
            {
                "number": 2,
                "title": "Untrusted pull request",
                "pull_request": {},
            },
        ]

        with patch.object(
            tracker,
            "github_api",
            return_value=records,
        ):
            issues = tracker.get_repository_issues()

        self.assertEqual(
            [issue["number"] for issue in issues],
            [1],
        )

    def test_untrusted_tracker_identifier(self):
        """VT-001-11: Reject impersonation of tracker issues."""

        graph = {
            "WP-101": node("WP-101"),
        }

        issues = [
            {
                "number": 999,
                "title": "WP-101 — Fake work package",
                "body": "<!-- tracker-id: WP-101 -->",
                "user": {
                    "login": "untrusted-contributor"
                },
            }
        ]

        with self.assertRaises(tracker.GitHubError):
            tracker.get_issue_mapping(graph, issues)


if __name__ == "__main__":
    unittest.main()
