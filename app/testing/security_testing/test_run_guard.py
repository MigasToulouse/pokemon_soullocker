"""The Claude Code hook that guards the owner's runs (.claude/hooks/run_guard.py, ADR-17): what it stops, asks or lets
through. It reads the text of the commands, so every way found to get past it is a case here."""
import importlib.util
import io
import json
import os
import sys
import time
from pathlib import Path

import pytest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".claude", "hooks", "run_guard.py")
RUN, OTHER = "Emerald" + "_run_generated", "Red" + "_run_generated"
M = "python -m " + "app"
S = "uv run python .claude/skills/"
SCRATCH = "$TEMP/soullocker_scratch/demo/" + RUN           # as Claude types it in Bash


@pytest.fixture
def guard(tmp_path, monkeypatch):
    """The hook, in a pretend project with two runs (the first one active) and no backups, and a pretend temporary
    folder."""
    spec = importlib.util.spec_from_file_location("run_guard", HOOK)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    project, temp = tmp_path / "project", tmp_path / "temp"
    for name in (RUN, OTHER):
        (project / name).mkdir(parents=True)
    (project / ".active_run").write_text(RUN, encoding="utf-8")
    monkeypatch.setattr(module, "PROJECT", str(project))
    monkeypatch.setattr(module, "ACTIVE_RUN", str(project / ".active_run"))
    monkeypatch.setattr(module, "TEMP", str(temp))
    monkeypatch.setattr(module, "TEMP_FOLDERS", [str(temp / "claude"), str(temp / "soullocker_scratch")])
    return module


def decision(guard, command=None, path=None, tool=None):
    event = {"tool_name": tool or ("Bash" if command is not None else "Edit"),
             "tool_input": {"command": command} if command is not None else {"file_path": path}}
    result = guard.decide(event)
    return result["hookSpecificOutput"]["permissionDecision"] if result else "allow"


def back_up(project, name):
    (project / name / "backups" / "2026-12-31_100000").mkdir(parents=True)


