"""Claude Code hook (PreToolUse): keeps Claude's hands off the owner's runs (*_run_generated/ in the project folder),
which git doesn't hold and nothing can rebuild (ADR-17), and decides on deleting with rm.

- Reading is free: the Read tool, show-run, and read-only commands (ls, cat, grep...).
- Changing a run (an edit, a command that names a run folder or runs inside one, a mode run in the project folder,
  or Python that imports the program, which work on the active run) is denied unless backup-run made a copy of that
  run in the last minutes; with one, the owner is asked to approve that one action.
- backup-run itself, and the scratch copies (in the temporary folder, or through the scratch skill), are never
  stopped.
- rm asks the owner, except when every path it deletes is in Claude's temporary folders (the owner's choice): the
  folder of Claude Code's temporary files (the scratchpad among them) and the scratch copies.

It reads the text of the command, so it's a net for mistakes, not a wall: the cases it must stop and let through
are in app/testing/security_testing/test_run_guard.py. Reads the hook's JSON on stdin; prints a decision only when
it stops something, asks, or lets an rm of temporary files through.
"""
from __future__ import annotations

import fnmatch
import json
import os
import re
import shlex
import sys
import tempfile
import time

PROJECT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
RUN = "run_generated"                   # the end of a run folder's name ("_run_generated"), also in globs
SCRATCH = "soullocker_scratch"          # the folder of the scratch copies, with their own runs
ACTIVE_RUN = os.path.join(PROJECT, ".active_run")     # the run in use, when there are several (config.json)
BACKUP_MINUTES = 30                     # how recent the backup of backup-run has to be
EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}
SHELL_TOOLS = {"Bash", "PowerShell"}
TEMP = tempfile.gettempdir()
# where rm deletes without a question: Claude Code's temporary files (its scratchpad is in there) and the scratch copies
TEMP_FOLDERS = [os.path.join(TEMP, "claude"), os.path.join(TEMP, SCRATCH)]
TEMP_NAMES = ("${TEMP}", "$TEMP", "${TMP}", "$TMP")           # Bash's (it leaves %TEMP% as it is)
# the skills that are free (they back up, show, or work in scratch copies), when the command is only them, fed by
# printf or echo
SKILL = re.compile(r"^\s*uv run python \.claude[/\\]skills[/\\](backup-run|show-run|scratch|make-examples)[/\\]")
FEED = re.compile(r"^\s*(printf|echo)\b")
# read-only commands, alone or piped into each other, after an optional "cd <folder> &&"
READ_ONLY = re.compile(r"^\s*(ls|dir|cat|head|tail|grep|rg|find|wc|sort|stat|file|git (status|diff|log|show)"
                       r"|Get-ChildItem|Get-Content|Select-String|Test-Path|Select-Object)\b")
# what makes a command more than reading: more commands, writing a file, running one inside, options that delete,
# write or run (find -exec/-execdir/-ok/-delete/-fprint/-fls, sort -o in any group of flags, rg --pre, --output),
# PowerShell's script blocks ({...}, run once per item) and lone carriage returns (a new line to PowerShell)
UNSAFE = re.compile(r"[;&>`\n\r(){}]|\$\(|<\(|\s-(exec|execdir|ok|okdir|delete|fprint\w*|fls)\b|\s--(pre|output)\b"
                    r"|\bsort\b[^|]*\s-[a-zA-Z]*o")
# the text of a heredoc with a quoted end word that only writes a file (cat > file <<'EOF' ... EOF), or that is the
# push skill's commit message, is data, not commands (the shell runs nothing in it): left out, so a file or a
# message that mentions a mode or a run can be written. No <<-: a tab before the end word could hide a line
FILE_HEREDOC = re.compile(r"((\bcat\s*>>?\s*\S+|^\s*uv run python \.claude/skills/push/push\.py)\s*<<\s*(['\"])(\w+)\3)"
                          r"\n(?:.*?\n)??\4[ \t]*(?=\n|$)", re.S | re.M)
