# AI Software Factory

A reusable, human-gated workflow that uses Claude Code to take a **separate target repository** from requirements to merged, tested code, **one small GitHub story and one reviewed pull request at a time**. It stops at every human gate, never merges anything itself, and can resume after a session ends at any point.

The factory works on any GitHub repository. Everything project-specific lives in the target repo: its `.factory/config.json` and its `docs/factory/` folder. The factory's own code, stations, templates and commands contain nothing about any one project (checked by `tests/test_reusability.py`).

> **Status: still in development.**
> - **M0–M7 are complete:** their tasks are merged, and the milestone demos are recorded in [docs/progress.md](docs/progress.md), including what each one did not show (M3 has no separate record).
> - **M8 is partly built:** the headless runner (T8.1) is merged; the eval harness (T8.2) and metrics (T8.3) are not built. **M9** (plugin packaging) has not started. See the [roadmap](docs/05-roadmap-m6-m9.md).
> - **Current work is security and reliability hardening** (milestone SR, [ADR-0007](docs/adr/0007-security-reliability-milestone-sr.md)), which comes before T8.2. Unattended runs are paused until it reaches the required release gate. [docs/task-log.md](docs/task-log.md) records each task, and [docs/backlog.md](docs/backlog.md) lists the known gaps.

## In plain English

AI coding assistants can write a lot of code quickly, but a large, unreviewed change is hard to trust. The Factory makes Claude Code work the way a careful team does: plan first, build one small piece at a time, show the test results, and wait for a person to approve.

1. **You write what you want** in a requirements file.
2. **The AI plans it** and opens a Planning pull request with the requirements, design and small user stories. You review and merge it.
3. **You say "continue"**, and the AI builds **one** story, with tests.
4. **The work is checked:** the Factory runs the project's test and build commands itself, a separate AI reviewer checks each acceptance criterion, and a pull request is opened with the results.
5. **You review and merge**, or ask for changes. Then repeat from step 3 for the next story.

**The AI is blocked from merging.** Its instructions forbid it, and Claude Code permission rules and a guard hook block merge commands and pushes to the default branch. These are safeguards on the commands the AI types, not an account-level lock: it works with your GitHub login, and code it writes and the Factory runs is not covered ([ADR-0006](docs/adr/0006-threat-model-typed-commands-and-executed-code.md)). Protect your default branch too, and do not rely on the Factory alone for a repository that matters.

```mermaid
flowchart TD
    A[1. You write requirements] --> B[2. AI plans and opens a Planning PR]
    B --> C{You review}
    C -- request changes --> B
    C -- you merge --> D[3. You say continue: AI builds one story with tests]
    D --> E[4. Checks run and a story PR is opened]
    E --> F{5. You review}
    F -- request changes --> D
    F -- you merge --> G[Story closed out]
    G -- next story --> D
```

## Requirements

- **Python 3.11 or later.** The factory uses the standard library only; there is nothing to `pip install`.
- **git** and the **GitHub CLI `gh`** 2.x, logged in as you: `gh auth login`. The token needs access to the target repo's contents, issues and pull requests.
- **Claude Code**: the CLI, the desktop app or an IDE extension.
- A **target repository** on GitHub, cloned locally, with at least one commit on its default branch. To build it and run its tests, the target's own toolchain must be installed too (for example Node.js, Python or Go).
- Recommended: protect the target's default branch (require a pull request, no required approvals, include administrators). `doctor` warns if it is not protected.

## Install

```
git clone https://github.com/Nandan-krishnamurthy/ai-software-factory.git
cd ai-software-factory
python -m unittest        # optional: check the factory itself (takes several minutes)
```

Then **open Claude Code in this folder**. The slash commands (`.claude/commands/`), the AC-verifier subagent (`.claude/agents/`), the permission allowlist and the safety guard hook (`.claude/settings.json`) are loaded from here. Do not open Claude Code in the target repo to run the factory.