STOPPED = {
    "a mode": f"{M} box",
    "a mode with an option": f"{M} box --debug",
    "a mode piped": f"{M} gym_start 2>&1 | tail -5",
    "a mode with a word after it": f"{M} switch_run Red",
    "a mode fed by a heredoc": f"{M} gym_finish <<'EOF'\n1\nEOF",
    "a mode fed by a file": f"{M} gym_finish < answers.txt",
    "the menu": M,
    "-mapp": "python -mapp box",
    "uv run with an option": "uv run --quiet gym_finish",
    "uv run": "uv run box",
    "the mode's own name": "box",
    "the menu's own name": "soullocker",
    "a mode after cd": "cd app && gym_finish",
    "a launcher": "./soullocker_linux",
    "clean_project": f"{M} clean_project",
    "a command after a newline": f"ls\nrm -rf {RUN}",
    "sort writing a file": f"sort -o {RUN}/f {RUN}/f",
    "a free skill and more": f"{S}show-run/show_run.py && rm -rf {RUN}",
    "a command run inside cd": f"cd $({M} box) && ls",
    "backquotes inside cd": f"cd `rm -rf {RUN}` && ls",
    "a heredoc that runs $()": f"cat > f <<EOF\n$(rm -rf {RUN})\nEOF",
    "a command hidden by an empty heredoc": f"cat > f <<'EOF'\nEOF\n{M} box\nEOF",
    "process substitution": f"cat <(rm -rf {RUN})",
    "PowerShell inside brackets": f"Get-ChildItem (Remove-Item {RUN} -Recurse)",
    "find -execdir": f"find {RUN} -execdir rm {{}} +",
    "find -fprint": f"find . -fprint {RUN}/list",
    "rg --pre": f"rg --pre rm x {RUN}",
    "a glob of the runs": "rm -rf *run_generated",
    "a glob of one run": "rm -rf Emerald_run_*",
    "git clean of ignored files": "git clean -fdX",
    "git stash of ignored files": "git stash --all",
    "python importing the program": 'uv run python -c "from app.core import paths; paths.set_run(1)"',
    "a script on stdin importing the program": "uv run python - <<'EOF'\nfrom app.run import lists\nEOF",
    "sort -o among other flags": f"sort -uo {RUN}/f {RUN}/f",
    "a PowerShell script block": f"Get-ChildItem | Select-Object @{{e={{Remove-Item {RUN} -Recurse}}}}",
    "a lone carriage return": f"Get-ChildItem\rRemove-Item {RUN}",
    "a glob before ;": "for d in *_generated; do rm -f $d/pokemon_list.xlsx; done",
    "a glob inside $()": 'cd "$(ls -d *_generated)" && rm -f pokemon_list.xlsx',
    "a mode after env": "env gym_finish",
    "a mode by its path": ".venv/Scripts/gym_finish",
    "a mode as .exe": "gym_finish.exe",
    "a mode in bash -c": "bash -c 'gym_finish'",
    "uv run with an option's value": "uv run --directory . gym_finish",
    "uv run --with": "uv run --with x box",
    "a run named in another case": f"rm -rf {RUN.lower()}",
    "a heredoc end word after a tab": f"cat > f <<-'EOF'\n\tEOF\nrm -rf {RUN}\nEOF",
    "a run behind a scratch path with ..": f"cat x > soullocker_scratch/../{RUN}/pokemon_list.xlsx",
    "a run behind a full scratch path with ..": f"cp x D:/Codigo/soullocker_scratch/../{RUN}/a",
    "an edit of a run's list": None,
}
LET_THROUGH = {
    "a dev command": f"{M} build_docsite",
    "the tests": f"{M}.testing.run_tests",
    "init": f"{M} init",
    "install_dependencies": f"{M} install_dependencies",
    "pytest": "uv run python -m pytest app",
    "show-run": f"{S}show-run/show_run.py",
    "scratch fed by printf": f"printf 'a\\n' | {S}scratch/scratch.py run x box",
    "backup-run": f"{S}backup-run/backup_run.py resources/run_data/gym_list.xlsx",
    "reading a run": f"ls {RUN} | head",
    "going into a run to read": f"cd {RUN} && ls",
    "a file that only mentions a mode": f"cat > n.md <<'EOF'\n{M} box\nEOF",
    "a scratch copy's run": f"rm -rf {SCRATCH}",
    "git clean of untracked files only": "git clean -fd",
    "the push skill's message naming runs and modes": f"{S}push/push.py <<'MSG'\nGuard rm -rf * and {RUN}, "
                                                      f"{M} box\nMSG",
    "grep -o over a run": f"grep -o x {RUN}/notes.txt",
    "python importing the tests": 'uv run python -c "from app.testing import conftest"',
}


@pytest.mark.parametrize("command", STOPPED.values(), ids=STOPPED.keys())
def test_changes_to_a_run_without_a_backup_are_blocked(guard, command):
    """A command that changes the owner's runs (in any of the ways found to get past the guard), or an edit of a
    run's file, with no backup: blocked."""
    assert decision(guard, command, path=os.path.join(guard.PROJECT, RUN, "pokemon_list.xlsx")) == "deny"


@pytest.mark.parametrize("command", LET_THROUGH.values(), ids=LET_THROUGH.keys())
def test_reading_the_dev_commands_and_the_scratch_copies_pass(guard, command):
    """Reading a run, the dev commands that leave the runs alone, the free skills and the scratch copies: let
    through, without a question."""
    assert decision(guard, command) == "allow"


def test_with_a_backup_of_that_run_the_owner_is_asked(guard):
    """A recent backup of the run being changed: the owner is asked, for an edit and for a mode on the active run."""
    back_up(Path(guard.PROJECT), RUN)
    assert decision(guard, path=os.path.join(guard.PROJECT, RUN, "pokemon_list.xlsx")) == "ask"
    assert decision(guard, f"{M} box") == "ask"


def test_a_backup_of_another_run_unlocks_nothing(guard):
    """A recent backup of another run: changing this one is still blocked."""
    back_up(Path(guard.PROJECT), OTHER)
    assert decision(guard, path=os.path.join(guard.PROJECT, RUN, "pokemon_list.xlsx")) == "deny"
    assert decision(guard, f"{M} box") == "deny"


