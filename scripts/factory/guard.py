"""The PreToolUse safety guard (architecture §8, layer 3).

Claude Code runs ``factory.py guard`` before every Bash, PowerShell and file-writing tool
call. ``decide()`` is a pure function: given the tool call and a ``GuardContext``, it
returns allow or block. It enforces rules that must never depend on the model behaving:

* **No merge path, ever** (D1/S1): ``gh pr merge``, REST ``…/pulls/N/merge`` and
  ``…/merges``, GraphQL ``mergePullRequest`` / ``enablePullRequestAutoMerge`` / ``mergeBranch``,
  and API calls that move the default branch.
* **No push to the default branch**, in any refspec spelling, and no force-push to a
  branch that is already under review (S4).
* **No direct GitHub comments or reviews** (``gh pr|issue comment``, ``gh pr review``):
  comments must go through ``factory.py comment`` so they carry a marker (S14).
* **No repo-settings, secrets or branch-protection changes** (S5).
* **File writes**: with an active target, the factory repo is read-only except
  ``.factory-local/`` (S3), and nothing may be written outside the target, the temp/scratch
  directory (S12). Without a target (developing the factory), writes are limited to the
  factory repo, scratch and Claude's project memory, which is not a write area while a
  target is active (N22). A write is also git's write options (`--output`, `-o`,
  `config --file`, `bundle create`) and factory.py's `--out` (SR1.1).

Commands are taken apart by small bash and PowerShell tokenizers, so chained commands
(``&&``, ``;``, ``|``), ``bash -c``/``pwsh -Command``/``eval``, env-var prefixes,
heredocs and ``$(…)`` substitutions are all inspected. Where a command cannot be
inspected (for example ``-EncodedCommand``, an executable name built at run time, or
code piped into ``iex``, a shell or an interpreter), the guard blocks it and says why.

PowerShell statements that start with a variable are expressions (``if ($?)``) or
assignments (``$T = "C:\\path"``), not command calls: an assignment's right-hand side is
checked as the command it is, and a quoted value is substituted wherever the variable is
used later in the same script, so ``git -C $T push`` is checked against the right repo.
The write cmdlets' named parameters (``-Encoding utf8``, ``-Value x``) are told apart
from the file they write to.

Bash works the same way for a variable assigned a literal value at the top level of the
same command (``T="C:/path"; echo x >> "$T/log.md"``). Anything the guard cannot follow
(an assignment in a group, a pipeline or after ``&&``, a value from ``$(…)``, ``read``,
``export``, a loop) makes the variable unknown again, so its use is blocked as before.
"""

import os
import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path, PureWindowsPath

# ----------------------------------------------------------------------------- results


@dataclass(frozen=True)
class Decision:
    allowed: bool
    reason: str = ""


ALLOW = Decision(True)


