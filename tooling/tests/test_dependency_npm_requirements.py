"""Independent stable npm interval expectations, not registry/install evidence."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_npm_requirements import RequirementRejected, matches_stable_requirement


class RequirementTests(unittest.TestCase):
    def test_exact_versions_never_select_a_replacement(self):
        self.assertTrue(matches_stable_requirement('1.2.3', '1.2.3'))
        for selected in ('1.2.2', '1.2.4', '1.3.0', '2.0.0'):
            with self.subTest(selected=selected):
                self.assertFalse(matches_stable_requirement('1.2.3', selected))

    def test_inclusive_minimum_and_exclusive_next_major(self):
        for selected, expected in [('0.9.9', False), ('1.2.2', False), ('1.2.3', True),
                                   ('1.2.4', True), ('1.99.99', True), ('2.0.0', False)]:
            with self.subTest(selected=selected):
                self.assertIs(matches_stable_requirement('^1.2.3', selected), expected)

    def test_zero_major_stops_at_next_minor(self):
        for selected, expected in [('0.29.99', False), ('0.30.20', False), ('0.30.21', True),
                                   ('0.30.999', True), ('0.31.0', False), ('1.0.0', False)]:
            with self.subTest(selected=selected):
                self.assertIs(matches_stable_requirement('^0.30.21', selected), expected)

    def test_zero_major_and_minor_lock_stable_patch(self):
        for selected, expected in [('0.0.2', False), ('0.0.3', True), ('0.0.4', False), ('0.1.0', False)]:
            with self.subTest(selected=selected):
                self.assertIs(matches_stable_requirement('^0.0.3', selected), expected)
        self.assertTrue(matches_stable_requirement('^0.0.0', '0.0.0'))
        self.assertFalse(matches_stable_requirement('^0.0.0', '0.0.1'))

    def test_concrete_observed_vue_requirements(self):
        cases = [('^7.29.12', '7.29.12', True), ('^7.29.12', '8.0.0', False),
                 ('^2.0.2', '2.1.0', True), ('^8.5.32', '8.5.31', False),
                 ('^1.3.0', '1.3.0', True), ('^0.30.21', '0.31.0', False)]
        for requirement, selected, expected in cases:
            with self.subTest(requirement=requirement, selected=selected):
                self.assertIs(matches_stable_requirement(requirement, selected), expected)

    def test_unsupported_requirement_or_candidate_rejects(self):
        invalid = [None, 1, {}, '', 'latest', '*', '^1', '^1.2', '~1.2.3', '>=1.2.3',
                   '1.2.3 || 2.0.0', ' 1.2.3', '1.2.3\n', '01.2.3', '1.02.3', '1.2.03',
                   '^1.2.3-beta.1', '1.2.3-beta.1', '1.2.3+build', 'v1.2.3',
                   'file:../package', 'npm:example@1.2.3', 'workspace:*', 'https://example.invalid/package',
                   '1.' + '9' * 260 + '.0']
        for value in invalid:
            with self.subTest(position='requirement', value=value), self.assertRaises(RequirementRejected):
                matches_stable_requirement(value, '1.2.3')
            with self.subTest(position='candidate', value=value), self.assertRaises(RequirementRejected):
                matches_stable_requirement('^1.2.3', value)

    def test_safe_integer_and_caret_upper_bound_limits(self):
        maximum = 9007199254740991
        self.assertTrue(matches_stable_requirement(f'{maximum}.0.0', f'{maximum}.0.0'))
        for version in (f'{maximum + 1}.0.0', f'0.{maximum + 1}.0', f'0.0.{maximum + 1}'):
            with self.subTest(version=version), self.assertRaises(RequirementRejected):
                matches_stable_requirement(version, '1.2.3')
        for requirement in (f'^{maximum}.0.0', f'^0.{maximum}.0', f'^0.0.{maximum}'):
            with self.subTest(requirement=requirement), self.assertRaises(RequirementRejected):
                matches_stable_requirement(requirement, '1.2.3')
        self.assertTrue(matches_stable_requirement(f'^1.{maximum}.{maximum}', f'1.{maximum}.{maximum}'))


if __name__ == '__main__': unittest.main()
