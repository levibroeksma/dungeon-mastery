"""Fixed read-only Rust WASM std component review; never install or execute it."""
from datetime import datetime, timezone
import hashlib
from http.client import HTTPException
import hmac
import io
import json
import zlib
from pathlib import PurePosixPath
import tarfile
import tomllib
from urllib.request import Request, build_opener

from dependency_json import loads as read_json
from dependency_metadata import validate_check_clock, validate_publication_time
from dependency_registry import RejectRedirect

VERSION = '1.100.1'
TARGET = 'wasm32-unknown-unknown'
COMPILER = '1.100.1 (20ddd0171 2026-11-25)'
RUST_COMMIT = '20ddd01716a87c0fcf06ae4752d85a4abc15bcdf'
COMMIT_INFO = RUST_COMMIT + '\n20ddd0171\n2026-11-25\n'
COMPONENT = 'rust-std-' + TARGET
ARCHIVE_ROOT = 'rust-std-' + VERSION + '-' + TARGET
RELEASE_ID = 460993504
PUBLISHED = '2026-11-27T19:31:41Z'
RELEASE_PAGE = 'https://github.com/rust-lang/rust/releases/tag/' + VERSION
RELEASE_URL = 'https://api.github.com/repos/rust-lang/rust/releases/tags/' + VERSION
MANIFEST_URL = 'https://static.rust-lang.org/dist/channel-rust-' + VERSION + '.toml'
MANIFEST_SHA256 = '5b7037aed7436905b9c8ebc5af92554df9e045408a294a8f08f216ff7687d273'
ARTIFACT_URL = 'https://static.rust-lang.org/dist/2026-11-27/' + ARCHIVE_ROOT + '.tar.gz'
ARTIFACT_SHA256 = 'd32ec64a90451a011a30f179c44b50e3e32b5e250ae847b1f84b4c6a5d3cd759'
MAX_METADATA = 2 * 1024 * 1024
MAX_ARCHIVE = 64 * 1024 * 1024
MAX_EXPANDED = 256 * 1024 * 1024
MAX_MEMBER = 128 * 1024 * 1024
OVERLAY = {'components', 'rust-installer-version', 'version', 'git-commit-hash',
           'git-commit-info', 'builder-config', 'LICENSE-APACHE', 'LICENSE-MIT',
           'COPYRIGHT', 'README.md', 'install.sh'}


class ComponentRejected(ValueError):
    """No complete supported component observation exists; never raw provider errors."""


def _require(condition):
    if not condition:
        raise ComponentRejected('Fixed Rust component metadata, age, bytes or archive inventory rejected')


def _now():
    return datetime.now(timezone.utc)


def _read(url, limit):
    _require(url in (RELEASE_URL, MANIFEST_URL, ARTIFACT_URL))
    req = Request(url, headers={'User-Agent': 'Dungeon-Mastery-Rust-component-review',
                               'Accept-Encoding': 'identity'})
    with build_opener(RejectRedirect()).open(req, timeout=30) as response:
        _require(response.status == 200 and response.geturl() == url)
        headers = response.headers
        _require(all(len(headers.get_all(name, [])) <= 1 for name in
                     ('Content-Length', 'Content-Encoding', 'Content-Type')))
        _require(headers.get('Content-Encoding', 'identity').lower() == 'identity'
                 and headers.get_all('Link') is None)
        length = headers.get('Content-Length')
        _require(length is None or length.isdecimal() and int(length) <= limit)
        body = response.read(limit + 1)
        _require(len(body) <= limit and (length is None or len(body) == int(length)))
        return body


def inspect_metadata(release, manifest, checked):
    """Pure literal-bound declaration checks, not transport or installation approval."""
    _require(type(release) is bytes and type(manifest) is bytes
             and len(release) <= MAX_METADATA and len(manifest) <= MAX_METADATA)
    _require(hmac.compare_digest(hashlib.sha256(manifest).hexdigest(), MANIFEST_SHA256))
    record = read_json(release)
    _require(type(record) is dict and type(record.get('id')) is int
             and record['id'] == RELEASE_ID and record.get('tag_name') == VERSION
             and record.get('draft') is False and record.get('prerelease') is False
             and record.get('published_at') == PUBLISHED and record.get('html_url') == RELEASE_PAGE)
    published = validate_publication_time(record['published_at'], checked)
    data = tomllib.loads(manifest.decode('utf-8'))
    package = data['pkg']['rust-std']; target = package['target'][TARGET]
    _require(data['date'] == '2026-11-27' and package['version'] == COMPILER
             and data['pkg']['rustc']['version'] == COMPILER)
    _require(target.get('available') is True and target.get('url') == ARTIFACT_URL
             and target.get('hash') == ARTIFACT_SHA256)
    return published


