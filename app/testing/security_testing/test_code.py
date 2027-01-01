"""The code itself, read without running it: nothing that runs text as code, starts a shell or loads files that can
carry code, and other programs only started where they're needed."""
import ast
import os

import pytest

from app.core import settings

FILES = sorted(os.path.relpath(os.path.join(folder, name), settings.APP).replace(os.sep, "/")
               for folder, _, names in os.walk(settings.APP) for name in names if name.endswith(".py"))
assert FILES and not [name for name in FILES if name.startswith("testing/")]     # the copy leaves the tests out
# the only modules that may start another program, and why
PROGRAMS = {"core/environment.py": "creates .venv and installs the packages with uv",
            "core/terminal.py": "asks PowerShell where its settings are",
            "core/git_hook.py": "installs the git hook of the checks with uv (pre-commit)",
            "dev_commands/build_docsite.py": "runs MkDocs"}
BUILT_INS = {"eval", "exec", "compile", "__import__"}         # called by their name, not re.compile
OS_CALLS = {"system", "popen", "startfile", "execv", "execl", "spawnv", "spawnl"}
DANGEROUS_MODULES = {"pickle", "marshal", "shelve", "yaml", "ctypes", "telnetlib", "ftplib"}


def tree(name):
    with open(os.path.join(settings.APP, name), encoding="utf-8") as f:
        return ast.parse(f.read())


def calls(node):
    for found in ast.walk(node):
        if isinstance(found, ast.Call):
            yield found, getattr(found.func, "attr", getattr(found.func, "id", ""))


@pytest.mark.parametrize("name", FILES)
def test_no_text_is_run_as_code(name):
    """The code never runs text as code (eval, exec, pickle)."""
    for call, function in calls(tree(name)):
        owner = getattr(getattr(call.func, "value", None), "id", None)
        assert not (isinstance(call.func, ast.Name) and function in BUILT_INS), f"{name}:{call.lineno} {function}"
        assert not (owner == "os" and function in OS_CALLS), f"{name}:{call.lineno} os.{function}"
        assert owner not in DANGEROUS_MODULES, f"{name}:{call.lineno} {owner}.{function}"     # pickle.load...


@pytest.mark.parametrize("name", FILES)
def test_no_dangerous_modules(name):
    """The code doesn't import modules that run commands or code from text."""
    for node in ast.walk(tree(name)):
        modules = [a.name for a in node.names] if isinstance(node, ast.Import) else \
            [node.module or ""] if isinstance(node, ast.ImportFrom) else []
        assert not {m.split(".")[0] for m in modules} & DANGEROUS_MODULES, f"{name}:{node.lineno}"


@pytest.mark.parametrize("name", FILES)
def test_other_programs_only_where_they_are_needed_and_never_with_a_shell(name):
    """Other programs are only started where needed, never through a shell."""
    for call, function in calls(tree(name)):
        if function in ("run", "Popen", "call", "check_call", "check_output") and \
                getattr(getattr(call.func, "value", None), "id", "") == "subprocess":
            assert name in PROGRAMS, f"{name}:{call.lineno} starts a program"
            assert not [k for k in call.keywords if k.arg == "shell"], f"{name}:{call.lineno} uses a shell"
            assert not isinstance(call.args[0], (ast.Constant, ast.JoinedStr)), \
                f"{name}:{call.lineno}: the command must be a list, not a text a shell would read"


@pytest.mark.parametrize("name", FILES)
def test_downloads_always_have_a_time_limit(name):
    """Every download has a time limit."""
    for call, function in calls(tree(name)):
        if function == "urlopen":
            assert [k for k in call.keywords if k.arg == "timeout"], f"{name}:{call.lineno}"


def test_files_are_never_opened_from_a_shell_or_made_executable():
    """No file is opened from a shell or made executable."""
    for name in FILES:
        for call, function in calls(tree(name)):
            assert function not in ("chmod", "setuid", "symlink", "link"), f"{name}:{call.lineno}"
