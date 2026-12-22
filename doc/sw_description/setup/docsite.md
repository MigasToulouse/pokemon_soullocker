# This documentation as a website

The same documents, with menus and search. It comes with the project: double-click `documentation.html`, in the project folder. It works without internet.

## Building it again

Only needed after changing a document:

```
soullocker install_dependencies
soullocker build_docsite
```

The first one is only needed once: say yes to the website packages (`mkdocs`). Building it needs internet the first time.

The result, `doc/doc_site/site`, is in the repository: commit it together with the documents you changed.

These words work in a terminal opened in the project folder. If yours doesn't know them, see [Ways to start the program](start.md).

## Changing it

- **See the changes while you write:** in `doc/doc_site`, run `uv run mkdocs serve` and open the address it shows. Ctrl+C stops it.
- **A new document** goes in `doc/sw_description`. Add it to `nav` in `doc/doc_site/mkdocs.yml`, so it appears in the menus, and to the tables of [Home](../../README.md).
- **Diagrams** are written in [Mermaid](https://mermaid.js.org), inside the document they explain. GitHub draws them by itself; in an editor you may need a Mermaid extension.
- **Never edit `doc/doc_site/site`:** it's replaced every time.
- **Pages from outside `doc/sw_description`:** `doc/doc_site/hooks.py` adds them: the home, the player guide (the root `readme.md`) and the [test results](../test_results.md), made from `app/testing/reports/summary.json`. So build the website again after running the tests too.

It's made with [MkDocs](https://www.mkdocs.org) and the [Material](https://squidfunk.github.io/mkdocs-material/) theme. Its settings are in `doc/doc_site`, and its packages are the group `docs` of `pyproject.toml`.
