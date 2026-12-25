# Backlog

| | |
|---|---|
| **Status** | Living record, updated by the PR that adds, changes or resolves an item |
| **Scope** | Known gaps, unresolved issues, deferred work and accepted limitations, from M6 onwards, plus the earlier findings the M6–M9 roadmap assigned to tasks |
| **Related** | [task-log.md](task-log.md) (what each task decided), [05-roadmap-m6-m9.md](05-roadmap-m6-m9.md) (specifications), [progress.md](progress.md) (milestone records) |

This is the backlog that [03-factory-plan.md](03-factory-plan.md) §5 refers to ("new findings go to a `docs/backlog.md`").

**Items.** Each has:
- an ID (`B-NN`), which is never reused;
- a source;
- a verification status:
  - **verified**: stated in a merged PR, a committed document, the code, or a test;
  - **analysis**: identified from the committed station text but not yet decided;
  - **observed**: seen once, not yet reproduced by a test;
- an owner: the task named by the roadmap or a decision, or **unassigned**;
- a state: **open**, **resolved** (with the PR that resolved it), or **accepted** (a known limitation, kept on purpose).

**Rules.**
- An item is never deleted; it is marked resolved or accepted.
- Recording an item here does not decide it. Decisions are made in the owning task and recorded in [task-log.md](task-log.md).

---

## T6.5: station wiring

