"""A read-only reviewer for this repo's own pull requests (factory development, not a target).

It does the mechanical half of the human's review: the Definition of Done items of
docs/03 §3 that a script can decide, the rules of CLAUDE.md, and a scan of the added
lines for the things that must never appear (a merge path, a shell string, a
dependency). What it cannot decide (does the diff meet the acceptance criteria? is the
design right?) is listed as *for you*, so the human reads only that.

``review`` is pure over a ``Snapshot``; ``gather`` is the only I/O and goes through
``gh.run_process``. Nothing here comments on, approves, merges or pushes anything.
"""

import json
import re
import sys
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from factory.errors import FactoryError
from factory.gh import ProcessResult, run_process

PASS, WARN, FAIL, INFO = "PASS", "WARN", "FAIL", "INFO"

BRANCH_RE = re.compile(r"^task/(?P<id>[A-Za-z]+-?\d+(?:\.\d+)?)-[A-Za-z0-9][A-Za-z0-9-]*$")
TITLE_RE = re.compile(r"^\[(?P<id>[^\]]+)\]\s+\S")

# docs/03, 05 and 06 hold the task specifications: never edited to match what was built.
SPEC_FILES = frozenset({
    "docs/01-factory-requirements.md",
    "docs/03-factory-plan.md",
    "docs/05-roadmap-m6-m9.md",
    "docs/06-remediation-sr.md",
})
# Files that control what a session may do: the human reads every change to them.
SENSITIVE = (
    re.compile(r"^scripts/factory/guard[^/]*\.py$"),
    re.compile(r"^scripts/factory/(files|target)\.py$"),
    re.compile(r"^\.claude/settings[^/]*\.json$"),
    re.compile(r"^stations/_rules\.md$"),
)
# An added line in scripts/ that matches one of these is a failure.
FORBIDDEN_ADDED = (
    (re.compile(r"\bpr[\s\"',]+merge\b|mergePullRequest|enablePullRequestAutoMerge|"
                r"pulls/\S*/merge|--auto-merge|\bgh\s+pr\s+review\b"),
     "a merge or approval path (DoD 6)"),
    (re.compile(r"shell\s*=\s*True|os\.system\(|os\.popen\("), "a shell string (DoD 5)"),
    (re.compile(r"git\s+push\b[^\n]*\b(?:main|master)\b"), "a push to the default branch"),
)
STDLIB = frozenset(sys.stdlib_module_names) | {"factory", "tests", "__future__"}
IMPORT_RE = re.compile(r"^(?:from|import)\s+([A-Za-z_][\w]*)")


@dataclass(frozen=True)
class Snapshot:
    number: int
    title: str
    body: str
    branch: str
    base: str
    state: str
    head_sha: str
    files: tuple[str, ...]
    diff: str
    ci: tuple[tuple[str, str], ...] = ()  # (check name, conclusion)


@dataclass(frozen=True)
class Finding:
    level: str
    check: str
    detail: str


@dataclass
class Report:
    findings: list[Finding] = field(default_factory=list)
    for_human: list[str] = field(default_factory=list)

    def add(self, level: str, check: str, detail: str) -> None:
        self.findings.append(Finding(level, check, detail))

    @property
    def failed(self) -> bool:
        return any(f.level == FAIL for f in self.findings)

    def render(self, title: str = "") -> str:
        lines = [title] if title else []
        lines += [f"{f.level:<4}  {f.check}: {f.detail}" for f in self.findings]
        counts = {lvl: sum(f.level == lvl for f in self.findings) for lvl in (PASS, WARN, FAIL)}
        lines.append("")
        lines.append(f"Result: {counts[FAIL]} fail, {counts[WARN]} warn, {counts[PASS]} pass")
        if self.for_human:
            lines.append("")
            lines.append("For you (a script cannot decide these):")
            lines += [f"  - {item}" for item in self.for_human]
        return "\n".join(lines)


def added_lines(diff: str) -> list[tuple[str, int, str]]:
    """``(file, line number in the new file, text)`` for every line the diff adds."""
    out: list[tuple[str, int, str]] = []
    path, n = "", 0
    for raw in diff.splitlines():
        if raw.startswith("+++ "):
            path = raw[4:].removeprefix("b/") if raw[4:] != "/dev/null" else ""
        elif raw.startswith("@@"):
            m = re.search(r"\+(\d+)", raw)
            n = int(m.group(1)) if m else 0
        elif raw.startswith("+") and not raw.startswith("+++"):
            out.append((path, n, raw[1:]))
            n += 1
        elif raw.startswith(" "):
            n += 1
    return out


