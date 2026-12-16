"""Synthetic locked inputs; no npm/Cargo execution or network."""
import base64
import copy
import json
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_locks import (LockRejected, read_npm_lock, read_cargo_lock,
                              require_matching_inputs, MAX_INPUT_BYTES)

SRI = 'sha512-' + base64.b64encode(bytes(range(64))).decode()
SOURCE = 'registry+https://github.com/rust-lang/crates.io-index'
MANIFEST = {'name': 'fixture-root', 'version': '1.0.0', 'dependencies': {'example': '1.2.3'}}


def package(name='example', version='1.2.3', **extra):
    leaf = name.split('/')[-1]
    return {'version': version, 'resolved': f'https://registry.npmjs.org/{name}/-/{leaf}-{version}.tgz',
            'integrity': SRI, **extra}


def npm_lock():
    return {'lockfileVersion': 3, 'packages': {'': copy.deepcopy(MANIFEST),
            'node_modules/example': package(),
            'node_modules/example/node_modules/nested': package('nested', '2.0.0', dev=True),
            'node_modules/@scope/optional': package('@scope/optional', '3.0.0', optional=True)}}


def encoded(value):
    return json.dumps(value).encode()


CARGO_MANIFEST = b'[package]\nname = "fixture-root"\nversion = "1.0.0"\n'
CARGO_LOCK = ('version = 4\n\n[[package]]\nname = "fixture-root"\nversion = "1.0.0"\n'
              '\n[[package]]\nname = "example"\nversion = "1.2.3"\nsource = "' + SOURCE + '"\n'
              'checksum = "' + 'a' * 64 + '"\n').encode()


