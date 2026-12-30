# Specs

A spec says what a feature has to do before it's built, and how to know it's done. The owner of the project approves
it before any code is written.

## When

- **Write a spec** for a feature that changes what a mode does or adds a mode, a dev command, a clause or a kind of
  image.
- **No spec** for a fix, a change of wording or colour, regenerating images or updating run data.

## How

1. Copy `template.md` to `<feature>.md` (short, with dashes: `defeat-image.md`), status **Draft**, and add it
   under Specs in the `nav` of `doc/doc_site/mkdocs.yml`.
2. Fill it in; the questions still open go in its last section. Mock-ups go in a scratch folder, never in the project
   root.
3. The owner reads it, answers the questions and says yes: status **Approved**. Only then is the code written.
4. The entries of its *Examples* section go into `examples.json`, and `make-examples` draws them once the code
   works. Every acceptance criterion becomes at least one test, whose docstring is the criterion. The code reviewer checks
   the change against the spec.
5. When it's merged, status **Done**: what it explains goes into `doc/sw_description/` (what the players see) and
   the [code guide](../technical/code-guide.md) (what the code relies on), and the design choices into
   [Architecture Decision Records](../technical/ADR.md). The spec stays as history and isn't kept up to date: the
   documentation is.

If the plan changes while building, change the spec first and ask again.
