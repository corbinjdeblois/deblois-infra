"""Acceptance fixtures for tracker integration and publication."""

import subprocess
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import update_implementation as tracker
from test_tracker import node, open_states, completed, IssueState


class TestProgressCounts(unittest.TestCase):
    def test_scope_progress_and_completion_semantics(self):
        """VT-001-05: Only valid accepted work contributes to progress."""
        graph = {
            "WP-101": node("WP-101"),
            "WP-102": node("WP-102"),
            "WP-103": node("WP-103"),
            "WP-104": node("WP-104", scope="L"),
            "WP-105": node("WP-105", scope="L", requires_all=["WP-102"]),
            "WP-106": node("WP-106", scope="E"),
            "WP-107": node("WP-107", scope="E"),
            "WP-108": node("WP-108", scope="E"),
        }
        states = open_states(graph)
        states["WP-101"] = completed()
        states["WP-102"] = IssueState(status="not_planned")
        states["WP-103"] = IssueState(status="completed")
        states["WP-106"] = replace(completed(), selected=True)
        states["WP-107"] = IssueState(selected=True)
        results = tracker.evaluate_graph(graph, states)
        self.assertEqual(results["WP-101"].state, "Complete")
        self.assertNotEqual(results["WP-102"].state, "Complete")
        self.assertEqual(results["WP-103"].state, "Needs review")
        self.assertEqual(results["WP-105"].state, "Blocked")
        self.assertEqual(results["WP-108"].state, "Deferred")
        self.assertEqual(tracker.scope_packages(graph, states, "E"),
                         ["WP-106", "WP-107"])
        mapping = {key: i for i, key in enumerate(graph, 1)}
        dashboard = tracker.render_dashboard(graph, states, results, mapping)
        for row in (
            "| Initial baseline | 1 | 3 | 33% |",
            "| Required later maturity | 0 | 2 | 0% |",
            "| Selected enhancements | 1 | 2 | 50% |",
        ):
            self.assertIn(row, dashboard)


class TestLifecycle(unittest.TestCase):
    def test_close_reopen_and_revalidate(self):
        """VT-001-04/07: Exercise the live adapter with isolated API fixtures."""
        graph = {
            "WP-101": node("WP-101"),
            "WP-102": node("WP-102", requires_all=["WP-101"]),
            "WP-103": node("WP-103", requires_all=["WP-102"]),
        }
        owner = tracker.REPOSITORY.split("/")[0]
        records = [
            {"number": n, "title": key, "body": f"<!-- tracker-id: {key} -->",
             "user": {"login": owner}, "state": "open", "labels": []}
            for n, key in enumerate(graph, 1)
        ]
        comments = {n: [] for n in range(1, 4)}
        events = {n: [] for n in range(1, 4)}

        def stamp(hour):
            return f"2026-12-06T{hour:02d}:00:00Z"

        def close(n, hour):
            t = stamp(hour)
            records[n-1].update(state="closed", state_reason="completed",
                                closed_at=t)
            comments[n].append({
                "id": len(comments[n]) + 1, "user": {"login": owner},
                "body": "- Decision: APPROVED\n- Evidence: fixture.md",
                "created_at": t, "updated_at": t,
            })

        def reopen(n, hour):
            records[n-1].update(state="open", state_reason=None, closed_at=None)
            events[n].append({"event": "reopened", "created_at": stamp(hour)})

        def api(endpoint, paginate=False, payload=None, method=None):
            if "/issues?" in endpoint:
                return records
            for n in range(1, 4):
                if f"/issues/{n}/comments?" in endpoint:
                    return comments[n]
                if f"/issues/{n}/events?" in endpoint:
                    return events[n]
            raise AssertionError(f"Unexpected API call: {endpoint}")

        def check(expected):
            states, mapping = tracker.load_live_issue_states(graph, include_mapping=True)
            results = tracker.evaluate_graph(graph, states)
            self.assertEqual([results[k].state for k in graph], expected)
            dashboard = tracker.render_dashboard(graph, states, results, mapping)
            self.assertEqual(mapping, {"WP-101": 1, "WP-102": 2, "WP-103": 3})
            for key, state in zip(graph, expected):
                self.assertIn(f'["{key}<br/>{state}"]', dashboard)
            return dashboard

        with patch.object(tracker, "github_api", side_effect=api):
            check(["Ready", "Blocked", "Blocked"])
            close(1, 1)
            check(["Complete", "Ready", "Blocked"])
            close(2, 2)
            check(["Complete", "Complete", "Ready"])
            reopen(1, 3)
            check(["Ready", "Needs review", "Blocked"])
            close(1, 4)
            check(["Complete", "Needs review", "Blocked"])
            reopen(2, 5)
            close(2, 6)
            final = check(["Complete", "Complete", "Ready"])
            self.assertEqual(final, check(["Complete", "Complete", "Ready"]))


class TestRemotePublication(unittest.TestCase):
    def test_non_fast_forward_publication_rejected(self):
        """VT-001-10: The workflow's ordinary push preserves a newer edit."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            remote = root / "remote.git"
            human = root / "human"
            runner = root / "runner"

            def git(cwd, *args, check=True):
                return subprocess.run(["git", *args], cwd=cwd, check=check,
                                      capture_output=True, text=True)

            def identity(repo):
                git(repo, "config", "user.name", "Fixture")
                git(repo, "config", "user.email", "fixture@example.invalid")
                git(repo, "config", "commit.gpgsign", "false")

            git(root, "init", "--bare", "--initial-branch=main", str(remote))
            git(root, "clone", str(remote), str(human))
            identity(human)
            original = (b"# Manual introduction\n"
                        + tracker.BEGIN_MARKER + b"\nOld dashboard\n"
                        + tracker.END_MARKER + b"\n")
            (human / "README.md").write_bytes(original)
            git(human, "add", "README.md")
            git(human, "commit", "-m", "initial")
            git(human, "push", "origin", "HEAD:refs/heads/main")
            git(root, "clone", str(remote), str(runner))
            identity(runner)

            generated = tracker.replace_tracker_section(original, "New dashboard\n")
            (runner / "README.md").write_bytes(generated)
            git(runner, "add", "README.md")
            git(runner, "commit", "-m", "refresh dashboard")

            newer = original + b"\nNew human documentation\n"
            (human / "README.md").write_bytes(newer)
            git(human, "add", "README.md")
            git(human, "commit", "-m", "manual edit")
            git(human, "push", "origin", "HEAD:refs/heads/main")

            result = git(runner, "push", "origin", "HEAD:refs/heads/main", check=False)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("rejected", result.stderr.lower())
            git(runner, "fetch", "origin", "main")
            self.assertEqual(
                git(runner, "show", "origin/main:README.md").stdout,
                newer.decode("utf-8"),
            )


if __name__ == "__main__":
    unittest.main()
