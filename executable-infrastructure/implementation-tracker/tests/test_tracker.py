
"""Unit tests for the Deblois Tech implementation tracker."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from dataclasses import replace
from datetime import datetime, timezone, timedelta
from itertools import count

import yaml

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
    

if __name__ == "__main__":
    unittest.main()