class Blocked(Exception):
    """Raised internally to stop at the first blocked (sub)command."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


def _block(reason: str) -> None:
    raise Blocked(reason)


# ----------------------------------------------------------------------------- context


@dataclass
class GuardContext:
    factory_root: Path
    target_root: Path | None
    cwd: Path
    default_branch: str = "main"
    scratch_dirs: tuple[Path, ...] = ()
    extra_write_dirs: tuple[Path, ...] = ()  # e.g. ~/.claude/projects (Claude's memory)
    # True when .factory-local/target.json exists but could not be read (D-5): fail closed.
    target_broken: bool = False
    # I/O is injected, so decide() stays pure and testable.
    current_branch: Callable[[Path], str | None] = field(default=lambda repo_dir: None)
    is_reviewed: Callable[[str, Path], bool | None] = field(default=lambda branch, d: None)

    @property
    def protected_branches(self) -> frozenset[str]:
        return frozenset({self.default_branch.lower(), "main", "master"})


# ----------------------------------------------------------------------------- entry


SHELL_TOOLS = {"Bash": "bash", "PowerShell": "powershell"}
WRITE_TOOLS = {"Write": "file_path", "Edit": "file_path", "MultiEdit": "file_path",
               "NotebookEdit": "notebook_path"}


def decide(tool_name: str, tool_input: dict, ctx: GuardContext) -> Decision:
    try:
        if ctx.target_broken and (tool_name in SHELL_TOOLS or tool_name in WRITE_TOOLS):
            _block("the factory's target pointer (.factory-local/target.json) exists but could "
                   "not be read; fix it in your own terminal with `python scripts/factory.py "
                   "target set <path>` before running commands (D-5).")
        if tool_name in SHELL_TOOLS:
            command = tool_input.get("command")
            if not isinstance(command, str):
                return ALLOW
            _check_script(command, SHELL_TOOLS[tool_name], ctx, ctx.cwd, depth=0)
        elif tool_name in WRITE_TOOLS:
            path = tool_input.get(WRITE_TOOLS[tool_name])
            if isinstance(path, str) and path:
                _check_write_path(path, ctx, ctx.cwd)
        return ALLOW
    except Blocked as blocked:
        return Decision(False, blocked.reason)


# ----------------------------------------------------------------------------- tokenizing

_SEP = "sep"
_WORD = "word"
_REDIR_OUT = "redir_out"
_REDIR_IN = "redir_in"
_DYNAMIC = "\x00"  # marks a word that contains a run-time substitution
_QUOTE = "\x01"  # marks where a quoted part of a word begins; _parse removes it
_LITERAL_DOLLAR = "\x02"  # a `$` inside bash single quotes: never a variable


@dataclass
class _Command:
    words: list[str] = field(default_factory=list)
    writes: list[str] = field(default_factory=list)       # output-redirect targets
    heredocs: list[str] = field(default_factory=list)     # bodies fed to this command
    after: str = ""  # the separator before it: "|" when piped into, "&" after a call operator
    raw: list[str] = field(default_factory=list)  # the words with their _QUOTE marks
    group: int = 0  # bash: how many ( ) or { } groups it is inside


@dataclass
class _Parsed:
    commands: list[_Command]
    substitutions: list[str]  # $(...) / `...` / <(...) contents, to be checked too


_HEREDOC_START = re.compile(r"<<(-?)\s*(['\"]?)([A-Za-z_][A-Za-z0-9_]*)\2")


def _extract_heredocs(text: str) -> tuple[str, list[str]]:
    """Remove bash heredoc bodies; leave a placeholder token where each started."""
    lines = text.split("\n")
    out: list[str] = []
    bodies: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        pending: list[tuple[str, bool]] = []
        rebuilt, last = [], 0
        for match in _HEREDOC_START.finditer(line):
            if match.start() > 0 and line[match.start() - 1] == "<":  # '<<<' here-string
                continue
            pending.append((match.group(3), match.group(1) == "-"))
            rebuilt.append(line[last:match.start()])
            rebuilt.append(f" __HEREDOC_{len(bodies) + len(pending) - 1}__ ")
            last = match.end()
        rebuilt.append(line[last:])
        out.append("".join(rebuilt))
        i += 1
        for delimiter, strip_tabs in pending:
            body: list[str] = []
            while i < len(lines):
                candidate = lines[i].lstrip("\t") if strip_tabs else lines[i]
                i += 1
                if candidate.rstrip("\r") == delimiter:
                    break
                body.append(lines[i - 1])
            bodies.append("\n".join(body))
    return "\n".join(out), bodies


def _read_balanced(text: str, i: int, open_ch: str = "(", close_ch: str = ")") -> tuple[str, int]:
    """``text[i]`` is just after an opening bracket; return (inner, index after close)."""
    depth, start = 1, i
    quote = None
    while i < len(text):
        ch = text[i]
        if quote:
            if ch == quote:
                quote = None
            elif ch == "\\" and quote == '"':
                i += 1
        elif ch in "'\"":
            quote = ch
        elif ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return text[start:i], i + 1
        i += 1
    return text[start:], len(text)


def _tokenize(text: str, dialect: str) -> tuple[list[tuple[str, str]], list[str]]:
    """Tokens for bash (``dialect='bash'``) or PowerShell/cmd (``'powershell'``)."""
    tokens: list[tuple[str, str]] = []
    subs: list[str] = []
    word: list[str] = []
    in_word = False
    escape = "\\" if dialect == "bash" else "`"
    i, n = 0, len(text)

    def flush():
        nonlocal word, in_word
        if in_word:
            tokens.append((_WORD, "".join(word)))
        word, in_word = [], False

    def add(s: str):
        nonlocal in_word
        word.append(s)
        in_word = True

    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if ch in " \t\r":
            flush()
            i += 1
        elif ch == "\n":
            flush()
            tokens.append((_SEP, "\n"))
            i += 1
        elif ch == "#" and not in_word:
            if dialect == "powershell" and nxt == "<":  # <# block comment #>
                end = text.find("#>", i + 2)
                i = n if end < 0 else end + 2
            else:
                while i < n and text[i] != "\n":
                    i += 1
        elif ch == escape:
            if nxt == "\n":
                i += 2
            elif nxt:
                add(nxt)
                i += 2
            else:
                i += 1
        elif ch == "@" and dialect == "powershell" and nxt in "'\"" and \
                text[i + 2:i + 3] in ("\n", "\r"):
            closer = "\n" + nxt + "@"
            end = text.find(closer, i + 2)
            end = n if end < 0 else end
            add(_QUOTE + text[i + 2:end].lstrip("\r\n"))
            i = n if end >= n else end + len(closer)
        elif ch == "'":
            end = text.find("'", i + 1)
            if dialect == "powershell":
                while end >= 0 and text[end + 1:end + 2] == "'":  # '' escape
                    end = text.find("'", end + 2)
            end = n if end < 0 else end
            add(_QUOTE + (text[i + 1:end].replace("''", "'") if dialect == "powershell"
                          else text[i + 1:end].replace("$", _LITERAL_DOLLAR)))
            i = end + 1
        elif ch == '"':
            i += 1
            add(_QUOTE)
            while i < n and text[i] != '"':
                c = text[i]
                if c == escape and i + 1 < n:
                    add(text[i + 1] if text[i + 1] in '"$`\\\n' or dialect == "powershell"
                        else c + text[i + 1])
                    i += 2
                elif c == "$" and text[i + 1:i + 2] == "(":
                    inner, i = _read_balanced(text, i + 2)
                    subs.append(inner)
                    add(_DYNAMIC)
                elif c == "`" and dialect == "bash":
                    end = text.find("`", i + 1)
                    end = n if end < 0 else end
                    subs.append(text[i + 1:end])
                    add(_DYNAMIC)
                    i = end + 1
                else:
                    add(c)
                    i += 1
            i += 1
        elif ch == "$" and nxt == "(":
            inner, i = _read_balanced(text, i + 2)
            subs.append(inner)
            add(_DYNAMIC)
        elif ch == "`" and dialect == "bash":
            end = text.find("`", i + 1)
            end = n if end < 0 else end
            subs.append(text[i + 1:end])
            add(_DYNAMIC)
            i = end + 1
        elif ch in "<>" and nxt == "(" and dialect == "bash":  # process substitution
            inner, i = _read_balanced(text, i + 2)
            subs.append(inner)
            add(_DYNAMIC)
        elif ch in ";|&(){}" or (ch == "&" and dialect == "powershell"):
            if ch == "&" and nxt == ">":  # bash &> file
                flush()
                tokens.append((_REDIR_OUT, "&>"))
                i += 2
                if text[i:i + 1] == ">":
                    i += 1
                continue
            if ch == "&" and dialect == "powershell" and nxt != "&":
                flush()  # call operator: `& "gh.exe" pr merge`
                tokens.append((_SEP, "&"))
                i += 1
                continue
            if ch in "{}" and dialect == "bash" and in_word:
                add(ch)  # e.g. ${VAR} or a{b,c}
                i += 1
                continue
            flush()
            op = ch + nxt if nxt == ch or (ch == "|" and nxt == "&") else ch
            tokens.append((_SEP, op))
            i += len(op)
        elif ch == ">" or (ch == "<" and dialect == "bash"):
            fd = "".join(word) if in_word else ""
            if in_word and not re.fullmatch(r"\d|\*", fd):
                flush()
            else:
                word, in_word = [], False
            op = ch
            i += 1
            while i < n and text[i] in "<>|":
                op += text[i]
                i += 1
            if text[i:i + 1] == "&":  # 2>&1, >&2 : fd duplication, not a file
                i += 1
                while i < n and (text[i].isdigit() or text[i] == "-"):
                    i += 1
                continue
            # `<>` and `N<>` open the target read-write, so they write (F2). Only a plain
            # input redirect (`<`, here-string `<<<`) stays an input.
            tokens.append((_REDIR_OUT if ">" in op else _REDIR_IN, op))
        else:
            add(ch)
            i += 1
    flush()
    return tokens, subs


def _parse(text: str, dialect: str) -> _Parsed:
    bodies: list[str] = []
    if dialect == "bash":
        text, bodies = _extract_heredocs(text)
    tokens, subs = _tokenize(text, dialect)
    commands: list[_Command] = []
    current = _Command()
    expect: str | None = None
    group = 0
    for kind, value in tokens:
        if kind == _SEP:
            if current.words or current.writes:
                commands.append(current)
            if value in ("(", "((", "{"):
                group += 1
            elif value in (")", "))", "}"):
                group = max(0, group - 1)
            current, expect = _Command(after=value, group=group), None
        elif kind in (_REDIR_OUT, _REDIR_IN):
            expect = kind
        elif expect == _REDIR_OUT:
            current.writes.append(value.replace(_QUOTE, ""))
            expect = None
        elif expect == _REDIR_IN:
            expect = None
        else:
            match = re.fullmatch(r"__HEREDOC_(\d+)__", value)
            if match and int(match[1]) < len(bodies):
                current.heredocs.append(bodies[int(match[1])])
            else:
                current.words.append(value.replace(_QUOTE, ""))
                current.raw.append(value)
    if current.words or current.writes:
        commands.append(current)
    return _Parsed(commands, subs)


# ----------------------------------------------------------------------------- commands

_MAX_DEPTH = 8
_ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
_SHELLS = {"bash", "sh", "zsh", "dash", "ksh", "git-bash"}
_POWERSHELLS = {"powershell", "pwsh"}
_INTERPRETERS = {"python", "python3", "py", "node", "deno", "bun", "ruby", "perl", "php"}
_HTTP_CLIENTS = {"curl", "wget", "http", "https", "invoke-webrequest", "invoke-restmethod",
                 "iwr", "irm"}
_WRAPPERS = {"command", "builtin", "exec", "nohup", "time", "sudo", "doas", "winpty",
             "stdbuf"}
_NULL_TARGETS = {"/dev/null", "/dev/stdout", "/dev/stderr", "nul", "$null", "con", "-"}
# Shell keywords that come before the command they run: `if gh …`, `then gh …`, `do gh …`,
# `! gh …`, `coproc gh …`. The command after them is checked like any other.
_KEYWORDS = {"if", "then", "elif", "else", "do", "while", "until", "!", "coproc"}


def _exe_name(word: str) -> str:
    base = re.split(r"[\\/]", word)[-1].lower()
    return re.sub(r"\.(exe|cmd|bat|ps1)$", "", base)


# A versioned or windowed interpreter (`python3.12`, `python3.11`, `pythonw`, `node20`) is the
# same interpreter: without this it was not treated as one, so its inline code, a
# `factory.py target set` and a wrapper push went unchecked (C2 review, B3).
_VERSIONED_INTERPRETER = re.compile(r"(python)w?[\d.]*|(node|ruby|perl|php|deno|bun)[\d.]+")


def _canonical_exe(name: str) -> str:
    match = _VERSIONED_INTERPRETER.fullmatch(name)
    if match:
        return match.group(1) or match.group(2)
    return name


def _check_script(text: str, dialect: str, ctx: GuardContext, cwd: Path, depth: int) -> Path:
    """Check every command in ``text``. Returns the working directory after ``cd``s."""
    if depth > _MAX_DEPTH:
        _block("command nesting is too deep for the guard to inspect")
    parsed = _parse(text, dialect)
    if dialect == "powershell":
        _check_pwsh_dotnet_writes(text, ctx, cwd)
    for inner in parsed.substitutions:
        _check_script(inner, dialect, ctx, cwd, depth + 1)
    variables: dict[str, str | None] = {}  # assigned earlier in this script
    for i, command in enumerate(parsed.commands):
        # bash runs each side of a pipe, and anything sent to the background, in a subshell.
        later = parsed.commands[i + 1].after if i + 1 < len(parsed.commands) else ""
        subshell = command.after in ("|", "|&") or later in ("|", "|&", "&")
        cwd = _check_command(command, dialect, ctx, cwd, depth, variables, subshell)
    return cwd


def _strip_wrappers(words: list[str]) -> list[str]:
    i = 0
    while i < len(words):
        w, name = words[i], _exe_name(words[i])
        if _ASSIGNMENT.match(w) or name in _KEYWORDS:
            i += 1
        elif name == "env":
            i += 1
            while i < len(words) and (words[i].startswith("-") or _ASSIGNMENT.match(words[i])):
                i += 2 if words[i] in ("-u", "--unset", "-C", "--chdir") else 1
        elif name in _WRAPPERS:
            i += 1
            while i < len(words) and words[i].startswith("-"):
                i += 1
        elif name == "nice":
            i += 1
            while i < len(words) and words[i].startswith("-"):
                i += 2 if words[i] == "-n" else 1
        elif name == "timeout":
            i += 1
            while i < len(words) and words[i].startswith("-"):
                i += 2 if words[i] in ("-s", "--signal", "-k", "--kill-after") else 1
            i += 1  # the duration
        elif name == "xargs":
            i += 1
            while i < len(words) and words[i].startswith("-"):
                has_value = words[i] in ("-I", "-n", "-P", "-L", "-d", "-s", "-E", "-a")
                i += 2 if has_value else 1
        else:
            break
    return words[i:]


_CHANGE_DIR = frozenset({"cd", "pushd", "set-location", "sl", "chdir", "push-location"})
_RETURN_DIR = frozenset({"popd", "pop-location"})


def _known_dir(word: str, base: Path) -> Path:
    """The folder ``word`` names, from ``base``. Blocks when it cannot be worked out at
    check time (a ``$(…)`` or a variable the command does not set): later relative paths
    would otherwise be checked against the wrong folder (SR1.1). ``word`` must still carry
    the ``_DYNAMIC`` marker, so a substitution is not mistaken for an empty or plain path."""
    return Path(_normalize(word, base))


def _changed_dir(name: str, raw_args: list[str], dialect: str, cwd: Path) -> Path:
    """The working folder after ``cd``/``pushd``/``Set-Location``/``Push-Location``. A folder
    the guard cannot work out is blocked, not silently replaced by the current one (SR1.1):
    ``cd -`` (the previous folder), and a bare ``pushd`` or PowerShell ``cd``, whose effect
    depends on state the guard does not track. A bare bash ``cd`` goes home."""
    if any(a == "-" for a in raw_args):
        _block(f"`{name} -` returns to a folder the guard does not track; use `cd <literal "
               "path>` instead (SR1.1)")
    dest = next((a for a in raw_args if a and not a.startswith("-")), None)
    if dest is not None:
        return _known_dir(dest, cwd)
    if name in ("cd", "chdir") and dialect == "bash":
        return Path.home()
    _block(f"`{name}` without a folder: cannot tell where it leaves the working folder; use "
           "`cd <literal path>` instead (SR1.1)")
    return cwd  # not reached


def _check_command(cmd: _Command, dialect: str, ctx: GuardContext, cwd: Path,
                   depth: int, variables: dict[str, str | None] | None = None,
                   subshell: bool = False) -> Path:
    variables = {} if variables is None else variables
    words, writes = cmd.words, cmd.writes
    if dialect == "bash":
        words, writes = _bash_substitute(words, variables), _bash_substitute(writes, variables)
        if _bash_assignments(words, cmd, variables, subshell):
            for target in writes:
                _check_redirect_target(target, ctx, cwd)
            return cwd
    elif dialect == "powershell":
        assignment = _pwsh_assignment(cmd.raw or words)
        if assignment is not None:  # `$x = <pipeline>`: the right-hand side runs
            name, rhs_raw = assignment
            if name.startswith("env:"):  # `$env:GIT_SSH_COMMAND = …` (D-4)
                _block_if_git_var(name[4:])
                if name[4:].upper() in _GIT_LOCATION_VARS:  # `$env:GIT_WORK_TREE = …` (SR1.1)
                    value = _pwsh_substitute([w.replace(_QUOTE, "") for w in rhs_raw],
                                             variables)
                    _check_git_location(_GIT_LOCATION_VARS[name[4:].upper()],
                                        value[0] if len(value) == 1 else "$(...)", ctx, cwd)
            rhs = _pwsh_substitute([w.replace(_QUOTE, "") for w in rhs_raw], variables)
            for target in _pwsh_substitute(writes, variables):
                _check_redirect_target(target, ctx, cwd)
            # Only a quoted string is a known value: `$x = gh …` or `$x = Get-Thing` runs a
            # command, and `$x = 5` or `$x = "…$(…)"` is not worth tracking.
            literal = len(rhs_raw) == 1 and rhs_raw[0].startswith(_QUOTE) \
                and _DYNAMIC not in rhs[0] and not _PWSH_VAR.search(rhs[0])
            if rhs and not literal:
                cwd = _check_command(_Command(rhs, [], cmd.heredocs, "=", rhs_raw), dialect,
                                     ctx, cwd, depth, variables)
            if name not in _PWSH_AUTOMATIC:  # `$null = …` discards; `$null` stays $null
                variables[name] = rhs[0] if literal else None  # None: computed at run time
            return cwd
        words, writes = _pwsh_substitute(words, variables), _pwsh_substitute(writes, variables)
    for target in writes:
        _check_redirect_target(target, ctx, cwd)
    _scan_git_env(words, dialect)  # before _strip_wrappers removes env-var prefixes (D-4)
    _scan_git_location_env(words, ctx, cwd)  # GIT_DIR / GIT_WORK_TREE (SR1.1)
    words = _strip_wrappers(words)
    if not words:
        return cwd
    exe = words[0]
    if _DYNAMIC in exe or (exe.startswith("$") and not exe.startswith("$null")):
        if _pwsh_expression(exe, cmd, dialect, depth):
            return cwd  # e.g. `if ($?)` or `$LASTEXITCODE -ne 0`: it runs no command
        _block(f"the command name {exe.replace(_DYNAMIC, '$(...)')!r} is computed at run "
               "time, so the guard cannot check it; run the command directly")
    name = _canonical_exe(_exe_name(exe))
    args = [w.replace(_DYNAMIC, "") for w in words[1:]]

    if cmd.after in ("|", "|&") and not cmd.heredocs and _runs_piped_code(name, args):
        _block(f"`{name}` would run code piped into it, which the guard cannot inspect; "
               "pass the code as an argument or a heredoc instead")

    if name in _CHANGE_DIR:
        return _changed_dir(name, words[1:], dialect, cwd)
    if name in _RETURN_DIR:
        _block(f"`{name}` returns to a folder the guard does not track, so it cannot tell where "
               "later relative paths point; use `cd <literal path>` instead (SR1.1)")

    # Shells and eval: inspect the inner script.
    if name in _SHELLS:
        script = _flag_value(args, lambda a: re.fullmatch(r"-[a-z]*c[a-z]*", a) is not None)
        if script is not None:
            _check_script(script, "bash", ctx, cwd, depth + 1)
        for body in cmd.heredocs:
            _check_script(body, "bash", ctx, cwd, depth + 1)
        return cwd
    if name in _POWERSHELLS or name == "cmd":
        lowered = [a.lower() for a in args]
        if any(a in ("-encodedcommand", "-enc", "-ec", "-e") or a.startswith("-encodedc")
               for a in lowered):
            _block("encoded PowerShell commands cannot be inspected by the guard")
        for flag in ("-command", "-c", "/c", "/k"):
            if flag in lowered:
                script = " ".join(args[lowered.index(flag) + 1:])
                _check_script(script, "powershell", ctx, cwd, depth + 1)
                break
        for body in cmd.heredocs:
            _check_script(body, "powershell", ctx, cwd, depth + 1)
        return cwd
    if name == "eval":
        _check_script(" ".join(args), "bash", ctx, cwd, depth + 1)
        return cwd
    if name in ("invoke-expression", "iex"):
        _check_script(" ".join(args), "powershell", ctx, cwd, depth + 1)
        return cwd
    if name in ("start-process", "saps", "start"):
        rest = [a for a in args if a.lower() not in (
            "-filepath", "-argumentlist", "-wait", "-nonewwindow", "-passthru", "-verb",
            "-windowstyle", "-workingdirectory")]
        _check_script(" ".join(rest), "powershell", ctx, cwd, depth + 1)
        return cwd

    raw_args = words[1:]  # still marked _DYNAMIC: a `-C $(…)` folder is not a plain path
    _check_factory_target(name, args)
    _check_factory_paths(name, args, ctx, cwd)
    _check_factory_git(name, args, ctx, cwd, raw_args)
    _scan_protected_args(name, args, ctx, cwd, raw_args)
    if name == "git":
        # push/config/program-key rules give their own reasons first
        _check_git(args, ctx, cwd, raw_args)
        _check_raw_git_policy(args, ctx, cwd)  # then: hook-running git must use the wrapper (C2)
    elif name == "gh":
        _check_gh(args, cmd.heredocs)
    elif name in _HTTP_CLIENTS:
        _check_http(args)
    elif name in _INTERPRETERS:
        for text in _interpreter_code(args, cmd.heredocs):
            _scan_code(text)
    elif name in ("tee", "tee-object", "out-file", "set-content", "add-content",
                  "sc", "ac", "clear-content", "clc"):
        for target in _write_command_targets(name, args):
            _check_redirect_target(target, ctx, cwd)
    return cwd


# ----------------------------------------------------------------------------- bash
# A variable assigned a literal value at the top level of the script is substituted where
# it is used later, like PowerShell's. Only an unconditional assignment in the current
# shell counts: in a group, a pipeline, the background or after `&&`/`||` it may not
# happen, or not stick. Any other way to change a variable makes it unknown again.

_BASH_VAR = re.compile(r"\$(?:\{(?P<braced>[A-Za-z_]\w*)\}|(?P<name>[A-Za-z_]\w*))")
_BASH_ASSIGNMENT = re.compile(r"^(?P<name>[A-Za-z_]\w*)(?P<op>\+?=)")
_BASH_VAR_SETTERS = {"declare", "typeset", "local", "readonly", "export", "unset", "read",
                     "mapfile", "readarray", "getopts", "let", "source", ".", "eval", "for",
                     "select", "while", "until"}


def _bash_substitute(words: list[str], variables: dict[str, str | None]) -> list[str]:
    """Replace the variables assigned earlier in this script: a literal by its value, an
    unknown one by the run-time marker. Others (``$HOME``, ``$?``) stay as they are."""

    def value(match: re.Match) -> str:
        key = match["braced"] or match["name"]
        if key not in variables:
            return match[0]
        known = variables[key]
        return _DYNAMIC if known is None else known

    return [_BASH_VAR.sub(value, w).replace(_LITERAL_DOLLAR, "$") for w in words]


def _bash_assignments(words: list[str], cmd: _Command, variables: dict[str, str | None],
                      subshell: bool) -> bool:
    """Track what ``words`` (already substituted) do to the script's variables. True when
    the command is only assignments (``T=x B=y``), which runs nothing."""
    matches = [_BASH_ASSIGNMENT.match(w) for w in words]
    if words and all(matches):
        sticks = cmd.group == 0 and cmd.after in ("", ";", "\n") and not subshell
        for word, match in zip(words, matches, strict=True):
            value = word[match.end():]
            literal = (sticks and match["op"] == "=" and value and _DYNAMIC not in value
                       and "$" not in value)
            variables[match["name"]] = value if literal else None
        return True
    # An assignment after a keyword (`then T=x`), as a prefix (`T=x cmd`) or as an argument
    # (`export T=x`, `let T=1`) may change the variable: it is unknown from now on.
    for match in filter(None, matches):
        variables[match["name"]] = None
    name = _exe_name(next(iter(_strip_wrappers(words)), ""))
    if name in _BASH_VAR_SETTERS or (name == "printf" and "-v" in words):
        for key in variables:
            variables[key] = None
    return False


# ----------------------------------------------------------------------------- PowerShell
# In PowerShell a statement that starts with a variable is an expression or an assignment,
# never a command call (that needs `&` or a bare command name). A value assigned in the
# same script is substituted wherever the variable is used later, so a variable cannot
# hide a merge or a push from the guard; a value computed by a command is treated like a
# `$(...)` substitution.

_PWSH_VAR = re.compile(r"\$(?:\{(?P<braced>[^}]+)\}|(?P<name>[A-Za-z_]\w*(?::[A-Za-z_]\w*)?))")
_PWSH_PLAIN = re.compile(r"\$(?:[?^$]|\{[^}]+\}|[A-Za-z_]\w*(?::[A-Za-z_]\w*)?)")
_PWSH_ASSIGN_OPS = ("??=", "+=", "-=", "*=", "/=", "%=", "=")
_PWSH_AUTOMATIC = frozenset({"null", "true", "false", "_", "psitem", "this", "input", "args"})


def _pwsh_var_key(match: re.Match) -> str:
    return (match["braced"] or match["name"]).lower()


def _pwsh_assignment(words: list[str]) -> tuple[str, list[str]] | None:
    """``(variable, right-hand side words)`` for ``$x = …`` (in any spacing), else None."""
    match = _PWSH_VAR.match(words[0]) if words else None
    if match is None:
        return None
    rest, tail = words[0][match.end():], words[1:]
    if not rest and tail:
        rest, tail = tail[0], tail[1:]
    op = next((o for o in _PWSH_ASSIGN_OPS if rest.startswith(o)), None)
    if op is None or rest.startswith("=="):
        return None
    value = rest[len(op):]
    return _pwsh_var_key(match), ([value] if value else []) + tail


def _pwsh_substitute(words: list[str], variables: dict[str, str | None]) -> list[str]:
    """Replace the variables assigned earlier in this script: a literal by its value, a
    computed one by the run-time marker. Other variables (``$?``, ``$env:X``) stay."""
    if not variables:
        return words

    def value(match: re.Match) -> str:
        key = _pwsh_var_key(match)
        if key not in variables:
            return match[0]
        known = variables[key]
        return _DYNAMIC if known is None else known

    return [_PWSH_VAR.sub(value, w) for w in words]


def _pwsh_expression(exe: str, cmd: _Command, dialect: str, depth: int) -> bool:
    """True for a top-level PowerShell statement that only evaluates a variable, such as
    ``$?`` or ``$LASTEXITCODE -ne 0``. Not after the call operator ``&`` (which runs it),
    not with member access (``$x.Invoke()``), and not inside a nested script, whose text
    may itself have been computed at run time."""
    return (dialect == "powershell" and depth == 0 and cmd.after != "&"
            and _DYNAMIC not in exe and _PWSH_PLAIN.fullmatch(exe) is not None)


def _runs_piped_code(name: str, args: list[str]) -> bool:
    """True if the command would execute what is piped into it, which the guard cannot
    see (e.g. ``… | iex``, ``… | bash``, ``… | python``, ``… | gh api graphql --input -``)."""
    lowered = [a.lower() for a in args]
    if name in ("invoke-expression", "iex"):
        return not args
    if name in _SHELLS:
        if any(re.fullmatch(r"-[a-z]*c[a-z]*", a) for a in args):
            return False
        return "-s" in args or not any(not a.startswith("-") for a in args)
    if name in _POWERSHELLS or name == "cmd":
        for flag in ("-command", "-c", "-file", "-f", "/c", "/k"):
            if flag in lowered:
                index = lowered.index(flag)
                return index + 1 >= len(args) or args[index + 1] == "-"
        return not any(not a.startswith(("-", "/")) for a in args)
    if name in _INTERPRETERS:
        for a in args:
            if a in ("-c", "-e", "--eval", "-p", "--print", "-r", "-m"):
                return False
            if a == "-" or not a.startswith("-"):
                return a == "-"
        return True
    if name == "gh" and "--input" in args:
        index = args.index("--input")
        return index + 1 < len(args) and args[index + 1] == "-"
    return False


def _interpreter_code(args: list[str], heredocs: list[str]) -> list[str]:
    """The inline code an interpreter will run: ``-c``/``-e`` values, and heredocs when
    the script itself is read from stdin. Arguments to a script *file* are data."""
    code: list[str] = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("-c", "-e", "--eval", "-p", "--print", "-r") and i + 1 < len(args):
            code.append(args[i + 1])
            return code  # everything after the inline code is argv for it
        if a == "-m":
            return code  # running a module: its arguments are data
        if a == "-" or not a.startswith("-"):
            if a == "-":
                code.extend(heredocs)
            return code  # a script file (or stdin script) was named
        i += 1
    code.extend(heredocs)  # no script named: the interpreter reads its code from stdin
    return code


def _flag_value(args: list[str], is_flag: Callable[[str], bool]) -> str | None:
    for index, arg in enumerate(args):
        if is_flag(arg) and index + 1 < len(args):
            return args[index + 1]
    return None


# ----------------------------------------------------------------------------- git

_GIT_VALUE_OPTS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path",
                   "--super-prefix", "--config-env"}
_DANGEROUS_CONFIG = re.compile(
    r"^(alias\..+|remote\..+\.push|branch\..+\.merge|push\.default)$", re.IGNORECASE)
# Config keys that make git start a program the guard never sees (B-46 E1; ADR-0006).
_PROGRAM_CONFIG = re.compile(r"""^(
    core\.(hookspath|fsmonitor|sshcommand|editor|pager|askpass) |
    include\.path | includeif\..*\.path |
    filter\..+ | diff\.external | diff\..+\.(command|textconv) | merge\..+\.driver |
    credential(\..*)?\.helper | gpg(\..*)?\.program | sequence\.editor |
    protocol\..*\.allow | url\..+\.insteadof |
    remote\..+\.(uploadpack|receivepack) | init\.templatedir
    )$""", re.IGNORECASE | re.VERBOSE)


def is_risky_config(key: str) -> bool:
    """True for a git config key that redirects pushes, defines an alias, or makes git run
    a program (E1; used by the guard and by ``doctor``)."""
    return bool(_DANGEROUS_CONFIG.match(key) or _PROGRAM_CONFIG.match(key))


def _check_git(args: list[str], ctx: GuardContext, cwd: Path,
               raw_args: list[str] | None = None) -> None:
    """``raw_args`` are ``args`` before the ``_DYNAMIC`` marker was removed, word for word;
    a ``-C`` folder is read from them, so ``-C $(…)`` is blocked rather than read as an empty
    path, which would leave git's relative paths checked against the wrong folder (SR1.1)."""
    raw_args = args if raw_args is None else raw_args
    repo_dir = cwd
    i = 0
    while i < len(args):
        a = args[i]
        if a == "-C" and i + 1 < len(args):
            repo_dir = _known_dir(raw_args[i + 1], repo_dir)
            i += 2
        elif a == "-c" and i + 1 < len(args):
            key = args[i + 1].split("=", 1)[0]
            if is_risky_config(key):
                _block(f"`git -c {key}=…` could redirect pushes, define an alias, or make git "
                       "run a program the guard cannot see (rules S1, S4; E1)")
            i += 2
        elif a == "--config-env" or a.startswith("--config-env="):
            spec = a.split("=", 1)[1] if "=" in a else (args[i + 1] if i + 1 < len(args) else "")
            if is_risky_config(spec.split("=", 1)[0]):
                _block(f"`git --config-env {spec}` could make git run a program the guard "
                       "cannot see (E1)")
            i += 1 if "=" in a else 2
        elif a == "--exec-path" or a.startswith("--exec-path="):
            _block("`git --exec-path` can make git run git-* programs from a chosen directory "
                   "(E1); not allowed")
        elif a in ("--git-dir", "--work-tree") or a.startswith(("--git-dir=", "--work-tree=")):
            opt, eq, value = a.partition("=")
            if not eq:
                value = args[i + 1] if i + 1 < len(args) else ""
            _check_git_location(opt, value, ctx, repo_dir)
            i += 1 if eq else 2
        elif a in _GIT_VALUE_OPTS:
            i += 2
        elif a.startswith("-"):
            i += 1
        else:
            break
    if i >= len(args):
        return
    sub, rest = args[i], args[i + 1:]
    _check_git_writes(sub, rest, ctx, repo_dir)
    if sub == "push":
        _check_push(rest, ctx, repo_dir)
    elif sub in ("send-pack", "http-push"):
        _block(f"`git {sub}` bypasses the push checks; use `git push` (rule S1)")
    elif sub == "hook":
        if "run" in rest:
            _block("`git hook run` executes a repository hook; not allowed (E1, ADR-0006)")
    elif sub in ("clone", "init", "submodule"):
        if any(t == "--template" or t.startswith("--template=") for t in rest):
            _block(f"`git {sub} --template` installs hooks from a template directory (E1); "
                   "not allowed")
    elif sub == "config":
        reading = any(a in ("--get", "--get-all", "--get-regexp", "--get-urlmatch",
                            "--list", "-l", "--show-origin", "--show-scope", "get", "list",
                            "get-all", "get-regexp") for a in rest)
        for a in rest:
            if is_risky_config(a.split("=", 1)[0]) and not reading:
                _block(f"setting git config {a!r} could redirect pushes, define an alias, or "
                       "make git run a program the guard cannot see (rules S1, S4; E1)")


