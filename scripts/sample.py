"""Sample a committed tree or additions from selected Git authors. No checkout or network needed."""
import argparse
import json
import os
import re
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
BULK = 8  # a commit adding this many source files is likely scaffolding or an import
MAX_BYTES = 256 * 1024  # larger source files are usually data, bundles or generated output
# Tool configuration rarely reflects coding choices. Explicit --path selections still include it.
CONFIG = re.compile(r'^\.|[.-]config\.\w+$|^(?:gulpfile|gruntfile|webpack(?:\.[\w-]+)?)\.\w+$', re.I)
# Leading lines that say little about coding choices: imports, package and namespace
# declarations, includes, shebangs and directives.
HEADER = re.compile(r'''^\s*(?:import\b|export\s+(?:type\s+)?(?:\*|\{[^}]*\}?)\s*(?:as\s+\w+\s+)?from\b|export\s+\*|from\s+\S+\s+import\b
    |use\s|using\s|package\s|namespace\s|library\s|part\s|require(?:_relative)?\b|\#!|<\?php
    |\#\s*(?:include|import|pragma)\b|declare\s*\(|\#\s*frozen_string_literal
    |(?:const|let|var|local)\s+[\w{}\s,]+=\s*require\b|["']use\s+(?:client|server|strict)["'];?\s*$)''', re.X)
LICENSE = re.compile(r'copyright|licen[cs]e|spdx', re.I)
SKIP = set('vendor node_modules dist build generated migrations fixtures third_party obj target'.split())


def git(repo, *args):
    return subprocess.check_output(
        ['git', '-C', str(repo), '--no-pager', '--literal-pathspecs', *args],
        stderr=subprocess.PIPE,
        env={**{k: v for k, v in os.environ.items() if not k.startswith('GIT_')}, 'GIT_NO_LAZY_FETCH': '1', 'GIT_OPTIONAL_LOCKS': '0'},
    ).decode('utf8', 'replace')


def language(path):
    parts = path.lower().split('/')
    name = parts[-1]
    if SKIP.intersection(parts) or name.endswith((
        '.min.js', '.g.dart', '.freezed.dart', '.designer.cs', '.g.cs', '.d.ts',
        '.generated.cs', '.pb.go', '.gen.ts',
    )):
        return None
    return EXT.get(Path(name).suffix[1:])


def selected(path, args):
    lang = language(path)
    if not lang or (args.language and lang.casefold() != args.language):
        return None
    if args.path and not any(path == root or path.startswith(root + '/') for root in args.path):
        return None
    return lang


GENERATED = ('generated code', 'code generated', 'auto-generated', '@generated',
             'automatically generated', 'do not edit')
COMMENT = ('//', '#', '/*', '*', '<!--', '--', '"""', "'''")


def generated(text):
    lines = text[:65536].splitlines()[:50]
    # Generators announce themselves in a comment near the top. Ignore code that merely
    # mentions these phrases, such as a test or a filter like this one.
    for line in lines[:30]:
        line = line.strip().lower()
        if line.startswith(COMMENT) and any(marker in line for marker in GENERATED):
            return True
    # Minified or bundled output has very long lines.
    return any(len(line) > 1000 for line in lines)


def comment_end(lines, i):
    """Last line index of the comment block starting at line i, or None if it is not a comment."""
    text = lines[i].strip()
    for opener, closer in (('/*', '*/'), ('<!--', '-->'), ('"""', '"""'), ("'''", "'''")):
        if text.startswith(opener):
            end = i
            if closer not in text[len(opener):]:
                end += 1
                while end < len(lines) and closer not in lines[end]:
                    end += 1
            return min(end, len(lines) - 1)
    for prefix in ('//', '--', '#'):
        if text.startswith(prefix):
            end = i
            while end + 1 < len(lines) and lines[end + 1].strip().startswith(prefix):
                end += 1
            return end
    return None


