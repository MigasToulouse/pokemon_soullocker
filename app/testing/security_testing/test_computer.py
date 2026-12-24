"""What the program does outside the project: the only places it may download from, the settings of the terminal,
which it only changes when the player says yes, and the files downloaded, which could be made to harm it."""
import os
from urllib.parse import urlparse

import pytest
from conftest import fill, png

from app.core import settings, terminal, web
from app.modes import box

HOSTS = {urlparse(url.split("{")[0]).netloc for url in [
    settings.POKEAPI_POKEMON_URL, settings.POKEAPI_SPECIES_LIST_URL, settings.POKEAPI_SPECIES_URL,
    *settings.POKEMON_SPRITE_URLS, *settings.POKEMON_FEMALE_SPRITE_URLS,
    settings.TRAINER_RENDER_URL, settings.SHOWDOWN_TRAINER_INDEX, settings.SHOWDOWN_TRAINER_URL, settings.MEDAL_URL,
    settings.ROUTES_URL, settings.LEAGUES_URL]}


# ---------- internet ----------
def test_it_only_downloads_from_its_sources(new_run, internet, answers):
    """A whole run: every download is from a source in config.json."""
    new_run("Sword")
    fill([("Onix*", "Onyx+", "Mew")])
    answers("")
    box.run()
    assert internet and {urlparse(url).netloc for url in internet} <= HOSTS
    assert all(url.startswith("https://") for url in internet)


def test_every_source_is_https():
    """Every address in config.json is https."""
    assert all(urlparse(url).scheme == "https" for url in [
        settings.POKEAPI_POKEMON_URL, settings.POKEAPI_SPECIES_URL, *settings.POKEMON_SPRITE_URLS,
        *settings.POKEMON_FEMALE_SPRITE_URLS, settings.TRAINER_RENDER_URL,
        settings.SHOWDOWN_TRAINER_URL, settings.MEDAL_URL, settings.ROUTES_URL, settings.LEAGUES_URL])


@pytest.mark.filterwarnings("ignore::PIL.Image.DecompressionBombWarning")     # what Pillow only warns about
@pytest.mark.parametrize("size", [(14000, 14000), (10000, 10000)], ids=["refused by Pillow", "only warned by Pillow"])
def test_a_decompression_bomb_is_left_out(draw, internet, capsys, size):
    """An image made to fill the memory when it's opened: it's removed, like any download that fails."""
    internet.answers["/sprites/pokemon/"] = png(size, mode="1")
    draw([("Onix", "Onyx", "Machop", "Route 1")])
    assert "no sprite found for #" in capsys.readouterr().out
    assert not [name for name in os.listdir(settings.POKEMON_SPRITES) if name.endswith(".png")]


# ---------- the settings of the terminal ----------
@pytest.fixture
def profile(tmp_path, monkeypatch):
    """A pretend settings file of the terminal, with something of the user's in it."""
    path = tmp_path / "profile.ps1"
    path.write_bytes(b"# the user's own settings\n")
    monkeypatch.setattr(terminal, "_files", lambda to_add=True: [(str(path), "utf-8")])
    monkeypatch.setattr(terminal.shutil, "which", lambda name: None)       # no PowerShell to ask about the policy
    return path


def test_the_terminal_is_not_changed_without_a_yes(profile, answers, watch):
    """init with a no: the shell settings aren't touched."""
    left = answers("")
    with watch() as seen:
        terminal.offer()
    assert not left and not seen
    assert profile.read_bytes() == b"# the user's own settings\n"


def test_the_terminal_settings_are_only_added_to(profile, answers, watch):
    """init with a yes: the lines are appended, nothing else changes."""
    answers("yes")
    with watch() as seen:
        terminal.offer()
    assert {path for kind, path in seen} <= {str(profile), str(profile.parent)}       # and its folder, if it's new
    text = profile.read_bytes()
    assert text.startswith(b"# the user's own settings\n") and terminal.NOTE.encode() in text
    terminal.offer()            # already there: it isn't asked or added again
    assert profile.read_bytes() == text


def lines_of(folder):
    """The lines init adds, as another copy of the program in that folder would write them."""
    lines = terminal._powershell_lines() if os.name == "nt" else terminal._sh_lines()
    return f"\n{terminal.NOTE}\n{lines.replace(os.path.join(settings.ROOT, ''), os.path.join(folder, ''))}\n"


