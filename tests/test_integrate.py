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
            self.assertEqual(data.count(BLOCK), 1)
            self.assertNotIn(b'private preference', data)
        manage('disable', ['codex'])
        self.assertEqual(self.file.read_bytes(), original)
        self.assertIn(BLOCK, targets()['claude'][0].read_bytes())
        manage('uninstall', agents)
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