## Usage

### 1. Select the target

Set the target **yourself, in your own terminal** (not through Claude) — this is the one
operational step the factory never does on its own (decision D-10):

```
python scripts/factory.py target set C:\path\to\target-repo
```

It validates the path (a git repo with a GitHub `origin`, not the factory itself), shows the
repository and path, and asks you to confirm; it then records it in the gitignored
`.factory-local/target.json` and gives Claude Code access to it. Switching to another repo is
just another `target set`; no factory file changes.

Then, inside Claude, run `/factory-target <path>` to see the current target, validate a path
(`target check`, read-only) and run `doctor`. Fix any `FAIL` before going on, except missing
labels on a new target: `/factory-start` creates them.

### 2. Plan an increment (up to Gate A)

```
/factory-start path\to\requirements.md
```

The requirements file can be a full PRD (a new project) or a change request (an existing project). The factory:
- creates its GitHub labels, then runs `doctor`;
- stores it as `docs/factory/increments/<NNN-slug>/00-prd.md`: a Markdown file is copied unchanged, and a plain-text file or a PDF gets a source header (a PDF is transcribed as faithful Markdown). For any other format, or a PDF whose requirements cannot be reproduced as text, it stops and asks for Markdown;
- for a project that already has code or earlier increments, runs **Codebase Discovery** (S01). It records the stack, conventions and commands, and runs the baseline tests. On a red baseline it stops and asks on an issue labelled `factory:needs-human`: fix the baseline, or reply `/accept-baseline` there;
- writes the requirements, architecture, plan and stories. For an existing project these describe the change: what exists, what changes, and what must keep working;
- opens a **Planning PR** and stops at **Gate A**.

The first increment is `001-initial`. Once every story of an increment is done, `/factory-start <change-request>` starts the next one (`002-<slug>`, …). REQ and STORY numbers continue across increments and are never reused.

### 3. Review at Gate A

- **Approve:** merge the Planning PR yourself, then run `/factory-resume`. The factory creates one GitHub issue per story and stops at **Gate C**.
- **Request changes:** comment on the PR with `/changes` on the first line, followed by your feedback, then run `/factory-resume`. Comments without `/changes` are not acted on.

### 4. Build stories (Gate C → Gate B)

```
/factory-continue
```

This starts **one** story: picks the next unblocked issue, creates its branch, implements it, writes tests for every acceptance criterion, has them checked by an independent AC-verifier subagent, and opens a PR with the evidence. Then it stops at **Gate B**.

### 5. Review at Gate B

- **Approve:** merge the PR yourself. Then:
  - `/factory-continue` closes the story out **and** starts the next one;
  - `/factory-resume` only closes it out and stops at Gate C.
- **Request changes:** comment `/changes` with your feedback, then run `/factory-resume`. The factory reworks the **same** PR and replies to each point.
- **Reject:** close the PR without merging. The factory then waits for your decision (`NEEDS_HUMAN`).

While a story PR is at Gate B, `/factory-status` also shows the latest evidence the factory recorded for it (each quality command's result, and whether it is for the PR's head) and the AC verifier's verdict.

Every result in a story PR comes from the factory's own run of the quality commands (`verify run`), never from text the model wrote. The factory runs only the commands on the default branch, which only your merges change. A new project's first story (the walking skeleton) sets those commands up, so its PR shows them as **Not run**: your merge approves them, and close-out runs them on the default branch before the story is marked done.

After you merge the last story of an increment, the close-out summary says the increment is complete and to run `/factory-start` with new requirements. After any other story it says to continue.

### Tracing a line back to its requirement

```
python scripts/factory.py trace src/ui/render.ts:42
```