# any heredoc with a quoted end word: the shell expands no glob in its text (a program reading it may still act)
QUOTED_HEREDOC = re.compile(r"<<\s*(['\"])(\w+)\1[^\n]*\n(?:.*?\n)??\2[ \t]*(?=\n|$)", re.S)
CD = re.compile(r"^\s*cd\s+[^;&|]+&&")
# the modes, the menu, the launchers and clean_project, which work on the active run: "-m app" with anything but the
# dev commands that leave the runs alone (and not app.testing...), "uv run [options] <mode>", the mode's own name
# (.venv puts the scripts of pyproject.toml on the PATH; also by path, as .exe, after env/time/nohup or in quotes),
# and Python code that imports the program (python -c "from app..." or a script on stdin)
_NAMES = r"(soullocker|init_run|box|gym_start|gym_finish|encounters|switch_run|end_run|clean_project)"
MODES = re.compile(r"(-m\s*app(?![.\w])(?!\s+(init|install_dependencies|build_docsite)\b)"
                   rf"|\buv\s+run(\s+-\S+(\s+[^-\s]\S*)?)*\s+{_NAMES}\b"
                   rf"|(^|[;&|(\n'\"]|\b(env|time|nohup)\s)\s*(\S*[/\\])?{_NAMES}(\.exe)?(\s|$|[;&|)'\"])"
                   r"|\b(from|import)\s+app\b(?!\.testing)"
                   r"|soullocker_(windows\.bat|linux)\b)", re.M)
NAMED_RUNS = re.compile(rf"[\w*?\[\]-]*{RUN}", re.I)         # Windows ignores the case of folder names
# deletes, or stashes away, what git ignores: the runs too
GIT_IGNORED = re.compile(r"\bgit\s+(clean\b[^;&|\n]*\s-\w*[xX]|stash\b[^;&|\n]*\s(--all|-\w*a))")
# an rm anywhere in the command, in any form (sudo rm, (rm ...), \rm, /usr/bin/rm, xargs rm, rm.exe), or find -delete
RM = re.compile(r"(?<![\w.-])\\?rm(\.exe)?\s|\s-delete\b")
ONLY_RM = re.compile(r"^\s*(cd\s+(?P<cd>\"[^\"]*\"|'[^']*'|[^\s;&|]+)\s*&&\s*)?rm\s+(?P<args>.+)$", re.S)


def _rest(command: str) -> str | None:
    """The command without its "cd <folder> &&", or None if it does more than reading or than one command."""
    cd = CD.match(command)
    if cd and re.search(r"[`()\n]", cd.group()):          # a command run inside the cd
        return None
    rest = CD.sub("", command, count=1)
    return None if UNSAFE.search(rest.strip()) else rest


def read_only(command: str) -> bool:
    rest = _rest(command)
    return rest is not None and all(READ_ONLY.match(part) for part in rest.split("|"))


def free_skill(command: str) -> bool:
    """Only a free skill, maybe fed by printf or echo: nothing else in the command."""
    rest = _rest(command)
    if rest is None:
        return False
    parts = rest.split("|")
    return bool(SKILL.match(parts[-1])) and all(FEED.match(part) or READ_ONLY.match(part) for part in parts[:-1])


def shell_globs(command: str, tool: str) -> str:
    """The text where the shell would expand a glob: for Bash, without quoted heredocs, '...' and \\-escaped
    characters (PowerShell expands wildcards also in quotes)."""
    if tool != "Bash":
        return command
    return re.sub(r"\\.", "", re.sub(r"'[^']*'", "", QUOTED_HEREDOC.sub("", command)))


def globbed(command: str, existing: list[str]) -> list[str]:
    """The runs a glob of the command could name (rm -rf Emerald_run_*, rm -rf *, for d in *_generated;)."""
    patterns = [os.path.basename(word.rstrip("/\\")) for word in re.findall(r"[^\s'\";&|()<>]+", command)
                if any(c in word for c in "*?[")]
    return [name for name in existing for pattern in patterns if fnmatch.fnmatch(name, pattern)]


def in_project(path: str) -> bool:
    path = os.path.normcase(os.path.abspath(os.path.join(PROJECT, path)))
    return SCRATCH not in path and path.startswith(os.path.normcase(PROJECT) + os.sep)


def runs() -> list[str]:
    return [name for name in os.listdir(PROJECT) if name.endswith(RUN) and os.path.isdir(os.path.join(PROJECT, name))]


def active_run() -> list[str]:
    try:
        with open(ACTIVE_RUN, encoding="utf-8") as f:
            name = f.read().strip()
    except OSError:
        name = ""
    return [name] if name in runs() else runs()


def run_of(folder: str) -> list[str]:
    """The run a folder of the project is in (the shell's working folder), or none."""
    if not folder or not in_project(folder):
        return []
    first = os.path.relpath(os.path.abspath(folder), PROJECT).replace("\\", "/").split("/")[0]
    return [first] if first.endswith(RUN) else []


