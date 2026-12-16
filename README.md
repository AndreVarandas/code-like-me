# Code Like Me

**Set it up once. Then ask for code the way you always do.**

Teach your coding agent how you make decisions from code you wrote by hand, a README, a style guide, a web page or a few preferences in your own words. One private profile follows you across projects on this machine.

## One-time setup

### 1. Install the skill

For Codex on macOS or Linux, clone the repository and start a fresh session. The setup helper needs Python 3.9+. Git history sampling also needs Git.

```sh
git clone https://github.com/AndreVarandas/code-like-me.git "${CODEX_HOME:-$HOME/.codex}/skills/code-like-me"
```

Prefer another client? Pick one of these alternatives instead of installing twice.

```sh
# Claude Code
git clone https://github.com/AndreVarandas/code-like-me.git "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/code-like-me"

# Gemini CLI
git clone https://github.com/AndreVarandas/code-like-me.git "$HOME/.gemini/skills/code-like-me"
```

In [Claude Code](https://code.claude.com/docs/en/skills), start with `/code-like-me` followed by your setup request. In [Gemini CLI](https://geminicli.com/docs/cli/tutorials/skills-getting-started/), verify discovery with `/skills list` and ask it to use the code-like-me skill in plain language. The examples below use Codex syntax.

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

After updating the checkout, run `enable` again for each configured client. It replaces everything between the managed markers, including older unversioned instructions. Keep personal notes outside those markers. Malformed or duplicate markers stop the update. Disable removes the block and leaves your profile and checkout intact. This replaces the old uninstall alias. Restart affected sessions.

Status inspects blocks on disk. It flags old blocks and checks user-level Gemini settings for a custom context filename. It cannot verify runtime loading or project overrides. For symlinked dotfiles, inspect the target first and explicitly pass `--follow-symlinks` to update it in place. A target in a tracked dotfiles checkout will change.

### Profile format

Automatic use has one fixed location. Store shared preferences as plain prose with each scoped path alone on its own line. For example, the index could contain

```text
Prefer guard clauses for invalid inputs.

## PHP
~/.code-like-me/languages/php.md
```

Use simple filenames like `php.md` or `csharp.md`. Only the index may list files. Keep scoped files to plain style preferences. Enable rejects symlinks and screens the index and scoped files for common path, link, import, HTML and code fence patterns, look-alike slashes and invisible characters. Short inline code such as `$this->repo`, `fn => x`, `Result<T>`, `async/await`, `@Injectable` or a scoped package like `@angular/core` is fine. Name components and elements in words (Button component, div element) and frameworks separately (React and Next.js), since the filter can mistake `<Button>` for HTML and `React/Next.js` for a file path. It warns about broad permissions. Use 700 for private directories and 600 for files.

Review the actual text before enabling and after edits. These checks cannot identify all malicious prose or prevent later changes. Run enable again to recheck. The profile is read on demand to avoid importing sample-derived text into unrelated sessions.

## What gets read

The optional sampler uses Git and Python 3.9+ with no third-party packages. Run from this checkout:

```sh
python3 scripts/sample.py --author me@example.org --before 2023-01-01 \
  --language PHP /projects/shop /projects/blog
```

- Supply full local Git roots. Repeat `--author` for aliases. The cutoff excludes that day and later by author-local date.
- Use repeatable `--path app/Services` or `--path resources/views` filters relative to each repository. Blade templates count as PHP.
- By default the sampler spreads up to 100 matching non-merge commits across HEAD history and returns up to eight distinct paths. Each path uses its best revision, preferring creations and falling back if unusable. Samples then rotate one file per commit, creations first, with bulk commits (eight or more new source files, such as scaffolding or imports) last. Adjust with `--commits` and `--files`. A limit of one commit selects the newest eligible commit.
- Each excerpt includes additions in `lines`. For modifications, `diff` includes surrounding and removed lines from a function-context patch. These may include other authors' work. The window covers up to 80 lines clipped to 239 content characters each. Check the original before inferring design intent.
- Each input, including a duplicate, emits one JSON line with its position and either samples or an error with Git's reason. Repository errors allow remaining inputs to run and yield exit status 1. Invalid arguments exit with status 2.
- See [the extension map](scripts/sample.py) for languages. Generated files and renames are filtered heuristically. Imports, copied code, shared commits and AI-assisted edits can still appear. Git metadata cannot prove authorship.
- The script prints JSON lines locally. The agent interprets the evidence. **Source excerpts can contain secrets and may be sent to your model provider.** Use approved repositories only. Keep the profile, evidence and evaluation solutions private. The skill does not train a model or monitor edits.

## Development

Run `python3 -m unittest discover -s tests -v`. Tests use disposable repositories.

Inspired by [Code Style Extractor](https://github.com/thepushkaraj/code-style-extractor) for evidence-based preferences, [Use My Own Way](https://github.com/eggermann/use-my-own-way) for historical sampling, and [ARS](https://github.com/ars-engine/ars) for comparison against a baseline. This implementation was written independently.

[MIT license](LICENSE)
