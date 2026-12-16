"""Sample additions from selected Git authors. No checkout or network needed."""
import argparse
import json
import os
import subprocess
from datetime import date
from pathlib import Path

LANGUAGES = {
    'php': 'PHP', 'js jsx mjs cjs': 'JavaScript', 'ts tsx': 'TypeScript',
    'dart': 'Dart', 'cs': 'C#', 'py': 'Python', 'rb': 'Ruby', 'go': 'Go',
    'rs': 'Rust', 'kt kts': 'Kotlin', 'java': 'Java', 'swift': 'Swift',
    'vue': 'Vue', 'svelte': 'Svelte', 'scala': 'Scala', 'c': 'C',
    'cpp cc hpp': 'C++', 'ex exs': 'Elixir', 'lua': 'Lua',
}
EXT = {suffix: lang for group, lang in LANGUAGES.items() for suffix in group.split()}
SKIP = set('vendor node_modules dist build generated migrations fixtures third_party obj target'.split())


def git(repo, *args):
    return subprocess.check_output(
        ['git', '-C', str(repo), '--no-pager', '--literal-pathspecs', *args],
        env={**os.environ, 'GIT_NO_LAZY_FETCH': '1', 'GIT_OPTIONAL_LOCKS': '0'},
    ).decode('utf8', 'replace')


def language(path):
    parts = path.lower().split('/')
    name = parts[-1]
    if SKIP.intersection(parts) or name.endswith((
        '.min.js', '.g.dart', '.freezed.dart', '.designer.cs', '.g.cs', '.d.ts',
        '.generated.cs', '.blade.php', '.pb.go', '.gen.ts',
    )):
        return None
    return EXT.get(Path(name).suffix[1:])


def sample(repo, args):
    if Path(git(repo, 'rev-parse', '--show-toplevel').rstrip('\n')).resolve() != repo:
        raise ValueError(f'Provide a Git root: {repo}')
    if git(repo, 'rev-parse', '--is-shallow-repository').strip() == 'true':
        raise ValueError('Use a full clone to avoid attributing a snapshot to one author')
    seen = set()
    eligible = 0
    history = git(repo, 'log', '--no-merges', '--format=%H%x00%ae%x00%aI', 'HEAD')
    for row in history.splitlines():
        sha, email, stamp = row.split('\0')
        if email.casefold() not in args.author:
            continue
        if args.before and date.fromisoformat(stamp[:10]) >= args.before:
            continue
        if eligible >= args.commits:
            break
        eligible += 1
        paths = git(repo, 'diff-tree', '--root', '-r', '-M', '--no-commit-id',
                    '--name-only', '-z', '--diff-filter=AM', sha)
        for path in paths.split('\0'):
            lang = language(path)
            if not lang or path in seen or (args.language and lang.casefold() != args.language):
                continue
            patch = git(repo, 'show', '--format=', '--root', '--no-ext-diff',
                        '--no-textconv', '--no-color', '--no-renames', '-U0',
                        '--output-indicator-new=+', sha, '--', path)
            if 'new file mode 120000' in patch:
                continue
            additions = []
            for line in patch.split('\n'):
                if line.startswith('@@ '):
                    additions.append([])
                elif additions and line.startswith('+'):
                    additions[-1].append(line[1:240])
            if not additions or any('generated code' in s.lower() or 'auto-generated' in s.lower()
                                    for s in additions[0][:6]):
                continue
            excerpt = max(additions, key=len)[:60]
            if not any(s.strip() for s in excerpt):
                continue
            seen.add(path)
            yield dict(commit=sha, date=stamp[:10], path=path, language=lang, lines=excerpt)
            if len(seen) >= args.files:
                return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repos', nargs='+', type=Path)
    parser.add_argument('--author', action='append', required=True, type=str.casefold,
                        help='exact Git author email, repeat for aliases')
    parser.add_argument('--before', type=date.fromisoformat, help='exclusive author date YYYY-MM-DD')
    parser.add_argument('--language', type=str.casefold)
    parser.add_argument('--files', type=int, default=8)
    parser.add_argument('--commits', type=int, default=100)
    args = parser.parse_intermixed_args()
    if min(args.files, args.commits) < 1:
        parser.error('limits must be positive')
    for index, repo in enumerate(dict.fromkeys(r.resolve() for r in args.repos), 1):
        try:
            print(json.dumps(dict(repo=index, samples=list(sample(repo, args)))))
        except (ValueError, subprocess.CalledProcessError) as error:
            parser.error(str(error))


if __name__ == '__main__':
    main()