def test_only_the_lines_of_this_project_are_removed(profile, answers, watch, tmp_path):
    """clean_project with the lines of two copies: only this one's are removed."""
    answers("yes")
    terminal.offer()
    other = lines_of(str(tmp_path / "another_copy")).encode()
    profile.write_bytes(profile.read_bytes() + other + b"# more of the user's\n")
    answers("yes")
    with watch() as seen:
        terminal.remove()
    assert {path for kind, path in seen} == {str(profile)}
    assert profile.read_bytes() == b"# the user's own settings\n" + other + b"# more of the user's\n"


def test_the_terminal_lines_are_only_removed_with_a_yes(profile, answers, watch):
    """clean_project with a no: the lines stay."""
    answers("yes")
    terminal.offer()
    added = profile.read_bytes()
    left = answers("")
    with watch() as seen:
        terminal.remove()
    assert not left and not seen and profile.read_bytes() == added


def test_without_the_lines_nothing_is_asked(profile, answers, watch):
    """clean_project without the lines: nothing is asked."""
    left = answers()
    with watch() as seen:
        terminal.remove()
    assert not left and not seen


def test_a_powershell_blocked_on_purpose_is_left_alone(monkeypatch):
    """A PowerShell whose policy blocks scripts on purpose: left alone."""
    monkeypatch.setattr(terminal.shutil, "which", lambda name: name)
    monkeypatch.setattr(terminal, "_policy", lambda name: "blocked")
    monkeypatch.setattr(terminal, "_allow_scripts", lambda name: pytest.fail("the policy was changed"))
    assert terminal._powershells() == []


def test_scripts_are_only_allowed_with_a_yes(monkeypatch, answers):
    """A PowerShell with Restricted: scripts allowed only with a yes."""
    monkeypatch.setattr(terminal, "_allow_scripts", lambda name: pytest.fail("the policy was changed"))
    answers("")
    assert terminal._ask_allow_scripts(["powershell"]) == []


def test_the_lines_added_only_work_inside_the_project():
    """The lines added activate .venv only inside the project folder."""
    lines = terminal._powershell_lines() if os.name == "nt" else terminal._sh_lines()
    assert os.path.join(settings.ROOT, "") in lines.replace("''", "'") and "activate" in lines


# ---------- PowerShell, with the pretend one of the computer fixture ----------
windows = pytest.mark.skipif(os.name != "nt", reason="PowerShell's settings are only changed on Windows")


def policies(computer, name):
    return {scope: computer.powershells[name][scope] for scope in computer.SCOPES}


@windows
def test_scripts_are_allowed_only_for_the_user_and_only_with_a_yes(computer, answers, watch):
    """Allowing scripts: only for the current user, and with a yes."""
    computer.add_powershell("powershell")               # as Windows comes: Restricted
    left = answers("yes", "yes")                        # allow scripts, add the lines
    with watch() as seen:
        terminal.offer()
    assert not left
    assert policies(computer, "powershell") == {"MachinePolicy": "Undefined", "UserPolicy": "Undefined",
                                                "CurrentUser": "RemoteSigned", "LocalMachine": "Undefined"}
    profile = computer.powershells["powershell"]["profile"]
    with open(profile, "rb") as f:
        content = f.read()
    assert content.startswith(b"\xef\xbb\xbf") and terminal.NOTE.encode() in content     # so both read any letter
    assert {path for kind, path in seen if kind == "write"} <= {profile, os.path.dirname(profile)}


@windows
@pytest.mark.parametrize("policy, forced", [("Restricted", "Undefined"), ("Undefined", "AllSigned")],
                         ids=["by the user", "by a company"])
def test_a_policy_set_on_purpose_is_never_changed_or_asked(computer, answers, policy, forced, watch):
    """A policy set on purpose: never changed or asked."""
    computer.add_powershell("powershell", policy=policy, forced=forced)
    before = policies(computer, "powershell")
    left = answers()
    with watch() as seen:
        terminal.offer()
    assert not left and not seen and policies(computer, "powershell") == before


@windows
def test_if_windows_does_not_allow_it_nothing_else_is_done(computer, answers, capsys):
    """Windows refuses the policy change: nothing else is changed."""
    computer.add_powershell("powershell")
    computer.locked.add("powershell")
    answers("yes")
    terminal.offer()
    assert "Windows didn't allow the change" in capsys.readouterr().out
    assert not os.path.exists(computer.powershells["powershell"]["profile"])