From any line in the active target, `trace` follows the chain line → commit → PR → `Closes #<I>` → the issue's **Traces to** → `REQ-###` → PRD section, and the REQ's row in `docs/factory/traceability.md`. It prints a link for every hop and how long it took. The file may be relative to the target's root or absolute (`C:/…`, or `/c/…` in Git Bash). `--ref <commit>` traces the file as it is at that commit (default `HEAD`), and `--json` gives the same chain as JSON. It changes nothing, and exits 1 naming the hop it could not follow. A GitHub error such as a wrong repo or no access (HTTP 404) also exits 1, with the reason.

It finds the PR with GitHub's commit-to-PR API, falling back to the `Merge pull request #<P>` merge commit. This is verified against live GitHub for merge-commit merges, which is how the factory's PRs have been merged so far. For squash and rebase merges, `trace` relies on GitHub associating the PR with the commit it wrote; that is tested only against GitHub-shaped answers, not yet against a real squash or rebase merge.

### Running unattended between gates (headless runner)

```
python scripts/factory.py run --until-gate --command continue
python scripts/factory.py run --until-gate --command resume
```

Run it yourself, in your own terminal, from the factory repo with the target set. It loops `state` → `claude -p "/factory-<command>"` → `state` and does what `/factory-continue` or `/factory-resume` would do, without you in the session, then stops at the next gate. It never goes past a gate.

- **`--command continue`** is your "continue" at Gate C. It asks you to confirm, starts **at most one** story, and from then on runs as `resume`. It stops at Gate B.
- **`--command resume`** never starts a story. Use it after you merge, to close the story out (it stops at Gate C), or after `/changes`, to rework the PR (it stops at Gate B).

It stops with a non-zero exit code and the reason when:

| Exit | When |
|---|---|
| 3 | `NEEDS_HUMAN` or `INCONSISTENT`, uncommitted changes in the target, or a story started that the command may not start |
| 4 | the state has not changed after 2 invocations in a row (`--max-no-progress`), or after 12 invocations (`--max-invocations`) |
| 5 | Claude failed, timed out (60 minutes per invocation, `--timeout-minutes`) or printed no result |
| 6 | Claude needed a permission it does not have: a headless session cannot ask you, so the runner stops and lists what was denied |

It exits 0 when it stops at a gate.

Claude runs with the factory's own permission rules and guard hook. Only the file-editing tools (`Edit`, `Write`, `MultiEdit`) are pre-allowed, the PowerShell tool is removed (`--disallowedTools PowerShell`), so Claude's shell is Bash, and no bypass or skip-permissions flag is ever passed. Claude cannot start the runner: the guard blocks `factory.py run`, and the runner refuses to start inside Claude Code. Each run writes a log, one JSON line per Claude invocation, to `.factory-local/runs/` in the factory repo.

Each session also gets the factory's headless rules in its system prompt (`--append-system-prompt`; rules S15 and S16 in `stations/_rules.md`): one command per Bash call, no `;`/`&&`/`|` chains, `echo`, `$?` or `$TEMP`, no `python -c`, heredocs or scripts, files only through the Write and Edit tools, the scratch folder from `python scripts/factory.py scratch`, and no reading of `.claude/` settings. Its shell returns to the factory root after every command (`CLAUDE_BASH_MAINTAIN_PROJECT_WORKING_DIR=1`), so `python scripts/factory.py …` always works. A denial still stops the run even when the session recovers from it (exit 6): read the run log's `after` state to see how far it got.

**Before the first run on a target:**
- Open Claude Code once in the factory repo and accept its workspace trust dialog. Without it, a headless session ignores the factory's `permissions.allow` rules.
- Allow the target's configured commands **exactly**, in your own `.claude/settings.local.json` (for example `"allow": ["Bash(python -m unittest)"]`). The AC verifier and the walking skeleton run them through Claude's shell, with your full environment (unlike `verify run`), so allow nothing broader, and remove the rule when you are done.
- Use the native `claude` executable; the runner refuses a `claude.cmd` shim.

