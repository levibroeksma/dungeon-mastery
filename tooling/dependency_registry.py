"""Bounded public registry metadata lookup, never an installation permit."""
from dataclasses import dataclass
from datetime import datetime, timezone
from http.client import HTTPException
import hashlib
import re
from urllib.error import URLError
from urllib.parse import quote
from urllib.request import HTTPRedirectHandler, Request, build_opener

from dependency_npm_peers import PeerRejected, read_npm_peers
from dependency_json import loads as read_json
from dependency_metadata import (MetadataRejected, VersionMetadata,
                                 validate_exact_candidate, validate_check_clock,
                                 validate_npm_version, validate_cargo_version)

from dependency_graph import GraphRejected, read_npm_requirements, read_cargo_exact_pin

from dependency_locks import (DeclaredArtifact, LockRejected, CARGO_REGISTRY_SOURCE,
                              validate_declared_artifact)

TIMEOUT = 15
MAX_BYTES = 2 * 1024 * 1024  # Cargo and the default metadata budget.
MAX_NPM_BYTES = 16 * 1024 * 1024
_NPM_PART = r'[a-z0-9][a-z0-9._-]*'
_NPM_NAME = re.compile(rf'(?:{_NPM_PART}|@{_NPM_PART}/{_NPM_PART})\Z')
_CARGO_NAME = re.compile(r'[A-Za-z][A-Za-z0-9_-]*\Z')


class RegistryRejected(ValueError):
    """Lookup cannot establish the bounded selected-version metadata proof."""


@dataclass(frozen=True)
class RegistryEvidence:
    endpoint: str
    retrieved_at: datetime
    metadata: VersionMetadata


@dataclass(frozen=True)
class RegistryArtifactEvidence:
    registry: RegistryEvidence
    artifact: DeclaredArtifact


class RejectRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _require(value, message):
    if not value:
        raise RegistryRejected(message)


def metadata_endpoint(ecosystem, package, version):
    """Canonical supported metadata endpoint after pure input validation."""
    _require(isinstance(ecosystem, str) and ecosystem in ('npm', 'cargo'),
             'Unsupported registry ecosystem')
    validate_exact_candidate(package, version)
    if ecosystem == 'npm':
        _require(len(package) <= 214 and _NPM_NAME.fullmatch(package),
                 'Unsupported npm package name')
        return 'https://registry.npmjs.org/' + quote(package, safe='')
    _require(len(package) <= 64 and _CARGO_NAME.fullmatch(package),
             'Unsupported Cargo package name')
    return 'https://crates.io/api/v1/crates/' + quote(package, safe='') + '/' + quote(version, safe='')


def _read_document(endpoint):
    # Production endpoints come from metadata_endpoint; a response cannot raise its budget.
    limit = MAX_NPM_BYTES if endpoint.startswith('https://registry.npmjs.org/') else MAX_BYTES
    request = Request(endpoint, headers={'Accept': 'application/json',
                                        'Accept-Encoding': 'identity',
                                        'User-Agent': 'Dungeon-Mastery-dependency-metadata'},
                      method='GET')
    # Default HTTPSHandler retains TLS verification and inherited proxy/CA behavior.
    with build_opener(RejectRedirect()).open(request, timeout=TIMEOUT) as response:
        _require(response.status == 200 and response.geturl() == endpoint,
                 'Unexpected registry response status or endpoint')
        headers = response.headers
        _require(headers.get_content_type() == 'application/json'
                 and headers.get_content_charset() in (None, 'utf-8', 'utf8'),
                 'Unsupported registry JSON media type or charset')
        _require(headers.get('Content-Encoding', 'identity').strip().lower() == 'identity',
                 'Encoded registry response is unsupported')
        length = headers.get('Content-Length')
        if length is not None:
            _require(re.fullmatch(r'[0-9]+', length) and int(length) <= limit,
                     'Invalid or oversized registry response length')
        body = response.read(limit + 1)
        _require(isinstance(body, bytes) and len(body) <= limit,
                 'Registry response exceeds metadata limit')
        _require(length is None or len(body) == int(length), 'Registry response length mismatch')
    document = read_json(body)
    _require(isinstance(document, dict), 'Registry JSON must be an object')
    return document


