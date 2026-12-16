<h1 align="center">
  <img src="assets/code-like-me.png" alt="Code Like Me" width="100%">
</h1>

<p align="center">
  <strong>Teach your coding agent the coding choices you like, from your own code, other projects or your own words.</strong>
</p>

<p align="center">
  <a href="https://github.com/AndreVarandas/code-like-me/actions/workflows/test.yml"><img alt="Test workflow" src="https://github.com/AndreVarandas/code-like-me/actions/workflows/test.yml/badge.svg?branch=main"></a>
  <a href="#installation"><img alt="Python 3.9+" src="https://img.shields.io/badge/Python-3.9%2B-9daee5?style=flat&amp;labelColor=17243e"></a>
  <a href="#where-settings-live"><img alt="Profile in Markdown" src="https://img.shields.io/badge/profile-Markdown-78d8bf?style=flat&amp;labelColor=17243e"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-ffbd43?style=flat&amp;labelColor=17243e"></a>
</p>

<p align="center">
  <a href="#installation">Install</a> ·
  <a href="#preview-your-style">Preview your style</a> ·
  <a href="#everyday-use">Everyday use</a> ·
  <a href="#manage-your-profile">Manage your profile</a> ·
  <a href="#privacy-and-sampling">Privacy</a>
</p>

Maybe you love the JSDoc in an old library, the structure of an app you built with AI, and the way a teammate tests failures. **Code Like Me** combines the choices you like into one private Markdown profile for Codex, Claude Code and Gemini CLI.

## Installation

Choose one client on macOS or Linux. You can configure all three from a single installation. The setup helper needs Python 3.9+ and the repository sampler also needs Git.

**Codex**

```sh
git clone https://github.com/AndreVarandas/code-like-me.git "${CODEX_HOME:-$HOME/.codex}/skills/code-like-me"
```

<details>
<summary><strong>Claude Code</strong></summary>

```sh
git clone https://github.com/AndreVarandas/code-like-me.git "${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/code-like-me"
```

