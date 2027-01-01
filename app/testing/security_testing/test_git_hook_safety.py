"""What installing the git hook does to the computer: nothing without a yes, and with one only uv, with fixed words."""
import os

import pytest
from conftest import write_hook

from app.core import git_hook, settings


@pytest.mark.parametrize("hook", [None, "another", "pre-commit"],
                         ids=["no hook and Enter", "another tool's", "pre-commit's"])
def test_without_a_yes_the_hook_changes_and_starts_nothing(git_copy, computer, answers, watch, hook):
    """Offering the hook without a yes: nothing is written and no program is started."""
    if hook:
        write_hook() if hook == "pre-commit" else write_hook("#!/bin/sh\necho mine\n")
    answers(*([] if hook else [""]))
    with watch() as seen:
        git_hook.offer()
    assert not seen and not computer.started


def test_the_hook_command_comes_from_the_settings_and_stays_in_the_project():
    """The words run after uv are the fixed ones of pre-commit install, and the hook's paths are in the project."""
    assert settings.HOOK_COMMAND == ["tool", "run", "pre-commit", "install"]
    for path in (settings.GIT_FOLDER, settings.HOOK_CONFIG, settings.GIT_HOOK):
        assert os.path.commonpath([path, settings.ROOT]) == settings.ROOT