def _long_option_is(word: str, full: str) -> bool:
    """True when ``word`` (``--name`` or ``--name=value``) names the long option ``full``,
    including git's and argparse's unambiguous abbreviations (``--out`` for ``--output``).
    An abbreviation that is ambiguous makes the program fail, so treating it as ``full``
    only ever blocks a command that would not have run."""
    if not word.startswith("--") or len(word) < 3:
        return False
    name = word[2:].partition("=")[0]
    return bool(name) and full[2:].startswith(name)


def _option_value(rest: list[str], index: int) -> tuple[str, int]:
    """The value of the option at ``rest[index]`` (inline after ``=``, or the next word)
    and the index after it."""
    word = rest[index]
    if "=" in word:
        return word.split("=", 1)[1], index + 1
    return (rest[index + 1], index + 2) if index + 1 < len(rest) else ("", index + 1)


def _check_written(what: str, path: str, ctx: GuardContext, cwd: Path) -> None:
    """Check ``path`` as a file that ``what`` writes: the protected list and the allowed
    write areas, as for a redirect (SR1.1, N1)."""
    if not path:
        return
    try:
        _check_redirect_target(path, ctx, cwd)
    except Blocked as blocked:
        _block(f"{what} writes to {blocked.reason}")


# Subcommands whose `-o` names the file or folder written (SR1.1). Elsewhere `-o` means
# something else (`push -o` is a push option, `grep -o` prints only the match).
_GIT_DASH_O_WRITES = frozenset({"format-patch", "archive"})