def body_start(lines):
    """Index of the first line after imports, directives and a license header."""
    i, close = 0, None
    while i < len(lines):
        text = lines[i].strip()
        if close:
            close = None if close in text else close
        elif not text:
            pass
        elif HEADER.match(lines[i]):
            # A namespace opens a code block, not a multiline import.
            if text.startswith(('namespace ', 'package ')) and '{' in text:
                break
            for opener, closer in (('{', '}'), ('(', ')')):
                if text.count(opener) > text.count(closer):
                    close = closer
        else:
            end = comment_end(lines, i)
            if end is None or not LICENSE.search('\n'.join(lines[i:end + 1])):
                break  # code or a documentation comment
            i = end
        i += 1
    return i if i < len(lines) else 0


def snapshot(repo, args):
    sha = git(repo, 'rev-parse', '--verify', 'HEAD^{commit}').strip()
    entries = git(repo, 'ls-tree', '-r', '-l', '-z', sha)
    groups = {}
    for entry in entries.split(chr(0)):
        if not entry:
            continue
        metadata, path = entry.split('\t', 1)
        mode, kind, oid, size = metadata.split()
        lang = selected(path, args)
        if not lang or kind != 'blob' or mode not in ('100644', '100755') or not size.isdigit():
            continue
        explicit = path in (args.path or [])
        hidden = any(part.startswith('.') for part in path.split('/'))
        if not explicit and (hidden or int(size) > MAX_BYTES or CONFIG.search(path.rsplit('/', 1)[-1])):
            continue
        relative = next((path[len(root) + 1:] for root in args.path or [] if path.startswith(root + '/')), path)
        folder = relative.split('/', 1)[0] if '/' in relative else ''
        groups.setdefault(folder, []).append((-int(size), path, oid, lang))
    # Take the largest file from each top-level folder in turn, so one folder of
    # boilerplate or a single area of the codebase cannot fill every slot.
    queues = sorted((sorted(files) for files in groups.values()), key=lambda files: files[0])
    order = [queue[rank] for rank in range(max(map(len, queues), default=0))
             for queue in queues if rank < len(queue)]
    count = 0
    for _, path, oid, lang in order:
        text = git(repo, 'cat-file', 'blob', oid)
        if chr(0) in text or generated(text) or not text.strip():
            continue
        lines = text.splitlines()
        start = body_start(lines)
        yield dict(commit=sha, path=path, language=lang, change='snapshot', start=start + 1,
                   lines=[line[:239] for line in lines[start:start + 80]], diff=[])
        count += 1
        if count >= args.files:
            break


