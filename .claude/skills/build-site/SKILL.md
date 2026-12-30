---
name: build-site
description: Strict build of the documentation website (doc/doc_site/site), after changing the documentation.
allowed-tools: Bash(uv run python .claude/skills/build-site/build_site.py*)
---

```bash
uv run python .claude/skills/build-site/build_site.py
```

It prints only the warnings and errors, then whether it built. A new page that isn't in the `nav` of
`doc/doc_site/mkdocs.yml`, or a broken link, fails it. The output, `doc/doc_site/site/`, is committed with the
documentation.
