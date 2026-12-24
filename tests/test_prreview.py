"""The PR reviewer (scripts/factory/prreview.py): pure checks over a snapshot, and gather."""

import json
import unittest
from pathlib import Path

from factory import prreview as pr
from factory.errors import FactoryError
from factory.gh import ProcessResult

GOOD_DIFF = """\
diff --git a/scripts/factory/x.py b/scripts/factory/x.py
--- a/scripts/factory/x.py
+++ b/scripts/factory/x.py
@@ -1,2 +1,3 @@
 import os
+import json
+x = 1
"""


def snap(**kw) -> pr.Snapshot:
    base = dict(
        number=7, title="[TOOL-1] Add a thing", body="Acceptance criteria: AC1 met.",
        branch="task/TOOL-1-add-a-thing", base="main", state="OPEN", head_sha="a" * 40,
        files=("scripts/factory/x.py", "tests/test_x.py", "docs/task-log.md"),
        diff=GOOD_DIFF)
    base.update(kw)
    return pr.Snapshot(**base)


def levels(report: pr.Report, check: str) -> list[str]:
    return [f.level for f in report.findings if f.check == check]


class ReviewTest(unittest.TestCase):
    def test_a_clean_pr_has_no_failure(self):
        report = pr.review(snap())
        self.assertFalse(report.failed, report.render())
        self.assertTrue(report.for_human)

    def test_branch_and_title(self):
        self.assertEqual(levels(pr.review(snap(branch="feature/x")), "branch"), [pr.FAIL])
        self.assertEqual(levels(pr.review(snap(title="did stuff")), "title"), [pr.FAIL])
        self.assertEqual(levels(pr.review(snap(title="[TOOL-2] x")), "title"), [pr.WARN])
        for branch in ("task/SR1.1-close-write-channels", "task/B-46-D5-merged-record"):
            self.assertEqual(levels(pr.review(snap(branch=branch)), "branch"), [pr.PASS], branch)

    def test_empty_body_fails(self):
        self.assertEqual(levels(pr.review(snap(body=" ")), "body"), [pr.FAIL])
        self.assertEqual(levels(pr.review(snap(body="done")), "body"), [pr.WARN])

    def test_body_accepts_acceptance_or_evidence(self):
        for body in ("Acceptance: met.", "acceptance met", "## Evidence\nsuite OK",
                     "Evidence (2026-11-26)", "AC1 met", "Acceptance criteria: AC1 met."):
            self.assertEqual(levels(pr.review(snap(body=body)), "body"), [pr.PASS], body)

    def test_body_with_neither_word_still_warns(self):
        self.assertEqual(levels(pr.review(snap(body="Fixed the hook test.")), "body"), [pr.WARN])

    def test_tests_only_pr_gets_the_task_log_and_tests_rows(self):
        r = pr.review(snap(files=("tests/test_x.py",), diff=""))
        self.assertEqual(levels(r, "tests"), [pr.PASS])
        self.assertEqual(levels(r, "task-log"), [pr.WARN])
        r = pr.review(snap(files=("tests/test_x.py", "docs/task-log.md", "docs/backlog.md"),
                           diff=""))
        self.assertEqual(levels(r, "tests"), [pr.PASS])
        self.assertEqual(levels(r, "task-log"), [pr.PASS])
        self.assertIn("the task-log entry's decisions and deviations match the diff",
                      r.for_human)

    def test_task_log_only_pr_gets_the_task_log_row_but_no_tests_row(self):
        r = pr.review(snap(files=("docs/task-log.md",), diff=""))
        self.assertEqual(levels(r, "task-log"), [pr.PASS])
        self.assertEqual(levels(r, "tests"), [])
        self.assertFalse(r.failed, r.render())

    def test_editing_a_specification_fails(self):
        files = ("docs/06-remediation-sr.md", "scripts/factory/x.py", "tests/t.py")
        self.assertEqual(levels(pr.review(snap(files=files)), "specification"), [pr.FAIL])

    def test_code_without_tests_fails_and_without_task_log_warns(self):
        r = pr.review(snap(files=("scripts/factory/x.py",)))
        self.assertEqual(levels(r, "tests"), [pr.FAIL])
        self.assertEqual(levels(r, "task-log"), [pr.WARN])

    def test_docs_only_pr_needs_no_tests(self):
        r = pr.review(snap(files=("docs/backlog.md",), diff=""))
        self.assertFalse(r.failed, r.render())

    def test_forbidden_added_lines(self):
        cases = {
            'run(["gh", "pr", "merge", "1"])': "merge",
            "subprocess.run(cmd, shell=True)": "shell string",
            "os.system('x')": "shell string",
            "git push origin main": "push",
            "import requests": "dependency",
            "import subprocess": "io boundary",
        }
        for line, what in cases.items():
            with self.subTest(what=what, line=line):
                diff = ("--- a/scripts/factory/x.py\n+++ b/scripts/factory/x.py\n"
                        f"@@ -1 +1,2 @@\n a\n+{line}\n")
                self.assertTrue(pr.review(snap(diff=diff)).failed)

    def test_comments_and_other_files_are_not_scanned(self):
        diff = ("+++ b/scripts/factory/x.py\n@@ -1 +1,2 @@\n a\n+# never gh pr merge\n"
                "+++ b/docs/x.md\n@@ -1 +1,2 @@\n a\n+gh pr merge 1\n")
        self.assertFalse(pr.review(snap(diff=diff)).failed)

    def test_added_lines_numbers(self):
        got = pr.added_lines(GOOD_DIFF)
        self.assertEqual(got, [("scripts/factory/x.py", 2, "import json"),
                               ("scripts/factory/x.py", 3, "x = 1")])

    def test_sensitive_files_are_left_to_the_human(self):
        r = pr.review(snap(files=("scripts/factory/guard.py", "tests/t.py"), diff=""))
        self.assertTrue(any("guard.py" in item for item in r.for_human))

    def test_ci(self):
        r = pr.review(snap(ci=(("lint", "FAILURE"),)))
        self.assertEqual(levels(r, "ci"), [pr.FAIL])
        self.assertEqual(levels(pr.review(snap(ci=(("lint", "SUCCESS"),))), "ci"), [pr.PASS])


