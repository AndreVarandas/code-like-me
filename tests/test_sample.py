import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/sample.py'


class History(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.repo = self.root / 'one'
        self.init()

    def init(self):
        self.repo.mkdir()
        self.git('init', '-q')
        self.git('config', 'user.name', 'Developer')
        self.git('config', 'user.email', 'dev@example.com')

    def git(self, *args):
        subprocess.run(['git', '-C', self.repo, *args], check=True)

    def commit(self, files, email='dev@example.com', year=2020):
        for name, value in files.items():
            path = self.repo / name
            path.parent.mkdir(exist_ok=True)
            path.write_text(value)
        self.git('add', '.')
        self.git('commit', '-qm', 'sample', '--no-gpg-sign', '--author', f'Dev <{email}>',
                 '--date', f'{year}-01-01T00:00:00+02:00')

    def scan(self, *args):
        output = subprocess.check_output([sys.executable, SCRIPT, self.repo, '--author',
                                          'DEV@example.com', *args])
        return [json.loads(row)['samples'] for row in output.splitlines()]

    def test_isolation(self):
        self.commit({'a.php': 'other\n'}, 'other@example.com')
        self.commit({'a.php': 'other\nmine\n'})
        self.commit({'a.php': 'later\n'}, year=2023)
        (self.repo / 'a.php').write_text('working tree')
        self.assertEqual(self.scan('--before', '2023-01-01')[0][0]['lines'], ['mine'])
        self.assertEqual((self.repo / 'a.php').read_text(), 'working tree')

    def test_filters(self):
        self.commit({'vendor/lib.php': 'vendor', 'build/a.cs': 'output', 'data.g.dart': 'generated',
                     'a.cs': '// auto-generated', 'a.dart': 'dart', 'a [1].cs': 'code'})
        self.assertEqual([s['lines'] for s in self.scan()[0]], [['code'], ['dart']])
        self.assertEqual(self.scan('--language', 'c#')[0][0]['lines'], ['code'])
        self.assertEqual(self.scan('--language', 'PHP'), [[]])

    def test_multiple_roots_aliases_and_limits(self):
        self.commit({'a.py': 'first', 'b.py': 'second'}, 'alias@example.com')
        first = self.repo
        self.repo = self.root / 'two'
        self.init()
        self.commit({'a.py': 'third'})
        samples = self.scan(first, '--author', 'alias@example.com', '--files', '1')
        self.assertEqual([[s['lines'] for s in group] for group in samples], [[['third']], [['first']]])

    def test_rename(self):
        self.commit({'old.php': 'other'}, 'other@example.com')
        self.git('mv', 'old.php', 'new.php')
        self.commit({'x.txt': 'ignore'})
        self.assertEqual(self.scan(), [[]])

    def test_git_environment_and_duplicates(self):
        from unittest.mock import patch
        import os
        self.commit({'a.php': 'mine'})
        other = self.root / 'other'
        subprocess.run(['git', 'init', '-q', other], check=True)
        with patch.dict(os.environ, GIT_DIR=str(other / '.git'), GIT_WORK_TREE=str(other)):
            groups = self.scan(self.repo)
        self.assertEqual([g[0]['lines'] for g in groups], [['mine'], ['mine']])

    def test_partial_failure(self):
        self.commit({'folder/a.php': 'root'})
        shallow = self.root / 'shallow'
        subprocess.run(['git', 'clone', '-q', '--depth=1', self.repo.as_uri(), shallow], check=True)
        result = subprocess.run([sys.executable, SCRIPT, '--author', 'dev@example.com',
                                 shallow, self.repo / 'folder', self.repo], capture_output=True)
        self.assertEqual(result.returncode, 1)
        rows = [json.loads(line) for line in result.stdout.splitlines()]
        self.assertIn('full clone', rows[0]['error'])
        self.assertIn('Git root', rows[1]['error'])
        missing = subprocess.run([sys.executable, SCRIPT, '--author', 'dev@example.com', self.root],
                                 capture_output=True)
        self.assertIn('not a git repository', json.loads(missing.stdout)['error'])
        self.assertEqual(rows[2]['samples'][0]['lines'], ['root'])

    def test_blade_context_and_header(self):
        generated = '// @generated\n' + 'x\n' * 40
        self.commit({'views/a.blade.php': 'first\n', 'generated.php': generated})
        self.commit({'views/a.blade.php': 'second\n', 'generated.php': generated + 'edit'})
        sample = self.scan('--commits', '1')[0]
        self.assertEqual(len(sample), 1)
        self.assertIn('-first', sample[0]['diff'])
        self.assertEqual(self.scan('--path', 'views')[0][0]['lines'], ['first'])

    def test_spread_and_unknown_language(self):
        for name in ['first', 'middle', 'last']:
            self.commit({name + '.py': name})
        self.assertEqual([s['path'] for s in self.scan('--files', '2')[0]], ['last.py', 'first.py'])
        result = subprocess.run([sys.executable, SCRIPT, '--author', 'dev@example.com',
                                 '--language', 'typo', self.repo], capture_output=True)
        self.assertEqual(result.returncode, 2)

    def test_scaffold_does_not_fill_samples(self):
        self.commit({f'app/Scaffold{i}.php': f'scaffold {i}' for i in range(10)}, year=2019)
        for i in range(10):
            self.commit({f'app/Mine{i}.php': f'mine {i}'})
        paths = [s['path'] for s in self.scan()[0]]
        self.assertEqual(len(paths), 8)
        self.assertTrue(all('Mine' in path for path in paths), paths)
        self.repo = self.root / 'only'
        self.init()
        self.commit({f'app/Import{i}.php': f'import {i}' for i in range(10)})
        self.assertEqual(len(self.scan()[0]), 8)

    def test_creation_wins_before_commit_rotation(self):
        self.commit({'a.py': 'first', 'b.py': 'design\n' * 30})
        self.commit({'b.py': 'design\n' * 30 + 'tiny edit'})
        self.commit({'c.py': 'another file'})
        rows = self.scan()[0]
        self.assertEqual({row['path'] for row in rows[:2]}, {'a.py', 'c.py'})
        self.assertEqual(rows[2]['change'], 'A')
        self.assertEqual(rows[2]['lines'], ['design'] * 30)

    def test_new_file_precedes_edit_in_same_commit(self):
        self.commit({'a.py': 'old'})
        self.commit({'a.py': 'changed', 'z.py': 'new'})
        rows = self.scan('--commits', '1', '--files', '1')[0]
        self.assertEqual(rows[0]['path'], 'z.py')

    def test_snapshot_uses_selected_committed_examples_regardless_of_author(self):
        self.commit({'src/a.ts': 'obsolete', 'tests/a.ts': 'outside scope'})
        self.commit({'src/a.ts': 'chosen', 'src/b.php': 'other language',
                     'src/c.ts': '// @generated', 'src/d.tsx': 'binary\0data'}, 'peer@example.org')
        (self.repo / 'src/link.ts').symlink_to('a.ts')
        self.git('add', 'src/link.ts')
        self.git('commit', '-qm', 'link', '--no-gpg-sign')
        (self.repo / 'src/a.ts').write_text('uncommitted')
        output = subprocess.check_output([sys.executable, SCRIPT, '--snapshot', '--path', 'src',
                                          '--language', 'TypeScript', self.repo])
        rows = json.loads(output)['samples']
        self.assertEqual([(r['path'], r['lines'], r['change']) for r in rows],
                         [('src/a.ts', ['chosen'], 'snapshot')])

    def test_snapshot_never_silently_drops_history_filters(self):
        for args in [[], ['--snapshot', '--author', 'dev@example.com'],
                     ['--snapshot', '--before', '2020-01-01'], ['--snapshot', '--commits', '1']]:
            result = subprocess.run([sys.executable, SCRIPT, self.repo, *args], capture_output=True)
            self.assertEqual(result.returncode, 2)

    def test_snapshot_spreads_across_folders_and_skips_config(self):
        body = lambda n: 'export function f() {\n  return 1;\n}\n' * n
        self.commit({'eslint.config.mjs': body(50), 'next.config.ts': body(50), '.eslintrc.js': body(50),
                     'app/layout.tsx': body(2), 'app/page.tsx': body(3), 'app/dashboard/page.tsx': body(40),
                     'components/Table.tsx': body(30), 'components/Form.tsx': body(10),
                     'lib/money.ts': body(20), 'hooks/useInvoices.ts': body(15),
                     'public/app.js': 'x' * 2000 + '\n'}, 'peer@example.org')
        paths = [s['path'] for s in self.scan_snapshot('--files', '4')]
        self.assertEqual(paths, ['app/dashboard/page.tsx', 'components/Table.tsx',
                                 'lib/money.ts', 'hooks/useInvoices.ts'])
        everything = [s['path'] for s in self.scan_snapshot('--files', '20')]
        self.assertNotIn('eslint.config.mjs', everything)
        self.assertNotIn('public/app.js', everything)
        self.assertEqual(everything.index('components/Form.tsx'), 5)
        explicit = self.scan_snapshot('--path', 'next.config.ts')
        self.assertEqual([s['path'] for s in explicit], ['next.config.ts'])

    def test_snapshot_starts_after_imports_and_license(self):
        self.commit({'a.ts': '/*\n * Copyright 2024 Someone\n * MIT License\n */\n"use client";\n'
                             'import {\n  a,\n  b,\n} from "x";\nimport c from "c";\n\n'
                             '/** Retries once. */\nexport function retry() {}\n',
                     'b.py': '#!/usr/bin/env python\nfrom x import (\n    a,\n)\nimport os\n\ndef run():\n    pass\n',
                     'c.php': '<?php\n\nnamespace App\\Actions;\n\nuse App\\Models\\User;\n\nfinal class Pay\n{\n}\n',
                     'index.ts': 'export * from "./a";\nexport { b } from "./b";\n'})
        rows = {s['path']: s for s in self.scan_snapshot('--files', '10')}
        self.assertEqual(rows['a.ts']['lines'][0], '/** Retries once. */')
        self.assertEqual(rows['a.ts']['start'], 12)
        self.assertEqual(rows['b.py']['lines'][0], 'def run():')
        self.assertEqual(rows['c.php']['lines'][0], 'final class Pay')
        self.assertEqual(rows['index.ts']['start'], 1)

    def scan_snapshot(self, *args):
        output = subprocess.check_output([sys.executable, SCRIPT, '--snapshot', self.repo, *args])
        return json.loads(output)['samples']

    def test_generated_marker_must_be_a_header_comment(self):
        self.commit({'filter.py': 'MARKERS = ("auto-generated", "@generated")\n\ndef keep():\n    pass\n',
                     'api.pb.go.txt': 'ignored', 'api.go': '// Code generated by protoc. DO NOT EDIT.\npackage api\n',
                     'late.py': 'def a():\n    pass\n' * 20 + '# auto-generated\n'})
        paths = sorted(s['path'] for s in self.scan_snapshot('--files', '10'))
        self.assertEqual(paths, ['filter.py', 'late.py'])

    def test_snapshot_skips_hidden_directories_and_keeps_namespace_body(self):
        self.commit({'.local/settings.py': 'private = True',
                     'Demo.cs': 'using System;\nnamespace Demo {\npublic class Item {}\n}\n'})
        rows = self.scan_snapshot()
        self.assertEqual([row['path'] for row in rows], ['Demo.cs'])
        self.assertIn('public class Item {}', rows[0]['lines'])
        self.assertEqual(self.scan_snapshot('--path', '.local/settings.py')[0]['path'],
                         '.local/settings.py')