def _lookup_version(ecosystem, package, version, *, clock=None):
    """GET metadata only. An injected test clock is not clock/provenance attestation.

    Restricted name grammar and large-document rejection may block legitimate
    candidates. No graph completeness, integrity or installation claim is made.
    """
    try:
        endpoint = metadata_endpoint(ecosystem, package, version)
        _require(clock is None or callable(clock), 'Lookup clock must be callable')
        now = clock if clock is not None else lambda: datetime.now(timezone.utc)
        started = validate_check_clock(now())
        document = _read_document(endpoint)
        retrieved = validate_check_clock(now())
        _require(retrieved >= started, 'Registry lookup clock moved backward')
        if ecosystem == 'npm':
            metadata = validate_npm_version(document, package=package, version=version,
                                            registry_url='https://registry.npmjs.org',
                                            checked_at=retrieved)
        else:
            metadata = validate_cargo_version(document, package=package, version=version,
                                              registry_url='https://crates.io', checked_at=retrieved)
        return RegistryEvidence(endpoint, retrieved, metadata), document
    except RegistryRejected:
        raise
    except MetadataRejected:
        raise RegistryRejected('Selected registry metadata rejected') from None
    except (OSError, URLError, HTTPException, ValueError, RecursionError):
        # Never forward transport exception text, response bodies or credential URLs.
        raise RegistryRejected('Registry metadata unavailable or malformed') from None


def fetch_version_metadata(ecosystem, package, version, *, clock=None):
    """Age/identity-only API, retaining its original result contract."""
    evidence, _ = _lookup_version(ecosystem, package, version, clock=clock)
    return evidence


def _declared_artifact(ecosystem, version, evidence, document):
    package = evidence.metadata.package
    try:
        if ecosystem == 'npm':
            dist = document['versions'][version]['dist']
            _require(isinstance(dist, dict), 'npm artifact declaration missing')
            source, integrity = dist.get('tarball'), dist.get('integrity')
        else:
            source, integrity = CARGO_REGISTRY_SOURCE, document['version'].get('checksum')
        artifact = validate_declared_artifact(ecosystem, package, version, source, integrity)
        return RegistryArtifactEvidence(evidence, artifact)
    except (KeyError, TypeError, LockRejected):
        raise RegistryRejected('Registry artifact declaration unavailable or unsupported') from None


@dataclass(frozen=True)
class NpmPackageEvidence:
    declaration: RegistryArtifactEvidence
    dependencies: tuple
    peers: tuple = ()
    execution: dict | None = None


def fetch_declared_artifact(ecosystem, package, version, *, clock=None):
    """Bind age and declared artifact fields to one metadata response, never bytes."""
    evidence, document = _lookup_version(ecosystem, package, version, clock=clock)
    return _declared_artifact(ecosystem, version, evidence, document)


def fetch_npm_declared_package(package, version, *, clock=None, runtime_caret=False, runtime_peers=False, include_execution_bindings=False):
    """One response for identity, age, artifact and raw supported requirements."""
    _require(type(runtime_caret) is bool and type(runtime_peers) is bool
             and type(include_execution_bindings) is bool
             and (not runtime_peers or runtime_caret), 'Explicit npm requirement profile required')
    evidence, document = _lookup_version('npm', package, version, clock=clock)
    declaration = _declared_artifact('npm', version, evidence, document)
    try:
        pins = read_npm_requirements(document['versions'][version], include_dev=False, runtime_caret=runtime_caret, runtime_peers=runtime_peers)
        peers = read_npm_peers(document['versions'][version]) if runtime_peers else ()
        execution = (_npm_execution_review(evidence, document, version, include_bindings=True)
                     if include_execution_bindings else None)
        return NpmPackageEvidence(declaration, tuple(sorted(pins.items())), peers, execution)
    except (GraphRejected, MetadataRejected, PeerRejected, ValueError, KeyError, TypeError, RecursionError):
        raise RegistryRejected('npm dependency declarations unavailable or unsupported') from None


@dataclass(frozen=True)
class CargoPackageEvidence:
    declaration: RegistryArtifactEvidence
    dependencies: tuple
    version_id: int
    dependency_endpoint: str
    dependencies_retrieved_at: datetime


def _positive_id(value):
    _require(type(value) is int and value > 0, 'Invalid registry version/dependency ID')
    return value


def _cargo_dependency_pins(document, version_id):
    _require(document.keys() == {'dependencies'} and isinstance(document['dependencies'], list),
             'Unsupported Cargo dependency response')
    fields = {'id', 'version_id', 'crate_id', 'req', 'kind', 'optional',
              'default_features', 'features', 'target', 'downloads'}
    ids, declarations, pins = set(), set(), set()
    for row in document['dependencies']:
        _require(isinstance(row, dict) and row.keys() == fields, 'Malformed Cargo dependency row')
        row_id = _positive_id(row['id'])
        _require(row_id not in ids and _positive_id(row['version_id']) == version_id,
                 'Duplicate dependency ID or mismatched Cargo version ID')
        ids.add(row_id)
        _require(row['kind'] in ('normal', 'dev', 'build') and row['optional'] is False
                 and row['default_features'] is True and row['features'] == []
                 and row['target'] is None and type(row['downloads']) is int
                 and row['downloads'] >= 0, 'Unsupported Cargo dependency semantics')
        name = row['crate_id']
        version = read_cargo_exact_pin(name, row['req'])
        metadata_endpoint('cargo', name, version)  # Validate the canonical target identifier only.
        key = (name, version, row['kind'])
        _require(key not in declarations, 'Duplicate Cargo dependency declaration')
        declarations.add(key)
        pins.add((name, version))
    return tuple(sorted(pins))


