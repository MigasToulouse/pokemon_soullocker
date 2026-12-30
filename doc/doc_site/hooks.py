"""MkDocs hooks (see mkdocs.yml): add to the site the files that are outside doc/sw_description, and the page with
the results of the tests, and adapt the Markdown that GitHub and MkDocs read differently."""
import json
import os
import re

from mkdocs.structure.files import File

# page in the site -> file, from the project folder
EXTRA_FILES = {"README.md": "doc/README.md", "player_guide.md": "readme.md",
               "LICENSE.txt": "LICENSE", "extra.css": "doc/doc_site/extra.css"}
# text in those files -> what it is in the site: links, and the title of the guide
LINKS = {"README.md": {"](sw_description/": "](", "](../readme.md)": "](player_guide.md)", "](../readme.md#": "](player_guide.md#",
                       "](../app/testing/reports/index.html)": "](test_results.md)",
                       "\n[To do](ToDo.md) is the list of things to come, and [templates](templates/README.md) has generic templates of "
                       "these documents, agents and skills, to reuse in other projects.\n": ""},     # only in the repository
         "player_guide.md": {"](doc/sw_description/": "](", "](doc/": "](", 'src="doc/': 'src="', "](LICENSE)": "](LICENSE.txt)",
                             "# Pokémon Soullocker\n": "# Player guide\n"}}


def on_files(files, config):
    root = os.path.join(os.path.dirname(config.config_file_path), "..", "..")
    for name, source in EXTRA_FILES.items():
        with open(os.path.join(root, *source.split("/")), encoding="utf-8") as f:
            text = f.read()
        for link, new in LINKS.get(name, {}).items():
            text = text.replace(link, new)
        files.append(File.generated(config, name, content=text))
    files.append(File.generated(config, "test_results.md", content=test_results(root)))
    for name in os.listdir(os.path.join(root, "doc", "examples")):        # the example images
        files.append(File.generated(config, f"examples/{name}", abs_src_path=os.path.join(root, "doc", "examples", name)))
    return files


# ---------- the results of the tests ----------
REPORTS = "app/testing/reports"
FROM_SITE = "../../../"           # from doc/doc_site/site to the project folder, where the reports are


def _cell(value):
    return str(value).replace("|", "\\|").replace("\n", " ")


def _table(headers, rows):
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    return "\n".join(lines + ["| " + " | ".join(_cell(v) for v in row) + " |" for row in rows])


def _link(path, text):
    """A link to a report: written in HTML, as MkDocs only checks the links to its own pages."""
    return f'<a href="{FROM_SITE}{REPORTS}/{path}">{text}</a>'


def test_results(root):
    """The page with the summary of the last run of the tests, from the summary.json that run_tests.py saves."""
    page = ["# Test results", ""]
    try:
        with open(os.path.join(root, *REPORTS.split("/"), "summary.json"), encoding="utf-8") as f:
            s = json.load(f)
    except (OSError, ValueError):
        return "\n".join(page + ["The tests haven't been run yet: see [Tests](setup/tests.md)."])
    percent = "{:.1f}%".format
    page += [f"The last run of the [tests](setup/tests.md): {s['date']}, Python {s['python']}. "
             f"Coverage goal: {s['goal']}%, with every type together.", "",
             _table(["Type", "What it checks", "Result", "Tests", "Failed", "Findings", "Functions called",
                     "Coverage", "Time"],
                    [[f"**{t['name']}**", t["about"], "Passed" if t["passed"] else "**Failed**", t["tests"],
                      t["failed"], t["findings"], t["functions"],
                      percent(t["coverage"]) if t["coverage"] is not None else "-", f"{t['seconds']} s"]
                     for t in s["types"]]), "",
             f"**Coverage of every type together: {percent(s['coverage']) if s['coverage'] is not None else '-'}**",
             "", "## Findings", "",
             "Problems of the program that a test has found and that aren't fixed yet.", ""]
    page.append(_table(["Type", "Test", "Problem"], [[f["type"], f"`{f['test']}`", f["problem"]]
                                                     for f in s["findings"]]) if s["findings"] else "None.")
    if s["failed"]:
        page += ["", "## Failed", "", _table(["Type", "Test", "Why"], [[f["type"], f"`{f['test']}`", f["why"]]
                                                                      for f in s["failed"]])]
    if s["below_goal"]:
        page += ["", f"## Below {s['goal']}%", "", _table(["File", "Coverage", "Lines not tested"], [
            [f"`{b['file']}`", percent(b["coverage"]), ", ".join(map(str, b["lines"][:25]))]
            for b in s["below_goal"]])]
    page += ["", "## The reports", "",
             f"In the project folder, in `{REPORTS}`. They open from this website when it's read from there.", "",
             _table(["Type", "Tests", "Coverage"],
                    [[t["name"], _link(f"{t['name']}/report.html", "each test"),
                      _link(f"{t['name']}/coverage/index.html", "lines")] for t in s["types"]]
                    + [["Every type together", _link("index.html", "summary"),
                        _link("coverage/index.html", "lines")]])]
    return "\n".join(page) + "\n"


def on_page_markdown(markdown, **_):
    """GitHub starts a list right after a paragraph, and MkDocs needs an empty line before it."""
    markdown = markdown.replace("](../../../readme.md", "](../player_guide.md")        # with or without #section
    markdown = markdown.replace("](../../README.md)", "](../README.md)")
    markdown = markdown.replace('src="../../examples/', 'src="../examples/')
    lines, code = [], False
    for line in markdown.split("\n"):
        item = re.match(r"(-|\d+\.) ", line)
        if item and not code and lines and lines[-1].strip() and not re.match(r"\s|(-|\d+\.) ", lines[-1]):
            lines.append("")
        if line.startswith("```"):
            code = not code
        lines.append(line)
    # nested lists: 3 spaces are enough on GitHub, but MkDocs needs 4
    return re.sub(r"(?m)^ {3}(?=[-*] )", "    ", "\n".join(lines))