def test_a_glob_needs_a_backup_of_every_run(guard):
    """A glob that could name any run: asked only when every run has a recent backup."""
    back_up(Path(guard.PROJECT), RUN)
    assert decision(guard, "rm -rf *run_generated") == "deny"
    back_up(Path(guard.PROJECT), OTHER)
    assert decision(guard, "rm -rf *run_generated") == "ask"


def test_an_old_backup_unlocks_nothing(guard):
    """A backup older than the limit: blocked."""
    back_up(Path(guard.PROJECT), RUN)
    old = time.time() - (guard.BACKUP_MINUTES + 1) * 60
    folder = os.path.join(guard.PROJECT, RUN, "backups", "2026-12-31_100000")
    os.utime(folder, (old, old))
    assert decision(guard, path=os.path.join(guard.PROJECT, RUN, "a.xlsx")) == "deny"


def test_edits_outside_the_runs_and_of_scratch_runs_pass(guard):
    """Editing the program, or a file of a scratch copy's run: let through."""
    assert decision(guard, path=os.path.join(guard.PROJECT, "app", "core", "pairs.py")) == "allow"
    assert decision(guard, path=os.path.join(SCRATCH, "pokemon_list.xlsx")) == "allow"


def test_other_tools_pass(guard):
    """Reading a run's file with the Read tool: let through."""
    assert decision(guard, path=os.path.join(guard.PROJECT, RUN, "a.xlsx"), tool="Read") == "allow"


def test_a_command_inside_a_run_folder_is_blocked(guard):
    """The shell's working folder inside a run (after cd into it): a command that writes is blocked, even without
    naming the run; reading still passes."""
    inside = os.path.join(guard.PROJECT, RUN, "resources")
    event = {"tool_name": "Bash", "tool_input": {"command": "rm -f pokemon_list.xlsx"}, "cwd": inside}
    assert guard.decide(event)["hookSpecificOutput"]["permissionDecision"] == "deny"
    assert guard.decide({**event, "tool_input": {"command": "ls"}}) is None
    outside = guard.decide({**event, "cwd": guard.PROJECT})        # an ordinary rm: asked, not blocked
    assert outside["hookSpecificOutput"]["permissionDecision"] == "ask"


def test_the_block_names_the_runs_without_a_backup(guard):
    """A glob over every run, with only the active one backed up: the reason names the other run and says to
    switch to it before backup-run."""
    back_up(Path(guard.PROJECT), RUN)
    reason = guard.decide({"tool_name": "Bash", "tool_input": {"command": "rm -rf *run_generated"}})
    reason = reason["hookSpecificOutput"]["permissionDecisionReason"]
    assert OTHER in reason and f"of {RUN}" not in reason and "switch_run" in reason


RM_FREE = {
    "a file of Claude's scratchpad": 'rm -rf "$TEMP/claude/s/1/scratchpad/t03"',
    "several paths": "rm -f $TEMP/claude/a.txt $TMP/soullocker_scratch/demo/b.txt",
    "a path after --": "rm -rf -- $TEMP/claude/-odd-name",
    "a scratch copy": "rm -rf ${TEMP}/soullocker_scratch/demo",
    "after cd into the scratchpad": 'cd "$TEMP/claude/s" && rm -rf t02a t02b',
    "a glob inside the scratchpad": "rm -rf $TEMP/claude/s/t0*",
}
RM_ASKED = {
    "a file of the project": "rm notes.txt",
    "the rest of the temporary folder": 'rm -rf "$TEMP/claudeAI-project-template"',
    "out of the scratchpad with ..": "rm -rf $TEMP/claude/../claudeAI-project-template",
    "a folder that only starts like it": "rm -rf $TEMP/claude*",
    "another variable": "rm -rf $TEMP/claude/$HOME",
    "the home folder": "rm -rf ~",
    "a second command": "rm -rf $TEMP/claude/x && rm y",
    "after another command": "ls && rm -rf $TEMP/claude/x",
    "a command run inside": "rm -rf $TEMP/claude/$(echo ../..)",
    "no path": "rm -rf",
    "%TEMP%, which Bash leaves as it is": "rm -rf %TEMP%/claude/x",
    "a pipe after it": "cd $TEMP/claude && rm nofile | sh -c 'rm -rf /d/Codigo'",
    "|| after it": 'cd $TEMP/claude && rm nofile || powershell -c "Remove-Item -Recurse D:/Codigo"',
    "cd - (the folder before)": "cd - && rm -rf x",
    "a path after -- out of the folder": "rm -rf $TEMP/claude/x -- -important",
    "in the background": "true & rm y",
    "in brackets": "(rm y)",
    "in braces": "{ rm y; }",
    "inside $()": "echo $(rm y)",
    "with sudo": "sudo rm y",
    "with command": "command rm y",
    "with env": "env rm y",
    "with time": "time rm y",
    "after !": "! rm y",
    "escaped": "\\rm y",
    "by its path": "/usr/bin/rm y",
    "through xargs": "xargs rm -rf < list",
    "inside if": "if true; then rm y; fi",
    "find -delete": "find . -name y -delete",
}


