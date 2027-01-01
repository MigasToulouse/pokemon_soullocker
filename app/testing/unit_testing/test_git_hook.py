"""The parts of the git hook's installation: whose hook there is, and which uv installs it."""
import pytest
from conftest import PRE_COMMIT_HOOK, write_hook

from app.core import environment, git_hook


@pytest.mark.parametrize("content, owner", [
    (PRE_COMMIT_HOOK, "pre-commit"),
    ("#!/bin/sh\n" + PRE_COMMIT_HOOK, "pre-commit"),
    ("#!/bin/sh\nexec lefthook run\n", "other"),
    ("#!/bin/sh\n" + "# more checks\n" * 100 + "# then pre-commit\n", "other")],
    ids=["pre-commit's", "pre-commit's after another first line", "another tool's", "named only far down"])
def test_whose_hook_it_is(git_copy, content, owner):
    """A hook file: pre-commit's if its beginning says so, else another tool's."""
    write_hook(content)
    assert git_hook._owner() == owner


def test_no_hook(git_copy):
    """A git copy without a hook: nobody's."""
    assert git_hook._owner() is None


@pytest.mark.parametrize("uv, online, which", [("accepted", True, "system"), ("other version", True, "own"),
                                               (None, True, "own"), (None, False, None)],
                         ids=["the system's", "another version", "no system uv", "none, and no internet"])
def test_the_uv_that_is_used(computer, uv, online, which):
    """The uv for the hook and the packages: the system's if accepted, else the one of .venv, else none."""
    computer.uv, computer.online = uv, online
    computer.make_venv()
    assert environment.find_uv() == {"system": computer.uv_path, "own": environment.OWN_UV, None: None}[which]
