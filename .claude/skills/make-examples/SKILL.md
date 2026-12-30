---
name: make-examples
description: Makes the doc/examples images again from examples.json in scratch runs, for review; install_examples.py copies them in, only with the owner's yes.
allowed-tools: Bash(uv run python .claude/skills/make-examples/make_examples.py*)
---

```bash
uv run python .claude/skills/make-examples/make_examples.py              # all (box, gym, elite_four, encounters + map, rules, summary), about a minute
uv run python .claude/skills/make-examples/make_examples.py box rules    # only these
uv run python .claude/skills/make-examples/make_examples.py --stale      # are the images in doc/examples older than what they're drawn from?
uv run python .claude/skills/make-examples/install_examples.py [names]   # copy into doc/examples: only with the owner's yes
```

The rows of every image are in `examples.json`, next to the script, with `options` passed to `render` as they
are (`notes`, `won`, `defeat`, `wiped`, `heading`...): a new kind of image is a new entry, not new code. A missed
encounter is the nickname `MISSED` with empty Pokémon cells. Change them there (and the captions in `readme.md` and
the pages if what they show changes).

The images go to `%TEMP%/soullocker_scratch/examples_out`, at the sizes of `doc/examples`, each with the
fingerprint of what it was drawn from (`examples_lib.INPUTS`: the rendering code, the downloads, the static images,
maps and game data, the style of `config.json` and `examples.json`). Show them to the owner first.
`install_examples.py` isn't pre-approved, so it always asks for permission; it refuses images drawn from older
inputs, and saves their fingerprints in `installed.json` (committed). `precommit` warns when the installed images are
out of date. After installing, rebuild the site.