def _is_code(path: str) -> bool:
    return path.startswith("scripts/") and path.endswith(".py")


def review(snap: Snapshot) -> Report:
    r = Report()
    files = set(snap.files)

    # --- the PR itself (DoD 1) -------------------------------------------------------
    m = BRANCH_RE.match(snap.branch)
    if m:
        r.add(PASS, "branch", f"{snap.branch}")
    else:
        r.add(FAIL, "branch", f"{snap.branch!r} is not task/<id>-<slug> (DoD 1)")
    t = TITLE_RE.match(snap.title)
    if not t:
        r.add(FAIL, "title", f"{snap.title!r} does not start with [<id>] (DoD 1)")
    elif m and t.group("id") != m.group("id"):
        r.add(WARN, "title", f"id [{t.group('id')}] differs from the branch id {m.group('id')}")
    else:
        r.add(PASS, "title", snap.title)
    if snap.state != "OPEN":
        r.add(INFO, "state", f"the PR is {snap.state}")
    if snap.base != "main":
        r.add(WARN, "base", f"targets {snap.base!r}, not main")
    if not snap.body.strip():
        r.add(FAIL, "body", "empty: no evidence for the acceptance criteria (DoD 2)")
    elif not re.search(r"(?i)acceptance|evidence|\bAC\d|criteri", snap.body):
        r.add(WARN, "body", "does not mention the acceptance criteria or give evidence (DoD 2)")
    else:
        r.add(PASS, "body", "mentions the acceptance criteria")
    if not snap.files:
        r.add(FAIL, "files", "the PR changes no file")

    # --- the rules of CLAUDE.md --------------------------------------------------------
    touched_specs = sorted(files & SPEC_FILES)
    if touched_specs:
        r.add(FAIL, "specification", "edits a task specification: " + ", ".join(touched_specs)
              + " (record deviations in docs/task-log.md instead)")
    else:
        r.add(PASS, "specification", "no task specification edited")
    code = sorted(f for f in files if _is_code(f))
    tests = sorted(f for f in files if f.startswith("tests/"))
    logged = "docs/task-log.md" in files
    if code or tests or logged:
        if logged:
            r.add(PASS, "task-log", "docs/task-log.md updated")
        else:
            what = "code" if code else "tests"
            r.add(WARN, "task-log", f"{what} changed but docs/task-log.md did not")
    if code or tests:
        if tests:
            r.add(PASS, "tests", f"{len(tests)} test file(s) changed (DoD 3)")
        else:
            r.add(FAIL, "tests", "scripts/ changed but no test did (DoD 3)")
    if code:
        if not files & {"docs/backlog.md", "docs/task-log.md", "README.md"} and not any(
                f.startswith(("docs/", "stations/")) for f in files):
            r.add(WARN, "docs", "no documentation changed (DoD 7)")

    # --- the added lines (DoD 4, 5, 6) -------------------------------------------------
    added = [a for a in added_lines(snap.diff) if _is_code(a[0])]
    hits = 0
    for path, n, text in added:
        if text.lstrip().startswith("#"):
            continue
        for pattern, what in FORBIDDEN_ADDED:
            if pattern.search(text):
                hits += 1
                r.add(FAIL, "added line", f"{path}:{n} adds {what}: {text.strip()[:80]}")
        im = IMPORT_RE.match(text)
        if im and im.group(1) not in STDLIB:
            hits += 1
            r.add(FAIL, "dependency", f"{path}:{n} imports {im.group(1)!r}, not stdlib (DoD 4)")
        if im and im.group(1) == "subprocess" and path not in (
                "scripts/factory/gh.py", "scripts/factory/git.py"):
            hits += 1
            r.add(FAIL, "io boundary", f"{path}:{n} imports subprocess outside gh.py/git.py")
    if not hits:
        r.add(PASS, "added lines", "no merge path, shell string, push to main or new dependency")
    markers = [a for a in added_lines(snap.diff) if re.search(r"\b(?:TODO|FIXME|XXX)\b", a[2])]
    if markers:
        r.add(WARN, "markers", f"{len(markers)} TODO/FIXME added, first at "
              f"{markers[0][0]}:{markers[0][1]}")

    # --- CI --------------------------------------------------------------------------
    bad = [f"{name}={c}" for name, c in snap.ci if c not in ("SUCCESS", "NEUTRAL", "SKIPPED")]
    if bad:
        r.add(FAIL, "ci", ", ".join(bad))
    elif snap.ci:
        r.add(PASS, "ci", f"{len(snap.ci)} check(s) green")

    # --- what only the human can judge -----------------------------------------------
    for f in sorted(files):
        if any(p.match(f) for p in SENSITIVE):
            r.for_human.append(f"{f} controls what a session may do: read every changed line")
    r.for_human.append("each acceptance criterion in the task's spec has a test that really "
                       "checks it (read the tests, not their names)")
    if code or tests or logged:
        r.for_human.append("the task-log entry's decisions and deviations match the diff")
    return r


