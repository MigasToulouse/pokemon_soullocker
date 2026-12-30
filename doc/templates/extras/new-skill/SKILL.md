---
name: [[skill-name]]
description: [[One line: what it does and when to use it. It's loaded in every turn, so keep it short.]]
allowed-tools: Bash(uv run python .claude/skills/[[skill-name]]/[[script]].py*)
---

```bash
uv run python .claude/skills/[[skill-name]]/[[script]].py            # [[what it does]]
uv run python .claude/skills/[[skill-name]]/[[script]].py $ARGUMENTS # [[with arguments]]
```

[[When to use it, what it prints, and what to do with the result. If it acts outside the computer (pushes, sends)
or needs the owner's yes, add `disable-model-invocation: true` above, so only the owner can type it, and leave it
out of `allowed-tools`.]]
