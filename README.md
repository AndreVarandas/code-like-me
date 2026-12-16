# Code Like Me

Teach your coding agent how you make decisions. Give it some code you wrote by hand, review what it learns, and carry those preferences into your next project.

A formatter can decide where a brace goes. This skill looks for decisions like when you extract a helper, which failures you treat as ordinary, and what belongs in a controller. The result is a short Markdown profile you can read and correct.

## Try it in Codex

Clone into your skills directory on macOS or Linux, then start a new session.

```sh
git clone https://github.com/AndreVarandas/code-like-me.git "${CODEX_HOME:-$HOME/.codex}/skills/code-like-me"
```

For another agent that understands SKILL.md, place this folder in its skill directory. You can also give an agent the profile directly. Discovery varies by client.

**Learn**

> Use $code-like-me to learn my PHP style from /projects/shop and /projects/blog. My Git email was me@example.org. Only use work before 2023-01-01. Show me the preferences before saving.

You can also supply individual files or paste examples. Pick work you still feel proud of. Keep one project aside if you want to test the result.

**Apply**

> Use $code-like-me to implement pagination on the invoices endpoint.

To use it routinely, add this to your personal agent instructions after reviewing your profile:

> When writing or changing code, read ~/.code-like-me/profile.md if present. Apply shared preferences and the matching language and framework sections, respecting the task and project constraints.

**Correct**

> Update my Code Like Me profile. In Laravel I only use a form request if validation is reused or includes authorization.

**Evaluate**

> Use $code-like-me to design a blind comparison for the invoice export task I reserved.

The [evaluation guide](references/evaluate.md) compares working solutions with and without the profile. It is a manual protocol.

## What gets read

The optional sampler uses Git and Python 3.9+ with no third-party packages. Run from this checkout:

```sh
python3 scripts/sample.py --author me@example.org --before 2023-01-01 \
  --language PHP /projects/shop /projects/blog
```

- Supply full local Git roots. Repeat `--author` for aliases. The cutoff excludes that day and later by author-local date.
- By default it considers up to 100 matching non-merge commits reachable from HEAD and returns up to eight distinct paths per repository. Adjust with `--commits` and `--files`. Each sample contains up to 60 lines from the largest addition hunk, clipped to 239 characters per line. This favors recent work and can miss patterns.
- See [the extension map](scripts/sample.py) for languages. Generated files and renames are filtered heuristically. Imports, copied code, shared commits and AI-assisted edits can still appear. Git metadata cannot prove authorship.
- The script prints JSON lines locally. The agent interprets the evidence. **Source excerpts can contain secrets and may be sent to your model provider.** Use approved repositories only. Keep the profile, evidence and evaluation solutions private. The skill does not train a model or monitor edits.

## Development

Run `python3 -m unittest discover -s tests -v`. Tests use disposable repositories.

Inspired by [Code Style Extractor](https://github.com/thepushkaraj/code-style-extractor) for evidence-based preferences, [Use My Own Way](https://github.com/eggermann/use-my-own-way) for historical sampling, and [ARS](https://github.com/ars-engine/ars) for comparison against a baseline. This implementation was written independently.

[MIT license](LICENSE)
