"""Corroborate one Cargo index/API candidate; no resolution or installation API."""
import argparse
from datetime import datetime, timezone
import hashlib
from http.client import HTTPException
import json
import re
from urllib.error import URLError
from urllib.parse import unquote
from urllib.request import Request, build_opener

from dependency_json import loads as read_json
from dependency_metadata import (validate_exact_candidate, validate_cargo_version, validate_check_clock,
                                 validate_publication_time, MetadataRejected)
from dependency_registry import RejectRedirect, metadata_endpoint

MAX_INDEX_BYTES = 4 * 1024 * 1024
MAX_API_BYTES = 2 * 1024 * 1024
MAX_VERSIONS = 4096
MAX_LINE_BYTES = 128 * 1024
MAX_DEPENDENCIES = 256
MAX_FEATURES = 512
# Bounded exception for the observed SDK dependency's generated interface metadata.
INDEX_BYTE_LIMITS = {'web-sys': 8 * 1024 * 1024}
FEATURE_NAME_LIMITS = {'web-sys': 4096}
CANONICAL_REGISTRY = 'https://github.com/rust-lang/crates.io-index'
_NAME = re.compile(r'[a-z][a-z0-9_-]{0,63}\Z')


class SparseRejected(ValueError):
    """Candidate metadata is incomplete/unsupported; no partial approval."""


def _require(value):
    if not value:
        raise SparseRejected('Cargo index/API candidate metadata rejected')


def _name(value):
    _require(type(value) is str and _NAME.fullmatch(value))
    return value


def _text(value):
    _require(type(value) is str and 0 < len(value) <= 1024
             and not any(ord(c) < 32 or ord(c) == 127 for c in value))
    return value


def _strings(value):
    _require(type(value) is list and len(value) <= MAX_FEATURES)
    values = [_text(item) for item in value]
    _require(len(set(values)) == len(values))
    return sorted(values)


def _features(value, max_names=MAX_FEATURES):
    _require(type(value) is dict and len(value) <= max_names)
    return {_text(key): _strings(items) for key, items in value.items()}


def _now():
    return datetime.now(timezone.utc)


def index_endpoint(package):
    package = _name(package)
    prefix = (str(len(package)) if len(package) < 3 else
              '3/' + package[0] if len(package) == 3 else package[:2] + '/' + package[2:4])
    return 'https://index.crates.io/' + prefix + '/' + package


def index_byte_limit(package):
    return INDEX_BYTE_LIMITS.get(_name(package), MAX_INDEX_BYTES)


def _transport_profile(url):
    _require(type(url) is str)
    if url.startswith('https://index.crates.io/'):
        _require(url == index_endpoint(url.rsplit('/', 1)[-1]))
        return index_byte_limit(url.rsplit('/', 1)[-1]), 'text/plain'
    match = re.fullmatch(r'https://crates.io/api/v1/crates/([^/]+)/([^/]+)(/dependencies)?', url)
    _require(match)
    package, version, suffix = match.groups()
    _name(package)
    _require(url == metadata_endpoint('cargo', package, unquote(version)) + (suffix or ''))
    return MAX_API_BYTES, 'application/json'


def read_document(url):
    """GET only a reconstructed canonical metadata endpoint; never archive URLs."""
    try:
        limit, media_type = _transport_profile(url)
        request = Request(url, headers={'Accept': media_type, 'Accept-Encoding': 'identity',
                          'User-Agent': 'Dungeon-Mastery-Cargo-metadata-review'}, method='GET')
        with build_opener(RejectRedirect()).open(request, timeout=15) as response:
            headers = response.headers
            _require(response.status == 200 and response.geturl() == url)
            _require(all(len(headers.get_all(key, [])) <= 1 for key in
                         ('Content-Type', 'Content-Length', 'Content-Encoding')))
            _require(len(headers.get_all('Content-Type', [])) == 1
                     and headers.get_all('Link') is None
                     and headers.get_content_type() == media_type
                     and headers.get_content_charset() in (None, 'utf8', 'utf-8')
                     and headers.get('Content-Encoding', 'identity').strip().lower() == 'identity')
            length = headers.get('Content-Length')
            _require(length is None or re.fullmatch(r'[0-9]+', length) and int(length) <= limit)
            body = response.read(limit + 1)
            _require(type(body) is bytes and len(body) <= limit
                     and (length is None or int(length) == len(body)))
            return body
    except SparseRejected:
        raise
    except (OSError, URLError, HTTPException, ValueError, TypeError, RecursionError):
        raise SparseRejected('Canonical Cargo metadata unavailable or unsupported') from None


