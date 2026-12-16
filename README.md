# Code Like Me

**Set it up once. Then ask for code the way you always do.**

Teach your coding agent how you make decisions from code you wrote by hand, a README, a style guide, a web page or a few preferences in your own words. One private profile follows you across projects on this machine.

## One-time setup

### 1. Install the skill

For Codex on macOS or Linux, clone the repository and start a fresh session. The setup helper needs Python 3.9+. Git history sampling also needs Git.

```sh
git clone https://github.com/AndreVarandas/code-like-me.git "${CODEX_HOME:-$HOME/.codex}/skills/code-like-me"
```

Already installed? Skip the clone. You can configure all three agents from one installation.

### 2. Teach it your style

> Set up $code-like-me for Codex and Claude Code. Learn from /projects/shop and /projects/blog, using my commits as me@example.org before 2023-01-01. I prefer explicit names and early returns.

Or start without a repository.

> Set up $code-like-me for Codex using this pasted controller and the coding guidelines in my README.

### 3. Review and enable

Review the proposed preferences and target agents. Once approved, the skill saves your profile and adds a small, removable instruction to each selected agent. Start a new session in each one. You can also choose profile-only mode.

## Everyday use

> Implement pagination on the invoices endpoint.

That’s the whole prompt. No skill name, history scan or per-project setup. For example, on a Laravel task the agent is instructed to read shared preferences and the PHP and Laravel files linked from the index. Project requirements and your current request take precedence.

This uses agent instructions. Compliance depends on the model, access to the profile and the client loading its global instructions. It does not enforce formatting or run a background process.

## Where settings live

The shared index is `~/.code-like-me/profile.md`. Its links point to private files under `languages/` and `frameworks/`. No profile content is copied into your projects.

| Agent | Default personal instructions |
| --- | --- |
| [Codex](https://developers.openai.com/codex/guides/agents-md/) | `~/.codex/AGENTS.md` or active `AGENTS.override.md` |
| [Claude Code](https://code.claude.com/docs/en/memory) | `~/.claude/CLAUDE.md` |
| [Gemini CLI](https://geminicli.com/docs/cli/gemini-md/) | `~/.gemini/GEMINI.md` |

The helper honors `CODEX_HOME` and `CLAUDE_CONFIG_DIR`. For custom instruction filenames or restricted home access, check your client configuration. If you switch Codex overrides, run enable again.

## Change your mind

Ask the skill to show, update or forget a preference. For example, “Update my Code Like Me profile to prefer inline validation in Laravel for single-use forms.” Linked preferences can change without reinstalling.

To manage integrations directly, run these examples from the skill checkout. Choose only the agents you want to change.

```sh
python3 scripts/integrate.py status codex claude gemini
python3 scripts/integrate.py disable codex
python3 scripts/integrate.py enable codex
```

Status checks instruction blocks on disk. Enabling twice keeps one block. Disable and uninstall both remove the managed block while retaining your profile and skill. The helper stops on modified blocks or symlinks. Restart sessions after changes.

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