class LockChecks(unittest.TestCase):
    def test_npm_inventory_keeps_nested_scoped_dev_and_optional_entries(self):
        inventory = read_npm_lock(encoded(MANIFEST), encoded(npm_lock()))
        self.assertEqual(inventory.ecosystem, 'npm')
        self.assertEqual([(r.package, r.version) for r in inventory.records],
                         [('@scope/optional', '3.0.0'), ('example', '1.2.3'), ('nested', '2.0.0')])
        self.assertEqual(inventory.records[0].flags, ('optional',))
        self.assertEqual(inventory.records[2].flags, ('dev',))
        self.assertEqual(inventory.records[0].declared_integrity, SRI)
        self.assertFalse(hasattr(inventory, 'safe_to_install'))
        self.assertFalse(hasattr(inventory, 'complete_graph'))

    def test_cargo_versions_and_matching_local_root(self):
        inventory = read_cargo_lock(CARGO_MANIFEST, CARGO_LOCK)
        self.assertEqual([(r.package, r.version, r.source, r.declared_integrity)
                          for r in inventory.records], [('example', '1.2.3', SOURCE, 'a' * 64)])
        for version in [3, 4]:
            self.assertEqual(len(read_cargo_lock(CARGO_MANIFEST,
                             CARGO_LOCK.replace(b'version = 4', f'version = {version}'.encode(), 1)).records), 1)

    def test_exact_input_binding_rejects_every_changed_input_without_resolution(self):
        manifest, lock = encoded(MANIFEST), encoded(npm_lock())
        inventory = read_npm_lock(manifest, lock)
        self.assertEqual(inventory, read_npm_lock(manifest, lock))
        self.assertIsNone(require_matching_inputs(inventory, manifest, lock))
        for left, right in [(manifest + b' ', lock), (manifest, lock + b'\n'), (b'{}', lock)]:
            with self.subTest(left=left[-10:], right=right[-10:]), self.assertRaises(LockRejected):
                require_matching_inputs(inventory, left, right)
        with self.assertRaises(LockRejected):
            require_matching_inputs(None, manifest, lock)

    def test_npm_manifest_root_and_dependency_declarations_must_match(self):
        for field, value in [('name', 'wrong'), ('version', '2.0.0'),
                             ('dependencies', {'other': '1.2.3'}), ('devDependencies', {'tool': '1.0.0'})]:
            lock = npm_lock(); lock['packages'][''][field] = value
            with self.subTest(field=field), self.assertRaises(LockRejected):
                read_npm_lock(encoded(MANIFEST), encoded(lock))

    def test_npm_source_integrity_link_and_path_variants_fail_closed(self):
        for changes in [{'resolved': 'https://evil.invalid/pkg.tgz'}, {'resolved': 'file:../pkg'},
                        {'resolved': 'https://user:secret@registry.npmjs.org/example/-/example-1.2.3.tgz'},
                        {'resolved': 'https://registry.npmjs.org/other/-/example-1.2.3.tgz'},
                        {'resolved': 'https://registry.npmjs.org/example/-/example-1.2.3.tgz?x=1'},
                        {'integrity': 'sha1-' + 'a' * 40}, {'integrity': 'sha512-bad'},
                        {'integrity': SRI + ' ' + SRI}, {'link': True}, {'name': 'alias-target'},
                        {'optional': 'true'}, {'version': '^1.2.3'}]:
            lock = npm_lock(); lock['packages']['node_modules/example'].update(changes)
            with self.subTest(changes=changes), self.assertRaises(LockRejected):
                read_npm_lock(encoded(MANIFEST), encoded(lock))
        for path in ['../node_modules/example', 'node_modules/example/extra',
                     'node_modules/../example', 'node_modules/example\\evil']:
            lock = npm_lock(); lock['packages'][path] = package()
            with self.subTest(path=path), self.assertRaises(LockRejected):
                read_npm_lock(encoded(MANIFEST), encoded(lock))

    def test_nonregistry_manifest_sources_are_rejected_even_when_lock_claims_registry(self):
        for source in ['file:../example', 'git+https://example.invalid/repo',
                       'workspace:*', 'npm:other@1.2.3', '../example', '.']:
            manifest = copy.deepcopy(MANIFEST)
            manifest['dependencies']['example'] = source
            lock = npm_lock(); lock['packages'][''] = copy.deepcopy(manifest)
            with self.subTest(source=source), self.assertRaises(LockRejected):
                read_npm_lock(encoded(manifest), encoded(lock))

    def test_missing_direct_npm_lock_entry_is_rejected(self):
        lock = npm_lock()
        del lock['packages']['node_modules/example']
        with self.assertRaises(LockRejected):
            read_npm_lock(encoded(MANIFEST), encoded(lock))

    def test_cargo_unknown_local_sources_duplicates_and_checksum_fail(self):
        variants = [CARGO_LOCK.replace(SOURCE.encode(), b'git+https://example.invalid/repo'),
                    CARGO_LOCK.replace(SOURCE.encode(), b'registry+https://mirror.invalid/index'),
                    CARGO_LOCK.replace(('a' * 64).encode(), b'bad'),
                    CARGO_LOCK.replace(b'name = "fixture-root"', b'name = "other-root"', 1),
                    CARGO_LOCK.replace(('source = "' + SOURCE + '"\n').encode(), b''),
                    CARGO_LOCK + CARGO_LOCK[CARGO_LOCK.index(b'[[package]]', CARGO_LOCK.index(b'[[package]]') + 1):]]
        for lock in variants:
            with self.subTest(lock=lock[-80:]), self.assertRaises(LockRejected):
                read_cargo_lock(CARGO_MANIFEST, lock)

    def test_cargo_nonregistry_manifest_overrides_and_target_sources_reject(self):
        declarations = [b'\n[dependencies]\nexample = { path = "../example", version = "1.2.3" }\n',
                        b'\n[build-dependencies]\nexample = { git = "https://example.invalid/repo" }\n',
                        b'\n[target.unix.dependencies]\nexample = { version = "1.2.3", registry = "mirror" }\n',
                        b'\n[patch.crates-io]\nexample = { path = "../example" }\n']
        for declaration in declarations:
            with self.subTest(declaration=declaration), self.assertRaises(LockRejected):
                read_cargo_lock(CARGO_MANIFEST + declaration, CARGO_LOCK)

    def test_workspaces_and_unknown_lock_formats_are_not_silently_supported(self):
        for version in [None, True, 2, 4, '3']:
            lock = npm_lock(); lock['lockfileVersion'] = version
            with self.subTest(version=version), self.assertRaises(LockRejected):
                read_npm_lock(encoded(MANIFEST), encoded(lock))
        manifest = dict(MANIFEST, workspaces=['packages/*'])
        with self.assertRaises(LockRejected):
            read_npm_lock(encoded(manifest), encoded(npm_lock()))
        with self.assertRaises(LockRejected):
            read_cargo_lock(CARGO_MANIFEST + b'\n[workspace]\n', CARGO_LOCK)
        with self.assertRaises(LockRejected):
            read_cargo_lock(CARGO_MANIFEST, CARGO_LOCK.replace(b'version = 4', b'version = 2', 1))

    def test_duplicate_json_keys_and_malformed_or_oversized_inputs_reject(self):
        for raw in [b'bad', b'[]', b'null', b'\xff', b'{"name":"a","name":"b"}',
                    b'{"x":NaN}', b'[' * 2000, b' ' * (MAX_INPUT_BYTES + 1)]:
            with self.subTest(raw=raw[:30]), self.assertRaises(LockRejected):
                read_npm_lock(raw, encoded(npm_lock()))
        with self.assertRaises(LockRejected):
            read_cargo_lock(CARGO_MANIFEST, b'version=4\nversion=4\n')
        with self.assertRaises(LockRejected):
            read_cargo_lock('not bytes', CARGO_LOCK)


if __name__ == '__main__':
    unittest.main()
