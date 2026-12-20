"""Read declared locked entries and bind exact input bytes; never install approval."""
import base64
from dataclasses import dataclass
import hashlib
import re
import tomllib

from dependency_json import loads as read_json
from dependency_metadata import MetadataRejected, validate_exact_candidate

MAX_INPUT_BYTES = 2 * 1024 * 1024
CARGO_REGISTRY_SOURCE = 'registry+https://github.com/rust-lang/crates.io-index'
_PART = r'[a-z0-9][a-z0-9._-]*'
_NPM_NAME = rf'(?:{_PART}|@{_PART}/{_PART})'
_LOCATION = re.compile(rf'(?:node_modules/{_NPM_NAME}/)*node_modules/({_NPM_NAME})\Z')
_FLAGS = ('dev', 'optional', 'devOptional', 'hasInstallScript')


class LockRejected(ValueError):
    """Locked inputs are unsupported, malformed or differ from the binding."""


@dataclass(frozen=True)
class LockedEntry:
    location: str
    package: str
    version: str
    source: str
    declared_integrity: str
    flags: tuple = ()


@dataclass(frozen=True)
class LockInventory:
    ecosystem: str
    manifest_sha256: str
    lock_sha256: str
    records: tuple


def _require(value, message):
    if not value:
        raise LockRejected(message)


def _bytes(value):
    _require(isinstance(value, bytes) and len(value) <= MAX_INPUT_BYTES,
             'Inputs must be bounded bytes')
    return value


def _object(value):
    _require(isinstance(value, dict), 'Expected structured lock/manifest object')
    return value


def _json(value):
    return _object(read_json(_bytes(value)))


def _snapshot(ecosystem, manifest, lock, records):
    return LockInventory(ecosystem, hashlib.sha256(_bytes(manifest)).hexdigest(),
                         hashlib.sha256(_bytes(lock)).hexdigest(),
                         tuple(sorted(records, key=lambda r: (r.package, r.version, r.location))))


def require_matching_inputs(inventory, manifest, lock):
    """Invalidate a byte binding on any change; not provenance or graph verification."""
    _require(isinstance(inventory, LockInventory), 'Expected locked input inventory')
    _require(inventory.manifest_sha256 == hashlib.sha256(_bytes(manifest)).hexdigest()
             and inventory.lock_sha256 == hashlib.sha256(_bytes(lock)).hexdigest(),
             'Manifest or lockfile changed')


def _sri(value):
    _require(isinstance(value, str) and value.startswith('sha512-'),
             'Canonical SHA-512 integrity required')
    raw = base64.b64decode(value[7:], validate=True)
    _require(len(raw) == 64 and base64.b64encode(raw).decode() == value[7:],
             'Malformed SHA-512 integrity')
    return value


def _registry_requirement(value):
    _require(isinstance(value, str) and bool(value) and value not in ('.', '..')
             and not any(c in value for c in ':/' + chr(92)),
             'Non-registry dependency declaration unsupported')


def _cargo_manifest_sources(manifest):
    _require(not any(k in manifest for k in ('workspace', 'patch', 'replace')),
             'Cargo workspace or source override unsupported')
    _require('workspace' not in _object(manifest.get('package', {})),
             'Cargo package workspace selection unsupported')
    scopes = [manifest, *_object(manifest.get('target', {})).values()]
    for scope in scopes:
        _require(not any(k in _object(scope) for k in ('dev_dependencies', 'build_dependencies')),
                 'Legacy Cargo dependency tables unsupported')
        for key in ('dependencies', 'dev-dependencies', 'build-dependencies'):
            for declaration in _object(_object(scope).get(key, {})).values():
                if isinstance(declaration, str):
                    _registry_requirement(declaration)
                else:
                    data = _object(declaration)
                    _require(data.keys() <= {'version', 'features', 'optional', 'default-features'},
                             'Cargo source/alias declaration unsupported')
                    _registry_requirement(data.get('version'))


@dataclass(frozen=True)
class DeclaredArtifact:
    source: str
    integrity: str


def validate_npm_name(package):
    """Canonical supported npm spelling, including absent optional peer names."""
    _require(isinstance(package, str) and len(package) <= 214
             and re.fullmatch(_NPM_NAME, package), 'Unsupported npm package name')