@windows
def test_both_powershells_get_the_lines_in_their_own_encoding(computer, answers):
    """Windows PowerShell and PowerShell 7: each gets the lines in its encoding."""
    computer.add_powershell("pwsh", policy="RemoteSigned")
    computer.add_powershell("powershell", policy="RemoteSigned")
    old = computer.powershells["powershell"]["profile"]
    os.makedirs(os.path.dirname(old))
    with open(old, "wb") as f:                           # a profile saved by Windows PowerShell's own editor
        f.write("# mine\n".encode("utf-16"))
    answers("yes")
    terminal.offer()
    with open(old, "rb") as f:
        assert f.read().decode("utf-16").startswith("# mine\n")
    with open(computer.powershells["pwsh"]["profile"], "rb") as f:
        assert terminal.NOTE.encode() in f.read()
    terminal.offer()                                    # already there: not asked again


@windows
def test_a_profile_saved_with_a_bom_keeps_it(computer, answers):
    """A profile with a BOM: it's kept."""
    computer.add_powershell("powershell", policy="RemoteSigned")
    profile = computer.powershells["powershell"]["profile"]
    os.makedirs(os.path.dirname(profile))
    with open(profile, "wb") as f:
        f.write("\ufeff# café\n".encode("utf-8"))
    answers("yes")
    terminal.offer()
    with open(profile, encoding="utf-8-sig") as f:
        assert f.read().startswith("# café\n")


@windows
def test_a_profile_that_cannot_be_changed_is_left_as_it_is(computer, answers, capsys):
    """A profile that can't be written: left as it is, and it says so."""
    import stat
    computer.add_powershell("powershell", policy="RemoteSigned")
    profile = computer.powershells["powershell"]["profile"]
    os.makedirs(os.path.dirname(profile))
    with open(profile, "wb") as f:
        f.write(b"# mine\n")
    os.chmod(profile, stat.S_IREAD)                     # read-only, e.g. managed by someone else
    try:
        answers("yes")
        terminal.offer()
        assert "Couldn't change" in capsys.readouterr().out
        with open(profile, "rb") as f:
            assert f.read() == b"# mine\n"
    finally:
        os.chmod(profile, stat.S_IWRITE | stat.S_IREAD)


# ---------- Linux and macOS ----------
@pytest.mark.parametrize("shell, platform, name", [("/bin/bash", "linux", ".bashrc"), ("/bin/zsh", "darwin", ".zshrc"),
                                                    ("/bin/bash", "darwin", ".bash_profile")])
def test_linux_and_macos_get_the_lines_in_their_shell(monkeypatch, tmp_path, answers, watch, shell, platform, name):
    """Linux and macOS: the lines go to the shell's own settings file."""
    monkeypatch.setattr(terminal.os, "name", "posix")
    monkeypatch.setattr(terminal.sys, "platform", platform)
    monkeypatch.setenv("SHELL", shell)
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    answers("yes")
    with watch() as seen:
        terminal.offer()
    settings_file = tmp_path / name
    text = settings_file.read_text(encoding="utf-8")
    assert "case \"$PWD/\" in" in text and terminal.NOTE in text and not text.startswith("\ufeff")
    assert {path for kind, path in seen if kind == "write"} <= {str(settings_file), str(tmp_path)}


def test_another_shell_is_left_alone(monkeypatch, answers, watch):
    """A shell the program doesn't know: left alone."""
    monkeypatch.setattr(terminal.os, "name", "posix")
    monkeypatch.setenv("SHELL", "/usr/bin/fish")
    left = answers()
    with watch() as seen:
        terminal.offer()
    assert not left and not seen


# ---------- addresses ----------
@pytest.mark.parametrize("address", ["file:///C:/Windows/win.ini", "http://pokeapi.co/api/v2/pokemon/onix",
                                     "ftp://example.com/sprite.png"])
def test_only_https_addresses_are_opened(address):
    """Addresses that aren't https: never opened."""
    with pytest.raises(ValueError, match="Only https"):
        OPEN(address)


OPEN = web._open        # the real one: the tests replace it with a pretend internet


@windows
@pytest.mark.parametrize("policy, said", [("RemoteSigned", True), ("Undefined", False), ("AllSigned", False)])
def test_the_policy_is_never_changed_back_only_explained(computer, answers, capsys, watch, policy, said):
    """clean_project: the policy isn't changed back, only explained."""
    computer.add_powershell("powershell", policy=policy)
    left = answers()
    with watch() as seen:
        terminal.remove()
    assert not left and not seen
    assert computer.powershells["powershell"]["CurrentUser"] == policy
    assert ("Set-ExecutionPolicy Undefined -Scope CurrentUser" in capsys.readouterr().out) is said
