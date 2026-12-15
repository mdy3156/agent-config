import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ManageTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base = Path(self.temp.name)
        self.repo = base / 'repo'
        self.config = self.repo / 'config'
        self.config.mkdir(parents=True)
        shutil.copytree(ROOT / 'src', self.repo / 'src', ignore=shutil.ignore_patterns('__pycache__'))
        (self.config / 'plugins.json').write_text(json.dumps({'codex_version': 'test', 'marketplaces': {}, 'plugins': {}}))
        (self.config / 'config.toml').write_text('model = "shared"\n')
        (self.repo / 'AGENTS.md').write_text('Shared writing preferences.\n')
        custom = self.repo / 'skills/custom/mine'
        custom.mkdir(parents=True)
        (custom / 'SKILL.md').write_text('custom\n')
        self.home = base / 'codex home 日本語'
        self.remote = base / 'remote'
        self.remote.mkdir()
        (self.remote / 'demo').mkdir()
        (self.remote / 'demo/SKILL.md').write_text('original v2\n')
        self.requirements = self.repo / 'skills/requirements.json'
        self.requirements.write_text(json.dumps({'demo': str(self.remote)}))
        self.bin = base / 'bin'
        self.bin.mkdir()
        npx = self.bin / 'npx'
        npx.write_text(f'''#!{sys.executable}
import pathlib, shutil, sys
assert sys.argv[1:4] == ['--yes', 'skills@latest', 'add']
assert sys.argv[5:] == ['--skill', 'demo', '--agent', 'codex', '--copy', '--yes']
source = pathlib.Path(sys.argv[4]) / 'demo'
shutil.copytree(source, pathlib.Path.cwd() / '.agents/skills/demo', symlinks=True)
''')
        npx.chmod(0o755)
        (self.remote / 'demo/SKILL.md').write_text('original v2\n')

    def run_manage(self, command, *args):
        options = ['--home', str(self.home)] if command == 'setup' else []
        return subprocess.run([sys.executable, str(self.repo / 'src/manage.py'), command, *options, *args],
                              capture_output=True, text=True, env={**os.environ, 'PATH': str(self.bin) + os.pathsep + os.environ['PATH']})

    def test_latest_install_replaces_fork_without_retaining_backups(self):
        old = self.home / 'skills/demo'
        old.mkdir(parents=True)
        (old / 'SKILL.md').write_text('my old fork\n')
        (old / 'extra.txt').write_text('old customization')
        (self.home / 'config.toml').write_text('model = "previous"\n')
        (self.home / 'AGENTS.md').write_text('Previous preferences.\n')
        (self.home / 'auth.json').write_text('untouched')
        (self.home / 'skills/unrelated').mkdir()
        result = self.run_manage('setup')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((old / 'SKILL.md').read_text(), 'original v2\n')
        self.assertFalse((old / 'extra.txt').exists())
        self.assertFalse(old.is_symlink())
        self.assertTrue((self.home / 'skills/mine').is_symlink())
        self.assertEqual((self.home / 'AGENTS.md').read_text(), 'Shared writing preferences.\n')
        config = tomllib.loads((self.home / 'config.toml').read_text())
        self.assertEqual(config['model'], 'shared')
        self.assertNotIn('notify', config)
        self.assertEqual((self.home / 'auth.json').read_text(), 'untouched')
        self.assertTrue((self.home / 'skills/unrelated').exists())
        self.assertFalse((self.home / 'backups').exists())
        self.assertFalse(list(self.home.glob('.setup-*')))
        self.assertEqual(self.run_manage('setup').returncode, 0)
        self.assertFalse((self.home / 'backups').exists())
        self.assertFalse((self.repo / 'skills/upstream').exists())

    def test_skills_only_targets_preserve_agent_configuration(self):
        for agent in ("agy", "claudecode"):
            with self.subTest(agent=agent):
                self.home = Path(self.temp.name) / agent
                self.home.mkdir()
                settings = self.home / "settings.json"
                settings.write_text('{"existing": true}')
                result = self.run_manage("setup", agent)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue((self.home / "skills/demo/SKILL.md").is_file())
                self.assertEqual(settings.read_text(), '{"existing": true}')
                self.assertFalse((self.home / "config.toml").exists())
                self.assertFalse((self.home / "AGENTS.md").exists())
                self.assertFalse((self.home / "backups").exists())
                self.assertEqual(json.loads((self.home / "agent-config-managed.json").read_text()),
                                 {"skills": ["demo", "mine"]})

    def test_dry_run_is_offline_and_writes_nothing(self):
        shutil.rmtree(self.remote)
        result = self.run_manage('setup', '--dry-run')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(str(self.home / 'AGENTS.md'), result.stdout)
        self.assertFalse(self.home.exists())

    def test_update_fetches_and_applies_latest_without_changing_requirements(self):
        before = self.requirements.read_bytes()
        self.assertEqual(self.run_manage('setup').returncode, 0)
        (self.remote / 'demo/SKILL.md').write_text('new upstream content\n')
        (self.repo / 'AGENTS.md').write_text('Updated writing preferences.\n')
        result = self.run_manage('setup')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.home / 'skills/demo/SKILL.md').read_text(), 'new upstream content\n')
        self.assertEqual((self.home / 'AGENTS.md').read_text(), 'Updated writing preferences.\n')
        self.assertEqual(self.requirements.read_bytes(), before)

    def test_update_retires_only_previously_managed_skills(self):
        self.assertEqual(self.run_manage('setup').returncode, 0)
        manual = self.home / 'skills/manual'
        manual.mkdir()
        self.requirements.write_text('{}')
        dry = self.run_manage('setup', '--dry-run')
        self.assertIn('Would retire managed skills: demo', dry.stdout)
        self.assertTrue((self.home / 'skills/demo').exists())
        result = self.run_manage('setup')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.home / 'skills/demo').exists())
        self.assertTrue(manual.is_dir())
        self.assertFalse((self.home / 'backups').exists())
        self.assertFalse(list(self.home.glob('.setup-*')))

    def test_failed_fetch_leaves_existing_config_untouched(self):
        self.home.mkdir()
        config = self.home / 'config.toml'
        config.write_text('model = "previous"\n')
        shutil.rmtree(self.remote)
        result = self.run_manage('setup')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(config.read_text(), 'model = "previous"\n')
        self.assertFalse((self.home / 'backups').exists())

    def test_cli_install_update_and_check_keep_app_preferences_without_requiring_app(self):
        manifest = {
            'marketplaces': {'openai-bundled': {'type': 'runtime'},
                             'remote': {'type': 'remote'}},
            'plugins': {'tool@remote': {'enabled': True}},
            'app_plugins': {'browser@openai-bundled': {'enabled': True}},
        }
        (self.config / 'plugins.json').write_text(json.dumps(manifest))
        self.home.mkdir()
        (self.home / 'config.toml').write_text('model = "previous"\n')
        (self.home / 'AGENTS.md').write_text('Previous preferences.\n')
        state = self.home / 'installed.json'
        state.write_text(json.dumps([{'pluginId': 'tool@remote', 'enabled': True}]))
        codex = self.bin / 'codex'
        codex.write_text(f'''#!{sys.executable}
import json, os, pathlib, sys
assert sys.argv[1] == 'plugin' and sys.argv[-1] == '--json'
args = sys.argv[2:-1]
state = pathlib.Path(os.environ['CODEX_HOME']) / 'installed.json'
if args == ['marketplace', 'list']:
    result = {{'marketplaces': []}}
elif args == ['add', 'tool@remote']:
    state.write_text(json.dumps([{{'pluginId': 'tool@remote', 'enabled': True}}]))
    result = {{'pluginId': 'tool@remote'}}
elif args == ['remove', 'tool@remote']:
    state.write_text(json.dumps([p for p in json.loads(state.read_text()) if p['pluginId'] != 'tool@remote']))
    result = {{}}
elif args == ['list']:
    result = {{'installed': json.loads(state.read_text()), 'available': []}}
else:
    raise AssertionError(args)
print(json.dumps(result))
''')
        codex.chmod(0o755)
        result = self.run_manage('setup')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('browser@openai-bundled', result.stdout)
        config = tomllib.loads((self.home / 'config.toml').read_text())
        self.assertEqual(config['plugins'], {'tool@remote': {'enabled': True}})
        self.assertNotIn('marketplaces', config)
        self.assertEqual((self.home / 'skills/demo/SKILL.md').read_text(), 'original v2\n')
        result = self.run_manage('setup')
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.run_manage('check-plugins', '--codex-home', str(self.home))
        self.assertEqual(result.returncode, 0, result.stderr)
        state.write_text('[]')
        result = self.run_manage('check-plugins', '--codex-home', str(self.home))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('tool@remote: missing', result.stderr)
        self.assertEqual(json.loads((self.config / 'plugins.json').read_text()), manifest)
        manual = {'pluginId': 'manual@remote', 'enabled': True, 'source': {'source': 'remote'}}
        state.write_text(json.dumps([manual, {'pluginId': 'tool@remote', 'enabled': True}]))
        manifest['plugins'].clear()
        (self.config / 'plugins.json').write_text(json.dumps(manifest))
        result = self.run_manage('setup')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(state.read_text()), [manual])
        config = tomllib.loads((self.home / 'config.toml').read_text())
        self.assertNotIn('tool@remote', config.get('plugins', {}))
        result = self.run_manage('snapshot-plugins', '--codex-home', str(self.home))
        self.assertEqual(result.returncode, 0, result.stderr)
        snapshot = json.loads((self.config / 'plugins.json').read_text())
        self.assertEqual(snapshot['plugins'], {'manual@remote': {'enabled': True}})
        self.assertEqual(snapshot['app_plugins'], manifest['app_plugins'])
        self.assertFalse((self.repo / 'plugins.json').exists())

    def test_apply_failure_restores_config_instructions_and_notify(self):
        self.home.mkdir()
        (self.home / 'config.toml').write_text('model = "previous"\n')
        (self.home / 'notify.py').write_text('previous notifier\n')
        (self.home / 'AGENTS.md').write_text('Previous preferences.\n')
        (self.home / 'skills').write_text('blocks directory creation\n')
        result = self.run_manage('setup')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((self.home / 'config.toml').read_text(), 'model = "previous"\n')
        self.assertEqual((self.home / 'notify.py').read_text(), 'previous notifier\n')
        self.assertEqual((self.home / 'AGENTS.md').read_text(), 'Previous preferences.\n')
        self.assertEqual((self.home / 'skills').read_text(), 'blocks directory creation\n')
        self.assertFalse(list(self.home.glob('.setup-*')))
        self.assertFalse((self.home / 'backups').exists())

    def test_rejects_path_escape_and_duplicate_name_before_install(self):
        data = json.loads(self.requirements.read_text())
        data['../outside'] = data.pop('demo')
        self.requirements.write_text(json.dumps(data))
        result = self.run_manage('setup')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.home.exists())
        data['demo'] = data.pop('../outside')
        data['mine'] = data.pop('demo')
        self.requirements.write_text(json.dumps(data))
        result = self.run_manage('setup')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Duplicate', result.stderr)
        self.assertFalse(self.home.exists())

    def test_upstream_symlink_is_rejected(self):
        (self.remote / 'demo/escape').symlink_to('/tmp')
        data = json.loads(self.requirements.read_text())
        self.requirements.write_text(json.dumps(data))
        result = self.run_manage('setup')
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.home.exists())

    def test_install_rejects_repository_as_home(self):
        self.home = self.repo
        result = self.run_manage('setup')
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('repository', result.stderr)

    def test_ancestor_symlink_cannot_move_custom_source(self):
        self.home.mkdir()
        (self.home / 'skills').symlink_to(self.repo / 'skills/custom')
        result = self.run_manage('setup')
        self.assertNotEqual(result.returncode, 0)
        source = self.repo / 'skills/custom/mine'
        self.assertFalse(source.is_symlink())
        self.assertEqual((source / 'SKILL.md').read_text(), 'custom\n')
        self.assertFalse((self.home / 'config.toml').exists())

    def test_upstream_executable_bit_change_is_installed(self):
        script = self.remote / 'demo/run.sh'
        script.write_text('#!/bin/sh\nexit 0\n')
        script.chmod(0o644)
        data = json.loads(self.requirements.read_text())
        self.requirements.write_text(json.dumps(data))
        self.assertEqual(self.run_manage('setup').returncode, 0)
        script.chmod(0o755)
        self.requirements.write_text(json.dumps(data))
        result = self.run_manage('setup')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.home / 'skills/demo/run.sh').stat().st_mode & 0o111, 0o111)


if __name__ == '__main__':
    unittest.main()
