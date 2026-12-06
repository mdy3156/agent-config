from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import manage


class InstallTests(unittest.TestCase):
    def test_windows_copies_custom_skills_without_symlink_privileges(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / 'Windows Codex home'
            empty = {'marketplaces': {}, 'plugins': {}, 'app_plugins': {}}
            with patch.object(sys, 'platform', 'win32'), \
                    patch.object(manage, 'fetch_skills', return_value={}), \
                    patch.object(manage.plugin_setup, 'resolve', return_value=(empty, {})), \
                    patch.object(manage.plugin_setup, 'install'):
                manage.install(root)
            for source in (manage.ROOT / 'skills/custom').glob('*/SKILL.md'):
                target = root / 'skills' / source.parent.name
                self.assertFalse(target.is_symlink())
                self.assertEqual((target / 'SKILL.md').read_bytes(), source.read_bytes())


if __name__ == "__main__":
    unittest.main()