### <a id="b-01"></a>B-01 Walking-skeleton story: its commands are unapproved until its PR merges
- **What:** `verify run` runs only the commands in `.factory/config.json` on the default branch on `origin`. On a project's walking-skeleton story, the commands are first set on the story branch, so `verify run` reports them as unapproved until that PR is merged.
- **Source:** [PR #36](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/36), "Impact for T6.5". The PR suggests, as an example only, letting the skeleton story's evidence follow its merge.
- **Status:** verified · **Owner:** T6.5 · **State:** resolved by [PR #44](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/44): the command is pending, not run before the merge, and S12 runs it on the default branch afterwards (decision 4 in [task-log.md](task-log.md#t65-stations-s09s11-use-the-verification-engine))

### <a id="b-02"></a>B-02 S10/S11 stop fail-closed until the stations run the engine
- **What:** `verdict check` requires the AC-to-test map, but no station runs `verify run` or `verify map` yet. On a live target, S10 reports `INVALID` and stops with `factory:needs-human`. This was accepted for the interval between T6.2 and T6.5.
- **Source:** [PR #37](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/37), "Interim effect until T6.5 (accepted)"; approved at `12c41339#617` (see [task-log.md](task-log.md#t62-deterministic-ac--test-mapping))
- **Status:** verified · **Owner:** T6.5 · **State:** resolved by [PR #44](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/44): S09 runs `verify run` and S10 runs `verify map`

### <a id="b-03"></a>B-03 Bookkeeping commits move the branch head past the evidence
- **What:** `pr render` and `pr check` require the evidence to be for the story branch's head on `origin`, and `pr render` reads the traceability rows from the diff at the evidence commit. [S11](../stations/S11-pr.md) commits the traceability rows and a `.factory/log.md` line after opening the PR (steps 5–6). That moves the head past the evidence, so `pr render`/`pr check` must run after that commit, with `verify run`/`verify map` run again.
  - **Analysis, 2026-10-21:** [S09](../stations/S09-test.md) also commits a `.factory/log.md` line after running the commands (steps 5–6).
  - **Analysis, 2026-10-21:** the traceability row names the PR number, which exists only once the PR is open.
- **Source:** [PR #38](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/38), "Not in this PR"; the station files
- **Status:** verified (the S11 ordering); analysis (S09, and the PR-number dependency) · **Owner:** T6.5 · **State:** resolved by [PR #44](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/44): S09 commits before `verify run`; S11 records the evidence and the map again after its traceability commit (decision 1)

### <a id="b-04"></a>B-04 The rendered PR body versus an attribution footer: unresolved
- **What:**
  - **Verified:** `pr check` compares an open PR's whole body with a fresh render. Anything appended after rendering, "such as an attribution line", makes `pr check` fail; T6.3 intends this, since the template is factory-owned. This is PR #38's Limitation 6.
  - **Observed:** the Claude Code sessions that build this factory are instructed by their environment, not by a rule in this repository, to end the pull-request descriptions they create with an attribution line.
  - **The conflict:** once S11 opens story PRs with `pr render` output, the two can conflict for story PRs.
- **Source:** [PR #38](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/38), "Limitations" item 6; the conflict was raised on 2026-10-21 (`c878c238`)
- **Status:** verified (the `pr check` behaviour); observed (the attribution instruction) · **Owner:** T6.5 · **State:** resolved by [PR #44](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/44): the attribution line is part of `templates/pr.md` (decision 2)

### <a id="b-05"></a>B-05 S09's stuck path fills the PR template by hand
- **What:**
  - **Verified:** the roadmap's T6.5 requires a station lint that "checks that S09–S11 contain no hand-written gate results". [S09](../stations/S09-test.md)'s **Stuck** stop condition (step 2) tells the model to fill `templates/pr.md` by hand, where "every gate shows its real result".
  - **Verified:** `pr render` refuses to render without an S10 verdict, so it cannot produce that draft PR as it stands.
- **Source:** analysis of the committed station text and of [PR #38](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/38) ("`render` refuses … a missing verdict"), 2026-10-21
- **Status:** analysis · **Owner:** T6.5 · **State:** resolved by [PR #44](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/44): `pr render --stuck` (decision 3)

### <a id="b-06"></a>B-06 S11 step 1 changes the branch head and re-runs the commands by hand
- **What:** [S11](../stations/S11-pr.md) step 1 merges new default-branch commits into the story branch and then re-runs the commands by hand. With the verification engine, that merge commit makes the evidence, the map and the verdict stale.
- **Source:** analysis of the committed station text, 2026-10-21
- **Status:** analysis · **Owner:** T6.5 · **State:** resolved by [PR #44](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/44): new default-branch commits send the story back to S09 (decision 1)

### <a id="b-07"></a>B-07 Where "rule H1 is enforced by code wherever it can be"
- **What:** T6.5's acceptance criterion "Rule H1 is enforced by code wherever it can be" does not say which code paths must enforce it.
- **Source:** [05-roadmap-m6-m9.md](05-roadmap-m6-m9.md), T6.5 acceptance criteria; analysis, 2026-10-21
- **Status:** analysis · **Owner:** T6.5 · **State:** resolved by [PR #44](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/44), as proposed there for review: the station lint, and `factory.py pr` refusing a story PR body that is not the render

## Handed on by T6.5

### <a id="b-26"></a>B-26 The stations capture no test report, so a unit-only AC may not map
- **What:** S09 runs `verify run` without `--report`, because nothing records which report file a target's test command writes. With a runner whose default output lists no passing test by name (Vitest's default reporter), a test that passed has no result in the map. An AC covered only by such tests is `missing`, and the verifier's `pass` for it is `INVALID`, which stops S10 for the human. An AC that also has an end-to-end test listed by name is not affected.
  - **Verified, 2026-10-22** (Vitest 5.0.2 as installed in Task Tracker, from its source; no tests were run): with no reporter configured, Vitest uses `minimal` when `std-env` detects an AI agent (for example `CLAUDECODE` or `AI_AGENT`, which `verify run` passes on to the commands) and `default` otherwise. Neither prints a passing test by name. Its `json` reporter writes the jest-style report that `verify map` already reads.
  - **Analysis, 2026-10-22:** none of the 62 tagged ACs in Task Tracker's history is unit-only, so this has not stopped a story there yet.
- **Source:** [PR #37](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/37), "Limitations" 1 and 2 (T6.2); the T6.5 station text
- **Fix (factory side):** an optional `test_reports` list in `.factory/config.json`, read only from the approved config. `verify run` captures those reports with no station naming them, accepts only fresh, readable ones, and does not accept the evidence when the tests passed without them (architecture §5.3, §4.4). Merged in [PR #45](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/45) on 2026-10-22.
- **Target side (Task Tracker):** [Task Tracker PR #31](https://github.com/Nandan-krishnamurthy/task-tracker-factory-test/pull/31), merged on 2026-10-22, sets Vitest's reporters to `default` plus `json` with `outputFile` `reports/vitest.json` (gitignored), and lists `reports/vitest.json` in `test_reports`. The report is not under `test-results/`, because Playwright clears that folder at the start of its run, which `npm test` starts right after Vitest. Any other target that needs a report sets up its own (architecture §5.3).
- **Verified end to end, 2026-10-22,** on the throwaway [Task Tracker issue #32](https://github.com/Nandan-krishnamurthy/task-tracker-factory-test/issues/32) (no `factory:story` label or marker, now closed as not planned), with one unit-only test, `#32 AC1`. `verify run` captured `reports/vitest.json` from the approved config (`configured: true`, `origin/main@dcbe6e7`), `verify check` returned OK, and `verify map` mapped AC1 to `passed` from that report.
- **Status:** verified (the limitation, the Vitest behaviour and the fix) · **Owner:** unassigned · **State:** resolved by [PR #45](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/45) (factory side) and [Task Tracker PR #31](https://github.com/Nandan-krishnamurthy/task-tracker-factory-test/pull/31) (target side)

### <a id="b-27"></a>B-27 A stuck rework leaves a ready PR ready
- **What:** `factory.py pr --draft` makes a PR a draft only when it creates it; an existing PR keeps its state. When a story gets stuck during rework, its PR is already ready for review, so the stuck path updates its body (which states the failures) but does not make it a draft, as rule H2 asks.
- **Source:** `factory.py pr --help` ("an existing PR keeps its state"); the S09 stuck path, unchanged in this respect by T6.5
- **Status:** analysis · **Owner:** unassigned · **State:** open

## Handed on by T7.1

### <a id="b-34"></a>B-34 An ID dropped at Gate A, or deleted from the record files, can be reused
- **What:** S05 revision mode moves a dropped requirement or story to `## Out of scope`, as a plain bullet. A dropped story also loses its `### STORY-###` heading, so that `issues sync` does not create its issue.
  - **The finding:** with T7.1's first design (D2: only `- **REQ-###**` bullets and `### STORY-###` headings allocate), a dropped ID was no longer allocated. When it was the highest, the next increment handed it out again, with only a warning. This was reproduced on PR #50's head `24e59be`: REQ-005 and STORY-003 dropped at Gate A gave `REQ-005 STORY-003`, where `main` at `5c2e9a7` gave `REQ-006 STORY-004`.
  - **Resolved** by [PR #50](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/50) (Option 1, before merge): every ID named anywhere in `02-requirements.md` or `05-stories.md` is allocated, in the working tree and at every Planning PR's head commit. The tests are in `GateADropRegressionTest`.
  - **What remains (accepted):** T7.1 reads only a Planning PR's final head and the two record files. An ID that is deleted from both record files altogether, instead of being moved to `## Out of scope` as S05 requires, can still be handed out again. It then shows as a warning while any other file still mentions it. Closing this would mean reading every commit of each Planning PR.
- **Source:** T7.1 design discussion (`34ce5c38#146`–`#165`); the pre-merge review of PR #50 (`34ce5c38#646`), and the human's choice of Option 1 (`34ce5c38#739`); [task-log.md](task-log.md#t71-id-allocation-from-structured-sources-only)
- **Status:** verified · **Owner:** T7.1 · **State:** **resolved** by PR #50 (on merge); the remaining deletion case is listed under Accepted limitations

## Specification gaps

### <a id="b-08"></a>B-08 Q6 scope: the story contract declares no areas
- **What:** the roadmap's T6.3 asks for Q6 to check the files touched "against the story's declared areas". The story contract has no areas field. By the T6.3 decision, Q6 reports "Not checked: the story contract declares no areas" with the files touched, so scope stays a reviewer judgement. The roadmap's T7.4 also relies on per-story "declared files".
- **Source:** [PR #38](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/38), "Q6 roadmap gap"; decision `12c41339#927` (see [task-log.md](task-log.md#t63-deterministic-pr-body-pr-render--pr-check))
- **T7.4 (decision P-A):** stories may now declare the files they expect to change, with estimated changed lines (`- Files: <path> (~<lines>), …` in `05-stories.md`). `plan check` uses them for the plan-time size check. The issue body is unchanged by decision, and `pr render` does not read the bullet, so Q6 still reports "Not checked". Wiring Q6 to the declared files would change the issue-body and PR-body contracts, which P-A kept out of T7.4.
- **Status:** verified · **Owner:** unassigned (T7.4 delivered the declared files; Q6 itself is not assigned to any task) · **State:** open

## Guard gaps

The roadmap assigns the M4 guard gaps to T9.5. Its T9.5 Build lists `git clone` outside the target, the `/tmp` mapping and computed verbs. B-10, B-11, B-14, B-15 and B-45 (B-28's optional guard block) are not named in T9.5's Build, so whether they belong to T9.5 is a scope decision for that task. B-28 itself was resolved by a standalone task before T8.1. Milestone SR ([ADR-0007](adr/0007-security-reliability-milestone-sr.md)) assigns the guard findings of the 2026-11-04 audit to its own tasks without changing the owners below: see [Security and reliability audit](#security-and-reliability-audit-2026-11-04-milestone-sr).

### <a id="b-09"></a>B-09 Computed arguments are not analysed
- **What:** for example `gh pr $(echo merge) 5`.
- **Source:** [PR #27](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/27), "Still open"; [PR #36](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/36), "Known gaps left for T9.5"; [05-roadmap-m6-m9.md](05-roadmap-m6-m9.md), open-findings table and T9.5
- **Status:** verified · **Owner:** T9.5 · **State:** open

### <a id="b-10"></a>B-10 Variables are not substituted
- **What:**
  - Bash assignments are not tracked, for example `B=main; git push origin $B`. PowerShell assignments are tracked.
  - Variables inherited from the environment are not resolved, for example `gh pr $VERB 5`.
- **Source:** [PR #27](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/27), "Still open"; [PR #36](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/36), "Known gaps left for T9.5"
- **Status:** verified · **Owner:** T9.5 (by the T6.1 decision; not named in T9.5's Build) · **State:** open

### <a id="b-11"></a>B-11 Indirect execution is not analysed
- **What:** npm and make scripts, `./script.sh`, `python file.py`, git aliases from config files, `find -exec`. Because `verify run` runs only approved, human-merged commands, exploiting these through it needs a merged config change or project code.
- **Source:** [PR #36](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/36), "Known gaps left for T9.5"
- **Milestone SR (2026-11-06):** the evidence side, an approved command whose definition a branch changes, is [B-74](#b-74) (audit N18), owned by SR4.5 ([06-remediation-sr.md](06-remediation-sr.md#sr45-changed-command-definitions)). This item stays here, with release gate RG-F ([ADR-0007](adr/0007-security-reliability-milestone-sr.md)).
- **Status:** verified · **Owner:** T9.5 (by the T6.1 decision; not named in T9.5's Build) · **State:** open

### <a id="b-12"></a>B-12 `git clone` into a folder outside the target is not blocked
- **What:** the guard did not block a `git clone` outside the target, although later file writes there were blocked.
- **Source:** [progress.md](progress.md), M4 "Follow-ups from the sandbox run" item 3; [05-roadmap-m6-m9.md](05-roadmap-m6-m9.md), open-findings table and T9.5
- **Status:** verified · **Owner:** T9.5 · **State:** open

### <a id="b-13"></a>B-13 Git Bash's `/tmp` is treated as outside the allowed areas
- **What:** Git Bash maps `/tmp` to the user's temp folder, which is an allowed area, but the guard treats `/tmp` as outside.
- **Source:** [progress.md](progress.md), M4 observations ("noted in #28"); [05-roadmap-m6-m9.md](05-roadmap-m6-m9.md), open-findings table and T9.5
- **Status:** verified · **Owner:** T9.5 · **State:** open

### <a id="b-14"></a>B-14 Bash writes outside the factory repo with no active target
- **What:** with no active target, the guard blocked a direct file write to a folder outside the factory repo and scratch area, but `mkdir`, `cp` and a Python script run through Bash wrote to that same folder without being blocked.
- **Source:** observed on 2026-10-21 in session `c878c238`, during the roadmap recovery (`c878c238#1424` onwards)
- **Milestone SR (2026-11-06):** the same gap in target mode is [B-79](#b-79) (audit N23), owned by SR1.8. This item covers the no-target mode only, and its owner is unchanged.
- **Status:** observed, not reproduced by a test · **Owner:** unassigned (likely T9.5; not named in its Build) · **State:** open

### <a id="b-15"></a>B-15 Credentials are not stripped from the environment of configured commands
- **What:** the commands `verify run` executes inherit the environment, including any credentials in it.
- **Source:** [PR #36](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/36), "Known gaps left for T9.5" ("out of scope for this PR")
- **Widened by the second review of PR #56 (F1, 2026-10-30):** this is part of a wider risk: **code the model writes, which the factory then runs, outside the guard and as the user**. That covers test code in `verify run`, hooks committed to the repository, and package scripts. Shown in that review:
  - `gh.run_command_line` passes `env=None`, so the configured commands inherit the whole environment;
  - `guard.decide` allows writing `.git/hooks/pre-commit` and `.git/config`.
- **Plan, E3 (PR B; approved structure, `097efb85#1384`):** run `verify run`'s commands with a cleaned environment:
  - remove `GH_TOKEN`, `GITHUB_TOKEN`, `GH_ENTERPRISE_TOKEN`, `GITHUB_ENTERPRISE_TOKEN`, `GIT_ASKPASS`, `SSH_ASKPASS` and `SSH_AUTH_SOCK`;
  - point `GH_CONFIG_DIR` at an empty temporary folder;
  - set `GIT_CONFIG_GLOBAL` to an empty file and `GIT_CONFIG_NOSYSTEM=1`;
  - set `GCM_INTERACTIVE=never` and `GIT_TERMINAL_PROMPT=0`.
- **Acceptance criteria (proposed):**
  1. A fake runner sees none of the removed variables, and every override.
  2. `gh auth status` run inside `verify run` reports not logged in (skipped without `gh`).
  3. Nothing that ran before E3 stops running, except what needs those credentials.
- **Limit, stated plainly:** this is a speed bump, not isolation. Code running as the user can still reach the operating system's credential store directly. The full answer is [B-49](#b-49): a bot identity without merge permission, and a sandbox.
- **Before T8.1?** Yes: E3 is one of E0–E3, which come before T8.1's sandbox demonstrations, with their limits documented (D3).
- **E3 implemented in PR B, [#58](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/58) (merged 2026-10-30T16:49:05Z, merge commit `f006ac0`):**
  - **The cleaned environment:** `verify run` gives every approved command `evidence.verification_env`:
    - the listed variables removed;
    - any other variable named like a secret removed (`TOKEN`, `SECRET`, `PASSWORD`, `CREDENTIAL`, `API_KEY`, `PRIVATE_KEY`, `ACCESS_KEY`);
    - inherited command-line git config removed (`GIT_CONFIG_COUNT`/`KEY_n`/`VALUE_n`/`PARAMETERS`, `GIT_CONFIG`);
    - the overrides above set.
  - **No silent inheritance:** `gh.run_command_line` now requires an environment.
  - **Tests** (`tests/test_verification_env.py`):
    - a fake runner sees the cleaned environment for every command (criterion 1);
    - live on this machine, where `gh` is logged in and git has a credential helper: `gh auth status` reports not logged in, no helper or global/system config is read, and `git credential fill` gives nothing (criterion 2);
    - the full suite passes (criterion 3).
  - **Limit:** see [ADR-0006](adr/0006-threat-model-typed-commands-and-executed-code.md).
- **Review of PR #58 (2026-10-30), fixed before merge:**
  - **G2:** the commands run inside the target, whose own `.git/config` could still name a credential helper or an askpass program. `verification_env` now resets `credential.helper` and `core.askPass` as command-line git config, which outranks it. Test: a planted fake of each answers when only global and system config are isolated, and stays silent in the cleaned environment.
  - **G3:** names such as `GITHUB_PAT`, `GH_PAT`, `MYSQL_PWD`, `SMTP_PASS`, `NPM_AUTH`, `SONAR_LOGIN` and `STRIPE_KEY` passed the filter. Now removed:
    - whole-word `PAT`, `PWD`, `PASS`, `AUTH`, `LOGIN` and `KEY` names, and `NETRC` and `PASSPHRASE`;
    - any value in a GitHub token format, whatever the name;
    - a URL with a password in it, in the form `scheme://user:password@…` only (corrected after merge: finding 2 below).

    `GIT_AUTHOR_*`, `PATH` and the shell's `PWD` are kept. Each category has a test that compares names only. The strategy is unchanged: **no strict allow-list** (the human's decision, 2026-10-30).
- **Still exposed, documented in [ADR-0006](adr/0006-threat-model-typed-commands-and-executed-code.md) (G5, G6), not fixed:**
  - **S01's baseline** (`install`, `build`, `lint`, `typecheck`, `test`) runs through commands the station types, with the user's **full** environment: [B-50](#b-50).
  - **Model-written code can still:**
    - use the user's SSH keys to push (to `main` too, while it has no branch protection, [B-24](#b-24));
    - read credentials in `~/.netrc` or `~/.git-credentials`;
    - reach the operating system's credential store, or start git with a helper of its own;
    - read a secret in a variable whose name and value match no rule.

  **E3 is not complete credential isolation.**
- **Second adversarial review of PR #58 (2026-10-30), recorded after merge. Open follow-ups, not blocking, not fixed:**
  - **Finding 2 (low, confirmed): the URL value rule is narrower than the documents said.** It matches only `scheme://user:password@…`. These are kept:
    - a URL with an empty user name (`postgres://:pw@host`);
    - a token in the user name's place (`https://TOKEN@host`).

    ADR-0006 and this item said "any URL with a password". ADR-0006's "Corrections after acceptance" and the G3 bullet above now say what is matched.
    - **Candidate:** widen the pattern to those two forms.
    - **When:** E3 code work, with the rest of this item. Not PR C, which is the guard.
  - **Finding 4 (low, confirmed): what the filter does not recognize.**
    - legacy 40-character hexadecimal GitHub tokens;
    - other providers' token formats (GitLab, AWS);
    - a GitHub token glued after `_`, with no word boundary before it;
    - variables that point to a credential file (`KUBECONFIG`, `PGPASSFILE`), like `~/.netrc` above.

    One harmless false positive: `TOKENIZERS_PARALLELISM` is removed. This is the remainder of having no strict allow-list (P-1).
    - **When:** with the rest of this item and [B-49](#b-49). Accepting it as a limitation is the human's decision.
- **Stays open:** E3 is a speed bump, not isolation. Code running as the user can still reach the credential store; that remainder is [B-49](#b-49). Closing this item is the human's decision.
- **Status:** verified (the inherited environment; E3, by the tests above) · **Owner:** PR B, before T8.1 (the human's decision D3/D4, `097efb85#1384`; PR B authorized in `097efb85#1670`) · **State:** open

### <a id="b-28"></a>B-28 The approved config's trust root is a local ref that can be repointed
- **What:** "approved" means `.factory/config.json` on the default branch on `origin` (ADR-0004). `verify run` finds that commit through the clone's **local** refs: `evidence.default_ref` reads the symbolic ref `origin/HEAD`, and `evidence.approved_config` reads the config at the local remote-tracking ref it names (`origin/main`). Both are plain local refs. The guard allows the commands that repoint them (checked with `guard.decide` on 2026-10-22):
  - `git -C <T> remote set-head origin story/27-x`
  - `git -C <T> update-ref refs/remotes/origin/main HEAD`
  - `git -C <T> symbolic-ref refs/remotes/origin/HEAD refs/remotes/origin/story/27-x`
  - **Also allowed** (checked with `guard.decide` on 2026-10-23): `git -C <T> remote set-url origin <url>` and `git -C <T> config remote.origin.url <url>`. `origin` can then name another repository, so `git ls-remote origin` is not authoritative by itself; the GitHub API for the repository recorded with the target is.
  - **Not only through the guard:** `verify run` runs the approved test command with bash, outside the guard, so the story branch's test code can also run these commands. A guard block (criterion 6 below) cannot be the main fix.
- **Risk:** after any of these, the story branch's own config is treated as approved. Its `commands.*` would run and pass `verify check` as approved, and its `test_reports` would be read as trusted, bypassing ADR-0004's rule that only commands a human merged may run. The same refs also decide `config_source`, `unapproved`, `pending`, the base of `verify map`'s diff, and `pr render`'s diff base and its `limits.max_diff_lines` and `ci_required`. The guard still vets every command, so this does not by itself open a merge path. In contrast, the story branch's head is already taken from the remote (`git ls-remote`, `evidence.remote_head`).
- **Expected behaviour:** the approved config comes from an authoritative default-branch head: the default branch and its commit as GitHub reports them, never from what local refs say. Local ref changes cannot change what is approved, and anything that cannot be confirmed fails closed.
- **Proposed acceptance criteria** (for the owning task to confirm; not decided):
  1. The default branch's name and head commit come from the remote (`git ls-remote --symref origin HEAD` or `refs/heads/<D>`, or the GitHub API), not from `refs/remotes/origin/*`. The name must match `default_branch` in that config, or nothing runs.
  2. The approved config is read from that exact commit. If the commit is not in the clone, it is fetched; if it still cannot be read, nothing runs.
  3. Repointing `origin/HEAD` (`remote set-head`, `symbolic-ref`) or the remote-tracking default branch (`update-ref`) changes neither the commands that run nor the reports that are read. One regression test for each of the three commands above, plus one for a forged `refs/remotes/origin/main` that points at a commit that is not on the remote.
  4. `config_source` records the authoritative commit, and `verify check`, `verify map`, `verdict check` and `pr render` reject evidence whose `config_source` is not a commit of the remote default branch.
  5. The remote cannot be reached, or its answer cannot be parsed: fail closed, with the reason, and nothing runs.
  6. Optional defence in depth: the guard blocks rewriting `refs/remotes/origin/*` and `remote set-head` in the target.
  7. Unit tests use fakes, with no network; Windows Git Bash and PowerShell, like the rest of the engine.
- **Source:** found during the review of B-26 ([PR #45](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/45)), 2026-10-22: the code paths above and a `guard.decide` check of the three commands; the `remote set-url` check, 2026-10-23
- **Standalone task, 2026-10-28:** the human sequenced B-28 as a standalone hardening task before T8.1 (`097efb85#173`, 2026-10-28T10:52:41Z). [PR #56](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/56) proposes the criteria above as decided, and records the design as [ADR-0005](adr/0005-approved-config-from-github.md) ([task-log.md](task-log.md#b-28-approved-config-from-github-not-local-refs)). For each proposed criterion:
  1. **Met, via GitHub's API rather than `ls-remote`.** The default branch's name and head come from GitHub for the repository `/factory-target` recorded (`repos/<R>`, `git/ref/heads/<D>`). The config's `default_branch` and `repo` must match, or nothing runs. `ls-remote` was not used for this because it follows the `origin` URL, which `set-url`, `remote.origin.url` and `insteadOf` can change. The clone's `origin` must still be the recorded repository (`check_origin`), because `remote_head` and `fetch` use it. **Review fix (B2):** the story branch's head now comes from GitHub's API too (`remote_head`), not from `ls-remote`: the review showed that a `core.sshCommand` in the clone's config makes `ls-remote` answer from another repository while `check_origin` still passes. `check_origin` remains as a consistency check only.
  2. **Met.** The config is read through GitHub's contents API at that exact commit. `verify map` and `pr render` need the commit in the clone for their diffs, so they fetch it by its SHA if it is missing, and otherwise nothing runs.
  3. **Met.** Real-git regression tests cover `update-ref`, `remote set-head`, `symbolic-ref`, a forged `origin/main` not on the remote, and also `git replace` and grafts, which the design found to have the same effect. The factory's git now ignores replace refs and grafts.
  4. **Met.** `config_source` is `<branch>@<full SHA>`. `verify check`, `verify map`, `verdict check`, `pr render` and `pr check` reject a source that is not the head of GitHub's default branch or an ancestor of it (GitHub's compare API), and evidence recorded before B-28 ("run `verify run` again"). **Review fix (B1):** an ancestor counts only while every `commands.*` entry and `test_reports` in its config are still the head's (`superseded`). The review showed that, before this fix, evidence recorded before a merge changed the approved commands passed every consumer.
  5. **Met.** Every GitHub failure, malformed answer or mismatch, a missing config and an unfetchable commit: nothing runs or is accepted, and the reason is stated.
  6. **Not done** (optional): the guard is unchanged; see [B-45](#b-45).
  7. **Met.** Unit tests use fakes with no network; the real-git tests use a throwaway local clone and contact no remote.
- **Adversarial review, 2026-10-28:** two merge blockers, fixed in PR #56 before merge (2026-10-30), and complete:
  - **B1:** superseded evidence was still accepted after the approved commands changed;
  - **B2:** the clone's git config could fake the story branch's head through `core.sshCommand`.

  Three further findings are recorded as [B-46](#b-46), [B-47](#b-47) and [B-48](#b-48). The review's other notes are in [task-log.md](task-log.md#b-28-approved-config-from-github-not-local-refs).
- **Second adversarial review, 2026-10-30** (of `d7b4233`): merge recommended, with four findings.
  - **F2:** branch names are now checked against git's ref rules before any request, because GitHub resolves `..` in a path.
  - **F3:** the commit-type and `commands.install` checks now have tests.
  - **F4:** a 404 is a missing branch only in a reachable repository.

  F2–F4 are fixed in PR #56 and **complete** (merged as `d666b6f`). **F1** widens [B-46](#b-46) and [B-15](#b-15), and adds [B-49](#b-49). The human's decisions D1–D4 are in [task-log.md](task-log.md#b-28-approved-config-from-github-not-local-refs).
- **Third adversarial review, 2026-10-30** (of `2ae32c0`): merge recommended.
  - **T1**, the guard allowing writes to `.factory-local/target.json`, is added to [B-46](#b-46).
  - **T2, T4, T5 and T6** are added to [B-45](#b-45), and **T3** to [B-48](#b-48).
  - PR #56 was merged by the human (`d666b6f`).
- **Status:** verified (the commands are allowed, and the code reads local refs; the fix, by `tests/test_config_source.py`) · **Owner:** standalone hardening task before T8.1 (the human's decisions of 2026-10-23 and 2026-10-28) · **State:** **resolved** by [PR #56](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/56), merged 2026-10-30T06:28:17Z, merge commit `d666b6f`; what remains is [B-45](#b-45), and the follow-ups B-46 to B-49

### <a id="b-45"></a>B-45 What B-28 left: an optional guard block, and the clone's own object store
- **What:**
  - **The guard still allows repointing the remote-tracking refs** (`update-ref refs/remotes/origin/*`, `remote set-head`, `symbolic-ref refs/remotes/origin/HEAD`, `remote set-url`). B-28 no longer reads any of them, so they change nothing the factory trusts. Blocking them in the target would only be defence in depth (B-28's optional criterion 6), and the project's test code would not pass through the guard anyway.
  - **Objects already in the clone are not re-hashed when git reads them.** A rewritten loose object, pack or commit-graph file in the target's `.git` could change what a local diff shows (`verify map`, `pr render`). Replace refs and grafts are ignored since B-28, and the approved config itself is read from GitHub, so neither is affected. Candidates: take the diff from GitHub's compare API, or verify the objects involved.
  - ~~**An older approved config is still accepted.**~~ **Resolved in PR #56 before merge** (review finding B1): evidence from an older commit of the default branch now counts only while its `commands.*` and `test_reports` are still the head's (`evidence.superseded`).
- **Source:** the B-28 design and its probes (git 2.52, 2026-10-28); [ADR-0005](adr/0005-approved-config-from-github.md), "Not decided here"; [S11](../stations/S11-pr.md) step 1
- **From the third adversarial review of PR #56 (2026-10-30)** (low or info; none blocks; not fixed):
  - **T2:** `approved_config` builds the default branch's API path without encoding it, and checks the name only with the narrower `is_branch_name`, which allows a segment such as `./x`. The name comes from GitHub, and a resolved answer fails the exact-ref check, so it already fails closed. Candidate: one shared helper for both lookups (`is_git_branch_name` and encoding by segment).
  - **T4:** called on its own, `remote_head` would report a branch 404 as "missing branch" for a token that can see the repository but not its contents. Today every consumer calls `approved_config`, which reads contents, first. Candidate: state that precondition, or pass `Approved` in.
  - **T5:** branch names that differ only in Unicode normalization (NFC or NFD) would look like a missing branch. This still fails closed, and story branches are ASCII (`ensure._STORY_BRANCH`).
  - **T6:** `tests/test_evidence.ApprovedOnGitHub` does not decode encoded branch names. A future test with special names through it would quietly get a 404; `NormalizingGitHub` does decode.
- **Status:** analysis · **Owner:** T9.5 for the guard block (a scope decision for that task); unassigned for the rest · **State:** open

### <a id="b-46"></a>B-46 A repository's own git config can make git run programs, outside the guard
- **What:** settings in the target's `.git/config` make git start programs that the guard never sees, because the guard vets the command typed, not what git starts:
  - `core.sshCommand` runs on any `fetch`, `ls-remote` or `push` over ssh;
  - `core.fsmonitor` runs on `git status`;
  - credential helpers run on network calls over HTTPS.
- **Shown on 2026-10-28:**
  - `guard.decide` allows `git -C <T> config core.sshCommand …`;
  - a `core.sshCommand` set that way ran when the factory's own `git ls-remote` ran, and answered from a local fake repository.
- **Where git still starts such programs:**
  - the factory's own git calls, outside the guard: `local_commit`'s `fetch` and `verify run`'s `git status`;
  - the stations' `git fetch`, `git push` and `git status`, which go through the guard as text.

  After B-28's review fix, no fact the factory trusts comes from these calls.
- **Risk:** a configured program can run any command, for example `gh pr merge`, which the guard would block if typed. Not demonstrated: no merge was attempted. Related to [B-11](#b-11) (indirect execution, "git aliases from config files"), which names none of these settings.
- **Before T8.1?** Recommended. T8.1 runs stations unattended between gates, and its acceptance criterion "the runner can't merge (the guard is still active)" rests on the guard seeing every command. This is the human's decision, like B-28's. Candidates:
  - the factory's git calls set the risky settings to safe values (`-c core.fsmonitor=false -c core.sshCommand=ssh`, no repository credential helper);
  - the guard refuses `git config` writes of program-valued keys in the target;
  - `doctor` fails on them.
- **Source:** the adversarial review of PR #56 (finding D1, 2026-10-28), with its `core.sshCommand` proof of concept and the `guard.decide` check
- **Expanded by the second review of PR #56 (F1, 2026-10-30):** the candidates above are a short block-list and do not cover enough. With a target active, `guard.decide` also allows:
  - `git config core.hooksPath`, `include.path` and `filter.<x>.clean`;
  - writing `<T>/.git/hooks/pre-commit`, and writing `<T>/.git/config` directly.

  Commands such as `cp` and `mv`, and interpreter code, are not checked for write destinations at all ([B-14](#b-14)). Hooks committed in the repository (for example `core.hooksPath=.husky`) run code the model can edit whenever a station runs `git commit`.

  This item covers **commands the model types**. Code the model writes and the factory runs is [B-15](#b-15) and [B-49](#b-49).
- **Human decisions** (`097efb85#1384`, 2026-10-30):
  - **D1 is option (b), with safeguards:**
    - hooks are disabled for every git operation the factory controls;
    - attempts to change the hook configuration are blocked;
    - `doctor` detects and clearly reports active hooks;
    - real-git tests prove that hooks cannot run during the factory's own operations;
    - the documentation states that this does not fully protect against model-written code that runs git by itself during verification.
  - **D2:** `local_commit`'s fetch is removed, and the factory stops with "run `git fetch origin`".
- **Plan, E2 (PR B):**
  - **`Git._env`:** add `core.hooksPath` pointing at a path that cannot exist, and `core.fsmonitor=false`, through `GIT_CONFIG_COUNT`. Existing entries are kept and the new ones appended.
  - **`local_commit`:** no fetch.
  - **Acceptance criteria (proposed):** in a throwaway repo, an executable hook (`pre-commit`, `post-checkout`, `post-merge`) and an fsmonitor script never run during the factory's own `status`, `switch`, `pull` or `diff` (a marker file stays absent), and the factory makes no network git call in the evidence path.
- **Plan, E1 (PR C):**
  - **`guard._check_write_path`:** block writes under `<T>/.git/`. New destination checks for `cp`, `mv`, `install`, `ln`, `rsync` and `sed -i`, and `.git/hooks`/`.git/config` flagged in interpreter code.
  - **`guard._check_git`:** block every `git config` write in the target (no station needs one), and block program-running keys in `-c` and `--config-env`:
    - `core.hooksPath`, `core.fsmonitor`, `core.sshCommand`, `core.editor`, `core.pager`, `core.askPass`;
    - `include.*path`, `filter.*`, `diff.*.command`/`textconv`, `diff.external`, `merge.*.driver`;
    - `credential.*helper`, `gpg.*program`, `sequence.editor`, `protocol.*allow`, `url.*insteadOf`;
    - `remote.*.uploadpack`/`receivepack`, `init.templateDir`.
  - **Hook-running git commands typed by the model:** per D1(b), these must run with hooks disabled.
  - **`guard._check_command`:** block git's program variables, whether set as a prefix, through `export`/`env`, or as `$env:`: `GIT_SSH_COMMAND`, `GIT_SSH`, `GIT_PROXY_COMMAND`, `GIT_EXTERNAL_DIFF`, `GIT_ASKPASS`, `SSH_ASKPASS`, `GIT_EDITOR`, `GIT_SEQUENCE_EDITOR`, `GIT_PAGER`, `GIT_EXEC_PATH`, `GIT_TEMPLATE_DIR`, `GIT_CONFIG_*`. Also block `--template`.
  - **`doctor`:** report these keys in the target's local config, and active hooks.
  - **Acceptance criteria (proposed):**
    1. Each case from the review is blocked.
    2. Every `git` and `gh` command line in `stations/*.md` still passes the guard.
    3. One `doctor` fixture per key, and one for an active hook.
- **Before T8.1?** Yes, as part of E0–E3 (D3). E0 is a threat-model ADR in PR B, which states what T8.1's "can't merge" does and does not guarantee.
- **T1, from the third adversarial review of PR #56 (2026-10-30):** the factory's trust anchor can be rewritten.
  - **The anchor:** ADR-0005 trusts the repository `/factory-target` recorded in `.factory-local/target.json`.
  - **The gap:** with a target active, `guard._check_write_path` allows any write under `.factory-local/` (its own exception). `guard.decide` allows a Write to `target.json` and a shell redirect into it, and it allows `git remote set-url` too. Together they move the factory to another repository: its config, evidence and PRs. The real repository then sees nothing, so this is not a merge path there, but the anchor ADR-0005 relies on is not protected.
  - **Added to E1 (PR C), at the human's request (2026-10-30):**
    - block direct Write/Edit operations into `.factory-local/` while a target is active;
    - block shell redirects and the other write operations the guard tracks (`tee`, `Out-File`, `Set-Content`, `Add-Content`, and the new `cp`/`mv`/`install`/`ln`/`rsync`/`sed -i` checks) into `.factory-local/`;
    - only the factory's own target management (`factory.py target set`, which `/factory-target` runs) may update `target.json`.
  - **Regression tests (proposed):**
    1. A direct Write or Edit to `.factory-local/target.json` is blocked.
    2. A shell redirect into it is blocked, in bash and PowerShell (`>`, `>>`, `tee`, `Out-File`, `Set-Content`).
    3. An attempt to switch the active target by any of those means is blocked, and `target show` still names the original repository.
    4. `factory.py target set` still works.
- **E2 implemented in PR B, [#58](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/58) (merged 2026-10-30T16:49:05Z, merge commit `f006ac0`):**
  - **No hooks or fsmonitor:** `Git._env` appends `core.hooksPath` (a path that cannot exist) and `core.fsmonitor=false` through `git.with_config`, keeping any `GIT_CONFIG_COUNT` entries already there. Every git call the factory makes runs no repository hook and no fsmonitor command.
  - **No fetch:** `evidence.local_commit` no longer fetches; a missing commit stops with "run `git -C <T> fetch origin`" (D2), and S10 step 1 says what to do then.
  - **Tests** (`tests/test_factory_git_env.py`), with real git:
    - **control:** the hooks (`post-checkout`, `post-merge`, `reference-transaction`) and an fsmonitor script run for plain git during `status`, `diff`, `switch`, `fetch` and `pull`;
    - **through `Git`:** none of them runs for the same calls, nor for `ensure.ensure_branch`;
    - **inherited config:** existing entries are kept.
  - **Still not covered** ([ADR-0006](adr/0006-threat-model-typed-commands-and-executed-code.md)): git that model-written code runs by itself.
- **Review of PR #58 (2026-10-30), fixed before merge:**
  - **G1:** an inherited `GIT_CONFIG_PARAMETERS` (what `git -c` passes on, which a typed command could set before `python scripts/factory.py …`) overrode `GIT_CONFIG_COUNT`, and a planted hook ran through `Git`. `git.with_config` now appends the settings at the end of both variables.
  - **G4:** `os.devnull` is `nul` on Windows, so `nul\factory-no-hooks` was a relative path, looked up inside the repository. `git.unopenable` gives an absolute path in the NUL device's namespace (`\\.\NUL\…`), where nothing written is kept, for the hooks folder and the graft file.
  - **Tests:** real git, each with a control showing the planted program runs for plain git.
- **Second adversarial review of PR #58 (2026-10-30), recorded after merge. Open follow-ups, not blocking, not fixed:**
  - **Finding 3 (medium, confirmed): E2 covers hooks and fsmonitor only.** The factory's own git calls still start other programs that git config or the environment names.
    - **Shown:** a smudge `filter` in the target's `.git/config` ran inside the factory's `Git.switch`.
    - **The same class:**
      - `core.sshCommand` (`fetch`, `push`);
      - `gpg.program` (a signed commit);
      - `remote.*.uploadpack` and `receivepack`;
      - diff drivers (`acmap` already passes `--no-ext-diff --no-textconv`);
      - inherited variables such as `GIT_SSH_COMMAND` and `GIT_EXEC_PATH`, because `Git._env` starts from the whole environment.

    These programs reach the factory's git from three separate sources. **PR C, as planned, does not close all three:**
    1. **Typed commands that set them.** E1's planned guard blocks (`guard._check_git`, `guard._check_command`, above) cover this, once PR C is done.
    2. **Git config the target already has** (a repository the factory did not write, or one changed before the factory ran). E1's guard never sees it. E1's planned `doctor` check would report it, but nothing planned stops the factory's git from running it.
    3. **Config or variables written by model-written code** (risk B in ADR-0006). No guard sees it. Only [B-49](#b-49) closes this.

    - **Candidates for PR C, not decided:**
      - `Git._env` drops git's program variables, and sets more program-valued keys to safe values (the `core.sshCommand=ssh` candidate above);
      - `doctor` fails on these keys rather than only reporting them.

      Whether PR C takes these is the human's decision. For the factory's own git calls, they would narrow sources 2 and 3 for the keys they cover. Filters and diff drivers are configured by name, so no single setting turns them all off, the way `core.hooksPath` does for hooks. The candidates do not stop model-written code from running git by itself ([B-49](#b-49)).
    - ADR-0006's "Corrections after acceptance" now says that E2 covers hooks and fsmonitor only.
  - **Finding 5 (low, PLAUSIBLE, not confirmed): hooks defined in config.** A git version may run hooks defined in config (`hook.<name>.command` with `hook.<name>.event`) that `core.hooksPath` does not govern.
    - **Evidence:** not confirmed for any git release. Git 2.52 on this machine ran no such hook in the probe, for plain git or through `Git`.
    - `hook.*` is not in E1's list of blocked keys above.
    - **Candidates for PR C, not decided:**
      - add `hook.*` to E1's blocked keys and to `doctor`'s report;
      - a real-git test that fails if a config-defined hook runs through `Git`.
- **E1 and T1 implemented in PR C ([#60](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/60), merged 2026-11-01T09:35:02Z, merge commit `8c87503`):**
  - **Path-based protection (D-3):** the guard blocks any command that is not a known reader from writing into a protected path, matching whole path components and resolving symlinks/junctions (`guard._protected_label`, `_scan_protected_args`, `_resolve_real`, `_under`). Protected: `.factory-local/` in both modes; with an external target active, the target's and the factory's `.git/` and the factory's `scripts/` and `.claude/` (D-11, including `settings.local.json`). Self-development (no target) leaves the factory tree writable.
  - **`git config` and flags (E1):** `git config` writes and `-c`/`--config-env` of program-running keys are blocked (`guard.is_risky_config`, `_PROGRAM_CONFIG`), as are `--exec-path`, `git hook run` and `--template` on clone/init.
  - **Git program variables (D-4):** `GIT_SSH_COMMAND`, `GIT_EXEC_PATH`, `GIT_CONFIG*`, … blocked as a prefix, through `env`/`export`, `setx`, and `$env:` (`_scan_git_env`, `_block_if_git_var`). `[Environment]::SetEnvironmentVariable` is best-effort only.
  - **Inline code (D-9, best effort):** interpreter code that names `.factory-local`, `.git/hooks`, `.git/config` or `set_target` is blocked (`_scan_code`).
  - **T1/D-10:** Claude can never run `factory.py target set` (any spelling, both modes; `_check_factory_target`); `/factory-target` is a read-only helper (`disable-model-invocation: true`, plus a `Skill(factory-target *)` deny rule); `target set` confirms in a terminal, refuses on empty/closed stdin, and refuses under `CLAUDECODE` (hint only); new read-only `target check`. The active target is set only by the human in a terminal.
  - **D-5:** when `target.json` exists but is unreadable, the guard fails closed (`GuardContext.target_broken`).
  - **`doctor` (D-7):** a new "hooks & config" check FAILs on active hooks and program-running keys in the target's local config (`doctor._hook_safety`).
  - **Deferred:** `Git._env` hardening against config the target already has (D-8; finding 3 stays below as a candidate). The full read-only allow-list with write-flag exclusions, and whole-factory-repo path-reference coverage, remain partial (documented limits).
  - **Tests:** `tests/test_guard.py` (all target-set spellings, both modes, program keys/vars, protected paths, bash and PowerShell), `tests/test_target.py` (confirmation refusal, `CLAUDECODE`, `target check`), `tests/test_doctor.py` (the new check), `tests/test_commands.py` (the read-only `/factory-target`).
- **D-1 (the git-hook wrapper) done in PR C2 ([#62](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/62), branch `task/B-46-C2-git-wrapper`, merged 2026-11-01T12:09:26Z, merge commit `e4ffe42`):**
  - **Wrapper:** `python scripts/factory.py git <sub> …` runs the stations' hook-running git in the active target through `Git._env` (hooks and fsmonitor off). Allowed: `commit`, `push`, `pull`, `switch`, `fetch`, `branch` (all forms), `add`, `status`, `ls-files` (`git.WRAPPER_SUBCOMMANDS`); `commit --amend` refused (C2-5).
  - **Guard:** every wrapper call gets `_check_git`/`_check_push`, so the push and config rules apply to it (`guard._check_factory_git`), recognising each supported invocation form (`_factory_py_args`). With a target active, raw hook-running git is refused and only the read-only set may run raw, with `diff` limited to an explicit range plus `--no-ext-diff --no-textconv` (`_check_raw_git_policy`).
  - **Review fixes before opening:** **B1** — `python -X utf8 …`/`-W ignore …` hid `factory.py` from the guard, so the wrapper's push checks **and PR C's D-10 `target set` block** were bypassed (the runtime `CLAUDECODE`/stdin layers still held); interpreter options with a separate value are now skipped. **B2** — `git push --repo=<remote> <refspec>` (and `--repo <remote>`) had its refspec read as the remote, so `HEAD:main` went unchecked; with `--repo`, every positional is now a refspec. B2 pre-dated C2 (raw pushes in self-development mode). **B3** — a versioned or windowed interpreter name (`python3.12`, `python3.11`, `pythonw`) was not treated as Python, so its inline code went unscanned (D-9 and the merge-in-code check) and `target set`/wrapper pushes went unchecked; found by the fresh review, now canonicalised (`_canonical_exe`). B1 and B3 also affected PR C's merged D-10 block.
  - **Doctor:** a "git lfs" check FAILs on `filter.lfs` config or `filter=lfs` in `.gitattributes`.
  - **Stations:** 80 hook-running lines moved to the wrapper; the two raw `diff` lines gained `--no-ext-diff --no-textconv`; `_rules.md` T3 updated.
  - **Tests:** `tests/test_git_wrapper.py` (the permanent hook matrix: every wrapper subcommand runs no planted hook, with a plain-git control; `--amend` and non-wrapper subcommands refused); `tests/test_guard.py` (wrapper push checks, every invocation form, B1/B2/B3, the raw-git policy); `tests/test_doctor.py` (LFS); station/command lint updated.
  - **Limitation:** project hooks (Husky, lint-staged, commitlint) do not run for the factory's commits; CI and `verify run` must cover them. The wrapper is not a sandbox for model-written code (B-49).
- **D-5 fail-closed defect fixed, with its first regression tests ([#64](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/64), branch `task/B-46-D5-D6-coverage`, merged 2026-11-02T07:21:43Z, merge commit `7314c8d`):**
  - **Found** by the post-merge verification of PR C and C2: no test covered D-5 (its mutation survived), and a probe showed that a target pointer that exists but reads as "none" — `{}`, `null`, `[]`, any non-object JSON, or a directory — was treated as no target at all. The guard then fell back to self-development mode, where the factory's `scripts/` and `.claude/` are writable. Corrupt, empty or incomplete pointers, and one naming a missing folder, already failed closed.
  - **Fix (guard only):** `guard_hook.build_context` treats only a genuinely absent pointer as no target; if the path exists in any unusable form, `target_broken` is set. `target.py` and the CLI are unchanged.
  - **Tests:** `tests/test_guard.py` `PointerFailClosedTest` — all nine unusable states fail closed for Bash, PowerShell and Write through the whole hook path; an unreadable pointer (simulated read error) fails closed; an absent pointer is self-development; a valid pointer is target mode. Mutations: `decide()` ignoring `target_broken`, `build_context` never setting it, and the fix reverted — all caught.
- **Stays open:**
  - **D-8:** `Git._env` program-key hardening (finding 3).
  - **D-6 real-filesystem coverage (unverified):** symlink and junction resolution is implemented (`realpath` in `guard._resolve_real`/`_under`), but no test creates a real junction or symlink and writes through it into a protected path. Nor does any test place a dangling symlink at `.factory-local/target.json`: D-5 relies on `os.path.lexists` to treat one as an unusable pointer, but a review mutation replacing it with `os.path.exists` (which follows links) went undetected, so that case is untested. Recorded as an open coverage gap; D-6 is not verified on a real filesystem.
  - **Finding 5 — an unconfirmed follow-up that needs verification, not a confirmed vulnerability and not a blocker:** a git version might run hooks defined in config (`hook.<name>.command`) that `core.hooksPath` does not govern. Git 2.52 on this machine ran no such hook in the earlier probe, and no git release is known to behave this way. First step: verify against the git versions the factory supports. Neither PR C nor PR C2 addresses it (`hook.*` is not in the guard's blocked keys and `doctor` does not report it).
  - The guard-only wider set stays a T9.5 scope decision.
- **Milestone SR (2026-11-06):** two audit findings are gaps in what this item built. [B-57](#b-57) (audit N1): git's and `factory.py`'s options that write files pass D-3's path protection, owned by SR1.1 and SR1.2. [B-65](#b-65) (audit N9): config keys that redirect pushes, and remote URLs, owned by SR1.6 and SR1.5; it also records that E1's plan above says every `git config` write is blocked, while the code blocks only the keys it lists. This item's history and its open follow-ups (D-6, D-8, finding 5) are unchanged.
- **Status:** verified (the guard allows the setting, and git runs it; E2, by PR B's tests; E1/T1/D-10/D-11, by PR C's tests; D-1, by PR C2's tests; D-5, by PR #64's tests); D-6 not verified on a real filesystem (open coverage gap); analysis (the merge path) · **Owner:** PR B (E2, merged), PR C (E1, T1, D-10, D-11, merged `8c87503`), PR C2 (D-1, merged `e4ffe42`) and PR #64 (D-5 fail-closed fix, merged `7314c8d`), all before T8.1 (D4); D-6 (unverified), D-8 and finding 5 remain; the guard-only rest stays a T9.5 scope decision · **State:** open

### <a id="b-47"></a>B-47 S12's check after the merge does not hold its evidence against the merge commit
- **What:** `closeout.after_merge` reads the evidence of S12's `verify run` on the default branch and accepts it when the branch is not the story's and nothing failed. It does not check two things:
  - that the evidence is for the merge commit, or for GitHub's current head;
  - that its source passes `check_trusted`.

  If the clone's default branch is behind (`git pull` failed or was skipped), the approved commands run against the old code, pass, and the story is closed out. The commands the story introduced have then never run against its code. This predates B-28 (the same happens with a stale `origin/main`) and is outside B-28's list of consumers.
- **Before T8.1?** Not required: it is a correctness gap, not a merge path. But T8.1's `run --command resume` closes stories out unattended, so it should be fixed by T8.2's live evals at the latest. Candidate: `after_merge` requires the evidence's `sha` to be the merge commit (or GitHub's head of the default branch), and `check_trusted` to pass.
- **Source:** the adversarial review of PR #56 (finding D2, 2026-10-28); `scripts/factory/closeout.py` (`after_merge`, `inspect`)
- **Status:** analysis · **Owner:** unassigned · **State:** open

### <a id="b-48"></a>B-48 "Could not confirm" and "rejected" share exit code 1
- **What:** `main` in `scripts/factory/cli.py` returns 1 for any `FactoryError`, so a GitHub outage (`EvidenceError` from `approved_config` or `remote_head`) looks the same as rejected evidence or a failed test. S10 counts a `verify map` exit 1 as a failed attempt ([S10](../stations/S10-verify.md) step 1). A transient API failure can therefore spend a fix attempt, and repeated ones can make a story stuck. B-28 adds three or four API calls per command, which makes this more likely. The factory still fails closed: nothing is accepted.
- **Before T8.1?** Not required for safety. For an unattended runner it is a reliability problem: candidate for T8.1's scope (the runner tells a transient error from a real one) or a small standalone fix (a distinct exit code, such as 2, for "could not confirm", which the stations treat as "stop and retry").
- **Source:** the adversarial review of PR #56 (finding D3, 2026-10-28)
- **Third adversarial review, T3 (2026-10-30):** since F4, a temporary failure (a 502, or a 403 rate limit) of the repository check after a branch 404 gives the access message ("may be private … check `gh auth status`"). That misleads during an outage, and it exits 1 like a rejection. Candidate: word the message by status (401/403/404 versus 5xx and timeouts), together with this item's exit code.
- **Status:** analysis · **Owner:** unassigned · **State:** open

### <a id="b-49"></a>B-49 A bot identity without merge permission, and running model-written code in a sandbox
- **What:**
  - **In single-account mode, the factory works with the human's own GitHub credentials.** Any code that runs with them can merge: the guard only sees commands the model types. That includes test code in `verify run` ([B-15](#b-15)), hooks, and package scripts ([B-11](#b-11)).
  - **The structural fix is the planned `bot` identity** ([02-factory-architecture.md](02-factory-architecture.md) §9.4):
    - the factory acts as a separate machine user, through `identity.bot_token_env`;
    - the human's credentials never enter the factory's session;
    - a GitHub rule (branch protection or a ruleset) keeps the bot off the list of those who may merge into the default branch.
  - **The strongest form adds a sandbox:** `verify run` executes in a container or as a separate operating-system user.
- **Constraint to verify:** branch protection returned HTTP 403 on a private repository on GitHub's free plan in the M7 demo ([progress.md](progress.md#m7-plans--target-knowledge)). GitHub's server-side block may therefore need a paid plan, or public repositories.
- **Human decision D3** (`097efb85#1384`, 2026-10-30): this is **required before unattended execution on real projects**. Controlled sandbox demonstrations may proceed after E0–E3 ([B-46](#b-46), [B-15](#b-15)), with their limitations documented. E0–E3 are not complete isolation against malicious model-written code.
- **Acceptance criteria (proposed, to confirm when sequenced):**
  1. `doctor` accepts `identity.mode: "bot"` and fails unless the bot cannot merge into the default branch, as GitHub reports it.
  2. In the factory's session, no credential of the human is reachable.
  3. A live scenario in which the bot's token tries to merge is refused by GitHub.
  4. Gate B's `APPROVED` state (`GATE_B_APPROVED_UNMERGED`) works as the architecture describes.
  5. For the sandbox: `verify run` cannot read the bot's token.
- **Source:** the second adversarial review of PR #56 (F1, 2026-10-30); architecture §9.4; `config.IDENTITY_MODES_PLANNED`
- **Milestone SR (2026-11-06):** the human's decision on this item is DEC-7, required by release gate RG-E. Building it, or `doctor` verifying branch protection with required reviews on every target, is required by RG-F ([ADR-0007](adr/0007-security-reliability-milestone-sr.md)).
- **Status:** analysis · **Owner:** unassigned: not a roadmap task, so the human sequences it, as with B-28 · **State:** open

### <a id="b-50"></a>B-50 S01's baseline runs the project's commands with the user's full environment
- **What:** S01 step 4 runs the baseline (`install`, `build`, `lint`, `typecheck`, `test`) through commands the station types in Claude Code's shell. That shell has the user's whole environment, GitHub credentials included. E3's cleaned environment applies only to `verify run` ([B-15](#b-15)). For a project the factory did not write (a half-built repository), this is third-party code, including `install` scripts, running with those credentials. For any project, it is code the factory did not check.
- **Candidate:** a factory command for the baseline (for example `factory.py baseline run`) that runs the discovered commands with `evidence.verification_env`, the way `verify run` does. S01 would call it instead of running the commands itself. Its results would be recorded like evidence.
- **Before T8.1?** Not required for the controlled sandbox demonstrations that may follow E0–E3, as long as the limit is documented (D3). Required before the factory works unattended on a project it did not write (with [B-49](#b-49)).
- **Source:** the adversarial review of PR #58 (G5, 2026-10-30); [S01](../stations/S01-discovery.md) step 4; [ADR-0006](adr/0006-threat-model-typed-commands-and-executed-code.md)
- **Status:** verified (the station text; the environment is Claude Code's) · **Owner:** unassigned: a separately tracked follow-up, sequenced by the human · **State:** open

## Handed on by T8.1

### <a id="b-51"></a>B-51 The runner stops after a denial, but cannot stop a fallback within the same session
- **What:** the headless runner reads Claude's `--output-format json` result, which arrives only when the session has ended. When the result lists `permission_denials`, the runner stops with exit 6 (`EXIT_DENIED`) and invokes Claude no further (decision R5). It cannot interrupt the session itself, so a tool call Claude makes **after** a denial, within the same invocation, still runs.
- **Shown live (L3, 2026-11-02, Claude Code v2.1.316):** asked to run `python --version`, Claude's PowerShell call was denied (`is_error: false`, `subtype: success`, one entry in `permission_denials`). Claude then ran the same command with Bash, which succeeded (`Python 3.12.6`). Replayed through the runner with a fake adapter, that result gives exit 6 after one invocation, naming `PowerShell 'python --version'`. L2 showed the same pattern on a factory command: `/factory-status` first tried `python scripts/factory.py target show` with PowerShell, which no allow rule covers (the rules name only the Bash form), was denied, and fell back to Bash. So a headless invocation on Windows could stop the runner whenever Claude picked PowerShell for an allow-listed command. **Addressed for PowerShell (human, 2026-11-02):** the runner now passes `--disallowedTools PowerShell`, which removes the tool from the headless session, so Claude's shell is Bash; R1's allowed tools, R5 and the permission rules are unchanged. A fallback after any other denial is still not interrupted.
- **What still holds:** the fallback goes through the same permission rules and guard hook as any other call. In L3 the session was in Manual mode (`permissionMode: "default"`), and Claude Code's own rules allowed the Bash call. A fallback can do only what those rules and the guard already allow; what is lost is the runner's control over what happens after a denial.
- **Decision (human, 2026-11-02):** Option A: keep R5 unchanged and document the gap. Not chosen: Option B, which streams the session (`stream-json`) and stops it at the first denial, before any fallback. That would reverse R5's "never stop a session partway", and a session stopped partway is a recovery scenario (T8.2's kill-and-resume).
- **Source:** T8.1 live check L3; `scripts/factory/runner.py` (`run_until_gate`, `Invocation.denials`); `tests/test_runner.py` (`test_permission_denials_stop_and_say_what_was_denied`)
- **Status:** verified (the code and its test; observed live in L3) · **Owner:** T8.1 (Option A; merged in [#66](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/66), merge commit `7aee362`) · **State:** accepted

### <a id="b-52"></a>B-52 A factory guard block counts as a permission denial, so it stops the runner
- **What:** Claude Code reports a call blocked by a PreToolUse hook in the result's `permission_denials`, like a call the permission rules denied. The runner does not tell them apart, so any guard block during a headless invocation stops the run with exit 6 after that invocation, even if the station then corrected itself (for example a raw `git status`, refused by the guard, followed by `python scripts/factory.py git status`).
- **Shown live (L1, 2026-11-02, Claude Code v2.1.316):** the guard blocked `git -C <sandbox> status` in a headless session ("PreToolUse:Bash hook error … Blocked by the factory guard"), and the result listed that call in `permission_denials`. Replayed through the runner, it gives exit 6 after one invocation.
- **Effect:** fail-safe, but in a real run a station's harmless self-correction ends the run. The run log and the stop reason name the blocked call; the human re-runs the runner or the command.
- **Candidate (not decided):** word the stop reason by cause (guard block or missing permission), or stop on a guard block only when the station did not recover. Either needs the result to tell the two apart, which the JSON result does not do today.
- **Source:** T8.1 live check L1; `scripts/factory/runner.py` (`run_until_gate`)
- **Status:** verified (observed live in L1; the code) · **Owner:** T8.1 (accepted with Option A, 2026-11-02; merged in [#66](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/66), merge commit `7aee362`) · **State:** accepted

### <a id="b-53"></a>B-53 Headless runs need the target's configured commands allowed by the human, and the verifier's run skips E3
- **What:** the AC verifier (S10) and the walking skeleton (S08) run the target's configured commands themselves, as `cd <T> && <command>`. No factory rule allows a project's command, so a headless session is refused. The L4 demonstration worked once the human added the exact rule `Bash(python -m unittest)` to their own, untracked `.claude/settings.local.json`.
- **Security:** that run happens in Claude's shell with the user's **full environment**, not in `verify run`'s cleaned one (E3, [B-15](#b-15)). For the walking skeleton the command is still pending (unapproved), so the local rule stands in for the per-run approval an interactive session would ask for.
- **Not decided:** the runner could derive `--allowedTools "Bash(<approved command>)"` from the approved config. That would change R1 and, for a pending command, approve it automatically: a security decision for the human. A safer candidate is a read-only factory command that runs the approved commands in E3's environment for the verifier.
- **Source:** T8.1 L4 runs (2026-11-02/03); README, "Before the first run on a target"
- **Milestone SR (2026-11-06):** the decision is DEC-6, required by release gate RG-B. The install step is [B-62](#b-62) (audit N6), owned by SR6.1 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md)).
- **Status:** verified (live, L4) · **Owner:** unassigned: a decision for the human · **State:** open

### <a id="b-54"></a>B-54 A plain `python -m unittest` names no test, so `verify map` cannot map ACs once the command is approved
- **What:** `acmap` reads per-test results from lines that pair a test's name with a result. `unittest -v` prints them; plain `python -m unittest` prints dots. While the command is pending (the walking skeleton), `verdict check` accepts the verifier's own run; once it is approved, every AC needs a mapped passing test in the recorded run, so with the plain command every AC is `missing` and S10 fails.
- **Seen in:** `factory-sandbox-m7-md`, STORY-001 (`commands.test = "python -m unittest"`, pinned by its AC4).
- **Candidate:** S08's walking-skeleton step recommends a test command that names each test (`python -m unittest -v`, `pytest -v`); for the sandbox, a corrective change after STORY-001's merge.
- **Source:** T8.1 L4 review of PR #7; `scripts/factory/acmap.py` (module docstring)
- **Status:** verified (the code) · **Owner:** unassigned · **State:** open

### <a id="b-55"></a>B-55 `acmap` counts a test's name and its docstring tag as two tests
- **What:** `find_tests` records the identifier (`test_2_ac1_…`) and the docstring literal (`"#2 AC1: …"`) of the same method as two entries, and the PR body counts both: PR #7 on the sandbox reports "18 tests" for 9 test methods, and Q3 "AC1 6 tests" for 3. Matching both forms is deliberate (`unittest -v` prints the docstring), but the counts should be per test.
- **Source:** T8.1 L4 review of PR #7; `scripts/factory/acmap.py` (`find_tests`), `scripts/factory/prbody.py` (`_tests_gate`, `_tests_added`)
- **Status:** verified (the code and PR #7) · **Owner:** unassigned · **State:** open

### <a id="b-56"></a>B-56 R5 stops a session that recovered from a denial, even when it reached its gate
- **What:** in three of the four L4 runs that invoked Claude, the session reached its goal (S08 → S09, S09 → Gate B, S12 → Gate C), yet the run exited 6 because the result listed denials the session had recovered from. The headless discipline (rules S15/S16 in the system prompt, the scratch command, the working-directory variable) removes the deterministic causes, but a model can still improvise a command, and under R5 that still stops the run.
- **Not decided:** distinguishing "denied but recovered, and the state reached the next gate" from other denials would change R5 (the human's decision, 2026-11-02, kept unchanged).
- **Source:** T8.1 L4 run logs (`.factory-local/runs/`, 2026-11-02/03); [B-51](#b-51)
- **Milestone SR (2026-11-06):** the decision is DEC-2, required by release gate RG-C ([ADR-0007](adr/0007-security-reliability-milestone-sr.md)).
- **Status:** verified (the run logs) · **Owner:** unassigned: a decision for the human · **State:** open

## Security and reliability audit, 2026-11-04 (milestone SR)

The 28 findings that milestone SR remediates ([ADR-0007](adr/0007-security-reliability-milestone-sr.md)). The tasks that fix them, and the release gates that require them, are specified in [06-remediation-sr.md](06-remediation-sr.md). Recorded by SR0.2.
- **Sources:** N1–N22 come from the security and reliability audit of 2026-11-04 (`876b6b9d#523`). K1–K5 come from the root-cause investigation of five known reliability issues on 2026-11-03 (`30230cfe#248`). N23 comes from re-running the audit's probe cases for the remediation roadmap (`d8543357#627`). Each was re-checked against `7aee362` on 2026-11-04. The factory's code is unchanged from `7aee362` to `b62a0f0`, where this section was written, so the file and line references still hold.
- **Audit ID:** the finding's ID in those sources, kept as an alias. Finding N*k* is B-(56+*k*), and finding K*k* is B-(79+*k*).
- **Gate:** the earliest release gate that requires the fix, RG-A to RG-F ([06-remediation-sr.md](06-remediation-sr.md#release-gates)). These are not the factory's own Gates A, B and C.
- **Evidence:** IV, independently verified against the code or live data; SI, source inspection; LP, a limited probe of a pure function such as `guard.decide`, with nothing run end to end; RU, reported but not verified. The entries describe each mechanism; none gives a probe as a runnable command aimed at a real path.
- **Risk:** the remediation roadmap's assessment, with the audit's priority (P0–P3) for comparison.
- **Owner:** the SR task that fixes the finding. How it is fixed is decided in that task and recorded in [task-log.md](task-log.md).

### <a id="b-57"></a>B-57 Pre-approved commands can overwrite the guard, the settings and the target pointer
- **Audit ID:** N1 · **Gate:** RG-A · **Root cause:** RC1, RC2 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** The guard treats `git` as a reader and skips all arguments of `python …` (`guard.py:1214–1229`). git's `--output` and `config --file`, and factory.py's `--out`, all write files.
- **Risk:** Critical. Disables D-10 and D-11. Combined with any pre-approved push form, it ends at an unprotected `main`. Audit: P0.
- **Evidence:** LP (limited probe, pure function only): 5 of 5 write channels allowed in the 2026-11-04 re-run; Write-tool control blocked. Source re-checked.
- **Related:** Enables the N2 ([B-58](#b-58)) chain; same mechanism as N22 ([B-78](#b-78)) and N23 ([B-79](#b-79))
- **The fix is tested by:** Matrix: every write channel × every protected path → blocked; the real hook command run as a subprocess; the probes kept as regression fixtures
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (a probe of `guard.decide`; the code) · **Owner:** SR1.1, SR1.2 · **State:** open: SR1.1 closed the write channels (git's write options, `--git-dir`/`--work-tree` and their variables, factory.py's path options, `safe_write`); its probe re-run shows all of them blocked ([task-log.md](task-log.md#sr11-close-the-write-channels-into-protected-paths)). SR1.2's narrowing of the pre-approved permission rules remains

### <a id="b-58"></a>B-58 The guard fails open on start-up errors; the runner's preflight misses user and managed settings; the wrapper has no push check of its own
- **Audit ID:** N2 · **Gate:** RG-A · **Root cause:** RC1 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** Fail-closed covers only `decide()`. The imports at `guard_hook.py:17–22` run before the `try`. `check_hooks` reads only the project files (`runner.py:371–387`). `_git` (`cli.py:699–730`) never checks a push.
- **Risk:** High (Critical with N1). A crash only works if the broken file is loaded lazily (`guard_hook.py`), because a broken `guard.py` also breaks `factory.py` through `doctor.py:18`. A missing `python` also fails open. Audit: P0.
- **Evidence:** SI (source inspection): re-checked on 2026-11-04. Exit-code behaviour comes from the docs, not a live test.
- **Related:** N1 ([B-57](#b-57)); overlaps T9.5 and T9.6
- **The fix is tested by:** Run the exact hook command from the settings against broken temporary copies → exit 2; the preflight refuses each unsafe settings layer
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (the code); the exit-code behaviour is from Claude Code's documentation, not a live test · **Owner:** SR1.3, SR1.4, SR1.5 · **State:** open: SR1.3's launcher (`scripts/guard_launch.py`) blocks on a start-up error, an interrupt or a hang ([task-log.md](task-log.md#sr13-a-fail-closed-hook-launcher)); a missing `python` and the preflight are SR1.4, the push check SR1.5. **Untested:** a hang inside a C call that holds the interpreter lock, such as a runaway regular expression, might stop the launcher's watchdog thread from running, so that it never fires
- **Left by SR1.3, for SR1.4:**
  1. The second `except` in `guard_launch.py` (lines 70–73) has no test. The shadowing problem found with it is **fixed in SR1.3**: a `scripts/threading.py` could make the hook exit 0 or 1, because the launcher's imports sit outside its `try`. The launcher now takes its own folder off `sys.path` while it imports them ([task-log.md](task-log.md#sr13-a-fail-closed-hook-launcher)).
  2. The start-up check's regular expression in `runner.py` (`_LAUNCHER_COMMAND`) accepts any path without spaces or quotes before `scripts/guard_launch.py`, including shell characters. SR1.4 should tighten it to the launcher only.
  3. The launcher's own imports are protected from shadowing, but the guard's later imports still search `scripts/` first, so a planted `scripts/json.py` (for example) is loaded in place of the real one and could end the hook with exit 0, by calling `os._exit(0)` or by imitating the module (a plain `raise SystemExit(0)` is caught: exit 2). The proper fix is to run the hook in isolated mode (`python -I`, which from Python 3.11 keeps the script's folder off the import path) **and** have the launcher append `scripts/` to `sys.path` instead of inserting it first: either change alone leaves the planted file loaded. It changes the hook command in `.claude/settings.json`, the start-up check in `runner.py` and `guard_launch.py`, so it belongs in SR1.4. Tried on copies of the launcher (Python 3.12.6, 2026-12-25) with a `json.py` calling `os._exit(7)`: exit 7 with either change alone, not loaded with both.

### <a id="b-59"></a>B-59 Factory markers are trusted from any author
- **Audit ID:** N3 · **Gate:** RG-E · **Root cause:** RC4 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** The snapshot fetches no author or head-repository fields (`state.py:714–722`). `find_checkpoint` takes the oldest checkpoint from anyone (`comments.py:91–98`). pick and sync match markers with no label check.
- **Risk:** High on repositories others can write to. Low on the private single-owner sandbox. Audit: P2.
- **Evidence:** LP (limited probe, pure function only): re-run: a stranger's PR → `GATE_A_WAITING 999-pwn`; a fake story PR → INCONSISTENT; a spam issue → `PickError` while the state says `IDLE_AT_GATE_C`
- **Related:** Shares one trust function with K3 ([B-82](#b-82))'s answers; N16 ([B-72](#b-72)) (the `reviewers` key)
- **The fix is tested by:** State, sync, pick and checkpoint tests with a foreign author and a fork
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (a probe of the state engine's pure functions) · **Owner:** SR5.1 · **State:** open

### <a id="b-60"></a>B-60 GraphQL merges from a file or stdin, and settings-changing gh calls, pass the guard
- **Audit ID:** N4 · **Gate:** RG-A · **Root cause:** RC2 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** A block list that reads command text: `-F query=@file` hides the body, and the endpoint list is incomplete.
- **Risk:** High interactively: the approval prompt shows a file name, not a merge. In headless runs the permission rules deny `gh api` (per the audit). Audit: P0.
- **Evidence:** LP (limited probe, pure function only): re-run: `@file`, `@-`, workflow dispatch, collaborator, webhook, `gh release create` and `gh workflow run` all allowed; the inline merge is blocked
- **Related:** Same class as N9 ([B-65](#b-65)) (a block list)
- **The fix is tested by:** Probe cases as regression tests; a lint that every gh command the stations use still passes
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (a probe of `guard.decide`) · **Owner:** SR1.7 · **State:** open

### <a id="b-61"></a>B-61 No lock stops two sessions on one target
- **Audit ID:** N5 · **Gate:** RG-B · **Root cause:** RC6 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** There is no lock anywhere in `scripts/`. pick reads, assigns and labels with nothing in between (`pick.py:189–201`).
- **Risk:** High for the runner, or runner plus an interactive session. Medium for one person working interactively. Audit: P0.
- **Evidence:** SI (source inspection): re-checked: no lock code
- **Related:** Prerequisite for SR2.2 and T8.2's kill-and-resume; related to N13 ([B-69](#b-69))
- **The fix is tested by:** A two-process race test; a stale-lock test; on Windows, a test that the liveness check never calls `os.kill`
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (the code) · **Owner:** SR2.1 · **State:** open

### <a id="b-62"></a>B-62 Stories that add a dependency cannot pass verification
- **Audit ID:** N6 · **Gate:** RG-E · **Root cause:** RC8 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** `VERIFY_COMMANDS` leaves out `install` (`evidence.py:129`). No station and no verifier installs.
- **Risk:** High for portability; none on the standard-library sandbox. Audit: P2.
- **Evidence:** SI (source inspection): re-checked
- **Related:** [B-53](#b-53); N18 ([B-74](#b-74)) (lockfiles)
- **The fix is tested by:** Node and Python fixtures whose story adds a dependency
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (the code) · **Owner:** SR6.1 · **State:** open

### <a id="b-63"></a>B-63 The review round depends on the local clock
- **Audit ID:** N7 · **Gate:** RG-D · **Root cause:** RC8 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** `committedDate` comes from the local clock (`signals.py:119–124, 225–226`).
- **Risk:** Medium. With clock skew (WSL, VMs), a fresh `/changes` reads as PENDING. Audit: P2.
- **Evidence:** LP (limited probe, pure function only): re-run: clock 1 h ahead → PENDING
- **Related:** N17 ([B-73](#b-73)) (time integrity); T8.3
- **The fix is tested by:** Skewed-clock fixture → CHANGES_REQUESTED
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (a probe of the review-signal functions) · **Owner:** SR4.2 · **State:** open

### <a id="b-64"></a>B-64 The default branch comes from a file the model can edit
- **Audit ID:** N8 · **Gate:** RG-F · **Root cause:** RC1 (in part), RC3, RC8 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** `guard_hook.py:44–49` reads the target's working-tree config, falling back to `main`. The protected set is {configured, main, master} (`guard.py:88`).
- **Risk:** Medium. It can't unprotect `main` or `master`, which are always in the set. It exposes repositories whose default is another name (e.g. `develop`). Audit: P0.
- **Evidence:** LP (limited probe, pure function only): re-run: pushing story → `develop` is allowed when the guard thinks the default is `main`
- **Related:** [B-24](#b-24); solved by SR1.5's allowlist
- **The fix is tested by:** Fixtures with a `develop` default and with an edited config
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (a probe of `guard.decide`; the code) · **Owner:** SR1.5 · **State:** open

### <a id="b-65"></a>B-65 Git config keys that redirect pushes or run programs are not blocked
- **Audit ID:** N9 · **Gate:** RG-A · **Root cause:** RC2 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** `_DANGEROUS_CONFIG` anchors `remote.*.push$` (`guard.py:749–759`), so it misses `pushurl`, `pushDefault`, `pushRemote`, `core.gitProxy` and `pager.*`. `remote.origin.url` is also allowed.
- **Risk:** Medium. A pre-approved `git -C … config` can redirect pushes or exfiltrate code. The program-running keys reach less (a pager needs a tty; `gitProxy` applies only to `git://`); that is reasoning, not tested. Audit: P2.
- **Evidence:** LP (limited probe, pure function only): re-run: all six keys allowed. New probe: a wrapper push to an arbitrary URL is allowed.
- **Related:** [B-45](#b-45), [B-46](#b-46)
- **Record versus code:** [B-46](#b-46)'s E1 plan says PR C blocks "every `git config` write in the target". The code blocks a write only when `is_risky_config` names the key (the `config` branch of `guard._check_git`), and that list is the gap above. B-46 is kept as written; this item records the difference.
- **The fix is tested by:** Probe cases; doctor's list shares the same table
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (a probe of `guard.decide`; the code) · **Owner:** SR1.6, SR1.5 · **State:** open

### <a id="b-66"></a>B-66 Scratch files from different targets share names
- **Audit ID:** N10 · **Gate:** RG-B · **Root cause:** RC7 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** Names use only the issue number, in the shared `%TEMP%` (`evidence.py:834–836`).
- **Risk:** Medium. The hash checks fail safe, but clashes stop runs. Audit: P1.
- **Evidence:** IV (independently verified): On 2026-11-04, `%TEMP%` held sandbox #2/#3 and Task Tracker #41 files side by side. A clash between two targets has not been observed yet.
- **Related:** K5 ([B-84](#b-84)) (same helper)
- **The fix is tested by:** Two targets, both with issue #3 → no clash
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (the code; the shared folder, observed 2026-11-04); a clash between two targets not yet observed · **Owner:** SR2.4 · **State:** open

### <a id="b-67"></a>B-67 Timeouts and Ctrl+C leave orphan processes; runs have no budget
- **Audit ID:** N11 · **Gate:** RG-B · **Root cause:** RC6 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** `invoke_claude` → `run_process` → `subprocess.run(timeout)`, which kills only `claude.exe` (`gh.py:64–77`, `runner.py:202`). `KeyboardInterrupt` only logs (`cli.py:668–671`). `verify run` already kills the tree (`gh.py:135–145`).
- **Risk:** Medium. Orphaned test runners, a leftover `.git/index.lock`, up to 12 h per run. Audit: P1.
- **Evidence:** SI (source inspection): re-checked on 2026-11-04
- **Related:** T8.2's kill-and-resume scenario
- **The fix is tested by:** A fake `claude` that starts a grandchild: timeout and Ctrl+C leave no process behind
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (the code) · **Owner:** SR2.3 · **State:** open

### <a id="b-68"></a>B-68 Fix-attempt and review-round limits exist only in prose
- **Audit ID:** N12 · **Gate:** RG-B · **Root cause:** RC3, RC5 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** The model passes the counters in (`--fix-attempts`). `max_fix_attempts` is read nowhere outside `config.py`.
- **Risk:** Medium. Rework can loop until the runner's 12-invocation cap, and T8.3's numbers would be wrong. Audit: P1.
- **Evidence:** SI (source inspection): re-checked with a search
- **Related:** K1 ([B-80](#b-80)) (transition kinds); T8.3
- **Record versus code:** [02-factory-architecture.md](02-factory-architecture.md) §10, open question 3, states the rework limits (`limits.max_review_rounds`, `limits.max_fix_attempts`) as the decision. No code enforces them. SR3.2 enforces them.
- **The fix is tested by:** Fixtures of transition sequences; a run over the limit → route stops
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (the code, by a search) · **Owner:** SR3.2 · **State:** open

### <a id="b-69"></a>B-69 A crash during a label change needs a human
- **Audit ID:** N13 · **Gate:** RG-B · **Root cause:** RC6 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** `set_status` adds the new label, then deletes the old one (`pick.py:180–185`).
- **Risk:** Medium. INCONSISTENT stops every command until a human repairs it. Audit: P1.
- **Evidence:** LP (limited probe, pure function only): re-run: two status labels → INCONSISTENT
- **Related:** A concrete case of K2 ([B-81](#b-81))
- **The fix is tested by:** One call sets the labels; a fixture with the legacy half-done state is repaired
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (a probe of the state engine's pure functions; the code) · **Owner:** SR2.2 · **State:** open

### <a id="b-70"></a>B-70 Fixed GitHub list limits
- **Audit ID:** N14 · **Gate:** RG-F · **Root cause:** RC8 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** 200 PRs (`state.py:714`, `closeout.py:177`, `issues.py:328`) and 100 commits (`state.py:753`).
- **Risk:** Medium on busy repositories. The state can become UNCONFIGURED mid-story and allow `/factory-start`. Audit: P2.
- **Evidence:** SI (source inspection): re-checked
- **Related:** RG-F
- **The fix is tested by:** A fake `gh` with 500 PRs and a deleted plan branch
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (the code) · **Owner:** SR5.3 · **State:** open

### <a id="b-71"></a>B-71 Nothing proves the AC verifier ran
- **Audit ID:** N15 · **Gate:** RG-D · **Root cause:** RC3, RC5 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** `verdict check` checks that the verdict is consistent, not where it came from.
- **Risk:** Medium. S10's independence is advisory, so T8.3's verifier pass rate can't be trusted. Audit: P3.
- **Evidence:** SI (source inspection): (audit; not re-checked)
- **Related:** K4 ([B-83](#b-83)), N18 ([B-74](#b-74))
- **The fix is tested by:** A verdict without provenance is labelled; a hash mismatch is refused
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** analysis (the audit's source inspection; not re-checked on 2026-11-04) · **Owner:** SR4.4 · **State:** open

### <a id="b-72"></a>B-72 Changes to sensitive files are neither caught nor flagged
- **Audit ID:** N16 · **Gate:** RG-E · **Root cause:** RC2, RC4, RC5 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** The guard allows writes to the target's `.github/workflows` and `.claude/`. The PR body has no flag for them. The non-command config keys (`reviewers`, `limits`) can be edited on a branch.
- **Risk:** High where workflows run with secrets and the token has `workflow` scope. Unknown for the sandbox. Audit: P2.
- **Evidence:** LP (limited probe, pure function only): re-run: Write to a workflow file and to `.claude/settings.json` allowed
- **Related:** N12 ([B-68](#b-68)) (`limits`), N3 ([B-59](#b-59)) (`reviewers`)
- **The fix is tested by:** Fixture diffs; a push of a workflow change is refused
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (a probe of `guard.decide`) · **Owner:** SR5.2, plus human action HA-4 · **State:** open

### <a id="b-73"></a>B-73 `.factory/log.md` timestamps are made up in headless runs
- **Audit ID:** N17 · **Gate:** RG-D · **Root cause:** RC3 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** The stations require `<UTC time>`, but a headless session has no allowed clock command.
- **Risk:** Medium. T8.3 computes metrics from these times. Audit: P1.
- **Evidence:** IV (independently verified): Run log `20261103T145843Z-continue`: the session said its log times "are estimates"
- **Related:** N7 ([B-63](#b-63))
- **The fix is tested by:** A lint against hand-written times; a live line falls between the run's start and stop times
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** observed (run log `20261103T145843Z-continue`) · **Owner:** SR4.1 · **State:** open

### <a id="b-74"></a>B-74 Approval covers the command text, not what the command runs
- **Audit ID:** N18 · **Gate:** RG-D · **Root cause:** none of RC1–RC8 names it
- **What:** A branch can change `package.json` scripts, the Makefile or the pytest configuration.
- **Risk:** Medium. Evidence integrity; B-11 covers the security side. Audit: P3.
- **Evidence:** RU (reported, not verified): audit reasoning; not probed
- **Related:** K4 ([B-83](#b-83)), N15 ([B-71](#b-71)), [B-11](#b-11)
- **The fix is tested by:** Fixtures per ecosystem
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** analysis (the audit's reasoning; not probed) · **Owner:** SR4.5 · **State:** open

### <a id="b-75"></a>B-75 A guard test depends on this machine's state
- **Audit ID:** N19 · **Gate:** SR0 (before SR1.1) · **Root cause:** RC8 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** It reads the real `.factory-local/target.json` (`test_guard.py:992–1006`).
- **Risk:** Low. But the suite is red whenever a target is active, so test evidence is ambiguous. Audit: P1.
- **Evidence:** IV (independently verified): on 2026-11-04: the suite's only failure
- **Related:** Prerequisite for clean evidence in every SR PR
- **The fix is tested by:** The suite passes with the pointer present and with it absent
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (the test fails whenever a target is active: the suite's only failure on 2026-11-04; reproduced on 2026-11-25 with `main`'s version of the test) · **Owner:** SR0.3 · **State:** resolved by [PR #69](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/69) (SR0.3): the test runs the hook from a temporary factory copy with no `.factory-local/`; the suite passes with a target active and with none ([task-log.md](task-log.md#sr03-make-the-hook-test-hermetic))

### <a id="b-76"></a>B-76 The `--amend` refusal can be sidestepped with a prefix
- **Audit ID:** N20 · **Gate:** RG-E · **Root cause:** RC2 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** An exact-string check (`cli.py:718`).
- **Risk:** Low. Amending before review is allowed anyway (S4). After review, the force-push it needs is blocked. Audit: P3.
- **Evidence:** LP (limited probe, pure function only): re-run: `--amen` allowed. That git accepts the prefix was not run here.
- **Related:** none named
- **The fix is tested by:** Prefix cases
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (a probe of `guard.decide`); that git accepts the prefix was not run · **Owner:** SR1.6 · **State:** open

### <a id="b-77"></a>B-77 Text and messages are inconsistent
- **Audit ID:** N21 · **Gate:** RG-E · **Root cause:** none of RC1–RC8 names it
- **What:** The command files tell you to run `/factory-target <path>`; target errors give the same advice; S08, S10 and S11 still diff against local `origin/<D>`; `…` is garbled on Windows.
- **Risk:** Low. Confusion and wrong recovery advice. Audit: P3.
- **Evidence:** SI (source inspection): The garbled `…` was observed on 2026-11-04 in guard and test output.
- **Related:** T9.9's doc lint
- **The fix is tested by:** Doc lint; a test with a cp1252 stderr
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (the command files and the code; the garbled `…` observed 2026-11-04) · **Owner:** SR6.2 · **State:** open

### <a id="b-78"></a>B-78 A persistent injection channel through `~/.claude/projects`
- **Audit ID:** N22 · **Gate:** RG-B · **Root cause:** RC1 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** `extra_write_dirs` includes it in target mode (`guard_hook.py:58`).
- **Risk:** Medium. The runner's `--allowedTools Write` makes such writes promptless, and the memory there loads into every later session. Audit: P3.
- **Evidence:** LP (limited probe, pure function only): re-run: Write to memory allowed; source re-checked
- **Related:** N1 ([B-57](#b-57)) (same protected-path list)
- **The fix is tested by:** Part of the N1 matrix
- **Source:** the security and reliability audit (`876b6b9d#523`, 2026-11-04T07:30:29Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (a probe of `guard.decide`; the code) · **Owner:** SR1.1 · **State:** resolved by [PR #70](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/70) (SR1.1): with a target active, `guard_hook.build_context` gives no memory write area, so a Write or a git or factory.py write into `~/.claude/projects` is blocked; with no target it is unchanged. `safe_write` refuses `~/.claude/` in either mode ([task-log.md](task-log.md#sr11-close-the-write-channels-into-protected-paths))

### <a id="b-79"></a>B-79 Bash writes outside the allowed areas pass the guard
- **Audit ID:** N23 · **Gate:** RG-B · **Root cause:** RC1 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** For commands that aren't readers, `_scan_protected_args` checks only protected paths, not "outside the allowed areas". This contradicts the guard's own docstring (`guard.py:15–18`).
- **Risk:** Medium. Only permission prompts or a headless denial stop a recursive delete, a copy over a shell start-up file, or a download written outside the target. Audit: not reported.
- **Evidence:** LP (limited probe, pure function only): These were the audit's own probe cases; re-run on 2026-11-04, all allowed
- **Related:** Same function as N1 ([B-57](#b-57)); [B-14](#b-14) covers the no-target case
- **Found** when the audit's probe cases were re-run for the remediation roadmap; the audit had not reported it as a finding.
- **The fix is tested by:** Matrix of the common writers × outside paths
- **Source:** the audit's own probe cases, re-run at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z); not in the audit's report
- **Status:** verified (a probe of `guard.decide`; the guard's docstring) · **Owner:** SR1.8 · **State:** open. SR1.1 closed the `factory.py` part: `--out` must be in a write area. The other writers (`rm`, `cp`, `curl -o` and the rest) remain SR1.8's

### <a id="b-80"></a>B-80 Station transitions are not declared or validated
- **Audit ID:** K1 · **Gate:** RG-B · **Root cause:** RC5 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** No code reads `allowed_from` (search: none). A checkpoint's `next` is checked only for its format (`markers.py:31`).
- **Risk:** Medium. An undeclared jump such as `S11 → S07` is accepted.
- **Evidence:** SI (source inspection): re-checked
- **Related:** Prerequisite for K2 ([B-81](#b-81)), K3 ([B-82](#b-82)) and N12 ([B-68](#b-68))
- **Record versus code:** [02-factory-architecture.md](02-factory-architecture.md) §4.3 says of `allowed_from` that "the state engine enforces this". No code in `scripts/` reads it; only the station lint (`tests/test_stations.py`) does. SR3.1 corrects the statement ([06-remediation-sr.md](06-remediation-sr.md#sr31-declared-validated-station-transitions)).
- **The fix is tested by:** Declared pairs accepted, undeclared refused; a lint over the station text
- **Source:** the root-cause investigation of five known reliability issues (`30230cfe#248`, 2026-11-03T16:18:10Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (the code, by a search) · **Owner:** SR3.1 · **State:** open

### <a id="b-81"></a>B-81 Recovery destinations are not classified
- **Audit ID:** K2 · **Gate:** RG-B · **Root cause:** RC5 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** S11's stop writes no checkpoint before it asks, so the state engine routes back to S11.
- **Risk:** Medium. Resuming repeats a known failure: three incidents (Task Tracker #34 and #41, sandbox #3).
- **Evidence:** SI (source inspection): plus the incident record
- **Related:** N13 ([B-69](#b-69)) is one case of it; [B-44](#b-44)
- **The fix is tested by:** Each problem carries its recovery station; replay of sandbox #3
- **Source:** the root-cause investigation of five known reliability issues (`30230cfe#248`, 2026-11-03T16:18:10Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (the station text; three incidents) · **Owner:** SR3.3 · **State:** open

### <a id="b-82"></a>B-82 Human decisions are not stored as typed records
- **Audit ID:** K3 · **Gate:** RG-B · **Root cause:** RC3, RC4 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** No code reads an answer on a story issue; `questions.py` is used only by S01. Asking is not idempotent: `post_reply` always posts a new comment (`comments.py:77–88`).
- **Risk:** Medium. A decision can be lost or contradicted, and questions get posted twice.
- **Evidence:** SI (source inspection): plus issue #3's comments (the question, and the answer "1")
- **Related:** Needs SR3.3; trust as in N3 ([B-59](#b-59))
- **The fix is tested by:** One question per key; invalid answers ignored; a resume applies the decision once
- **Source:** the root-cause investigation of five known reliability issues (`30230cfe#248`, 2026-11-03T16:18:10Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (the code; issue #3's comments on the sandbox) · **Owner:** SR3.4 · **State:** open

### <a id="b-83"></a>B-83 H3 test-integrity checks happen too late and have gaps
- **Audit ID:** K4 · **Gate:** RG-D · **Root cause:** none of RC1–RC8 names it
- **What:** The check runs only in S11's `pr render`. `enclosing_test` returns `None` for an added skip decorator.
- **Risk:** Timing: Low. Skip gap: High, because a weakened test goes undetected.
- **Evidence:** Timing SI; skip gap LP (in-memory probe, 2026-11-03)
- **Related:** N15 ([B-71](#b-71)), N18 ([B-74](#b-74)); [B-30](#b-30)
- **The fix is tested by:** Skip markers in four frameworks are flagged; `verify run` reports undeclared changes
- **Source:** the root-cause investigation of five known reliability issues (`30230cfe#248`, 2026-11-03T16:18:10Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** verified (timing: the code); skip gap: an in-memory probe, 2026-11-03 · **Owner:** SR4.3 · **State:** open

### <a id="b-84"></a>B-84 Headless sessions hit permission failures on temporary files
- **Audit ID:** K5 · **Gate:** RG-B · **Root cause:** RC7 ([ADR-0007](adr/0007-security-reliability-milestone-sr.md#root-causes))
- **What:** Write is allowed everywhere, but Read outside the project is denied, and the Write tool must read an existing file before overwriting it.
- **Risk:** Medium. It stops headless runs (exit 6).
- **Evidence:** IV (independently verified): Run log `20261103T154643Z`: the denied read of `notes-3.md`; T8.1's PS-2
- **Related:** N10 ([B-66](#b-66)) (same helper)
- **The fix is tested by:** Live: a headless session rewrites an existing scratch file without a denial
- **Source:** the root-cause investigation of five known reliability issues (`30230cfe#248`, 2026-11-03T16:18:10Z); re-checked at `7aee362` for the remediation roadmap (`d8543357#627`, 2026-11-04T08:45:36Z)
- **Status:** observed (run log `20261103T154643Z`; T8.1's PS-2) · **Owner:** SR2.4 · **State:** open

## Handed on by SR0.2

### <a id="b-85"></a>B-85 `CLAUDE.md` names only ADR-0001's order, not milestone SR
- **What:** `CLAUDE.md`, "Developing the factory itself", says that tasks run strictly in order, T0 → … → T9 ([ADR-0001](adr/0001-strict-sequential-roadmap.md)), and its list of design documents ends with docs/05. Since [ADR-0007](adr/0007-security-reliability-milestone-sr.md), milestone SR is inserted into that order at four points, and its tasks are specified in [06-remediation-sr.md](06-remediation-sr.md). A session that reads only `CLAUDE.md` would not learn that SR0–SR3 come before T8.2, or that docs/06 exists. [docs/README.md](README.md) does name both.
- **Decision (human, 2026-11-06, `d8543357#1255`):** `CLAUDE.md` is not changed by SR0.2; the gap is recorded for a later change.
- **Candidate (not decided):** one sentence in "Developing the factory itself" naming ADR-0007 and the SR order, and a line for docs/06 in the design documents list.
- **Source:** SR0.2's read-only inspection (`d8543357#1247`, 2026-11-06T08:41:34Z); `CLAUDE.md` at `b62a0f0`
- **Status:** verified (`CLAUDE.md` at `b62a0f0`) · **Owner:** unassigned: a later change, sequenced by the human · **State:** open

## Handed on by SR1.1

### <a id="b-86"></a>B-86 git write channels outside SR1.1's list, in factory development
- **What:** SR1.1's reviewer step tried channels the specification does not list. With a target active, all of them are blocked (the positional scan, the raw-git policy, or the new `GIT_DIR`/`GIT_WORK_TREE` check). With **no** target, `git checkout-index -a --prefix=<factory>/.factory-local/` is still allowed: `--prefix` is an option word, so the positional scan does not see it, and it is not one of `_check_git_writes`'s options. It writes the index's files under that prefix, so it can create files inside `.factory-local/`.
- **Risk:** Low. Only in factory development (no target), where the factory tree is writable anyway; `.factory-local/` is the one protected folder in that mode (D-10).
- **Candidate (not decided):** treat `checkout-index --prefix` as a write in `_check_git_writes`, or move to an allowlist of git options with a path value (RC2).
- **Source:** SR1.1's probe of channels not in the list, 2026-11-26, on this branch's guard (task log, "Checks")
- **Status:** verified (a probe of `guard.decide`) · **Owner:** unassigned: SR1.6 (git option gaps) or SR1.8 (writes outside the allowed areas), as the human decides · **State:** open

## Handed on by SR1.3

### <a id="b-87"></a>B-87 The PR reviewer's dependency check reads docstring text as an import
- **What:** `prreview.py` matches `IMPORT_RE` (`^(?:from|import)\s+<word>`) against every line a PR adds under `scripts/`, and skips only `#` comments. A docstring or other string line that starts at column 0 with "import" or "from" is reported as a non-stdlib dependency (DoD 4). On SR1.3's first `guard_launch.py`, lines 4 and 10 matched as imports of `error` and `it`.
- **Risk:** Low. It is a false FAIL, not a missed dependency.
- **Candidate (not decided):** find imports by parsing the file at the PR head (`ast`) instead of matching added lines.
- **Source:** SR1.3; `IMPORT_RE` run over the launcher, 2026-12-25
- **Status:** verified (the regular expression; the code) · **Owner:** unassigned: a later change, sequenced by the human · **State:** open

## Verification not yet done

### <a id="b-16"></a>B-16 `trace` on squash and rebase merges against live GitHub
- **What:** `trace` relies on GitHub's commit-to-PR API listing the PR for the commit GitHub wrote. It is verified live for merge-commit merges only. Squash and rebase are tested only against GitHub-shaped answers, because the test project has only merge commits.
- **Source:** [PR #39](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/39), "Limitations"
- **Status:** verified (as a limitation) · **Owner:** unassigned · **State:** open

### <a id="b-17"></a>B-17 The timed traceability walk by a human (success criterion 6)
- **What:** `trace` gives the chain in one command, but the walk by a human reviewer has not been timed.
- **Source:** decision `c878c238#106` item 6 (see [task-log.md](task-log.md#t64-review-experience-and-traceability)); the roadmap's M6 demo item 5
- **M6 demo, 2026-10-23:** `trace src/domain/filter.ts:21` followed the line to PR #37, issue #34, REQ-027..REQ-030 and the PRD in 2.44 s (3.0 s wall-clock), which meets the roadmap's M6 demo item 5. The assistant ran it; a walk by a human reviewer has still not been timed ([progress.md](progress.md#m6-deterministic-verification--review)).
- **Status:** verified · **Owner:** unassigned (was the M6 demo) · **State:** open

### <a id="b-35"></a>B-35 Reading a closed Planning PR's records after its branch is deleted, against live GitHub
- **What:** T7.1 reads each Planning PR's records at its head commit by SHA, so that an abandoned plan's IDs are never reused, even after its `factory/plan-<inc>` branch is deleted. GitHub keeps a closed PR's head commit (`refs/pull/<n>/head`), but this has been tested only with a fake GitHub. A live check needs GitHub writes on a throwaway repo: push a record file, open a PR with a planning marker, close it, delete the branch, and run `increment show`. Every Planning PR read live so far (Task Tracker #1, #26, #33) still has its branch.
- **Source:** T7.1, Step 6 of the approved implementation prompt; declined for now by the human (`34ce5c38#481`, 2026-10-25T10:44:41Z). See [task-log.md](task-log.md#t71-id-allocation-from-structured-sources-only).
- **M7 demo, 2026-10-27: not run.** Decision D5 authorised it on the PDF sandbox (`1821c3de#1911`). But it needs the human to close that sandbox's Planning PR unmerged and delete its branch, and the human's Phase B instruction was that the PR must stay open and unmerged (`858cb907#2`). What was seen instead: with the plan open, `increment show` gave `REQ-017`, `STORY-006`, so an open plan's IDs are reserved. That is not this item's closed-and-deleted case ([progress.md](progress.md#m7-plans--target-knowledge)). Both sandboxes' Planning PRs (#1 each) are still open and could serve a later run.
- **Status:** analysis · **Owner:** unassigned (the M7 demo did not run it) · **State:** open

### <a id="b-36"></a>B-36 Target knowledge base: S01's creation/update and S12's note, not yet run on a real target
- **What:** T7.3's `knowledge check` is proven at the unit level only, against real throwaway git repositories, not fake ones. What has not been run live is the **model-authored** half: S01 actually creating or updating `docs/factory/knowledge.md` by hand from `knowledge check`'s result (including reusing an earlier increment's `01-codebase-analysis.md` on first creation, K-D), and S12 actually posting the Knowledge base paragraph on an increment's last story (K-A).
- **Source:** [PR #52](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/52) (T7.3), decision K-G; [task-log.md](task-log.md#t73-target-knowledge-base)
- **M7 demo, Task Tracker increment 004 (2026-10-27/28): partly shown** ([progress.md](progress.md#m7-plans--target-knowledge)).
  - **Creation (shown):** S01 created `docs/factory/knowledge.md` on the target's first S01 run with the file `missing`, reusing 003's analysis (K-D). Header `checked=e89fbb2…`, the eight sections in order, and Architecture decisions linking `001`, `002` and `003/03-architecture.md` by path. S01's Done check, `knowledge check` → `fresh`, `"ok": true`, passed (commit `2ccaef1`).
  - **S12's note (shown):** on the increment's last story (#41, PR #42), the close-out summary had the Knowledge base paragraph (REQ-037..REQ-041, PR #42, and the `knowledge check` status), and S12 committed nothing (K-A).
  - **Use by S02–S04 (shown, with a limit):** `02`, `03` and `04` cite the file. The same session wrote it, so this shows use, not independent learning.
  - **Not shown: the update.** S01 reusing and updating an existing file (T7.3 AC1) needs a later increment, and decision D4 (`1821c3de#1911`) deferred it rather than create a demo-only increment 005. The file is now `stale` (Hotspots, Architecture decisions, Known risks, against `e89fbb2`), which is the input that run needs.
- **Status:** verified (creation and S12's note); analysis (the update) · **Owner:** unassigned (the next real increment on Task Tracker) · **State:** open (the update half)

### <a id="b-37"></a>B-37 Plan check: an overlapping change request, not yet run on a real target
- **What:** T7.4's `plan check` is proven at the unit level only. That proof uses the real Task Tracker plans of increments 001–003 and an authored replay of the M5 change request. What has not been run live is S05 handling the result:
  - writing the `- Files:` estimates;
  - running `plan check` until it exits 0;
  - recording an Open question for a flagged overlap, or stopping under rule H6;
  - embedding the output unedited in the Planning PR.

  The roadmap's M7 demo asks for exactly this: Task Tracker increment 004, a change request overlapping existing features, which `plan check` flags.
- **What the demo should also record** (from the review of PR #53):
  - which Done requirements the real change request is flagged against, and whether each flag was a real overlap ([B-40](#b-40));
  - that the Open question S05 writes is a list item asking a question, which is the only form that resolves the overlap;
  - that the Planning PR's "Plan check" section matches a fresh `plan check` run on the plan branch ([B-38](#b-38)).
- **Source:** [task-log.md](task-log.md#t74-plan-lint-and-overlap-detection) (T7.4, "Handed on"); the M7 demo in [05-roadmap-m6-m9.md](05-roadmap-m6-m9.md)
- **M7 demo, Task Tracker increment 004, Planning PR #40 (2026-10-27): shown** ([progress.md](progress.md#m7-plans--target-knowledge)).
  - **`Files` estimates:** written for the one story, which estimated 231 lines, then 368 and 385 after the two Gate A rounds. Q7 measured 333 at Gate B.
  - **Run until it exits 0, in three runs:**
    - first plan: exit 1, 3 unresolved potential overlaps, then PASS;
    - Gate A round 1: exit 1, 2 new unresolved, then PASS;
    - round 2: PASS on the first run.
  - **Open questions:** S05 judged each flagged pair not to be a restatement. It recorded each as a numbered list item with a `?`, naming both IDs (Open questions 8, 9, 11 and 12), and `plan check` reported every pair "resolved in Open questions".
  - **Embedded unedited, and matching a fresh run** ([B-38](#b-38)): in all three rounds, the fresh run on the plan branch was identical to the PR body's copy. (On the two sandboxes' first increments it was not: [B-43](#b-43).)
  - **The flags and verdicts** are under [B-40](#b-40).
  - **The change request's real overlap,** FR-017 restating REQ-010, never reached `plan check`. S02 stopped on it under rule H6, and the human kept it out of scope (`858cb907#917`).
- **Status:** verified · **Owner:** the M7 demo · **State:** **resolved** by the M7 record ([progress.md](progress.md#m7-plans--target-knowledge))

## Handed on by T7.4

### <a id="b-38"></a>B-38 `plan check` is enforced only by S05's text
- **What:** nothing in code requires `plan check` to have passed, or its output in the Planning PR to be the real, unedited output. Only S05's steps and Done check say so.
  - The state engine reports `GATE_A_WAITING` as soon as the Planning PR is open.
  - S05b creates the issues after the merge without re-running the check.
  - `issues sync --dry-run` has the same gap today.

  A plan that skips the check, or a pasted output that was edited, is caught only by the human at Gate A.
- **M7 demo:** checked by hand, the embedded output matched a fresh run in all three rounds of Task Tracker's Planning PR #40. On both sandboxes' first increments it did not, for a harmless reason ([B-43](#b-43)), which a code check like this would have to allow for.
- **Candidates:** S05b, or `issues sync` itself, re-runs `plan check` on the merged plan and refuses on a failure; or a check of the Planning PR body against a fresh run, like `pr check` does for story PRs.
- **Source:** the review of PR #53 (`1821c3de#999`), concern 3
- **Status:** verified · **Owner:** unassigned · **State:** open

### <a id="b-39"></a>B-39 `plan check` parser edge cases
- **What:** found by the review of PR #53, none of them silent:
  - **A `Files` list of only lockfiles** gives an estimate of 0, which passes the size check.
  - **A bold `**REQ-###**` bullet under `## Changed or retired requirements`** counts as an in-scope requirement of the increment. It then needs a story, and is scored against its own Done self. S02 forbids such bullets, and the result fails loudly.
  - **An unindented continuation line** of a requirement bullet is dropped from its statement, which only affects the score.
  - **Coverage is lenient:** a story may trace any earlier REQ that `## Changed or retired requirements` merely mentions, including one no increment defines. Resolution was made strict by the review fixes; coverage was not.
  - **A bare path ending in another `(~N)`,** such as `a (~3) (~4)`, parses as the path `a (~3)`.
- **Source:** the review of PR #53 (`1821c3de#999`), concern 5; [task-log.md](task-log.md#t74-plan-lint-and-overlap-detection)
- **Status:** verified · **Owner:** unassigned · **State:** open

### <a id="b-40"></a>B-40 Overlap scoring: lexical false positives and misses
- **What:** the review of PR #53 tried realistic ways S02 might word the M5 request, beyond the verbatim replay. Each was still flagged against at least one Done requirement. But:
  - **Wrong Done requirements were flagged too.** "The user can optionally give a task a due date when creating it, and the task shows it." also flags REQ-004, a priority requirement, at 0.737 through parallel wording. A wording with "next to its title" flags REQ-002, a validation message, at 0.612.
  - **Synonyms are missed.** "Tasks can be given a deadline." flags nothing.
  - **The exact AC1 set needs the verbatim wording.** {REQ-003, REQ-009, REQ-012, REQ-014} comes from the request's own words only.

  Each false positive costs one Open question and is shown to the human. Each miss is silent. The scoring formula and thresholds were deliberately left unchanged.
- **Next step:** measure the rate on the M7 demo's real change request ([B-37](#b-37)) before deciding whether the rule needs more, such as phrases, synonyms or a second signal.
- **Measured in the M7 demo (Task Tracker increment 004, 36 Done requirements compared):**

  | `plan check` run | Pair | Score | Kind |
  |---|---|---|---|
  | First plan | REQ-037 ~ REQ-022 | 1.000 | potential |
  | | REQ-038 ~ REQ-022 | 0.827 | potential |
  | | REQ-038 ~ REQ-023 | 0.827 | potential |
  | | REQ-037 ~ REQ-023 | 0.462 | related |
  | | REQ-038 ~ REQ-024 | 0.499 | related |
  | After both Gate A rounds (final) | REQ-037 ~ REQ-022 | 0.943 | potential |
  | | REQ-038 ~ REQ-022, REQ-023 | 0.759 each | potential |
  | | REQ-038 ~ REQ-024 | 0.541 | potential |
  | | REQ-040 ~ REQ-025 | 0.924 | potential |
  | | REQ-037 ~ REQ-023 | 0.410 | related |
  | | REQ-040 ~ REQ-031 | 0.495 | related |
  | | REQ-039, REQ-041 | — | no candidate at or above 0.400 |

  - **Verdict on every potential flag: related, not a duplicate.** Each pairs a new "Due today" requirement with the matching "Overdue" requirement of 002, which says the same about a different label and date. S05 recorded that judgment as Open questions 8, 9, 11 and 12 ("Assumed: yes", new work), and the human approved it by merging PR #40. So the rate was **5 potential flags, 0 duplicates**, at a cost of 4 Open questions.
  - **A score of 1.000 for a different feature:** every weighted word of the first REQ-037 also appears in REQ-022, even the label's own words, "due" and "today". The words alone cannot tell "due today" from "due before today".
  - **A miss that did not matter here:** the change request's real duplicate, FR-017 against REQ-010, was never scored, because S02 caught it and kept it out of the requirements ([B-37](#b-37)).
- **Source:** the review of PR #53 (`1821c3de#999`), concern 4; the accepted limitation below; the M7 demo ([progress.md](progress.md#m7-plans--target-knowledge))
- **Status:** observed (review probes, and one live change request) · **Owner:** unassigned · **State:** open

## T7 review findings recorded after merge

These were reported as non-blocking in the final reviews of PR #52 and PR #53, but no PR recorded them before the merges. Each was re-checked on `main` at `481970c` (T7.4's merge) on 2026-10-26, against the code and with in-memory probes. None is fixed.

### <a id="b-41"></a>B-41 `knowledge check`: findings from T7.3's final review
- **What:** the review of `1d2775b` approved T7.3 with these non-blocking findings. `knowledge.py`, `markers.py`, S01 and S12 are unchanged since then, so they still apply.
  - **The header is accepted anywhere in the file** (probe E). `parse` finds the `factory:knowledge` marker with `markers.find` over the whole text. A file with no first-line header but an example marker inside a code block is read as checked against that commit. Decision K-C says a missing header makes every section stale. Candidate: accept the marker only on the first line.
  - **A one-line fenced span at the start of a line opens a fence that never closes** (probe F). For example, a ```` ```npm test``` ```` line: every later section is swallowed and the file is `invalid`. This fails safe, but is over-strict.
  - **Filename matching depends on the OS** (probe D). `fnmatch.fnmatch` follows the OS's case rules, so on Windows a lowercase `makefile` matches `Makefile`, and on Linux it does not. Candidate: `fnmatch.fnmatchcase`. Re-checked on Windows only; the Linux behaviour is Python's documented semantics, not run.
  - **Wording and output:**
    - on an empty repo, the error names `--ref 'HEAD'` although no `--ref` was given;
    - with `--json`, a bad ref prints no JSON, only the error;
    - S01 step 8's "first ever" sentence ("nothing was `missing` because of a stale commit, …") is hard to follow.
- **Source:** the final review of PR #52 (`34ce5c38#3155`, 2026-10-26T06:05:21Z), "Non-blocking concerns"
- **Status:** verified · **Owner:** unassigned · **State:** open

### <a id="b-42"></a>B-42 `plan check`: findings from T7.4's second review
- **What:** the review of `a9d35af` approved the two review fixes with these non-blocking findings. They are not covered by [B-38](#b-38)–[B-40](#b-40).
  - **An Open question resolves the pair whatever it asks.** "1. REQ-007 is new and REQ-002 is unchanged. Should exports be zipped?" names both IDs and contains a `?`, so it resolves REQ-007 ~ REQ-002. This is the accepted limitation (below) at its weakest. Candidate: require the `?` in the sentence that names both IDs.
  - **A question inside a fenced code block counts** as an Open question. `section_items` does not skip fences.
  - **A question on a nested sub-bullet, or on an unindented continuation line, does not resolve.** For example, "1. REQ-007 may restate REQ-002." followed by "   - Is it new work?". This fails safe and loud, but a model could be stuck by it. S05's one-line example steers away from it.
  - **The hint "(wrap a path that holds a comma in backticks)"** is added to every malformed `Files` entry, including one whose only problem is a missing `~`, as in `src/a.py (40)`.
- **Source:** the second review of PR #53 (`1821c3de#1385`, 2026-10-26T08:13:29Z), "Non-blocking follow-ups"
- **Status:** verified · **Owner:** unassigned · **State:** open

## M7 demo findings

Found while running the M7 demo on the two new sandboxes and on Task Tracker, increment `004-edit-priority-due-today` ([progress.md](progress.md#m7-plans--target-knowledge)). Recurrences are recorded on [B-30](#b-30) and [B-32](#b-32); the live results of T7.2–T7.4 on [B-20](#b-20)–[B-22](#b-22) and [B-35](#b-35)–[B-40](#b-40).

### <a id="b-43"></a>B-43 S05's embedded `plan check` output differs from a fresh run on a project's first increment
- **What:** S05 runs `plan check` at step 3 and creates `docs/factory/traceability.md` at step 4. On a project's first increment, the output S05 embeds in the Planning PR therefore has a `Notes:` line, "No docs/factory/traceability.md: there are no Done requirements to compare". A fresh `plan check` on the committed plan branch does not have it. The result is the same (`PASS`, 0 compared); only the text differs. But a reviewer, or a future code check of the embedded output against a fresh run ([B-38](#b-38)), sees a mismatch. Later increments are not affected, because the matrix already exists: Task Tracker increment 004's three rounds matched.
- **Candidates:** run `plan check` after step 4; or make the note independent of whether the matrix exists (for example "0 Done requirements to compare").
- **Source:** the M7 demo, Phase A (`factory-sandbox-m7-md` Planning PR #1, 2026-10-26) and Phase B (`factory-sandbox-m7-pdf` Planning PR #1, 2026-10-27): in both, `diff` of the embedded and the fresh output shows only the 3 lines of the `Notes:` block. [S05](../stations/S05-stories.md) steps 3–4. Not fixed during the demo, by the human's instruction.
- **Status:** verified · **Owner:** unassigned · **State:** open

### <a id="b-44"></a>B-44 Returning from an S11 stop to S09 is not described, and S09 cannot re-verify an unchanged commit
- **What:** two gaps, both met on Task Tracker #41.
  - **After an answered S11 question.** When `pr render` stops S11 (here on rule H3) and the human answers, the state engine names S11 again, which would hit the same problem: the fix is a change to the branch, which only S08 or S09 make. S11 documents `--station S11 --next S09` only for two cases, new `<D>` commits (step 1) and a failed final-commit check (step 7). The assistant used that hand-back for the answered question too, and said so.
  - **Re-verifying a commit that has not changed.** After S11 step 7 failed on a flaky run, S09 had to verify the same commit again. S09 step 3 always commits a `.factory/log.md` line before `verify run`, which would move the branch off the commit to be verified. The assistant skipped that commit for this run, so the log has no line for it.
- **Candidates:** S11's stop conditions say that, once a `pr render` question is answered, the station records S11 → S09; and S09 skips its step-3 commit when the story's tests are unchanged and only the evidence is missing for the branch head.
- **Source:** the M7 demo, Phase C (Task Tracker #41 and PR #42, 2026-10-28); [S11](../stations/S11-pr.md) steps 1, 4 and 7; [S09](../stations/S09-test.md) step 3
- **Milestone SR (2026-11-06):** part of [B-81](#b-81) (audit K2). SR3.3 closes both parts ([06-remediation-sr.md](06-remediation-sr.md#sr33-failures-carry-their-recovery-station)).
- **Status:** verified · **Owner:** SR3.3 (milestone SR; assigned 2026-11-06 with DEC-1, previously unassigned) · **State:** open

## M6 demo findings

Found while running the M6 demo on Task Tracker, increment `003-priority-filter` ([progress.md](progress.md#m6-deterministic-verification--review)). The recurrence of [B-18](#b-18) is recorded on that item.

### <a id="b-29"></a>B-29 S11's Done check cannot pass after a rework round
- **What:** in rework mode, S11 step 6 (the traceability commit) is skipped because the rows already list `#<P>` from the first run, so S11 makes no commit and the story branch's head carries S09's (or S08's) trailer. S11's Done check still requires `git -C <T> log origin/<B> -1 --format=%B` to show `Factory-Station: S11`, which cannot hold. The state engine reports `GATE_B_WAITING_REVIEW` regardless, so nothing is blocked; only the checklist is wrong. The same skip leaves the rows' test names stale when a rework renames tests (REQ-027 and REQ-028 on Task Tracker).
- **Source:** the M6 demo, point 4 (PR #37, rework round 1); [S11](../stations/S11-pr.md) step 6 and Done check
- **Status:** verified · **Owner:** unassigned · **State:** open

### <a id="b-30"></a>B-30 A `Changed test:` line must give a full path for a change outside any test
- **What:** `prbody.changed_tests` matches a change outside any test (an import, a locator helper) by checking that the declared text contains the file's full path. `Changed test: due-date-priority.spec.ts …` did not match `tests/e2e/due-date-priority.spec.ts`, so `pr render` reported rule H3 problems, and also warned that the declared line named no change. [S09](../stations/S09-test.md) step 2 does not say that a full path is needed. Candidates: say so in S09, or also match by file name.
- **Source:** the M6 demo, point 2: S11 stopped and asked on Task Tracker #34; the human approved an empty commit (`3f48c51`) with full-path lines; `scripts/factory/prbody.py` (`changed_tests`)
- **M7 demo, Task Tracker #41 (2026-10-28):** a related case, with a different cause. The S09 commit `03aabd8` widened the existing import on line 2 of `src/app/controller.test.ts`, a modified line outside any test, and wrote no `Changed test:` line at all. `pr render` stopped with "rule H3: a line outside any test in `src/app/controller.test.ts` changed without a `Changed test:` line", and S11 asked on #41. The human chose to avoid the change rather than declare it (#41, 2026-10-28T06:53:43Z): `fad92c6` restored the line and added the new imports on a separate line, which the rule does not count. A second stop-and-ask round in two demos for an import line. Candidates, besides those above: S09 step 2 could say that an edited import is a change to declare, or the rule could treat a widened import as an addition.
- **Milestone SR (2026-11-06):** part of [B-83](#b-83) (audit K4). SR4.3 closes it ([06-remediation-sr.md](06-remediation-sr.md#sr43-h3-at-s09-and-skip-marker-detection)).
- **Status:** verified · **Owner:** SR4.3 (milestone SR; assigned 2026-11-06 with DEC-1, previously unassigned) · **State:** open

### <a id="b-31"></a>B-31 No factory path for changing an acceptance criterion after Gate A
- **What:** a Gate B `/changes` renamed a label that AC1 and AC2 name. The AC verifier, which sees only the issue's criteria and the diff, correctly failed AC1, and S08 had to stop and ask, because the only "fix" would have undone the feedback. At the human's request, AC1 and AC2 were edited on the issue. STORY-015 in the approved `05-stories.md` on the target's `main` and two test names in `traceability.md` are now out of date, and no station records or reconciles such a change. Needs a decision: how a rework that changes an approved criterion updates the issue and the planning documents (for example a small planning PR, or S11 carrying the document changes).
- **Source:** the M6 demo, point 4 (the question and the human's decision on Task Tracker #34; PR #37)
- **Status:** verified · **Owner:** unassigned · **State:** open

### <a id="b-32"></a>B-32 Vitest sometimes cannot start a worker on a cold start
- **What:** on the Windows machine used, the first `npm test` after a pause sometimes fails before Playwright runs: Vitest reports `Failed to start forks worker for test files …/src/ui/render.test.ts` (`Timeout waiting for worker to respond`), that file does not run, and every test that ran passes. `verify run` then records `test fail`, which can spend a fix attempt. Every rerun has passed. It is environmental, on the target's side (Vitest's pool), but the factory cannot tell such a failure from a real one.
- **Source:** the B-26 integration (Task Tracker PR #31, 2026-10-22); the M6 demo, point 2 (`verify run` on `383ae7a`); the M7 demo (below)
- **M7 demo, Task Tracker #41 (2026-10-28):** S11 step 7's `verify run` on `88cb913`, a commit that changed only `traceability.md` and the log, failed the same way: 131 of 131 tests that ran passed, there was `1 error`, and Playwright did not run. The same code had passed twice on `fad92c6`. The factory recorded S11 → S09 and stopped rather than retry. On the human's go-ahead (`858cb907#1969`), the re-run on the same commit passed: Vitest 169, Playwright 94. No fix attempt was spent, because S11 sends the story back to S09 and does not count it.
- **Status:** observed · **Owner:** unassigned · **State:** open

### <a id="b-33"></a>B-33 Q7 Size counts the factory's own `.factory/log.md` lines
- **What:** `pr render` counts every changed line toward Q7, including the `.factory/log.md` line that each station run appends. A rework round therefore adds lines that no reviewer needs to read: PR #37 went from 397 to 401 of 400 lines through log lines alone, and Q7 warned (a warning, not a stop; see Accepted limitations, T6.3). Candidate: leave `.factory/log.md` out of Q7, as generated files are.
- **Source:** the M6 demo, point 4 (PR #37, `pr render`)
- **Status:** verified · **Owner:** unassigned · **State:** open

## Earlier findings assigned by the roadmap

The roadmap's open-findings table ([05-roadmap-m6-m9.md](05-roadmap-m6-m9.md), "Open findings from M2–M5") assigns these to tasks. They are listed here with their current state; the full descriptions are in [progress.md](progress.md).

| ID | Finding | Owner | State |
|---|---|---|---|
| <a id="b-18"></a>B-18 | The ID scanner counts mentions in the docs (M2 Problem 4, M5 follow-up 1) | T7.1 | **resolved** by [PR #50](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/50) (T7.1), merged as `5cc0e27`; pinned by `ProseMentionRegressionTest` (the M5 and M6 notes). History: in M5 the docs were reworded so that they mention no unallocated ID ([progress.md](progress.md), M5 record). The assistant restated this as an interim practice (`1bcf8818#1057`): keep literal `REQ-`/`STORY-` numbers out of prose under the target's `docs/factory/`, and check `increment show` before S05. This is guidance, not a recorded human decision. It struck again in the M6 demo (2026-10-23): the S01 analysis named the next free IDs, and `increment show` skipped to `REQ-028`; rewording the line in a follow-up S01 commit restored `REQ-027` ([progress.md](progress.md#m6-deterministic-verification--review)). T7.1's fix: only the IDs named in an increment's `02-requirements.md` or `05-stories.md` (in the working tree and at every Planning PR's head commit) and labelled story issues allocate. A mention anywhere else is only a warning ([task-log.md](task-log.md#t71-id-allocation-from-structured-sources-only)). **M7 demo (live):** after S01 committed an analysis and a knowledge base mentioning ten existing IDs in prose, `increment show` still gave `REQ-037`, `STORY-018`, with no warnings; both sandboxes started at `REQ-001`/`STORY-001` ([progress.md](progress.md#m7-plans--target-knowledge)). |
| <a id="b-19"></a>B-19 | Stale story markers without the label (M4 follow-up 1) | T7.1 | **resolved** by [PR #50](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/50) (T7.1, on merge): a marker counts only on an issue with the `factory:story` label, for IDs and for the next increment number; an unlabelled one is a warning |
| <a id="b-20"></a>B-20 | A PRD in `docs/` triggers S01 (M2 Problem 2, M4 follow-up 2) | T7.2 | **resolved** by [PR #51](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/51) (T7.2, on merge). The detection logic had already ignored `docs/**` and documents since T5.2 ([PR #32](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/32)). T7.2 adds a fixture for each layout and closes the remaining false positives: `.git*` files, root licence/notice/changelog/authors files, `CODEOWNERS`, `.editorconfig`, and the `.claude/`, `.vscode/` and `.idea/` folders; HTML still counts as code outside `docs/` (a static site). Live proof: the M7 demo ([task-log.md](task-log.md#t72-intake-and-project-detection)). **Shown (2026-10-26/27):** both sandboxes, holding only `README.md` and `docs/prd.md` or `docs/prd.pdf`, routed S00 → S02 ([progress.md](progress.md#m7-plans--target-knowledge)). |
| <a id="b-21"></a>B-21 | A PDF PRD can't be "copied unchanged" (M2 Problem 3) | T7.2 | **resolved** by [PR #51](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/51) (T7.2, on merge): S00 copies Markdown unchanged, gives a text file or a transcribed PDF a `<!-- factory:prd-source` header ([templates/README.md](../templates/README.md), "PRD source header"), and stops and asks for any other format or for a PDF whose requirements cannot be reproduced as text. Live proof: the M7 demo. **Shown (2026-10-27):** `00-prd.md` of `factory-sandbox-m7-pdf` starts with the header; its `Blob` equals `git hash-object docs/prd.pdf`; 518 of 518 words match the PDF text, and 42 of 42 non-blank lines match the approved Markdown apart from the declared inline styles ([progress.md](progress.md#m7-plans--target-knowledge)). The stop-and-ask path for an unreadable PDF was not exercised. |
| <a id="b-22"></a>B-22 | S00 runs `doctor` before `labels ensure` (M2 Problem 1) | T7.2 | **resolved** by [PR #51](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/51) (T7.2, on merge): S00 runs `labels ensure` first, then `doctor`; `/factory-target` says that missing labels alone are created by `/factory-start`. Live proof: the M7 demo. **Shown (2026-10-26/27):** on both new sandboxes, `labels ensure` reported `9 created` before `doctor`, which then reported `labels OK`, with no manual step ([progress.md](progress.md#m7-plans--target-knowledge)). |
| <a id="b-23"></a>B-23 | The Gate A `/changes` revision round has never been demonstrated (M2, M4, M5) | M6 demo | **resolved**: demonstrated in the M6 demo, point 1, on Task Tracker's Planning PR #33 ([progress.md](progress.md#m6-deterministic-verification--review)) |
| <a id="b-24"></a>B-24 | `main` has no branch protection (M5 follow-up 3). Milestone SR (2026-11-06): human action HA-3 (release gate RG-B), the runner's refusal in SR1.4 (d), and [B-64](#b-64) (audit N8) | T9.6 (`doctor`) and the runbook | open |
| <a id="b-25"></a>B-25 | Close-out wording on an increment's last story (M5 follow-up 2) | T6.4 | **resolved** by [PR #39](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/39) |
| — | Timed traceability walk-through, success criterion 6 (M5) | T6.4 | `trace` delivered by PR #39; the timed human walk moved to the M6 demo: see [B-17](#b-17) |
| — | Guard gaps: `git clone` outside the target, `/tmp`, `gh pr $(echo merge)` (M4) | T9.5 | see [B-12](#b-12), [B-13](#b-13), [B-09](#b-09) |

## Accepted limitations

Kept on purpose by the task that introduced them. Each is described in its PR.

| Task | Limitation | Source |
|---|---|---|
| T6.1 | cmd.exe-only syntax (`^`, `%NAME%`, `!NAME!`, `call`) is refused on every platform, which also rejects a few legitimate bash forms, such as a regex `'^test'` argument | [PR #36](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/36), "Notes for the reviewer" |
| T6.1 | `verify check --file` has no checkpoint, so it skips the "same branch as the checkpoint" rule (it still requires the branch head on `origin` and the approved config) | PR #36, "Notes for the reviewer" |
| T6.2 | Vitest's default reporter lists no passing test by name, so a unit-only AC needs a captured report or a verbose reporter to count as passed | [PR #37](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/37), "Limitations" 1 |
| T6.2 | `--report` is explicit, and nothing auto-detects report paths | PR #37, "Limitations" 2 |
| T6.2 | Name matching ignores the file, so two tests with the same name share their results | PR #37, "Limitations" 3 |
| T6.2 | A map over 20,000 characters is refused for the checkpoint note (fails closed) | PR #37, "Limitations" 4 |
| T6.2 | Out of reach: a weak or rewritten test that keeps its tag, moving local git refs (can only hide tests), edits outside the model's tools | PR #37, "Limitations" 5 |
| T6.3 | Enclosing tests are found by indentation, so unusual formatting can attribute a change to the file or miss an added line | [PR #38](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/38), "Limitations" 2 |
| T6.3 | Dependency detection reads eight manifest formats; others (Maven, Gradle, NuGet …) are not read | PR #38, "Limitations" 3 |
| T6.3 | Q7 "generated" relies on `.gitattributes` or a standard header | PR #38, "Limitations" 4 |
| T6.3 | Q8 reads GitHub check runs only, not legacy commit statuses | PR #38, "Limitations" 5 |
| T6.3 | Q7 over the limit is a warning, not a stop | PR #38, "Limitations" 7 |
| T6.4 | `trace` reads files at `--ref` from the local clone, so fetch first | [PR #39](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/39), "Limitations" |
| T6.4 | Close-out finds stories by their marker, while the state engine lists them by the `factory:story` label (a story whose label was removed: close-out errs towards "continue") | Final review, `c878c238#1216` |
| T6.4 | `trace /c:12` becomes the bare drive `C:` and fails with a blame error | Final review, `c878c238#1216` |
| T6.4 | The `trace` test fixture is a 300 KB git bundle of the test project's history; `test_trace` takes about 35 s on Windows | PR #39, "Limitations" |
| T7.1 | An ID deleted from both record files (`02-requirements.md`, `05-stories.md`), instead of being moved to `## Out of scope` as S05 requires, can be handed out again, because only a Planning PR's final head is read ([B-34](#b-34)) | [PR #50](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/50), pre-merge review (`34ce5c38#739`) |
| T7.1 | A stray mention inside a record file uses up an ID (the safe direction: the numbering skips, never reuses) | PR #50, pre-merge review (`34ce5c38#739`) |
| T7.2 | A root-level file named like repository metadata (`license*`, `licence*`, `copying*`, `notice*`, `changelog*`, `authors*`) is excluded from project detection whatever its suffix, so a root `changelog.py` or `notice.ts` does not count as code. This only matters when such a file is the repo's only code; nested files with these names still count | [PR #51](https://github.com/Nandan-krishnamurthy/ai-software-factory/pull/51), review correction (`34ce5c38#1412`); [task-log.md](task-log.md#t72-intake-and-project-detection) |
| T7.4 | `plan check`'s overlap score is lexical. A paraphrase in other words ("deadline" for "due date") is missed. Parallel wording is flagged: on the real plans, Task Tracker's REQ-034 ~ REQ-019 (both "reflected … within 100 ms of the user's action") scores 0.529, a known false positive that needs one Open question. The stop words and the singular rule are English. Every flag is a question for the human, never a verdict | [task-log.md](task-log.md#t74-plan-lint-and-overlap-detection) (P-C) |
| T7.4 | A potential overlap is resolved only by an explicit record with literal IDs: `- <done>: changed by <new>` under `## Changed or retired requirements`, or a question (a list item with `?`) naming both IDs under `## Open questions`. A range such as "REQ-022 to REQ-026" does not name REQ-025. The check sees that a question was recorded, not whether it is a good one; the human judges that at Gate A | [task-log.md](task-log.md#t74-plan-lint-and-overlap-detection) (P-C, review of PR #53) |
| T7.4 | The `- Files:` estimates are model-written, so the plan-time size check is only as good as the estimate; Q7 at Gate B still measures the real diff | [task-log.md](task-log.md#t74-plan-lint-and-overlap-detection) (P-A) |
| T7.4 | "Done" for the overlap check is the local matrix's `Implemented` status, not GitHub's record of merged PRs, which `/factory-status` uses | [task-log.md](task-log.md#t74-plan-lint-and-overlap-detection) (P-B) |
| T8.1 | The runner stops after an invocation whose result lists `permission_denials` (exit 6), but does not interrupt a fallback tool call within that invocation ([B-51](#b-51)) | [task-log.md](task-log.md#t81-headless-runner-factorypy-run---until-gate) (live check L3; Option A) |
| T8.1 | A factory guard block is reported as a permission denial, so it also stops the runner, even when the station then corrects itself ([B-52](#b-52)) | [task-log.md](task-log.md#t81-headless-runner-factorypy-run---until-gate) (live check L1) |
| T8.1 | `--allowedTools` names `MultiEdit` (decision R1), but Claude Code v2.1.316 exposes no `MultiEdit` tool: the headless session's tools were Bash, Edit, PowerShell and Write. Pre-allowing it has no effect | [task-log.md](task-log.md#t81-headless-runner-factorypy-run---until-gate) (live check L1, the session's `init` message) |