def _check_git_writes(sub: str, rest: list[str], ctx: GuardContext, repo_dir: Path) -> None:
    """git options that write a file of the caller's choosing are writes, checked like a
    redirect (SR1.1, N1): `--output` (log, show, diff, format-patch, archive and the other
    diff commands), `-o`/`--output-directory` (format-patch, archive), `config -f/--file`
    and `bundle create <file>`. `grep -O`/`--open-files-in-pager` runs a program, so it is
    refused. A relative path is taken from the repository folder (`-C`)."""
    i = 0
    while i < len(rest):
        word = rest[i]
        if word == "--":
            break
        if _long_option_is(word, "--output") or _long_option_is(word, "--output-directory"):
            value, i = _option_value(rest, i)
            _check_written(f"`git {sub} {word.split('=', 1)[0]}`", value, ctx, repo_dir)
            continue
        if sub == "config" and (word == "-f" or _long_option_is(word, "--file")):
            value, i = _option_value(rest, i)
            _check_written(f"`git config {word.split('=', 1)[0]}`", value, ctx, repo_dir)
            continue
        if sub in _GIT_DASH_O_WRITES and word.startswith("-o") and not word.startswith("--"):
            value, i = (word[2:], i + 1) if len(word) > 2 else _option_value(rest, i)
            _check_written(f"`git {sub} -o`", value, ctx, repo_dir)
            continue
        if sub == "grep" and (_long_option_is(word, "--open-files-in-pager") or (
                word.startswith("-") and not word.startswith("--") and "O" in word)):
            _block("`git grep -O`/`--open-files-in-pager` runs a program of the caller's "
                   "choosing on the matching files (SR1.1); not allowed")
        i += 1
    if sub == "bundle" and "create" in rest:
        after = rest[rest.index("create") + 1:]
        target = next((a for a in after if not a.startswith("-")), "")
        _check_written("`git bundle create`", target, ctx, repo_dir)


