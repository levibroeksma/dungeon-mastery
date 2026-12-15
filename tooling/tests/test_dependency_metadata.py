"""Synthetic registry metadata shapes; no network or package execution."""
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_metadata import (Candidate, MetadataRejected, validate_npm_version,
                                 validate_cargo_version, validate_selected_versions)

UTC = timezone.utc
NOW = datetime(2026, 12, 3, 10, tzinfo=UTC)
PUBLICATION = '2026-12-01T10:00:00Z'


def npm(name='example-package', version='1.2.3', published=PUBLICATION):
    return {'name': name, 'dist-tags': {'latest': version},
            'versions': {version: {'name': name, 'version': version}},
            'time': {'created': '2020-01-01T00:00:00Z',
                     'modified': '2026-12-03T09:00:00Z', version: published}}


def cargo(name='example_crate', version='1.2.3', published=PUBLICATION):
    return {'version': {'crate': name, 'num': version, 'created_at': published,
                        'updated_at': '2026-12-03T09:00:00Z', 'yanked': False,
                        'checksum': '0' * 64}}


class MetadataChecks(unittest.TestCase):
    def check(self, ecosystem, document, **changes):
        args = dict(package='example-package' if ecosystem == 'npm' else 'example_crate',
                    version='1.2.3', registry_url='https://registry.npmjs.org' if ecosystem == 'npm'
                    else 'https://crates.io', checked_at=NOW)
        args.update(changes)
        fn = validate_npm_version if ecosystem == 'npm' else validate_cargo_version
        return fn(document, **args)

    def test_exact_boundary_uses_version_publication_not_modified_time(self):
        for ecosystem, fixture in [('npm', npm), ('cargo', cargo)]:
            item = self.check(ecosystem, fixture())
            self.assertEqual(item.published_at, NOW - timedelta(hours=48))
            self.assertEqual(item.checked_at, NOW)
            self.assertEqual(item.version, '1.2.3')
            self.assertFalse(hasattr(item, 'safe_to_install'))
            with self.assertRaises(MetadataRejected):
                self.check(ecosystem, fixture(), checked_at=NOW - timedelta(minutes=1))

    def test_offsets_normalize_and_fractional_boundary_is_not_rounded(self):
        for ecosystem, fixture in [('npm', npm), ('cargo', cargo)]:
            item = self.check(ecosystem, fixture(published='2026-12-01T12:00:00+02:00'),
                              checked_at=datetime(2026, 12, 3, 5, tzinfo=timezone(timedelta(hours=-5))))
            self.assertEqual(item.published_at, NOW - timedelta(hours=48))
            self.assertEqual(item.published_at.tzinfo, UTC)
            self.assertEqual(item.checked_at, NOW)
            with self.assertRaises(MetadataRejected):
                self.check(ecosystem, fixture(published='2026-12-01T10:00:00.000001Z'))

    def test_missing_naive_malformed_future_publication_fails(self):
        values = [None, False, 0, '', 'bad', '2026-12-01', '2026-12-01T10:00:00',
                  '2026-12-04T10:00:00Z', '2026-13-01T10:00:00Z',
                  '2026-12-01T10:00:00-00:00',
                  '0001-01-01T00:00:00+23:00', '9999-12-31T23:59:59-23:00']
        for ecosystem, fixture in [('npm', npm), ('cargo', cargo)]:
            for value in values:
                with self.subTest(ecosystem=ecosystem, value=value), self.assertRaises(MetadataRejected):
                    self.check(ecosystem, fixture(published=value))

    def test_invalid_rfc3339_offset_fields_are_rejected(self):
        for offset in ['+00:60', '-00:60', '+01:99', '-01:99', '+24:00', '-24:00']:
            for ecosystem, fixture in [('npm', npm), ('cargo', cargo)]:
                with self.subTest(offset=offset, ecosystem=ecosystem), self.assertRaises(MetadataRejected):
                    self.check(ecosystem, fixture(published='2026-12-01T00:00:00' + offset))

    def test_bad_or_naive_clock_fails(self):
        for value in [None, False, '2026-12-03T10:00:00Z', datetime(2026, 12, 3, 10),
                      datetime.min.replace(tzinfo=timezone(timedelta(hours=1))),
                      datetime.max.replace(tzinfo=timezone(timedelta(hours=-1)))]:
            for ecosystem, fixture in [('npm', npm), ('cargo', cargo)]:
                with self.subTest(value=value), self.assertRaises(MetadataRejected):
                    self.check(ecosystem, fixture(), checked_at=value)

    def test_declared_noncanonical_origins_fail(self):
        for ecosystem, fixture, host in [('npm', npm, 'registry.npmjs.org'), ('cargo', cargo, 'crates.io')]:
            for value in [None, False, 'http://' + host, 'https://' + host + '.evil.invalid',
                          'https://user:secret@' + host, 'https://' + host + ':444',
                          'https://' + host + '/mirror', 'https://' + host + '?x=1', 'https://' + host + '#x']:
                with self.subTest(value=value), self.assertRaises(MetadataRejected):
                    self.check(ecosystem, fixture(), registry_url=value)

    def test_exact_npm_name_version_and_time_entry_required(self):
        documents = []
        doc = npm(); del doc['versions']['1.2.3']; documents.append(doc)
        doc = npm(); doc['name'] = 'another'; documents.append(doc)
        doc = npm(); doc['versions']['1.2.3']['name'] = 'another'; documents.append(doc)
        doc = npm(); doc['versions']['1.2.3']['version'] = '1.2.4'; documents.append(doc)
        doc = npm(); del doc['time']['1.2.3']; documents.append(doc)
        for doc in documents:
            with self.subTest(doc=doc), self.assertRaises(MetadataRejected):
                self.check('npm', doc)

    def test_cargo_exact_name_version_and_unyanked_state_required(self):
        for field, value in [('crate', 'another'), ('num', '1.2.4'), ('yanked', True),
                             ('yanked', None), ('yanked', 'false')]:
            doc = cargo(); doc['version'][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(MetadataRejected):
                self.check('cargo', doc)

    def test_scoped_npm_and_prerelease_versions(self):
        item = self.check('npm', npm('@example/scoped', '1.2.3-beta.1'),
                          package='@example/scoped', version='1.2.3-beta.1')
        self.assertEqual(item.package, '@example/scoped')
        self.assertEqual(self.check('cargo', cargo(version='1.2.3+build.1'),
                                    version='1.2.3+build.1').version, '1.2.3+build.1')

    def test_ranges_tags_invalid_candidate_types_fail(self):
        for value in ['latest', '^1.2.3', '~1.2.3', '*', '', None, False]:
            for ecosystem, fixture in [('npm', npm), ('cargo', cargo)]:
                with self.subTest(value=value), self.assertRaises(MetadataRejected):
                    self.check(ecosystem, fixture(), version=value)
        for value in ['', None, False]:
            with self.assertRaises(MetadataRejected):
                self.check('npm', npm(), package=value)

    def test_malformed_response_shapes_fail_through_typed_api(self):
        for doc in [None, [], False, {}, {'name': 'example-package', 'versions': [], 'time': []},
                    {'version': []}, {'version': {'crate': 'example_crate'}}]:
            for ecosystem in ['npm', 'cargo']:
                with self.subTest(doc=doc, ecosystem=ecosystem), self.assertRaises(MetadataRejected):
                    self.check(ecosystem, doc)

    def test_young_transitive_rejects_selected_set_with_old_parent(self):
        parent = Candidate('npm', 'example-package', '1.2.3', 'https://registry.npmjs.org', npm())
        transitive = Candidate('cargo', 'example_crate', '1.2.3', 'https://crates.io',
                               cargo(published='2026-12-02T10:00:00Z'))
        with self.assertRaises(MetadataRejected):
            validate_selected_versions([parent, transitive], checked_at=NOW)
        result = validate_selected_versions([parent], checked_at=NOW)
        self.assertIsInstance(result, tuple)
        self.assertEqual(result[0].package, 'example-package')

    def test_empty_bad_or_unsupported_selected_entries_fail(self):
        for selected in [[], None, [False], [Candidate('git', 'example', '1.2.3',
                                                     'https://example.invalid', {})]]:
            with self.subTest(selected=selected), self.assertRaises(MetadataRejected):
                validate_selected_versions(selected, checked_at=NOW)


if __name__ == '__main__':
    unittest.main()
