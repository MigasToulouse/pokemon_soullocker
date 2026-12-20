"""MkDocs hooks (see mkdocs.yml): add to the site the files that are outside doc/sw_description, and adapt the
Markdown that GitHub and MkDocs read differently."""
import os
import re

from mkdocs.structure.files import File

# page in the site -> file, from the project folder
EXTRA_FILES = {"README.md": "doc/README.md", "ToDo.md": "doc/ToDo.md", "player_guide.md": "readme.md",
               "LICENSE.txt": "LICENSE", "extra.css": "doc/doc_site/extra.css"}
# text in those files -> what it is in the site: links, and the title of the guide
LINKS = {"README.md": {"](sw_description/": "](", "](../readme.md)": "](player_guide.md)"},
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
    for name in os.listdir(os.path.join(root, "doc", "examples")):        # the example images
        files.append(File.generated(config, f"examples/{name}", abs_src_path=os.path.join(root, "doc", "examples", name)))
    return files


def on_page_markdown(markdown, **_):
    """GitHub starts a list right after a paragraph, and MkDocs needs an empty line before it."""
    markdown = markdown.replace("](../../../readme.md)", "](../player_guide.md)")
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