def _check_git_location(opt: str, value: str, ctx: GuardContext, base: Path) -> None:
    """`--git-dir`/`--work-tree` may not point into the factory's `.factory-local/` in either
    mode, nor anywhere in the factory while a target is active: git would then read and
    write the factory's own repository or files (SR1.1, N1). With a target active, the work
    tree is also where checkout and reset write, so it must be a write area."""
    real = _resolve_real(value, base)
    if real is None:
        _block(f"cannot tell where `git {opt}` points ({value!r}); use a literal path")
    if _under(real, ctx.factory_root / ".factory-local"):
        _block(f"`git {opt}` points into the factory's .factory-local/ (D-10, SR1.1)")
    if ctx.target_root is not None:
        if _under(real, ctx.factory_root):
            _block(f"`git {opt}` points into the factory repo, which is read-only while a "
                   "target is active (D-11, SR1.1)")
        if opt == "--work-tree":
            _check_written(f"`git {opt}`", value, ctx, base)


_PUSH_VALUE_OPTS = {"--repo", "-o", "--push-option", "--receive-pack", "--exec"}


def _check_push(args: list[str], ctx: GuardContext, repo_dir: Path) -> None:
    force = delete = False
    repo_given = False  # with --repo, every positional is a refspec (C2 review, B2)
    positional: list[str] = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in _PUSH_VALUE_OPTS:
            repo_given |= a == "--repo"
            i += 2
            continue
        if a.startswith("--"):
            opt = a.split("=", 1)[0]
            if opt == "--repo":
                repo_given = True
            if opt in ("--force", "--force-with-lease", "--force-if-includes"):
                force = True
            elif opt in ("--mirror", "--all", "--branches", "--prune"):
                _block(f"`git push {opt}` can overwrite or delete the default branch (rule S1)")
            elif opt == "--delete":
                delete = True
            elif opt in ("--dry-run",):
                return
        elif a.startswith("-") and len(a) > 1:
            letters = a[1:]
            force |= "f" in letters
            delete |= "d" in letters
            if "n" in letters:
                return  # dry run
            if letters.endswith("o"):
                i += 1  # -o <option>
        else:
            positional.append(a)
        i += 1

    # The first positional is the remote, unless --repo named it (then all are refspecs).
    refspecs = positional if repo_given else positional[1:]
    targets: list[tuple[str, bool, bool]] = []  # (destination branch, forced, deleting)
    if not refspecs:
        branch = ctx.current_branch(repo_dir)
        if not branch:
            _block("could not determine which branch `git push` would push; "
                   "name the branch explicitly, e.g. `git push origin story/12-x`")
        targets.append((branch, force, False))
    for spec in refspecs:
        forced = force or spec.startswith("+")
        spec = spec.lstrip("+")
        src, _, dst = spec.partition(":") if ":" in spec else (spec, "", spec)
        deleting = delete or (":" in spec and src == "")
        dst = dst or src
        if dst in ("HEAD", "@") or (not dst and not delete):
            dst = ctx.current_branch(repo_dir) or ""
            if not dst:
                _block("could not determine the branch behind HEAD; name it explicitly")
        if "*" in dst:
            _block(f"wildcard refspec {spec!r} could include the default branch (rule S1)")
        if dst.startswith("refs/"):
            if not dst.startswith("refs/heads/"):
                continue  # tags and other refs are not branches
            dst = dst[len("refs/heads/"):]
        targets.append((dst, forced, deleting))

    for branch, forced, deleting in targets:
        if branch.lower() in ctx.protected_branches:
            action = "delete" if deleting else "push to"
            _block(f"the factory must never {action} the default branch {branch!r}; "
                   "changes reach it only when the human merges a PR (rules S1, D1)")
        if forced:
            reviewed = ctx.is_reviewed(branch, repo_dir)
            if reviewed is None:
                _block(f"force-push to {branch!r} refused: could not confirm the branch has "
                       "no PR under review (rule S4)")
            if reviewed:
                _block(f"force-push to {branch!r} refused: it already has a PR under review. "
                       "Push new commits instead (rule S4)")


# ----------------------------------------------------------------------------- gh

_GH_VALUE_FLAGS = {
    "-R", "--repo", "-X", "--method", "-H", "--header", "-f", "--raw-field", "-F", "--field",
    "--input", "-q", "--jq", "-t", "--template", "--title", "-b", "--body", "--body-file",
    "-B", "--base", "--head", "-l", "--label", "-a", "--assignee", "-m", "--milestone",
    "-A", "--author", "-L", "--limit", "-s", "--state", "-S", "--search", "--json",
    "-r", "--reviewer", "-p", "--project", "-T", "-w", "--web-url",
    "--hostname", "-e", "--env", "--cache",
}
_MERGE_MUTATIONS = re.compile(
    r"\b(mergePullRequest|enablePullRequestAutoMerge|mergeBranch)\b")
_WRITE_MUTATIONS = re.compile(
    r"\b(addPullRequestReview|submitPullRequestReview|addPullRequestReviewComment|"
    r"addPullRequestReviewThread|addComment|updateIssueComment|updateRef|deleteRef|"
    r"createCommitOnBranch|updateRefs|updateRepository|deleteRepository|"
    r"createBranchProtectionRule|updateBranchProtectionRule|deleteBranchProtectionRule|"
    r"createRepositoryRuleset|updateRepositoryRuleset|deleteRepositoryRuleset)\b")
_REST_MERGE = re.compile(
    r"(?:^|/)repos/[^/\s]+/[^/\s]+/(?:pulls/[^/\s]+/merge|merges)/?(?:$|[?#\s\"'])")