@pytest.mark.parametrize("command", RM_FREE.values(), ids=RM_FREE.keys())
def test_rm_of_claudes_temporary_files_needs_no_question(guard, command):
    """rm (after an optional cd) whose every path is in Claude's temporary folders (the scratchpad, the scratch
    copies): let through without a question."""
    assert decision(guard, command) == "allow"
    assert guard.decide({"tool_name": "Bash", "tool_input": {"command": command}}) is not None


@pytest.mark.parametrize("command", RM_ASKED.values(), ids=RM_ASKED.keys())
def test_any_other_rm_asks_the_owner(guard, command):
    """rm of anything else, or with more in the command than one rm of temporary files: the owner is asked."""
    assert decision(guard, command) == "ask"


def test_a_pipe_after_rm_in_the_scratchpad_is_asked(guard):
    """The shell's working folder in the scratchpad, and an rm there piped into another command: asked, as the words
    after the pipe aren't files to delete."""
    event = {"tool_name": "Bash", "tool_input": {"command": "rm nofile | sh -c 'rm -rf /d/Codigo'"},
             "cwd": os.path.join(guard.TEMP, "claude", "s")}
    assert guard.decide(event)["hookSpecificOutput"]["permissionDecision"] == "ask"


def test_the_push_message_may_mention_rm(guard):
    """The push skill's commit message (a quoted heredoc) that mentions rm: no question from the guard."""
    assert decision(guard, f"{S}push/push.py <<'MSG'\nAsk before rm -rf\nMSG") == "allow"


def test_a_star_the_shell_wouldnt_expand_names_no_run(guard):
    """A * in single quotes, escaped, or in a quoted heredoc's text (a script, a message): not a glob of the runs."""
    for command in ("uv run python x.py 'Bash(git commit * -n*)'", 'grep -n "guard\\*\\*" notes.md && ls',
                    "uv run python - <<'EOF'\nrules = ['Bash(git commit * -n*)']\nEOF"):
        assert decision(guard, command) == "allow"
    assert decision(guard, "rm -rf *") == "deny"


def test_a_run_is_named_once_in_the_reason(guard):
    """A command that names the same run twice: the reason names it once."""
    reason = guard.decide({"tool_name": "Bash", "tool_input": {"command": f"cp {RUN}/a {RUN}/b"}})
    assert reason["hookSpecificOutput"]["permissionDecisionReason"].count(RUN) == 1


def test_what_isnt_a_hook_call_passes(monkeypatch, capsys):
    """Run with text that isn't JSON, or a harmless command: it prints nothing and ends well."""
    for text in ("not json", json.dumps({"tool_name": "Bash", "tool_input": {"command": "ls"}})):
        monkeypatch.setattr(sys, "stdin", io.StringIO(text))
        spec = importlib.util.spec_from_file_location("run_guard_main", HOOK)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        assert module.main() == 0 and capsys.readouterr().out == ""