**Currently paused** while the security hardening above is in progress. **Sandbox targets only.** The runner works with your GitHub credentials, so code the model writes could still use them. Unattended runs on real projects wait for the bot identity without merge permission ([B-49](docs/backlog.md#b-49)); see [ADR-0006](docs/adr/0006-threat-model-typed-commands-and-executed-code.md).

### Commands

| Command | What it does | Stops at |
|---|---|---|
| `/factory-target <path>` | Show and validate the target (read-only); you set it with `target set` in a terminal | Immediately |
| `/factory-start <requirements-file>` | Begin an increment and plan it | Gate A (Planning PR) |
| `/factory-resume` | Finish whatever is in motion: planning, rework, issue creation, a story already started, a close-out. **Never starts a new story.** | The next gate |
| `/factory-continue` | Your "continue" at Gate C: finish anything pending, then start **one** story and take it to a PR | Gate B (story PR) |
| `/factory-status` | Read-only report. Its first line says what you do next. | Immediately |

If a session ends (a usage limit, a crash, a closed terminal), open a new one, run `/factory-target <path>` if needed, then `/factory-status` or `/factory-resume`. The factory works out where it is from GitHub and the target repo, and never duplicates a branch, PR, issue or checkpoint.

### What the factory never does

It never merges a PR, never pushes to the default branch, never starts a story without your `continue`, never force-pushes a reviewed branch, never changes repo settings, secrets or CI unless a story requires it, and never deploys. `stations/_rules.md` lists every rule, and a guard hook (`python scripts/guard_launch.py`) blocks dangerous commands such as merges and pushes to the default branch (see the limits under [In plain English](#in-plain-english)).

### Where things live in the target repo

| Path | Contents |
|---|---|
| `.factory/config.json` | Repo, default branch, reviewers, the build/lint/typecheck/test commands (discovered, never guessed), limits |
| `.factory/log.md` | One line per station run |
| `docs/factory/increments/<NNN-slug>/` | `00-prd.md` … `05-stories.md`, and `01-codebase-analysis.md` for an existing project |
| `docs/factory/traceability.md` | REQ → story → PR → tests, across all increments |
| `docs/factory/knowledge.md` | The target's recorded stack, layout, conventions, commands, hotspots, architecture decisions and known risks, kept across increments; S01 creates or updates it |
| GitHub | Story issues with `status:*` labels, PRs, and `<!-- factory:… -->` markers in their bodies and comments |

## Working on the factory itself

While a target is active, the factory never modifies its own repo (rule S3). To change the factory:

1. **Deactivate the target:** delete the two gitignored files `.factory-local/target.json` and `.claude/settings.local.json`. `python scripts/factory.py target show` should then say there is no active target.
2. Follow [CLAUDE.md](CLAUDE.md): one task from the plan or roadmap per branch `task/<id>-<slug>`, a PR titled `[<id>] …`, and you merge it.
3. Run the checks:
   ```
   python -m unittest
   python -m ruff check
   ```
   Code in `scripts/` uses the standard library only, `pathlib` for paths, and argument lists for subprocesses.
4. Set the target again in your terminal (`python scripts/factory.py target set <path>`) before the next factory command.

## Documents

The full index, and which document is the source of truth for what, is in [docs/README.md](docs/README.md).

- [01 — Requirements](docs/01-factory-requirements.md): what the factory must do
- [02 — Architecture](docs/02-factory-architecture.md): how it is built
- [03 — Implementation plan](docs/03-factory-plan.md): tasks T0.1–T5.4
- [04 — Task Tracker test plan](docs/04-task-tracker-test-plan.md): the runbook that proves success criteria 1–8
- [05 — Roadmap M6–M9](docs/05-roadmap-m6-m9.md): tasks T6.1–T9.9
- [Progress and milestone demos](docs/progress.md)
- [Task log](docs/task-log.md), [backlog](docs/backlog.md) and [architecture decision records](docs/adr/)
- [Stations](stations/) and their rules ([_rules.md](stations/_rules.md))
- [Templates](templates/README.md): what the factory writes into a target repo