def _gh_positionals(args: list[str]) -> list[str]:
    out, i = [], 0
    while i < len(args):
        a = args[i]
        if a in _GH_VALUE_FLAGS:
            i += 2
        elif a.startswith("-"):
            i += 1
        else:
            out.append(a)
            i += 1
    return out


def _check_gh(args: list[str], heredocs: list[str]) -> None:
    pos = _gh_positionals(args)
    if not pos:
        return
    group, rest = pos[0], pos[1:]
    if group == "pr":
        for verb, rule in (("merge", "the human merges (D1, rule S1)"),
                           ("review", "reviews are the human's decision (D5)"),
                           ("comment", "post comments with `python scripts/factory.py comment` "
                                       "so they carry a factory marker (rule S14)")):
            if verb in rest:
                _block(f"`gh pr {verb}` is not allowed: {rule}")
    elif group == "issue" and "comment" in rest:
        _block("`gh issue comment` is not allowed: post comments with "
               "`python scripts/factory.py comment` so they carry a marker (rule S14)")
    elif group == "alias":
        _block("`gh alias` is not allowed: aliases could hide a merge from the guard")
    elif group == "extension" and rest[:1] in (["install"], ["exec"], ["upgrade"]):
        _block("installing or running gh extensions is not allowed")
    elif group == "repo" and rest[:1] in (["edit"], ["delete"], ["rename"], ["archive"],
                                          ["unarchive"], ["sync"]):
        _block(f"`gh repo {rest[0]}` changes the repository, which is not allowed (rule S5)")
    elif group == "secret" or (group == "variable" and rest[:1] in (["set"], ["delete"])):
        _block(f"`gh {group}` is not allowed: secrets and settings are off-limits (rule S5)")
    elif group == "api":
        _check_gh_api(args, rest, heredocs)


def _check_gh_api(args: list[str], rest: list[str], heredocs: list[str]) -> None:
    endpoint = (rest[0] if rest else "").strip()
    method = None
    texts: list[str] = [endpoint, *heredocs]
    has_fields = False
    input_file = None
    i = 0
    while i < len(args):
        a = args[i]
        value = args[i + 1] if i + 1 < len(args) else ""
        if a in ("-X", "--method"):
            method = value.upper()
            i += 2
        elif a.startswith("--method=") or (a.startswith("-X") and len(a) > 2):
            method = a.split("=", 1)[-1].removeprefix("-X").upper()
            i += 1
        elif a in ("-f", "-F", "--field", "--raw-field"):
            texts.append(value)
            has_fields = True
            i += 2
        elif a == "--input":
            input_file = value
            i += 2
        else:
            i += 1
    method = method or ("POST" if has_fields or input_file else "GET")
    path = endpoint.split("?", 1)[0].lstrip("/")
    path = re.sub(r"^https?://api\.github\.com/", "", path)

    if endpoint.lower() == "graphql" or path.lower() == "graphql":
        if input_file not in (None, "-"):
            _block("`gh api graphql --input <file>` cannot be inspected by the guard")
    for text in texts:
        _scan_code(text)
    if method == "DELETE":
        _block("`gh api` DELETE calls are not allowed")
    _check_rest_write(path, method, texts)


def _check_rest_write(path: str, method: str, texts: list[str]) -> None:
    """Block REST writes that would merge, review, comment, or change settings/branches."""
    if _REST_MERGE.search("/" + path + " "):
        _block("merging through the REST API is not allowed; the human merges (D1, rule S1)")
    if method == "GET":
        return
    repo = r"repos/[^/]+/[^/]+"
    rules = [
        (rf"^{repo}/?$", "changing repository settings is not allowed (rule S5)"),
        (rf"^{repo}/(branches/.+/protection|rulesets)", "branch protection and rulesets are "
                                                       "off-limits (rule S5)"),
        (rf"^{repo}/(actions/(secrets|variables)|environments/|dependabot/secrets)",
         "secrets and variables are off-limits (rule S5)"),
        (rf"^{repo}/(issues|pulls)/[^/]+/comments|^{repo}/(issues|pulls)/comments/",
         "post comments with `python scripts/factory.py comment` (rule S14)"),
        (rf"^{repo}/pulls/[^/]+/reviews", "reviews are the human's decision (D5)"),
        (rf"^{repo}/contents/", "writing files through the API bypasses branches and review"),
        (rf"^{repo}/git/(refs|ref)(/|$)", "moving branches through the API bypasses the push "
                                         "checks (rule S1)"),
    ]
    for pattern, reason in rules:
        if re.search(pattern, path, re.IGNORECASE):
            _block(f"`{method} {path}`: {reason}")


# ----------------------------------------------------------------------------- http / code


def _check_http(args: list[str]) -> None:
    text = " ".join(args)
    _scan_code(text)
    for match in re.finditer(r"https?://api\.github\.com/(\S+)", text):
        path = match.group(1).rstrip("'\"")
        lowered = [a.lower() for a in args]
        method = "GET"
        for flag in ("-x", "--request", "-method"):
            if flag in lowered:
                method = args[lowered.index(flag) + 1].upper()
        if any(a in ("-d", "--data", "--data-raw", "--data-binary", "--json", "-f",
                     "--form", "-body") or a.startswith("--data") for a in lowered) \
                and method == "GET":
            method = "POST"
        if method != "GET":
            _block(f"write calls to the GitHub API through {args[0] if args else 'HTTP'} are "
                   "not allowed; the factory uses gh and factory.py")
        _check_rest_write(path.split("?", 1)[0], method, [])


def _scan_code(text: str) -> None:
    """Scan script/API text for merge paths (used for interpreters, gh api and HTTP)."""
    if _MERGE_MUTATIONS.search(text):
        _block("GraphQL merge mutations are not allowed; the human merges (D1, rule S1)")
    if _WRITE_MUTATIONS.search(text) and re.search(r"\bmutation\b", text):
        _block("this GraphQL mutation would review, comment, move branches or change settings;"
               " not allowed (rules S1, S5, S14)")
    if _REST_MERGE.search(text):
        _block("merging through the REST API is not allowed; the human merges (D1, rule S1)")
    if re.search(r"\bgh\b[\s'\",\]\[]+pr[\s'\",\]\[]+merge\b", text):
        _block("this script runs `gh pr merge`; the human merges (D1, rule S1)")
    if re.search(r"\bgit\b[\s'\",\]\[]+push\b[^\n]*[\s'\":/]+(main|master)\b", text):
        _block("this script appears to push to the default branch (rule S1)")
    # D-9 (best effort): inline code that touches the target pointer, git hooks or config.
    if re.search(r"\.factory-local\b", text) or re.search(r"\bset_target\b", text) \
            or re.search(r"\.git[\\/](hooks|config)\b", text):
        _block("this code refers to the factory's target pointer, git hooks or git config; "
               "those are changed only outside Claude (E1, T1, D-9)")


# ----------------------------------------------------------------------------- paths


# Parameters of Out-File, Set-Content, Add-Content and Tee-Object (and the common ones):
# the ones naming the file, the ones that take a value (e.g. `-Encoding utf8`), and the
# switches. PowerShell accepts any unambiguous prefix (`-Enc`) and `-Name:value`.
_PS_PATH_PARAMS = ("filepath", "literalpath", "path", "pspath", "lp")
_PS_VALUE_PARAMS = (
    "encoding", "width", "inputobject", "value", "filter", "include", "exclude",
    "credential", "stream", "variable", "erroraction", "warningaction", "informationaction",
    "progressaction", "errorvariable", "warningvariable", "informationvariable",
    "outvariable", "outbuffer", "pipelinevariable")
_PS_SWITCH_PARAMS = ("append", "force", "noclobber", "nonewline", "passthru", "asbytestream",
                     "whatif", "confirm", "verbose", "debug")


def _ps_param_kind(name: str) -> str | None:
    """"path", "value" or "switch" for a parameter name or unambiguous prefix; else None."""
    kinds = {p: "path" for p in _PS_PATH_PARAMS} | {p: "value" for p in _PS_VALUE_PARAMS} \
        | {p: "switch" for p in _PS_SWITCH_PARAMS}
    if name in kinds:
        return kinds[name]
    matches = {kind for param, kind in kinds.items() if param.startswith(name)}
    return matches.pop() if name and len(matches) == 1 else None


def _write_command_targets(name: str, args: list[str]) -> list[str]:
    # Out-File / Set-Content / Add-Content / Tee-Object: the file is the -Path-like
    # parameter or the first positional argument. After a parameter the guard does not
    # know, every positional argument might be the file, so all are checked. `tee` (bash,
    # or PowerShell's alias of Tee-Object) writes to every positional argument.
    targets: list[str] = []
    positional: list[str] = []
    unknown = False
    i = 0
    while i < len(args):
        a = args[i]
        if a.startswith("-") and len(a) > 1:
            param, colon, inline = a[1:].partition(":")
            kind = _ps_param_kind(param.lower())
            takes_value = kind in ("path", "value") and not colon
            if kind == "path":
                targets.append(inline if colon else (args[i + 1] if i + 1 < len(args) else ""))
            elif kind is None:
                unknown = True
            i += 2 if takes_value else 1
            continue
        positional.append(a)
        i += 1
    if name == "tee":
        return targets + positional
    if not targets:
        targets = positional if unknown else positional[:1]
    return targets