def touches_a_run(tool: str, data: dict, cwd: str = "") -> tuple[str, list[str]] | None:
    """What the action would change in the owner's runs, and which runs; None if nothing."""
    if tool in EDIT_TOOLS:
        path = (data.get("file_path") or data.get("notebook_path") or "").replace("\\", "/")
        named = [part for part in path.split("/") if part.endswith(RUN)]
        return (path, named) if named and in_project(path) else None
    if tool not in SHELL_TOOLS:
        return None
    command = FILE_HEREDOC.sub(r"\1", data.get("command", ""))
    command = re.sub(rf"(?<!\S)(?!\S*\.\.)\S*{SCRATCH}\S*", "", command)   # paths of scratch copies (without ..)
    if free_skill(command) or read_only(command):
        return None
    inside = run_of(cwd)
    if inside:
        return "a command run inside a run folder", inside
    existing = runs()
    if GIT_IGNORED.search(command):
        return "git clean or stash of the ignored files (the runs among them)", existing
    named = NAMED_RUNS.findall(command) + globbed(shell_globs(command, tool), existing)
    if named:
        exact = [name for name in named if name in existing]
        return "a command that names a run folder", exact if len(exact) == len(named) else existing
    if MODES.search(command):
        return "a mode, or the program, run in the project folder (it works on the active run)", active_run()
    return None


def _temp_path(word: str, base: str) -> str | None:
    """A path of the command (the temporary folder's variables already filled in) as an absolute path; None if it
    holds anything else the shell would fill in ($HOME, ~, `...`). Symbolic links aren't followed: none are made in
    the temporary folders."""
    if re.match(r"^/[a-zA-Z]/", word):                  # Git Bash's /c/... is C:/...
        word = f"{word[1]}:{word[2:]}"
    if any(c in word for c in "$%`~") or word == "-":   # cd - goes back to the folder before
        return None
    return os.path.normcase(os.path.abspath(os.path.join(base, word)))


def temp_removal(command: str, cwd: str) -> bool:
    """Only rm (after an optional cd), nothing else in the command, and every path it deletes inside TEMP_FOLDERS."""
    for name in TEMP_NAMES:                             # ${TEMP} holds braces, which UNSAFE would stop
        command = command.replace(name, TEMP.replace("\\", "/"))      # shlex reads \ as an escape, as Bash does
    found = ONLY_RM.match(command)
    if not found or UNSAFE.search(found.group("args")) or re.search(r"[|!\\<]", found.group("args")):
        return False                                    # a pipe, ||, history or an input: more than one rm
    base = cwd or PROJECT
    if found.group("cd"):
        base = _temp_path(found.group("cd").strip("'\""), base) or ""
    try:
        words = shlex.split(found.group("args"))
    except ValueError:
        return False
    after = words.index("--") if "--" in words else len(words)       # after --, every word is a path
    targets = [word for word in words[:after] if not word.startswith("-")] + words[after + 1:]
    paths = [_temp_path(word, base) if base else None for word in targets]
    folders = [os.path.normcase(os.path.abspath(folder)) + os.sep for folder in TEMP_FOLDERS]
    return bool(paths) and all(path and any(path.startswith(folder) for folder in folders) for path in paths)


def not_backed_up(names: list[str]) -> list[str]:
    """Those of these runs without a backup of the last BACKUP_MINUTES."""
    limit = time.time() - BACKUP_MINUTES * 60

    def recent(name: str) -> bool:
        backups = os.path.join(PROJECT, name, "backups")
        return os.path.isdir(backups) and any(os.path.getmtime(os.path.join(backups, b)) > limit
                                              for b in os.listdir(backups))
    return [name for name in dict.fromkeys(names) if not recent(name)]


def _answer(decision: str, reason: str) -> dict:
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": decision,
                                   "permissionDecisionReason": reason}}


def decide(event: dict) -> dict | None:
    tool, data, cwd = event.get("tool_name", ""), event.get("tool_input") or {}, event.get("cwd") or ""
    found = touches_a_run(tool, data, cwd)
    if found:
        what, names = found
        missing = not_backed_up(names)
        if not missing:
            return _answer("ask", f"This changes the owner's run ({what}). A backup exists: approve only if the "
                                  "owner asked for this change.")
        return _answer("deny", f"Blocked: this changes the owner's run ({what}), and there's no backup of the last "
                               f"{BACKUP_MINUTES} minutes of {', '.join(missing)}. If the owner asked for it, run the "
                               "backup-run skill first (it backs up the active run: for another one, switch_run to "
                               "it first), then try again (the owner approves it). To try things, use the scratch "
                               "skill instead.")
    command = data.get("command", "") if tool == "Bash" else ""
    if command and temp_removal(command, cwd):
        return _answer("allow", "Deleting Claude's own temporary files.")
    if command and RM.search(FILE_HEREDOC.sub(r"\1", command)):     # not in a file's text or the push message
        return _answer("ask", "Deleting files.")
    return None


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0                        # not a hook call: nothing to guard
    result = decide(event)
    if result:
        print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