def read_index(body, package):
    """Bounded raw records; only exact selected records are semantically corroborated."""
    try:
        _name(package)
        _require(type(body) is bytes and 0 < len(body) <= index_byte_limit(package))
        lines = body.splitlines()
        _require(0 < len(lines) <= MAX_VERSIONS)
        records = {}
        for line in lines:
            _require(0 < len(line) <= MAX_LINE_BYTES)
            row = read_json(line)
            _require(type(row) is dict and row.get('name') == package)
            version = row.get('vers')
            validate_exact_candidate(package, version)
            _require(version not in records)
            records[version] = row
        return records
    except SparseRejected:
        raise
    except (ValueError, TypeError, KeyError, RecursionError):
        raise SparseRejected('Malformed or unsupported Cargo sparse index') from None


def filter_recent_index(body, package, checked):
    """Conservative selection hints only; selected exact APIs must still prove age."""
    try:
        checked = validate_check_clock(checked)
        rows = read_index(body, package)
        retained = []; excluded = []
        for line, (version, row) in zip(body.splitlines(keepends=True), rows.items()):
            try:
                validate_publication_time(row.get('pubtime'), checked)
            except MetadataRejected as error:
                if str(error) == 'Selected version is younger than 48 elapsed hours':
                    excluded.append({'package': package, 'version': version,
                        'index_pubtime': row['pubtime'], 'hint_checked_at': checked.isoformat()})
                    continue
                # Unknown/future/malformed hints never establish eligibility.
                # Retained candidates still face the independent exact API check.
            retained.append(line)
        return b''.join(retained), excluded
    except SparseRejected:
        raise
    except (ValueError, TypeError, KeyError, RecursionError):
        raise SparseRejected('Cargo index selection hint unavailable') from None


def _dependency(row, *, api=False, version_id=None):
    _require(type(row) is dict)
    if api:
        fields = {'id', 'version_id', 'crate_id', 'req', 'kind', 'optional',
                  'default_features', 'features', 'target', 'downloads',
                  'explicit_name_in_toml', 'registry'}
        _require(row.keys() <= fields and type(row.get('id')) is int and row['id'] > 0
                 and type(row.get('version_id')) is int and row['version_id'] == version_id
                 and type(row.get('downloads')) is int and row['downloads'] >= 0)
        package = _name(row.get('crate_id'))
        alias = row.get('explicit_name_in_toml')
        alias = None if alias is None else _name(alias)
    else:
        fields = {'name', 'package', 'req', 'kind', 'optional', 'default_features',
                  'features', 'target', 'registry'}
        _require(row.keys() <= fields)
        alias = _name(row.get('name'))
        package = alias if row.get('package') is None else _name(row['package'])
    _require(row.get('registry') in (None, CANONICAL_REGISTRY)
             and row.get('kind') in ('normal', 'dev', 'build')
             and type(row.get('optional')) is bool and type(row.get('default_features')) is bool
             and (row.get('target') is None or type(row['target']) is str))
    target = None if row.get('target') is None else _text(row['target'])
    return {'alias': alias, 'package': package, 'requirement': _text(row.get('req')),
            'kind': row['kind'], 'optional': row['optional'],
            'default_features': row['default_features'], 'features': _strings(row.get('features')),
            'target': target}


def _declaration_keys(rows):
    keys = [json.dumps(row, sort_keys=True) for row in rows]
    _require(len(set(keys)) == len(keys))
    # Same declaration identity with conflicting options is unsupported too.
    identities = [(row['alias'], row['kind'], row['target']) for row in rows]
    _require(len(set(identities)) == len(identities))
    return set(keys)


def _corroborate_declarations(declarations, api):
    """API omits some aliases: match other fields bijectively, retain provenance."""
    _declaration_keys(declarations)
    remaining = list(range(len(declarations))); confirmed = {}
    for row in sorted(api, key=lambda d: d['alias'] is None):
        common = {key: value for key, value in row.items() if key != 'alias'}
        matches = [i for i in remaining
            if {key: value for key, value in declarations[i].items() if key != 'alias'} == common
            and (row['alias'] is None or declarations[i]['alias'] == row['alias'])]
        _require(len(matches) == 1)
        index = matches[0]; remaining.remove(index)
        confirmed[index] = row['alias'] is not None
    _require(not remaining)
    return [dict(row, alias_api_confirmed=confirmed[i]) for i, row in enumerate(declarations)]