def _check_redirect_target(target: str, ctx: GuardContext, cwd: Path) -> None:
    if target.lower() in _NULL_TARGETS or target.startswith("&"):
        return
    _check_write_path(target, ctx, cwd)


def _normalize(path: str, cwd: Path) -> str:
    expanded = os.path.expandvars(os.path.expanduser(path.replace(_DYNAMIC, "")))
    if "$" in expanded or "%" in expanded or _DYNAMIC in path:
        shown = path.replace(_DYNAMIC, "$(...)")
        _block(f"cannot tell where {shown!r} points (unexpanded variable or substitution); "
               "use a literal path")
    match = re.match(r"^/([a-zA-Z])(/|$)", expanded)  # Git Bash /c/Users → C:/Users
    if match and os.name == "nt":
        expanded = f"{match[1]}:/{expanded[3:]}"
    candidate = Path(expanded)
    if not candidate.is_absolute() and not PureWindowsPath(expanded).is_absolute():
        candidate = cwd / candidate
    return os.path.normcase(os.path.abspath(candidate))


def _resolve(path: str, cwd: Path) -> Path:
    try:
        return Path(_normalize(path, cwd))
    except Blocked:
        return cwd


def _within(path: str, root: Path | None) -> bool:
    if root is None:
        return False
    base = os.path.normcase(os.path.abspath(root))
    return path == base or path.startswith(base.rstrip("\\/") + os.sep)


def _resolve_real(path: str, cwd: Path) -> str | None:
    """``path`` normalized and with symlinks/junctions resolved, or ``None`` when it cannot
    be worked out (a run-time substitution or unexpanded variable)."""
    try:
        norm = _normalize(path, cwd)
    except Blocked:
        return None
    try:
        return os.path.normcase(os.path.realpath(norm))
    except OSError:
        return norm


def _under(real: str, root: Path) -> bool:
    """True when the already-resolved ``real`` is ``root`` or inside it, matching whole path
    components (so ``.github`` is not inside ``.git``, nor ``.factory`` in ``.factory-local``)."""
    base = os.path.normcase(os.path.realpath(os.path.abspath(root)))
    return real == base or real.startswith(base.rstrip("\\/") + os.sep)


def _protected_label(path: str, ctx: GuardContext, cwd: Path) -> str | None:
    """The reason ``path`` is protected from the model's commands, or ``None``.

    ``.factory-local/`` is protected in both modes (D-10/T1: only ``factory.py target set``,
    run by the human in a terminal, changes it). With an external target active, the target's
    and the factory's ``.git/`` and the factory's ``scripts/`` and ``.claude/`` are read-only
    (E1, D-11). When the factory itself is being developed (no target), its own tree stays
    writable."""
    real = _resolve_real(path, cwd)
    if real is None:
        return None
    if _under(real, ctx.factory_root / ".factory-local"):
        return ("the factory's .factory-local/ is set only by `python scripts/factory.py "
                "target set <path>`, run by you in a terminal (D-10, T1)")
    if ctx.target_root is not None:
        for folder, why in (
            (ctx.target_root / ".git", "the target's .git/ is protected (E1, rule S3)"),
            (ctx.factory_root / ".git", "the factory's .git/ is protected (E1)"),
            (ctx.factory_root / "scripts",
             "the factory's scripts/ (the guard's own code) is read-only while a target is "
             "active (D-11, rule S3)"),
            (ctx.factory_root / ".claude",
             "the factory's .claude/ settings and hooks are read-only while a target is "
             "active (D-11, rule S3)"),
        ):
            if _under(real, folder):
                return why
    return None


# Commands that only read; naming a protected path with one of these is allowed. `git` is not
# one (SR1.1, N1): `clone`, `init`, `worktree add` and `bundle create` write to a positional
# path, and its write options (`--output`, `-o`, `config --file`) are checked by
# `_check_git_writes`.
_READ_ONLY = frozenset({
    "cat", "type", "head", "tail", "less", "more", "nl", "od", "xxd", "strings", "cmp",
    "get-content", "gc", "ls", "dir", "get-childitem", "gci", "test-path", "get-item", "gi",
    "resolve-path", "rg", "grep", "egrep", "fgrep", "findstr", "select-string", "sls", "wc",
    "stat", "file", "readlink", "dirname", "basename", "get-filehash", "md5sum", "sha1sum",
    "sha256sum", "gh", "cd", "pushd", "popd", "set-location", "sl", "chdir",
    "push-location", "pop-location", "eval", "invoke-expression", "iex", "cmd",
    "start-process", "saps", "start",
})


def _scan_protected_args(name: str, args: list[str], ctx: GuardContext, cwd: Path,
                         raw_args: list[str] | None = None) -> None:
    """Block a command that is not a known reader when any of its path arguments is a
    protected path (E1, T1, D-11). Interpreters are handled by ``_scan_code`` (D-9).
    ``raw_args`` are ``args`` before the ``_DYNAMIC`` marker was removed (git's ``-C``)."""
    if name in _READ_ONLY or name in _SHELLS or name in _POWERSHELLS or name in _INTERPRETERS:
        return
    if name == "dd":  # `dd of=<file>` writes; `if=<file>` only reads, so leave it alone (F1)
        for a in args:
            if a.lower().startswith("of=") and len(a) > 3:
                _check_redirect_target(a[3:], ctx, cwd)
        return
    if name == "git":
        _scan_git_paths(args, ctx, cwd, raw_args)
        return
    for a in args:
        if not a or a.startswith("-"):
            continue
        label = _protected_label(a, ctx, cwd)
        if label:
            _block(f"{a}: {label}")


def _scan_git_paths(args: list[str], ctx: GuardContext, cwd: Path,
                    raw_args: list[str] | None = None) -> None:
    """``_scan_protected_args`` for git: a relative path is git's, taken from the folder the
    ``-C`` options lead to, not from the session's folder (SR1.1 review). Each ``-C`` value
    is checked against the folder so far, then becomes the folder for what follows; chained
    ``-C``s are each relative to the one before, as git reads them. Only the global options
    before the subcommand move the folder (after it, ``-C`` means other things). A ``-C``
    folder that cannot be worked out is blocked (``raw_args`` keep the ``$(…)`` marker)."""
    raw_args = args if raw_args is None else raw_args
    base = cwd
    i, global_options = 0, True
    while i < len(args):
        a = args[i]
        if global_options and a == "-C" and i + 1 < len(args):
            value = args[i + 1]
            label = _protected_label(value, ctx, base)
            if label:
                _block(f"{value}: {label}")
            base = _known_dir(raw_args[i + 1], base)
            i += 2
            continue
        if global_options and a in _GIT_VALUE_OPTS and i + 1 < len(args):
            value = args[i + 1]  # `--git-dir <d>`, `-c k=v`: checked as a path, as before
            label = _protected_label(value, ctx, base)
            if label:
                _block(f"{value}: {label}")
            i += 2
            continue
        if a and not a.startswith("-"):
            global_options = False  # the subcommand, or a path after it
            label = _protected_label(a, ctx, base)
            if label:
                _block(f"{a}: {label}")
        i += 1


# PowerShell .NET/file write calls: the destination is a string literal inside the call's
# parentheses, which the tokenizer splits into a separate group, so it is not a scanned
# argument (F3). Read-only verbs (`OpenRead`, `OpenText`, `ReadAll…`) are deliberately
# excluded by requiring one of these write verbs immediately before `(`.
_PWSH_WRITE_CALL = re.compile(
    r"::\s*(WriteAll\w*|AppendAll\w*|Create\w*|OpenWrite|OpenOrCreate|Open|AppendText|"
    r"Move|Copy|Replace|Delete|Encrypt)\s*\(([^)]*)\)", re.IGNORECASE)


def _check_pwsh_dotnet_writes(text: str, ctx: GuardContext, cwd: Path) -> None:
    for call in _PWSH_WRITE_CALL.finditer(text):
        for literal in re.findall(r"""['"]([^'"]+)['"]""", call.group(2)):
            label = _protected_label(literal, ctx, cwd)
            if label:
                _block(f"{literal}: {label} (a .NET file write targets it; F3)")


# Interpreter options whose value is a separate argument (`python -X utf8 …`, `-W ignore`):
# the value must not be mistaken for the script path (C2 review, B1).
_PY_VALUE_OPTS = frozenset({"-X", "-W", "--check-hash-based-pycs"})


def _factory_py_args(name: str, args: list[str]) -> list[str] | None:
    """The arguments after ``factory.py`` for a supported invocation form — ``python``/
    ``py``/``python3`` (with options such as ``-u``, ``-X utf8`` or ``-W ignore``) running a
    path that ends ``factory.py``, or ``factory.py`` run directly — else ``None``. With
    ``-c``/``-m`` the interpreter runs inline code or a module, not a script file (D-9 scans
    inline code)."""
    if name in _INTERPRETERS:
        i = 0
        while i < len(args):
            a = args[i]
            if a in ("-c", "-m"):
                return None
            if a in _PY_VALUE_OPTS:
                i += 2
                continue
            if a.startswith("-"):
                i += 1
                continue
            return args[i + 1:] if a.endswith("factory.py") else None
        return None
    if name == "factory.py":
        return args
    return None


