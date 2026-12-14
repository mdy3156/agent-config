import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from src import manage


class InstallTests(unittest.TestCase):
    @unittest.skipIf(os.name == "nt", "POSIX shell launcher")
    def test_setup_uses_uv_without_python_on_path(self):
        with tempfile.TemporaryDirectory() as temporary:
            uv = Path(temporary) / "uv"
            uv.write_text(
                '#!/bin/sh\n'
                '[ "$1 $2" = "run --no-project" ] || exit 1\n'
                'shift 2\n'
                'exec "$TEST_INTERPRETER" "$@"\n'
            )
            uv.chmod(0o755)
            env = {"PATH": temporary, "TEST_INTERPRETER": sys.executable}
            home = Path(temporary) / "test home"
            result = subprocess.run(
                [manage.ROOT / "setup.sh", "agy", "--home", home, "--dry-run"],
                cwd=temporary, env=env, capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(str(home / "skills"), result.stdout)
            self.assertFalse(home.exists())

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