def result(out="", code=0, err=""):
    return ProcessResult(["x"], code, out, err)


class GatherTest(unittest.TestCase):
    VIEW = {"number": 7, "title": "[T] x", "body": None, "headRefName": "task/T-1-x",
            "baseRefName": "main", "state": "OPEN", "headRefOid": "b" * 40,
            "files": [{"path": "a.py"}],
            "statusCheckRollup": [{"name": "ci", "conclusion": "success"}]}

    def runner(self, view_code=0):
        calls = []

        def run(argv, **kw):
            calls.append(list(argv))
            if argv[:3] == ["gh", "pr", "view"]:
                return result(json.dumps(self.VIEW), view_code, err="no PR")
            return result("+++ b/a.py\n")
        run.calls = calls
        return run

    def test_gather_reads_only(self):
        run = self.runner()
        s = pr.gather(7, runner=run)
        self.assertEqual((s.number, s.body, s.files, s.ci),
                         (7, "", ("a.py",), (("ci", "SUCCESS"),)))
        for argv in run.calls:
            self.assertEqual(argv[:2], ["gh", "pr"])
            self.assertIn(argv[2], ("view", "diff"))

    def test_a_failing_gh_is_an_error(self):
        with self.assertRaises(FactoryError):
            pr.gather(7, runner=self.runner(view_code=1))


class ChecksTest(unittest.TestCase):
    def test_not_run_when_the_checkout_is_not_the_pr_head(self):
        calls = []

        def run(argv, **kw):
            calls.append(argv)
            return result("c" * 40)
        r = pr.checks_report(Path("."), "a" * 40, runner=run)
        self.assertEqual(levels(r, "checks"), [pr.WARN])
        self.assertEqual(len(calls), 1)

    def test_runs_both_at_the_head_and_reports_a_failure(self):
        def run(argv, **kw):
            if "rev-parse" in argv:
                return result("a" * 40)
            return result("", 1, "FAILED") if "unittest" in argv else result("All checks passed!")
        r = pr.checks_report(Path("."), "a" * 40, runner=run)
        self.assertEqual(levels(r, "unittest"), [pr.FAIL])
        self.assertEqual(levels(r, "ruff"), [pr.PASS])


if __name__ == "__main__":
    unittest.main()