def fetch_cargo_declared_package(package, version, *, clock=None):
    """Two bounded responses correlated by canonical endpoint and parent version ID."""
    try:
        evidence, document = _lookup_version('cargo', package, version, clock=clock)
        declaration = _declared_artifact('cargo', version, evidence, document)
        parent = document['version']
        version_id = _positive_id(parent.get('id'))
        _require(isinstance(parent.get('features'), dict) and not parent['features'],
                 'Cargo version features unsupported')
        endpoint = evidence.endpoint + '/dependencies'
        dependencies = _read_document(endpoint)
        now = clock if clock is not None else lambda: datetime.now(timezone.utc)
        retrieved = validate_check_clock(now())
        _require(retrieved >= evidence.retrieved_at, 'Cargo dependency clock moved backward')
        pins = _cargo_dependency_pins(dependencies, version_id)
        return CargoPackageEvidence(declaration, pins, version_id, endpoint, retrieved)
    except RegistryRejected:
        raise
    except (GraphRejected, MetadataRejected, OSError, URLError, HTTPException,
            ValueError, RecursionError, KeyError, TypeError):
        raise RegistryRejected('Cargo dependency metadata unavailable or unsupported') from None


def npm_execution_capabilities(manifest):
    """Potential lifecycle/native capabilities; no command text or permission."""
    _require(isinstance(manifest, dict), 'Malformed npm capability object')
    scripts = manifest.get('scripts', {})
    _require(isinstance(scripts, dict) and all(
        isinstance(k, str) and k and isinstance(v, str) for k, v in scripts.items()),
        'Malformed npm script metadata')
    bins = manifest.get('bin')
    _require('bin' not in manifest or (isinstance(bins, str) and bool(bins)) or (
        isinstance(bins, dict) and all(isinstance(k, str) and k and isinstance(v, str) and v
                                      for k, v in bins.items())), 'Malformed npm bin metadata')
    gyp = manifest.get('gypfile', False)
    _require(type(gyp) is bool, 'Malformed npm native build metadata')
    hooks = ('preinstall', 'install', 'postinstall', 'prepublish', 'preprepare', 'prepare', 'postprepare')
    return {'install_hooks': [name for name in hooks if name in scripts], 'has_bin': bool(bins), 'gypfile': gyp}


def npm_execution_bindings(manifest, artifact):
    """Exact script digests and declared artifact identity; never execution authority."""
    capabilities = npm_execution_capabilities(manifest)
    scripts = manifest.get('scripts', {})
    return {**capabilities, 'source': artifact.source, 'integrity': artifact.integrity,
            'hook_sha256': {name: hashlib.sha256(scripts[name].encode('utf-8')).hexdigest()
                            for name in capabilities['install_hooks']}}


def _npm_execution_review(evidence, document, version, *, include_bindings):
    manifest = document['versions'][version]
    capabilities = (npm_execution_bindings(manifest, _declared_artifact('npm', version, evidence, document).artifact)
                    if include_bindings else npm_execution_capabilities(manifest))
    return {'metadata_endpoint': evidence.endpoint,
            'published_at': evidence.metadata.published_at.isoformat(),
            'checked_at': evidence.retrieved_at.isoformat(), **capabilities}


def fetch_npm_execution_review(package, version, *, include_bindings=False):
    """Fresh age/source evidence plus capabilities, not execution approval.

    Publisher dev scripts are unselected. The union includes root lifecycle
    hooks, not a claim that every hook runs in every consumer mode. Bin presence
    is disclosed; script-free materialization never links or invokes those bins.
    Opt-in bindings validate declared source/integrity and hash exact UTF-8 hook
    strings from this same response, without returning command text.
    """
    _require(type(include_bindings) is bool, 'Explicit npm execution binding profile required')
    try:
        evidence, document = _lookup_version('npm', package, version)
        return _npm_execution_review(evidence, document, version, include_bindings=include_bindings)
    except RegistryRejected:
        raise
    except (ValueError, KeyError, TypeError, RecursionError):
        raise RegistryRejected('npm execution metadata unavailable or malformed') from None