def correlate_candidate(package, version, index_body, version_doc, dependencies_doc, checked):
    """Pure supplied-document correlation, not source, graph or build approval."""
    try:
        _name(package); validate_exact_candidate(package, version)
        checked = validate_check_clock(checked)
        metadata = validate_cargo_version(version_doc, package=package, version=version,
                                         registry_url='https://crates.io', checked_at=checked)
        row = read_index(index_body, package)[version]
        fields = {'name', 'vers', 'deps', 'cksum', 'features', 'features2', 'yanked',
                  'links', 'rust_version', 'v', 'pubtime'}
        _require(row.keys() <= fields and type(row.get('v', 1)) is int
                 and row.get('v', 1) in (1, 2) and row.get('yanked') is False)
        checksum = row.get('cksum')
        parent = version_doc['version']
        _require(type(checksum) is str and re.fullmatch(r'[0-9a-f]{64}', checksum)
                 and checksum == parent.get('checksum')
                 and type(parent.get('id')) is int and parent['id'] > 0)
        feature_limit = FEATURE_NAME_LIMITS.get(package, MAX_FEATURES)
        features = _features(row.get('features'), feature_limit)
        second = _features(row.get('features2', {}), feature_limit)
        _require(not (features.keys() & second.keys()) and (not second or row.get('v') == 2))
        features.update(second)
        _require(len(features) <= feature_limit and features == _features(parent.get('features'), feature_limit))
        _require(type(row.get('deps')) is list and len(row['deps']) <= MAX_DEPENDENCIES
                 and type(dependencies_doc) is dict and dependencies_doc.keys() == {'dependencies'}
                 and type(dependencies_doc['dependencies']) is list
                 and len(dependencies_doc['dependencies']) <= MAX_DEPENDENCIES)
        declarations = [_dependency(dep) for dep in row['deps']]
        api_rows = dependencies_doc['dependencies']
        api = [_dependency(dep, api=True, version_id=parent['id']) for dep in api_rows]
        _require(len({dep['id'] for dep in api_rows}) == len(api_rows))
        declarations = _corroborate_declarations(declarations, api)
        for field in ('links', 'rust_version'):
            _require(row.get(field) is None or type(row[field]) is str)
            if row.get(field) is not None:
                _text(row[field])
        return {'profile': 'read-only-cargo-index-api-candidate-not-install-approval',
                'package': package, 'version': version, 'version_id': parent['id'],
                'published_at': metadata.published_at.isoformat(), 'checked_at': checked.isoformat(),
                'checksum': checksum, 'index_sha256': hashlib.sha256(index_body).hexdigest(),
                'features': features, 'dependencies': declarations,
                'rust_version': row.get('rust_version'), 'links': row.get('links')}
    except SparseRejected:
        raise
    except (ValueError, TypeError, KeyError, RecursionError):
        raise SparseRejected('Cargo candidate correlation unavailable or unsupported') from None


def fetch_candidate(package, version):
    """Three fresh bounded metadata reads; real UTC clock, no cache or install API."""
    try:
        index = index_endpoint(package)
        endpoint = metadata_endpoint('cargo', package, version)
        started = validate_check_clock(_now())
        bodies = [read_document(url) for url in (index, endpoint, endpoint + '/dependencies')]
        checked = validate_check_clock(_now())
        _require(checked >= started)
        result = correlate_candidate(package, version, bodies[0], read_json(bodies[1]),
                                     read_json(bodies[2]), checked)
        result['sources'] = [{'endpoint': url, 'sha256': hashlib.sha256(body).hexdigest()}
                             for url, body in zip((index, endpoint, endpoint + '/dependencies'), bodies)]
        return result
    except SparseRejected:
        raise
    except (ValueError, TypeError, KeyError, RecursionError):
        raise SparseRejected('Cargo candidate lookup unavailable or unsupported') from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('package'); parser.add_argument('version'); args = parser.parse_args()
    try:
        result = fetch_candidate(args.package, args.version)
    except SparseRejected as error:
        print('BLOCKED: ' + str(error)); return 1
    print(json.dumps(result, sort_keys=True)); return 0


if __name__ == '__main__':
    raise SystemExit(main())
