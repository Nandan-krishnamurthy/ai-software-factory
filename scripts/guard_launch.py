"""The PreToolUse hook's entry point: runs the guard, and blocks if the guard cannot run.

Claude Code treats only exit code 2 as a block. A hook that dies on a syntax error, a
failed import or a timeout exits with another code, and the tool call then goes ahead. So
this file stays tiny, imports nothing from ``factory`` itself, and loads the guard inside
a ``try``: whatever goes wrong while loading or running it, including ``SystemExit`` and
``KeyboardInterrupt``, ends with exit code 2 and a reason on stderr (SR1.3, N2).

Only an exit code of exactly 0 from the guard lets a call through, and only exit code 2
that it returns blocks with its own message; any other result is a failure. A watchdog
thread gives up before Claude Code's 60-second hook timeout (``.claude/settings.json``).

A missing ``python`` or a syntax error in this very file cannot be caught from here; the
runner's start-up check (SR1.4) and T9.5 cover that.
"""

import sys

# This file's folder is searched first, so a ``scripts/threading.py`` would stand in for the
# standard library's and could exit 0 before anything below runs. Take it off the path while
# importing (``sys`` is built in and cannot be shadowed), then put it back.
_HERE = sys.path.pop(0)
import os  # noqa: E402
import runpy  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402

sys.path.insert(0, _HERE)

BLOCK = 2
DEADLINE = 50.0  # seconds; Claude Code's hook timeout is 60


def _say(message: str) -> None:
    try:
        sys.stderr.write(message + "\n")
        sys.stderr.flush()
    except BaseException:  # a closed stderr must not turn a block into a pass
        pass


def _describe(err: BaseException) -> str:
    try:
        return f"{type(err).__name__}: {err}"
    except BaseException:
        return type(err).__name__


def _watchdog() -> None:
    time.sleep(DEADLINE)
    _say(f"factory guard: no decision after {DEADLINE:g} s; blocked.")
    os._exit(BLOCK)


def main() -> int:
    threading.Thread(target=_watchdog, daemon=True).start()
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        code = runpy.run_module("factory.guard_hook", run_name="factory_guard_hook")["main"]()
    except BaseException as err:  # deliberately wide: see the module docstring
        _say(f"factory guard failed to run ({_describe(err)}); blocked.")
        return BLOCK
    if code in (0, BLOCK) and type(code) is int:
        return code
    _say(f"factory guard returned {code!r}, not 0 or 2; blocked.")
    return BLOCK


if __name__ == "__main__":
    try:
        status = main()
    except BaseException:  # nothing above should get here; if it does, still block
        status = BLOCK
    sys.exit(status)
