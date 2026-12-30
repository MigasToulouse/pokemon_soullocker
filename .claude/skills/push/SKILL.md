---
name: push
description: Precommit, then commit every change and push. Typed by the owner only.
disable-model-invocation: true
allowed-tools: Bash(uv run python .claude/skills/push/push.py*)
---

Only when the owner asked to commit and push. Before it:

1. Ask whether to run the full checks (`full-checks`), unless the owner already answered; if yes, run them.
2. Have the `code-reviewer` agent review the change (CLAUDE.md), and fix or report what it finds.
3. Write the message: a title line in the imperative (under 72 characters), a blank line, the changes as short `-`
   lines, a blank line, and the attribution lines of the system reminder (`Co-Authored-By: ...` and the rest).

Then:

```bash
uv run python .claude/skills/push/push.py <<'MSG'
<the message>
MSG
```

It runs the precommit checks (stops on an error), stages everything with `git add -A`, commits and pushes to
`origin`. Report the commit line it prints. If it stops, report why; never bypass a check or a git hook.
