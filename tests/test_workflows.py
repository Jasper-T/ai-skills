import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASH = os.environ.get('SKILLS_TEST_BASH', '/bin/bash')
spec = importlib.util.spec_from_file_location('validate_skills', ROOT / 'scripts/validate_skills.py')
validator = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validator)


class Workflows(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='skills-tests-')
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.repo = self.base / 'source repo'
        shutil.copytree(ROOT, self.repo, ignore=shutil.ignore_patterns('.git', '__pycache__'))
        self.env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        self.env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull,
                        GIT_AUTHOR_NAME='Fixture', GIT_AUTHOR_EMAIL='fixture@example.invalid',
                        GIT_COMMITTER_NAME='Fixture', GIT_COMMITTER_EMAIL='fixture@example.invalid',
                        HOME=str(self.base / 'home'),
                        CODEX_HOME=str(self.base / 'client'), GIT_TERMINAL_PROMPT='0')
        # Ensure the install subprocess launched by update uses the selected Bash.
        self.bin = self.base / 'bin'
        self.bin.mkdir()
        (self.bin / 'bash').symlink_to(shutil.which(BASH) or BASH)
        self.env['PATH'] = str(self.bin) + os.pathsep + self.env['PATH']
        self.skill_count = len(list((self.repo / 'skills').glob('*/SKILL.md')))

    def run_cmd(self, *args, cwd=None, ok=True):
        result = subprocess.run(args, cwd=cwd or self.repo, env=self.env,
                                text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        self.assertEqual(result.returncode == 0, ok, result.stdout)
        return result.stdout

    def install(self, target, *args, ok=True):
        return self.run_cmd(BASH, 'scripts/install.sh', '--target', str(target), *args, ok=ok)

    def git(self, *args, cwd=None):
        return self.run_cmd('git', *args, cwd=cwd)

    def test_default_install_discovery_and_explicit_target(self):
        self.run_cmd(BASH, 'scripts/install.sh')
        target = self.base / 'home/.agents/skills'
        for skill in (self.repo / 'skills').iterdir():
            if (skill / 'SKILL.md').is_file():
                self.assertEqual((target / skill.name).resolve(), skill.resolve())
        self.assertFalse((self.base / 'client').exists())
        self.install(self.base / 'custom skills')
        self.assertTrue((self.base / 'custom skills/document-writing/SKILL.md').is_file())

    def test_install_preflight_and_paths(self):
        target = self.base / 'client skills'
        (target / 'skill-repo-sync').mkdir(parents=True)
        self.install(target, ok=False)
        self.assertEqual([p.name for p in target.iterdir()], ['skill-repo-sync'])
        alias = self.base / 'alias'
        alias.symlink_to(self.repo / 'skills')
        for path in [self.repo, self.repo / 'skills', self.repo / 'skills/nested', alias]:
            self.install(path, '--force', ok=False)
        self.assertTrue((self.repo / 'skills/change-planning/SKILL.md').is_file())

    def test_backup_idempotence_and_failure(self):
        target = self.base / 'client skills'
        self.install(target)
        self.assertIn(f'0 installed, {self.skill_count} already current', self.install(target))
        for _ in range(2):
            self.install(target, '--copy', '--force')
        backup = self.base / '.client skills.backups'
        self.assertEqual(len(list(backup.glob('*/original'))), 2 * self.skill_count)
        self.assertEqual(len(list(target.iterdir())), self.skill_count)
        fake = self.bin / 'cp'
        fake.write_text('#!/bin/sh\nexit 73\n')
        fake.chmod(0o755)
        output = self.install(target, '--copy', '--force', ok=False)
        self.assertIn('Original content preserved at:', output)
        self.assertIn('0 installed', output)
        self.assertEqual(len(list(backup.glob('*/original'))), 2 * self.skill_count + 1)

    def test_help_and_arguments_do_not_call_git(self):
        marker = self.base / 'called'
        fake = self.bin / 'git'
        fake.write_text('#!/bin/sh\ntouch "' + str(marker) + '"\nexit 99\n')
        fake.chmod(0o755)
        self.run_cmd(BASH, 'scripts/update.sh', '--help')
        for args in [('--unknown',), ('--target',), ('--target', ''), ('--target', '--force'),
                     ('--no-install', '--copy'), ('--target', 'path', '--no-install')]:
            self.run_cmd(BASH, 'scripts/update.sh', *args, ok=False)
        self.assertFalse(marker.exists())

    def test_update_git_states_and_empty_arguments(self):
        self.git('init', '-b', 'main')
        self.git('add', '.')
        self.git('commit', '-m', 'fixture')
        remote = self.base / 'remote.git'
        self.git('init', '--bare', str(remote))
        self.git('remote', 'add', 'origin', str(remote))
        self.git('push', '-u', 'origin', 'main')
        self.run_cmd(BASH, 'scripts/update.sh')
        self.assertTrue((self.base / 'home/.agents/skills/change-planning/SKILL.md').is_file())
        dirty = self.repo / 'dirty'
        dirty.write_text('local')
        self.assertIn('uncommitted', self.run_cmd(BASH, 'scripts/update.sh', ok=False))
        dirty.unlink()
        self.git('checkout', '--detach')
        self.assertIn('detached HEAD', self.run_cmd(BASH, 'scripts/update.sh', ok=False))
        self.git('checkout', '-b', 'no-upstream')
        self.assertIn('no upstream', self.run_cmd(BASH, 'scripts/update.sh', ok=False))
        self.git('checkout', 'main')
        worktree = self.base / 'worktree'
        self.git('worktree', 'add', '-b', 'linked', str(worktree))
        self.git('branch', '--set-upstream-to=origin/main', cwd=worktree)
        self.assertTrue((worktree / '.git').is_file())
        self.run_cmd(BASH, 'scripts/update.sh', '--target', str(self.base / 'other skills'), cwd=worktree)
        peer = self.base / 'peer'
        self.git('clone', '-b', 'main', str(remote), str(peer))
        (peer / 'remote-change').write_text('remote')
        self.git('add', '.', cwd=peer)
        self.git('commit', '-m', 'remote fixture', cwd=peer)
        self.git('push', cwd=peer)
        self.run_cmd(BASH, 'scripts/update.sh')
        self.assertTrue((self.repo / 'remote-change').exists())
        for directory, filename in [(self.repo, 'local-only'), (peer, 'remote-only')]:
            (directory / filename).write_text(filename)
            self.git('add', '.', cwd=directory)
            self.git('commit', '-m', filename, cwd=directory)
        self.git('push', cwd=peer)
        head = self.git('rev-parse', 'HEAD')
        self.run_cmd(BASH, 'scripts/update.sh', '--target', str(self.base / 'absent'), ok=False)
        self.assertEqual(self.git('rev-parse', 'HEAD'), head)
        self.assertFalse((self.base / 'absent').exists())
        self.assertEqual(self.git('status', '--porcelain'), '')

    def test_update_source_only_validation_and_ahead(self):
        self.git('init', '-b', 'main')
        self.git('add', '.')
        self.git('commit', '-m', 'fixture')
        remote = self.base / 'remote.git'
        self.git('init', '--bare', str(remote))
        self.git('remote', 'add', 'origin', str(remote))
        self.git('push', '-u', 'origin', 'main')
        peer = self.base / 'peer'
        self.git('clone', '-b', 'main', str(remote), str(peer))
        (peer / 'remote-change').write_text('remote')
        self.git('add', '.', cwd=peer)
        self.git('commit', '-m', 'remote change', cwd=peer)
        self.git('push', cwd=peer)
        output = self.run_cmd(BASH, 'scripts/update.sh', '--no-install', '--validate')
        self.assertIn('Source synchronized:', output)
        self.assertIn('Skill metadata and resource links valid.', output)
        self.assertTrue((self.repo / 'remote-change').exists())
        self.assertFalse((self.base / 'home/.agents/skills').exists())
        self.assertFalse((self.base / 'client').exists())
        # A failed validation after a successful pull must skip installation.
        with (peer / 'skills/change-planning/SKILL.md').open('a') as out:
            out.write('\n[missing](absent.md)\n')
        self.git('add', '.', cwd=peer)
        self.git('commit', '-m', 'invalid skill', cwd=peer)
        self.git('push', cwd=peer)
        peer_head = self.git('rev-parse', 'HEAD', cwd=peer)
        output = self.run_cmd(BASH, 'scripts/update.sh', '--validate', ok=False)
        self.assertIn('source synchronized, but Skill validation failed', output)
        self.assertEqual(self.git('rev-parse', 'HEAD'), peer_head)
        self.assertFalse((self.base / 'home/.agents/skills').exists())
        self.assertFalse((self.base / 'client').exists())
        # Being ahead is not successful synchronization and must not publish.
        (self.repo / 'local-change').write_text('local')
        self.git('add', '.')
        self.git('commit', '-m', 'local change')
        local_head = self.git('rev-parse', 'HEAD')
        output = self.run_cmd(BASH, 'scripts/update.sh', ok=False)
        self.assertIn('1 local-only, 0 upstream-only', output)
        self.assertEqual(self.git('rev-parse', 'HEAD'), local_head)
        self.assertEqual(self.git('rev-parse', 'main', cwd=remote), peer_head)
        self.assertFalse((self.base / 'home/.agents/skills').exists())
        self.assertFalse((self.base / 'client').exists())

    def test_metadata_detects_broken_references(self):
        self.assertEqual(validator.validate(self.repo), [])
        skill = self.repo / 'skills/change-planning'
        path = skill / 'agents/openai.yaml'
        path.write_text(path.read_text().replace('$change-planning', '$missing-skill'))
        self.assertTrue(validator.validate(self.repo))
        shutil.copy(ROOT / 'skills/change-planning/agents/openai.yaml', path)
        with (skill / 'SKILL.md').open('a') as out:
            out.write('\n[missing](references/absent.md)\n')
        self.assertTrue(validator.validate(self.repo))


if __name__ == '__main__':
    unittest.main()
