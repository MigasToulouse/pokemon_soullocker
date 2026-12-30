---
name: precommit
description: Before a commit - personal data, user folders written in full, secret files and root images in the changes. Doesn't stage anything.
allowed-tools: Bash(uv run python .claude/skills/precommit/precommit.py*)
---

```bash
uv run python .claude/skills/precommit/precommit.py
```

**ERROR** lines block the commit: fix them (or ask the owner) and run it again, and never repeat the personal data
found anywhere else. The personal data is read from the computer when
it runs (git's email and the user's folder name), so it's never written in the script.