def _archive_contents(body):
    """One bounded parser; return inert inventory and selected bytes, never write/run."""
    _require(type(body) is bytes and len(body) <= MAX_ARCHIVE)
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    expanded = decoder.decompress(body, MAX_EXPANDED + 1)
    _require(len(expanded) <= MAX_EXPANDED and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail)
    files, directories = {}, set()
    with tarfile.open(fileobj=io.BytesIO(expanded), mode='r:') as archive:
        count = 0
        for member in archive:
            count += 1; _require(count <= 256)
            path = member.name
            _require(isinstance(path, str) and not any(ord(c) < 32 or ord(c) == 127 for c in path)
                     and '\\' not in path and not path.startswith('/'))
            _require(all(part not in ('', '.', '..') for part in path.rstrip('/').split('/')))
            _require(path == ARCHIVE_ROOT or path.startswith(ARCHIVE_ROOT + '/'))
            relative = path[len(ARCHIVE_ROOT):].lstrip('/').rstrip('/')
            _require(relative not in files and relative not in directories)
            _require(member.type in (tarfile.REGTYPE, tarfile.AREGTYPE, tarfile.DIRTYPE)
                     and not member.issparse())
            if member.isdir(): directories.add(relative); continue
            _require(0 <= member.size <= MAX_MEMBER)
            stream = archive.extractfile(member); _require(stream is not None)
            content = stream.read(MAX_MEMBER + 1)
            _require(len(content) == member.size)
            files[relative] = content
    _require(files.get('components') == (COMPONENT + '\n').encode()
             and files.get('rust-installer-version') == b'3\n')
    _require(files.get('version') == COMPILER.encode()
             and files.get('git-commit-hash') == RUST_COMMIT.encode()
             and files.get('git-commit-info') == COMMIT_INFO.encode())
    prefix = COMPONENT + '/lib/rustlib/' + TARGET + '/lib/'
    selected = {name: content for name, content in files.items() if name.startswith(prefix)}
    manifest_name = COMPONENT + '/manifest.in'
    _require(manifest_name in files and selected)
    declared = files[manifest_name].decode('utf-8').splitlines()
    _require(len(declared) == len(set(declared)) and all(row.startswith('file:') for row in declared))
    _require(set(declared) == {'file:' + name[len(COMPONENT) + 1:] for name in selected})
    _require(set(files) <= OVERLAY | {manifest_name} | set(selected))
    for name, content in selected.items():
        path = PurePosixPath(name)
        parts = PurePosixPath(name[len(prefix):]).parts
        _require(len(parts) == 1 or len(parts) == 2 and parts[0] == 'self-contained')
        _require(content and path.suffix in ('.rlib', '.rmeta', '.a', '.o'))
    _require(all(any(PurePosixPath(name).name.startswith('lib' + role + '-')
                     and name.endswith('.rlib') for name in selected)
                 for role in ('core', 'alloc', 'std', 'compiler_builtins')))
    inventory = {'library_files': {name: hashlib.sha256(content).hexdigest() for name, content in sorted(selected.items())},
            'inert_overlay': {name: hashlib.sha256(content).hexdigest() for name, content in sorted(files.items())
                             if name not in selected}, 'expanded_bytes': len(expanded)}
    return inventory, selected


def _validated_archive(body):
    """Private data parser for reviewed callers; no checksum/admission/write authority."""
    try:
        return _archive_contents(body)
    except ComponentRejected:
        raise
    except (OSError, ValueError, TypeError, KeyError, EOFError, tarfile.TarError, zlib.error):
        raise ComponentRejected('Rust component archive unavailable or unsupported; nothing extracted') from None


def _inspect_archive(body):
    return _validated_archive(body)[0]


def inspect_archive(body):
    """Return the bounded inert inventory or a fixed failure for malformed archives."""
    try:
        return _inspect_archive(body)
    except ComponentRejected:
        raise
    except (OSError, ValueError, TypeError, KeyError, EOFError, tarfile.TarError, zlib.error):
        raise ComponentRejected('Rust component archive unavailable or unsupported; nothing extracted') from None


def review_component():
    """Fresh fixed metadata before archive acquisition; read-only, no saved-report input."""
    try:
        checked = validate_check_clock(_now())
        release = _read(RELEASE_URL, MAX_METADATA)
        manifest = _read(MANIFEST_URL, MAX_METADATA)
        published = inspect_metadata(release, manifest, checked)
        body = _read(ARTIFACT_URL, MAX_ARCHIVE)
        _require(hmac.compare_digest(hashlib.sha256(body).hexdigest(), ARTIFACT_SHA256))
        finished = validate_check_clock(_now()); _require(finished >= checked)
        inspect_metadata(release, manifest, finished)
        inventory = inspect_archive(body)
        return {'status': 'read-only-component-inventory-not-install-approval', 'version': VERSION,
                'target': TARGET, 'compiler_commit': RUST_COMMIT, 'published_at': published.isoformat(), 'checked_at': finished.isoformat(),
                'manifest_sha256': MANIFEST_SHA256, 'artifact_sha256': ARTIFACT_SHA256,
                'artifact_url': ARTIFACT_URL, **inventory}
    except ComponentRejected:
        raise
    except (OSError, HTTPException, ValueError, TypeError, KeyError, RecursionError, EOFError, tarfile.TarError, zlib.error):
        raise ComponentRejected('Rust component evidence unavailable or unsupported; nothing installed') from None


def main():
    try:
        print(json.dumps(review_component(), sort_keys=True))
        return 0
    except ComponentRejected as error:
        print('BLOCKED: ' + str(error)); return 1


if __name__ == '__main__': raise SystemExit(main())