Start your [Claude Code](https://code.claude.com/docs/en/skills) request with `/code-like-me`.

</details>

<details>
<summary><strong>Gemini CLI</strong></summary>

```sh
git clone https://github.com/AndreVarandas/code-like-me.git "$HOME/.gemini/skills/code-like-me"
```

Check [Gemini CLI](https://geminicli.com/docs/cli/tutorials/skills-getting-started/) discovery with `/skills list`, then ask it to use the code-like-me skill in plain language.

</details>

Start a fresh session. The examples below use Codex syntax.

## Preview your style

You can start with a single snippet, guideline, URL or conversation. To combine several sources, tell the agent which choices you like in each one. Replace these paths with your own.

> Use $code-like-me in preview mode.
>
> - From /projects/sdk, learn only how I document public APIs. Ignore its folder structure.
> - From /projects/shop, an AI-assisted Laravel app, learn how I organise controllers and actions.
> - From /projects/team/tests, learn how the team tests failed payments. Ignore naming.
> - My rule is that comments should explain why a constraint exists, especially where changing it could break something.
>
> Show me what you would combine and which decisions still need my input. Save nothing.

An example preview might look like this:

| Source | Proposed preference | Applies to |
| --- | --- | --- |
| Your rule | Explain why a constraint exists and what breaks if it changes | Shared |
| SDK | Use JSDoc for units, defaults and surprising edge cases | Public TypeScript APIs |
| Shop | Keep routine CRUD in controllers. Extract multi-step workflows into actions | Laravel |
| Team tests | Simulate a declined payment and check that the order stays unpaid | Payment tests |

The agent ignores the SDK’s folder structure and the team’s naming conventions. You can limit reading to specific files or directories.

<details>
<summary>How does the agent resolve disagreements?</summary>

Your explicit instructions come first, followed by specific decisions you confirmed in comparisons, aspects you picked from examples, recurring patterns across projects and finally tentative historical habits. A language-specific exception can coexist with a general rule. If equally preferred examples disagree in the same situation, the agent asks which you want and leaves that decision out of the proposed changes until resolved.

</details>

### Enable once

Review the proposed rules, then name the agents you want to use.

> Save the approved preferences and enable them for Codex and Claude Code.

The skill adds a removable instruction to each selected agent. Start a fresh session in each one. You can also save the profile without enabling any integrations.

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

## Manage your profile

You can add a source without rebuilding the profile.

> Use $code-like-me to update only my TypeScript documentation preferences from this new SDK. Keep my other preferences. Preview the changes first.

Ask the skill to show, update or forget a preference. For example, “Update my Code Like Me profile to prefer inline validation in Laravel for single-use forms.” Linked preferences can change without reinstalling.

<details>
<summary>Enable, disable or check integrations from the terminal</summary>

To manage integrations directly, run these examples from the skill checkout. Choose only the agents you want to change.

```sh
python3 scripts/integrate.py status codex claude gemini
python3 scripts/integrate.py disable codex
python3 scripts/integrate.py enable codex
```

After updating the checkout, run `enable` again for each configured client. It replaces everything between the managed markers. Keep personal notes outside those markers. Malformed or duplicate markers stop the update. Disable removes the block and leaves your profile and checkout intact. Restart affected sessions.

Status inspects blocks on disk. It flags old blocks and checks user-level Gemini settings for a custom context filename. It cannot verify runtime loading or project overrides. For symlinked dotfiles, inspect the target first and explicitly pass `--follow-symlinks` to update it in place. A target in a tracked dotfiles checkout will change.

</details>

<details>
<summary>Profile format and permissions</summary>

Automatic use has one fixed location. Store shared preferences as plain prose with each scoped path alone on its own line. For example, the index could contain

```text
Prefer guard clauses for invalid inputs.

## PHP
~/.code-like-me/languages/php.md
```

Use simple filenames like `php.md` or `csharp.md`. Only the index may list files. Keep scoped files to plain style preferences. Enable rejects symlinks and screens the index and scoped files for common path, link, import, HTML and code fence patterns, look-alike slashes and invisible characters. Short inline code such as `$this->repo`, `fn => x`, `Result<T>`, `async/await`, `@Injectable` or a scoped package like `@angular/core` is fine. Name components and elements in words (Button component, div element) and frameworks separately (React and Next.js), since the filter can mistake `<Button>` for HTML and `React/Next.js` for a file path. It warns about broad permissions. Use 700 for private directories and 600 for files.

Review the actual text before enabling and after edits. These checks cannot identify all malicious prose or prevent later changes. Run enable again to recheck. The profile is read on demand to avoid importing sample-derived text into unrelated sessions.

</details>

## Privacy and sampling

> [!IMPORTANT]
> Source excerpts can contain secrets and may be sent to your model provider. Use only approved material and keep your profile, evidence and evaluation solutions private.

The agent reads only the sources you choose. It can use current committed code from any author or filter historical contributions by email and date. It does not automatically learn from future edits or train a model.

<details>
<summary>Sample a repository or filter Git history</summary>

The optional sampler uses Git and Python 3.9+ with no third-party packages. The agent handles selection and interpretation. The script only collects excerpts. Run from this checkout:

```sh
# Current committed code from any author
python3 scripts/sample.py --snapshot --path src /projects/sdk

# Historical contributions by selected authors
python3 scripts/sample.py --author me@example.org --before 2023-01-01 \
  --language PHP /projects/shop /projects/blog
```

- Snapshot mode reads up to eight eligible files at HEAD, taking the largest file from each top-level folder in turn. It skips common tool configurations, hidden files and directories, and files over 256 KiB unless you select an individual file with `--path`. Generated and minified code filters still apply. Each excerpt covers up to 80 lines after the imports and any license header, and `start` gives its first line number. It ignores uncommitted changes, symlinks and submodules. Narrow the selection with paths, language or file count. Read specific files directly for deeper context.
- For history, supply full local Git roots. Repeat `--author` for aliases. The cutoff excludes that day and later by author-local date.
- Use repeatable `--path app/Services` or `--path resources/views` filters relative to each repository. Blade templates count as PHP.
- In history mode the sampler spreads up to 100 matching non-merge commits across HEAD history and returns up to eight distinct paths. Each path uses its best revision, preferring creations and falling back if unusable. Samples then rotate one file per commit, creations first, with bulk commits (eight or more new source files, such as scaffolding or imports) last. Adjust with `--commits` and `--files`. A limit of one commit selects the newest eligible commit.
- Each historical excerpt includes additions in `lines`. For modifications, `diff` includes surrounding and removed lines from a function-context patch. These may include other authors' work. The window covers up to 80 lines clipped to 239 content characters each. Check the original before inferring design intent.
- Each input, including a duplicate, emits one JSON line with its position and either samples or an error with Git's reason. Repository errors allow remaining inputs to run and yield exit status 1. Invalid arguments exit with status 2.
- See [the extension map](scripts/sample.py) for languages. Generated files and renames are filtered heuristically. Imports, copied code, shared commits and AI-assisted edits can still appear. Git metadata cannot prove authorship.

</details>

## Development

Run the test suite against disposable repositories.

```sh
python3 -m unittest discover -s tests -v
```

[Source selection](references/sources.md) · [Profile format](references/profile.md) · [Blind evaluation](references/evaluate.md)

## Acknowledgements

Inspired by [Code Style Extractor](https://github.com/thepushkaraj/code-style-extractor) for evidence-based preferences, [Use My Own Way](https://github.com/eggermann/use-my-own-way) for historical sampling, and [ARS](https://github.com/ars-engine/ars) for comparison against a baseline. This implementation was written independently.

[MIT license](LICENSE)
