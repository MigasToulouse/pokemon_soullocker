---
name: scratch
description: Scratch copies of the program in the temporary folder, with their own runs, to try a mode or make images without touching the owner's runs.
allowed-tools: Bash(uv run python .claude/skills/scratch/scratch.py*)
---

```bash
uv run python .claude/skills/scratch/scratch.py new <name> --game x      # copy of app/ + a run of X (presets: x, x-clauses, sword, heartgold, emerald)
uv run python .claude/skills/scratch/scratch.py new <name> --answers "Emerald\n\n1\nmax\nno\n\nboy\nA\ngirl\nB\n"
uv run python .claude/skills/scratch/scratch.py run <name> box --answers "\n"   # a mode of that copy, answers piped
uv run python .claude/skills/scratch/scratch.py list
uv run python .claude/skills/scratch/scratch.py remove <name>
```

The copy is in `%TEMP%/soullocker_scratch/<name>`, with `app/` (no tests) and `shared_sprites/`, so it downloads
only what's missing. Its paths are printed with `%TEMP%`, never in full. `new` replaces an older copy with the same
name. If init_run's questions change, update `PRESETS` in the script. Remove copies you no longer need.
