---
name: backup-run
description: Copies files of the active run to <run>/backups/<date and time>/ before changing them by hand.
allowed-tools: Bash(uv run python .claude/skills/backup-run/backup_run.py*)
---

```bash
uv run python .claude/skills/backup-run/backup_run.py               # resources/run_data and images
uv run python .claude/skills/backup-run/backup_run.py $ARGUMENTS    # only these, relative to the run folder
```

Run it before changing anything in `*_run_generated/`, and tell the owner the backup folder it prints. Restoring is
copying the files back from there. Old backups are the owner's to delete; never delete them yourself.