def checks_report(root: Path, head_sha: str, runner: Callable[..., ProcessResult] = run_process,
                  timeout: float = 1800.0) -> Report:
    """Run ``python -m unittest`` and ``ruff check`` in ``root``, if it is at the PR head."""
    r = Report()
    here = runner(["git", "-C", str(root), "rev-parse", "HEAD"], timeout=30).stdout.strip()
    if here != head_sha:
        r.add(WARN, "checks", f"not run: this checkout is at {here[:8] or '?'}, the PR head is "
              f"{head_sha[:8]} (check the PR branch out first)")
        return r
    for label, argv in (("unittest", [sys.executable, "-m", "unittest"]),
                        ("ruff", [sys.executable, "-m", "ruff", "check"])):
        res = runner(argv, timeout=timeout, cwd=root)
        tail = (res.stderr or res.stdout).strip().splitlines()[-1:] or [""]
        r.add(PASS if res.returncode == 0 else FAIL, label, tail[0][:100])
    return r


def gather(number: int | None, runner: Callable[..., ProcessResult] = run_process,
           cwd: Path | None = None) -> Snapshot:
    """Read the PR (``number``, or the current branch's) with ``gh``. Read-only."""
    ref = [str(number)] if number is not None else []
    fields = "number,title,body,headRefName,baseRefName,state,headRefOid,files,statusCheckRollup"
    view = runner(["gh", "pr", "view", *ref, "--json", fields], timeout=60, cwd=cwd)
    if view.returncode != 0:
        raise FactoryError(f"gh pr view failed: {view.stderr.strip()[:200]}")
    data = json.loads(view.stdout)
    diff = runner(["gh", "pr", "diff", str(data["number"])], timeout=120, cwd=cwd)
    if diff.returncode != 0:
        raise FactoryError(f"gh pr diff failed: {diff.stderr.strip()[:200]}")
    ci = tuple((c.get("name") or c.get("context") or "?",
                (c.get("conclusion") or c.get("state") or "PENDING").upper())
               for c in data.get("statusCheckRollup") or [])
    return Snapshot(
        number=data["number"], title=data["title"], body=data.get("body") or "",
        branch=data["headRefName"], base=data["baseRefName"], state=data["state"],
        head_sha=data["headRefOid"], files=tuple(f["path"] for f in data.get("files") or []),
        diff=diff.stdout, ci=ci)


def main(argv: Sequence[str] | None = None) -> int:
    import argparse

    p = argparse.ArgumentParser(prog="review_pr", description=__doc__.split("\n\n")[0])
    p.add_argument("number", nargs="?", type=int, help="PR number (default: this branch's PR)")
    p.add_argument("--run-checks", action="store_true",
                   help="also run the full unittest suite and ruff here (needs the PR checked out)")
    p.add_argument("--json", action="store_true", help="print the report as JSON")
    args = p.parse_args(argv)
    try:
        snap = gather(args.number)
        report = review(snap)
        if args.run_checks:
            extra = checks_report(Path(__file__).resolve().parents[2], snap.head_sha)
            report.findings += extra.findings
    except (FactoryError, ValueError, KeyError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"pr": snap.number, "failed": report.failed,
                          "findings": [f.__dict__ for f in report.findings],
                          "for_human": report.for_human}, indent=2))
    else:
        print(report.render(f"PR #{snap.number}: {snap.title}  ({snap.head_sha[:8]})"))
    return 1 if report.failed else 0