def validate_declared_artifact(ecosystem, package, version, source, integrity):
    """Canonical declaration syntax only; no artifact content verification."""
    try:
        validate_exact_candidate(package, version)
        if ecosystem == 'npm':
            validate_npm_name(package)
            expected = f'https://registry.npmjs.org/{package}/-/{package.split("/")[-1]}-{version}.tgz'
            _require(source == expected, 'Unsupported npm artifact source')
            digest = _sri(integrity)
        elif ecosystem == 'cargo':
            _require(re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,63}', package)
                     and source == CARGO_REGISTRY_SOURCE, 'Unsupported Cargo artifact source')
            _require(isinstance(integrity, str) and re.fullmatch(r'[0-9a-f]{64}', integrity),
                     'Malformed Cargo checksum')
            digest = integrity
        else:
            raise LockRejected('Unsupported artifact ecosystem')
        return DeclaredArtifact(source, digest)
    except LockRejected:
        raise
    except ValueError:
        raise LockRejected('Artifact declaration malformed') from None


def read_npm_lock(manifest, lock):
    """Inventory supported npm v3 entries only, with no dependency resolution."""
    try:
        m, data = _json(manifest), _json(lock)
        _require('workspaces' not in m, 'npm workspaces unsupported')
        _require(type(data.get('lockfileVersion')) is int and data['lockfileVersion'] == 3,
                 'Unsupported npm lockfile version')
        packages = _object(data.get('packages'))
        root = _object(packages.get(''))
        for key in ('name', 'version'):
            _require(root.get(key) == m.get(key), 'npm root identity differs from manifest')
        for key in ('dependencies', 'devDependencies', 'optionalDependencies'):
            declared = _object(m.get(key, {}))
            _require(all(isinstance(k, str) and bool(k) and isinstance(v, str) and bool(v)
                         for k, v in declared.items()), 'Malformed dependency declaration')
            _require(root.get(key, {}) == declared, 'npm root dependency declarations differ')
            for name, requirement in declared.items():
                _registry_requirement(requirement)
                _require('node_modules/' + name in packages, 'Direct npm lock entry missing')
        records = []
        for location, value in packages.items():
            if location == '':
                continue
            match = _LOCATION.fullmatch(location)
            _require(match, 'Unsupported npm package location')
            name, entry = match[1], _object(value)
            _require(len(name) <= 214 and entry.get('name', name) == name,
                     'npm alias or unsupported name')
            _require(entry.get('link', False) is False and entry.get('inBundle', False) is False,
                     'npm linked or bundled sources unsupported')
            version = entry.get('version')
            validate_exact_candidate(name, version)
            artifact = validate_declared_artifact('npm', name, version,
                                                  entry.get('resolved'), entry.get('integrity'))
            _require(all(type(entry.get(key, False)) is bool for key in _FLAGS),
                     'Malformed npm entry flags')
            records.append(LockedEntry(location, name, version, artifact.source, artifact.integrity,
                                       tuple(key for key in _FLAGS if entry.get(key, False))))
        return _snapshot('npm', manifest, lock, records)
    except LockRejected:
        raise
    except (ValueError, UnicodeError, RecursionError, MetadataRejected):
        raise LockRejected('npm locked input malformed or unsupported') from None


def read_cargo_lock(manifest, lock):
    """Inventory one local root and canonical Cargo registry entries, without resolving."""
    try:
        m = _object(tomllib.loads(_bytes(manifest).decode('utf-8')))
        data = _object(tomllib.loads(_bytes(lock).decode('utf-8')))
        _cargo_manifest_sources(m)
        root = _object(m.get('package'))
        validate_exact_candidate(root.get('name'), root.get('version'))
        _require(type(data.get('version')) is int and data['version'] in (3, 4),
                 'Unsupported Cargo lockfile version')
        entries = data.get('package')
        _require(isinstance(entries, list) and bool(entries), 'Cargo package entries missing')
        seen, records, roots = set(), [], 0
        for value in entries:
            entry = _object(value)
            name, version, source = entry.get('name'), entry.get('version'), entry.get('source')
            validate_exact_candidate(name, version)
            _require(re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,63}', name), 'Unsupported Cargo name')
            _require(source is None or isinstance(source, str), 'Malformed Cargo source')
            key = (name, version, source)
            _require(key not in seen, 'Duplicate Cargo package entry')
            seen.add(key)
            if source is None:
                _require((name, version) == (root.get('name'), root.get('version'))
                         and entry.get('checksum') is None, 'Unsupported Cargo local package')
                roots += 1
                continue
            artifact = validate_declared_artifact('cargo', name, version, source, entry.get('checksum'))
            records.append(LockedEntry(f'package/{name}/{version}', name, version,
                                       artifact.source, artifact.integrity))
        _require(roots == 1, 'Matching local Cargo root missing')
        return _snapshot('cargo', manifest, lock, records)
    except LockRejected:
        raise
    except (ValueError, UnicodeError, RecursionError, MetadataRejected):
        raise LockRejected('Cargo locked input malformed or unsupported') from None
