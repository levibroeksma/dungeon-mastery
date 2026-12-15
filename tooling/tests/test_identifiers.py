"""Real Git-history regressions; no network or installed dependencies."""
from pathlib import Path
import subprocess
import tempfile
import unittest

MODULE = Path(__file__).resolve().parents[1] / 'identifiers.py'


class Identifiers(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.git('init', '-q', '-b', 'main')
        self.git('config', 'user.name', 'Fixture')
        self.git('config', 'user.email', 'fixture@example.invalid')
        self.write('0001-one.md', '# ADR 0001 — One\n')
        self.write('0004-four.md', '# ADR 0004 — Four\n')
        self.commit('legacy')
        self.baseline = self.git('rev-parse', 'HEAD')

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, text=True,
                                       stderr=subprocess.PIPE).strip()

    def write(self, name, data=None):
        p = self.root / 'docs/adr' / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(data or '# ADR pending — Decision\n\nID: pending\nStatus: Proposed.\n')

    def commit(self, message):
        self.git('add', '.')
        self.git('commit', '-qm', message)
        return self.git('rev-parse', 'HEAD')

    def run_cli(self, mode='publish', ref='HEAD', base=None, success=True):
        args = ['python3', str(MODULE), '--repository', str(self.root),
                '--baseline', self.baseline, '--ref', ref, '--mode', mode]
        if base:
            args += ['--base', base]
        result = subprocess.run(args, text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        if not success:
            self.assertIn("BLOCKED:", result.stderr)
        return result.stdout + result.stderr

    def test_legacy_gap_and_pending_assignment_only_after_merge(self):
        self.git('checkout', '-qb', 'proposal')
        self.write('new-decision.md')
        self.commit('proposal')
        check = self.run_cli('check', base=self.baseline)
        self.assertIn('| pending | `docs/adr/new-decision.md` |', check)
        self.assertNotIn('| 0005 |', check)
        self.git('checkout', '-q', 'main')
        self.git('merge', '--no-ff', '-qm', 'owner merge', 'proposal')
        self.assertIn('| 0005 | `docs/adr/new-decision.md` |', self.run_cli())

    def test_parallel_branches_merge_in_either_order_without_shared_file_edits(self):
        for branch, name in [('alpha', 'alpha.md'), ('beta', 'beta.md')]:
            self.git('checkout', '-qB', branch, self.baseline)
            self.write(name)
            self.commit(branch)
        outputs = []
        for order in [('alpha', 'beta'), ('beta', 'alpha')]:
            self.git('checkout', '-qB', 'main', self.baseline)
            for branch in order:
                self.git('merge', '--no-ff', '-qm', 'owner merge', branch)
            out = self.run_cli()
            self.assertIn('| 0005 | `docs/adr/' + order[0] + '.md` |', out)
            self.assertIn('| 0006 | `docs/adr/' + order[1] + '.md` |', out)
            self.assertEqual(out, self.run_cli())
            outputs.append(out)
        self.assertNotEqual(outputs[0], outputs[1])

    def test_same_merge_uses_path_order_and_later_edit_preserves_id(self):
        self.write('zeta.md'); self.write('alpha.md')
        first = self.commit('two decisions')
        self.assertIn('| 0005 | `docs/adr/alpha.md` |', self.run_cli())
        self.write('alpha.md', '# ADR pending — Edited title\n\nID: pending\n')
        self.commit('edit')
        self.assertIn('| 0005 | `docs/adr/alpha.md` |', self.run_cli())
        self.assertEqual(self.run_cli(ref=first), self.run_cli(ref=first))

    def test_manual_new_numbers_are_rejected_in_both_modes(self):
        self.write('0005-manual.md', '# ADR 0005 — Manual\n')
        self.commit('manual')
        self.run_cli(success=False)
        self.run_cli('check', base=self.baseline, success=False)

    def test_renaming_or_deleting_assigned_records_is_rejected(self):
        self.write('decision.md'); assigned = self.commit('decision')
        self.git('mv', 'docs/adr/decision.md', 'docs/adr/renamed.md')
        self.commit('rename')
        self.run_cli(success=False)
        self.run_cli('check', base=assigned, success=False)
        self.git('reset', '--hard', assigned)
        self.git('rm', 'docs/adr/decision.md'); self.commit('delete')
        self.run_cli(success=False)

    def test_missing_pending_marker_and_unsafe_filename_are_rejected(self):
        for name, content in [('missing.md', '# ADR pending — Missing marker\n'),
                              ('0005.md', '# ADR pending — Bad path\n\nID: pending\n'),
                              ('weird name.md', '# ADR pending — Bad path\n\nID: pending\n')]:
            self.git('reset', '--hard', self.baseline)
            self.write(name, content); self.commit('malformed')
            self.run_cli(success=False)

    def test_legacy_id_header_changes_and_duplicate_legacy_ids_are_rejected(self):
        self.write('0001-one.md', '# ADR 0009 — Wrong\n'); self.commit('wrong')
        self.run_cli(success=False)
        self.git('reset', '--hard', self.baseline)
        self.write('0001-duplicate.md', '# ADR 0001 — Duplicate\n')
        duplicate_baseline = self.commit('duplicate')
        self.baseline = duplicate_baseline
        self.run_cli(success=False)

    def test_unrelated_or_shallow_history_is_rejected(self):
        self.write('new.md'); current = self.commit('new')
        self.run_cli('check', ref=self.baseline, base=current, success=False)
        self.run_cli('check', success=False)
        (self.root / '.git/shallow').write_text(current + '\n')
        self.run_cli(success=False)

    def test_old_revision_report_is_independent_of_later_merges(self):
        self.write('first.md'); first = self.commit('first')
        report = self.run_cli(ref=first)
        self.write('second.md'); self.commit('second')
        self.assertEqual(report, self.run_cli(ref=first))
        self.assertIn('| 0006 | `docs/adr/second.md` |', self.run_cli())


if __name__ == '__main__':
    unittest.main()
