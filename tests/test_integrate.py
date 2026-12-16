import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.integrate import BLOCK, START, manage, targets


class Integration(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        env = patch.dict(os.environ, HOME=temp.name, CODEX_HOME='', CLAUDE_CONFIG_DIR='')
        env.start()
        self.addCleanup(env.stop)
        self.profile = Path(temp.name) / '.code-like-me/profile.md'
        self.profile.parent.mkdir()
        self.profile.write_text('private preference')
        self.file = targets()['codex'][0]
        self.file.parent.mkdir()

    def test_round_trip(self):
        original = b'# Personal\r\nKeep this'
        self.file.write_bytes(original)
        agents = list(targets())
        manage('enable', agents)
        manage('enable', agents)
        for paths in targets().values():
            data = paths[0].read_bytes()
            self.assertEqual(data.count(START), 1)
            self.assertNotIn(b'private preference', data)
        manage('disable', ['codex'])
        self.assertEqual(self.file.read_bytes(), original)
        self.assertIn(BLOCK, targets()['claude'][0].read_bytes())
        manage('disable', agents)
        self.assertTrue(self.profile.exists())

    def test_override(self):
        manage('enable', ['codex'])
        override = self.file.with_name('AGENTS.override.md')
        override.write_bytes(b'custom')
        manage('enable', ['codex'])
        self.assertEqual(override.read_bytes(), b'custom' + BLOCK)
        self.assertEqual(self.file.read_bytes(), b'')

    def test_preflight(self):
        self.file.write_bytes(START)
        with self.assertRaises(ValueError):
            manage('enable', ['claude', 'codex'])
        self.assertFalse(targets()['claude'][0].exists())

    def test_missing_profile(self):
        self.profile.unlink()
        with self.assertRaises(ValueError):
            manage('enable', ['codex'])
        self.assertFalse(self.file.exists())

    def test_upgrade_crlf_and_status(self):
        import io
        original = b'personal\r\n'
        self.file.write_bytes(original + b'\r\n\r\n<!-- code-like-me:start -->\r\nold\r\n<!-- code-like-me:end -->\r\n')
        with patch('sys.stdout', new_callable=io.StringIO) as output:
            manage('status', ['codex'])
            self.assertIn('upgrade needed', output.getvalue())
            manage('enable', ['codex'])
            manage('status', ['codex'])
            self.assertIn('codex enabled', output.getvalue())
        self.assertEqual(self.file.read_bytes(), original + BLOCK.replace(b'\n', b'\r\n'))
        manage('disable', ['codex'])
        self.assertEqual(self.file.read_bytes(), original)

    def test_links(self):
        for text in ['[link](~/.ssh/key)', 'https://example.com', '```bash\nexample\n```',
                     '~/.code-like-me/languages/x.md/../../bad']:
            self.profile.write_text(text)
            with self.assertRaises(ValueError):
                manage('enable', ['codex'])
        self.profile.write_text('PHP\n~/.code-like-me/languages/php.md')
        scope = self.profile.parent / 'languages/php.md'
        scope.parent.mkdir()
        scope.symlink_to(self.profile)
        with self.assertRaises(ValueError):
            manage('enable', ['codex'])
        scope.unlink()
        scope.write_text('Prefer guard clauses')
        manage('enable', ['codex'])

    def test_symlink_opt_in(self):
        target = self.file.with_name('real.md')
        target.write_bytes(b'custom')
        self.file.symlink_to(target)
        with self.assertRaises(ValueError):
            manage('enable', ['codex'])
        manage('enable', ['codex'], follow=True)
        self.assertTrue(self.file.is_symlink())
        self.assertEqual(target.read_bytes(), b'custom' + BLOCK)

    def test_gemini_custom(self):
        settings = targets()['gemini'][0].with_name('settings.json')
        settings.parent.mkdir()
        settings.write_text('{"context":{"fileName":"OTHER.md"}}')
        with self.assertRaises(ValueError):
            manage('status', ['gemini'])
