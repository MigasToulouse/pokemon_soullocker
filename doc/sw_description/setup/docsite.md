# This documentation as a website

The same documents, with menus and search. The website isn't in the repository: you build it on your computer. Do it again after changing a document.

```
soullocker install_dependencies
soullocker build_docsite
```

The first one is only needed once: say yes to the website packages (`mkdocs`). Then double-click `documentation.html`, in the project folder. Building it needs internet the first time; reading it doesn't.

These words work in a terminal opened in the project folder. If yours doesn't know them, see [Ways to start the program](start.md).

## Changing it

- **See the changes while you write:** in `doc/doc_site`, run `uv run mkdocs serve` and open the address it shows. Ctrl+C stops it.
- **A new document** goes in `doc/sw_description`. Add it to `nav` in `doc/doc_site/mkdocs.yml`, so it appears in the menus, and to the tables of [Home](../../README.md).
- **Never edit `doc/doc_site/site`:** it's replaced every time.

It's made with [MkDocs](https://www.mkdocs.org) and the [Material](https://squidfunk.github.io/mkdocs-material/) theme. Its settings are in `doc/doc_site`, and its packages are the group `docs` of `pyproject.toml`.