def _check_factory_target(name: str, args: list[str]) -> None:
    """Block Claude running ``factory.py target set`` in either mode: the active target is
    changed only by the human, in a terminal (D-10). ``target show`` and ``target check``
    stay available. Block ``factory.py run`` too: the headless runner is started only by
    the human, because its ``continue`` is the human's "continue" (T8.1 R2, D2)."""
    rest = _factory_py_args(name, args)
    if rest is None:
        return
    positional = [a for a in rest if not a.startswith("-")]
    if positional[:2] == ["target", "set"]:
        _block("Claude must not change the factory's active target. Run `python "
               "scripts/factory.py target set <path>` yourself in a terminal (D-10). "
               "`target show` and `target check <path>` are available here.")
    if positional[:1] == ["run"]:
        _block("Claude must not start the headless runner: only the human says continue "
               "(D2). Run `python scripts/factory.py run --until-gate --command …` yourself "
               "in a terminal (T8.1).")


def _check_factory_paths(name: str, args: list[str], ctx: GuardContext, cwd: Path) -> None:
    """Check every path option of a ``factory.py`` call (SR1.1, N1). A write option
    (``--out``) is checked as a write: the protected list and the allowed write areas. A
    read option (``--notes``, ``--body-file``, ``--file``, ``--report``, ``--path``) may not
    name a protected path. Options are matched anywhere after ``factory.py``, by their
    argparse abbreviations too, against every subcommand's options at once, so neither the
    position of the subcommand nor an abbreviation can hide one. The tables are the CLI's
    own (``cli.WRITE_PATH_OPTIONS``, ``cli.READ_PATH_OPTIONS``)."""
    rest = _factory_py_args(name, args)
    if not rest or rest[0] == "git":  # the wrapper's arguments are git's: `_check_git`
        return
    # Imported here: cli imports doctor, which imports this module.
    from factory.cli import READ_PATH_OPTIONS, WRITE_PATH_OPTIONS

    writes = {opt for opts in WRITE_PATH_OPTIONS.values() for opt in opts}
    reads = {opt for opts in READ_PATH_OPTIONS.values() for opt in opts}
    i = 0
    while i < len(rest):
        word = rest[i]
        if word == "--":
            break
        write = next((o for o in sorted(writes) if _long_option_is(word, o)), None)
        read = None if write else next((o for o in sorted(reads) if _long_option_is(word, o)),
                                       None)
        if write is None and read is None:
            i += 1
            continue
        value, i = _option_value(rest, i)
        if not value or value == "-":  # `-` is stdin
            continue
        if write:
            _check_written(f"`factory.py {write}`", value, ctx, cwd)
        else:
            label = _protected_label(value, ctx, cwd)
            if label:
                _block(f"`factory.py {read}` reads {value}: {label} (SR1.1)")


# Must equal git.WRAPPER_SUBCOMMANDS (a test asserts this): the hook-running git commands the
# stations run through `factory.py git …` (D-1, C2). Kept here so the guard imports no
# subprocess-backed module.
_WRAPPER_GIT_SUBCOMMANDS = frozenset({
    "commit", "push", "pull", "switch", "fetch", "branch", "add", "status", "ls-files",
})
# Raw git subcommands the stations may still run directly with a target active (read-only;
# C2). `diff` and `hash-object` are handled specially below.
_RAW_READONLY_GIT = frozenset({
    "log", "rev-parse", "rev-list", "show", "cat-file", "config", "ls-remote",
})


def _check_factory_git(name: str, args: list[str], ctx: GuardContext, cwd: Path,
                       raw_args: list[str] | None = None) -> None:
    """A wrapper call ``factory.py git <gitargs>`` gets the same push/config checks as raw
    git, so it can never become a way around the merge and push rules (C2). ``raw_args``
    (``args`` before the ``_DYNAMIC`` marker was removed) let it refuse ``-C $(…)``."""
    rest = _factory_py_args(name, args)
    if rest is None:
        return
    positional = [a for a in rest if not a.startswith("-")]
    if not positional or positional[0] != "git":
        return
    start = len(args) - len(rest) + rest.index("git") + 1  # the same words in raw_args
    raw_args = args if raw_args is None else raw_args
    _check_git(args[start:], ctx, ctx.target_root or cwd, raw_args[start:])


def _check_raw_git_policy(args: list[str], ctx: GuardContext, cwd: Path) -> None:
    """With a target active, hook-running git must go through the factory wrapper; only the
    agreed read-only commands may be run raw (C2). Self-development (no target) is unchanged."""
    if ctx.target_root is None:
        return
    i = 0
    while i < len(args):
        a = args[i]
        if a in _GIT_VALUE_OPTS:
            i += 2
        elif a.startswith("-"):
            i += 1
        else:
            break
    if i >= len(args):
        return
    sub, rest = args[i], args[i + 1:]
    if sub in _WRAPPER_GIT_SUBCOMMANDS:
        _block(f"run `git {sub}` through the factory wrapper so repository hooks stay "
               f"disabled: `python scripts/factory.py git {sub} …` (D-1, C2). Raw `git "
               f"{sub}` is not allowed while a target is active.")
    if sub == "diff":
        ranged = any(".." in a for a in rest if not a.startswith("-"))
        if not (ranged and "--no-ext-diff" in rest and "--no-textconv" in rest):
            _block("raw `git diff` must compare an explicit commit range and pass "
                   "`--no-ext-diff --no-textconv` (C2-4): a working-tree diff can run a diff "
                   "driver and write the index.")
        return
    if sub == "hash-object":
        if any(a == "-w" or a.startswith("-w") or a == "--stdin-paths" for a in rest):
            _block("`git hash-object -w` writes to the object store; not allowed raw (C2).")
        return
    if sub not in _RAW_READONLY_GIT:
        _block(f"`git {sub}` is not an allowed raw git command while a target is active; use "
               "`python scripts/factory.py git …` for writes, or an allowed read-only command "
               "(C2).")


_GIT_PROGRAM_VAR = re.compile(
    r"^(GIT_SSH_COMMAND|GIT_SSH|GIT_PROXY_COMMAND|GIT_EXTERNAL_DIFF|GIT_ASKPASS|SSH_ASKPASS|"
    r"GIT_EDITOR|GIT_SEQUENCE_EDITOR|GIT_PAGER|GIT_EXEC_PATH|GIT_TEMPLATE_DIR|GIT_CONFIG.*)$",
    re.IGNORECASE)


def _block_if_git_var(name: str) -> None:
    if _GIT_PROGRAM_VAR.match(name):
        _block(f"setting {name} changes how git finds programs and would reach the factory's "
               "own git calls; not allowed (E1, rule S1)")


def _scan_git_env(words: list[str], dialect: str) -> None:
    """Block git program-running variables set as a prefix, through ``env``/``export``, with
    ``setx``, or through ``[Environment]::SetEnvironmentVariable`` (D-4)."""
    match = re.search(r"SetEnvironmentVariable\s*\(\s*['\"]([A-Za-z_]\w*)", " ".join(words))
    if match:
        _block_if_git_var(match.group(1))
    for index, w in enumerate(words):
        assignment = _BASH_ASSIGNMENT.match(w)
        if assignment and (index == 0 or _BASH_ASSIGNMENT.match(words[index - 1])):
            _block_if_git_var(assignment["name"])  # prefix VAR=val
        name = _exe_name(w)
        if name in ("env", "export"):
            for a in words[index + 1:]:
                inner = _BASH_ASSIGNMENT.match(a)
                if inner:
                    _block_if_git_var(inner["name"])
                elif name == "env" and not a.startswith("-"):
                    break
        elif name == "setx" and index + 1 < len(words):
            _block_if_git_var(words[index + 1])


# The environment spellings of `--git-dir` and `--work-tree`. The git wrapper passes the
# environment on, so `GIT_WORK_TREE=<factory> factory.py git switch …` would check files out
# into the factory (SR1.1).
_GIT_LOCATION_VARS = {"GIT_DIR": "--git-dir", "GIT_WORK_TREE": "--work-tree"}


def _scan_git_location_env(words: list[str], ctx: GuardContext, cwd: Path) -> None:
    """Check ``GIT_DIR=``/``GIT_WORK_TREE=`` set as a prefix or with ``env``/``export``, as
    ``_check_git_location`` checks the options (SR1.1)."""
    for index, w in enumerate(words):
        assignment = _BASH_ASSIGNMENT.match(w)
        prefix = assignment and (index == 0 or _BASH_ASSIGNMENT.match(words[index - 1])
                                 or _exe_name(words[index - 1]) in ("env", "export"))
        if prefix and assignment["name"].upper() in _GIT_LOCATION_VARS:
            opt = _GIT_LOCATION_VARS[assignment["name"].upper()]
            _check_git_location(opt, w[assignment.end():], ctx, cwd)


def _check_write_path(path: str, ctx: GuardContext, cwd: Path) -> None:
    label = _protected_label(path, ctx, cwd)
    if label:
        _block(f"{path}: {label}")
    p = _normalize(path, cwd)
    shared = [*ctx.scratch_dirs, *ctx.extra_write_dirs]
    if ctx.target_root is not None:
        if _within(p, ctx.factory_root):
            _block(f"{path}: the factory repo is read-only while a target is active "
                   "(rule S3, D4)")
        if _within(p, ctx.target_root) or any(_within(p, d) for d in shared):
            return
        _block(f"{path}: writes are allowed only inside the target repo "
               f"({ctx.target_root}) or the scratch directory (rule S12)")
    if _within(p, ctx.factory_root) or any(_within(p, d) for d in shared):
        return
    _block(f"{path}: with no active target, writes are allowed only inside the factory repo "
           "or the scratch directory")