def sample(repo, args):
    if not Path(git(repo, 'rev-parse', '--show-toplevel').rstrip('\n')).samefile(repo):
        raise ValueError(f'Provide a Git root: {repo}')
    if args.snapshot:
        yield from snapshot(repo, args)
        return
    if git(repo, 'rev-parse', '--is-shallow-repository').strip() == 'true':
        raise ValueError('Use a full clone to avoid attributing a snapshot to one author')
    seen = set()
    eligible = []
    history = git(repo, 'log', '--no-merges', '--format=%H%x00%ae%x00%aI', 'HEAD')
    for row in history.split('\n'):
        if not row:
            continue
        sha, email, stamp = row.split('\0')
        if email.casefold() in args.author and (not args.before or date.fromisoformat(stamp[:10]) < args.before):
            eligible.append((sha, stamp))
    count = min(args.commits, len(eligible))
    by_path = {}
    # Visit both ends and then subdivide, so a small file limit spans history too.
    order = [0] if count else []
    if count > 1:
        order.append(count - 1)
    intervals = [(0, count - 1)]
    for left, right in intervals:
        if right - left > 1:
            middle = (left + right) // 2
            order.append(middle)
            intervals.extend([(left, middle), (middle, right)])
    for rank, i in enumerate(order):
        sha, stamp = eligible[round(i * (len(eligible) - 1) / max(1, count - 1))]
        paths = git(repo, 'diff-tree', '--root', '-r', '-M', '--no-commit-id',
                    '--name-status', '-z', '--diff-filter=AM', sha)
        fields = paths.split(chr(0))
        changed = [(status, path, language(path)) for status, path in zip(fields[::2], fields[1::2])]
        bulk = sum(status == 'A' and lang is not None for status, _, lang in changed) >= BULK
        for status, path, _ in changed:
            lang = selected(path, args)
            if not lang:
                continue
            priority = (bulk, status != 'A', rank)
            by_path.setdefault(path, []).append((priority, status, sha, stamp, path, lang))

    # Choose the best revision per path before assigning turns to commits.
    # Retain lower-ranked revisions if a preferred excerpt is unusable.
    groups = {}
    for revisions in by_path.values():
        for attempt, (priority, *revision) in enumerate(sorted(revisions)):
            bulk, modified, rank = priority
            groups.setdefault((attempt, bulk, rank), []).append((modified, revision))

    candidates = []
    for (attempt, bulk, rank), changes in groups.items():
        for position, (modified, revision) in enumerate(sorted(changes)):
            key = (attempt, bulk, position, modified, rank)
            candidates.append((key, *revision))
    candidates.sort(key=lambda item: item[0])
    for _, status, sha, stamp, path, lang in candidates:
        if path in seen:
            continue
        if generated(git(repo, 'cat-file', 'blob', f'{sha}:{path}')):
            continue
        patch = git(repo, 'show', '--format=', '--root', '--no-ext-diff',
                    '--no-textconv', '--no-color', '--no-renames', '-W', '-U3',
                    '--output-indicator-new=+', sha, '--', path)
        if 'new file mode 120000' in patch:
            continue
        hunks = []
        for line in patch.split('\n'):
            if line.startswith('@@ '):
                hunks.append([])
            elif hunks and line.startswith(('+', '-', ' ')):
                hunks[-1].append(line[:240])
        if not hunks:
            continue
        hunk = max(hunks, key=lambda h: sum(line.startswith('+') for line in h))
        first = next((i for i, line in enumerate(hunk) if line.startswith('+')), 0)
        start = max(0, first - 12)
        context = hunk[start:start + 80]
        excerpt = [line[1:] for line in context if line.startswith('+')]
        if not any(s.strip() for s in excerpt):
            continue
        seen.add(path)
        yield dict(commit=sha, date=stamp[:10], path=path, language=lang, lines=excerpt,
                   change=status, diff=context if status == 'M' else [])
        if len(seen) >= args.files:
            return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('repos', nargs='+', type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--snapshot', action='store_true', help='sample HEAD regardless of authorship')
    mode.add_argument('--author', action='append', type=str.casefold,
                        help='exact Git author email, repeat for aliases')
    parser.add_argument('--before', type=date.fromisoformat, help='exclusive author date YYYY-MM-DD')
    parser.add_argument('--language', type=str.casefold, choices=sorted({v.casefold() for v in EXT.values()}))
    parser.add_argument('--path', action='append', type=lambda v: str(Path(v)), help='repository-relative file or directory')
    parser.add_argument('--files', type=int, default=8)
    parser.add_argument('--commits', type=int, help='history limit (default 100)')
    args = parser.parse_intermixed_args()
    if args.snapshot and (args.before or args.commits is not None):
        parser.error('--before and --commits require --author')
    if args.commits is None:
        args.commits = 100
    if min(args.files, args.commits) < 1:
        parser.error('limits must be positive')
    if any(Path(v).is_absolute() or '..' in Path(v).parts for v in args.path or []):
        parser.error('paths must be relative to the repository root')
    if '.' in (args.path or []):
        args.path = []
    failed = False
    for index, repo in enumerate(args.repos, 1):
        try:
            print(json.dumps(dict(repo=index, samples=list(sample(repo, args)))))
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            failed = True
            message = str(error)
            if isinstance(error, subprocess.CalledProcessError):
                detail = (error.stderr or b'').decode('utf8', 'replace').strip().splitlines()
                reason = next((line for line in detail if line.startswith('fatal:')), detail[0] if detail else '')
                message = 'Git could not read this history' + (f' ({reason})' if reason else '')
            print(json.dumps(dict(repo=index, error=message)))
    if failed:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
