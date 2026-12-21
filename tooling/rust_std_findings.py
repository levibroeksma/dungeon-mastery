"""Six std finding conditions and fixed official source freshness, never admission."""
import argparse
from datetime import datetime, timezone
from http.client import HTTPException
import hashlib
import json
import os
import re
from urllib.error import URLError
from urllib.request import Request, build_opener

from dependency_json import loads as read_json
from dependency_registry import RejectRedirect

BLOG_URL = 'https://api.github.com/repos/rust-lang/blog.rust-lang.org/git/trees/main?recursive=1'
RUSTSEC_URL = 'https://api.github.com/repos/RustSec/advisory-db/contents/rust/std/CVE-2018-1000657.md?ref=main'
CONTENT_SHA = 'e4f472bdf8bdc5c038ed53dc94f654b3a81d445e'
RUSTSEC_SHA = '87c118e5fa34e3619983f20cd95ec4d856782ff3'
STD_BLOBS = {
    'Security-advisory-for-std.md': '993a8f4c1105711c993b983e4ef508440b5a56ac',
    'Rust-1.29.1.md': '332d67ff4fe3c3afc207d2ab56c2a6fc7112d2e3',
    'Security-advisory.md': 'c30e2e3d535b1ba74297b8d2b2e3e9c836bb120b',
    'Rust-1.34.2.md': '407af46b57f724d57cb430137d693be4c9f43ec5',
    'cve-2022-21658.md': 'd7bdc9256741ca8bc2b33ef8531dad041eae63f1',
    'Rust-1.58.1.md': 'f598132f8830e7e9acf0402520e31282ffb9c42e',
    'cve-2024-24576.md': 'a41bf7e130b6256225aabea8a620b0e3e0fc92ce',
    'cve-2024-43402.md': '7c65c3a7911f0ad49c61aff09835aca89a5466d2',
    'Rust-1.81.0.md': '904f24d8b478c43a5565e7f543dea87e42167ea8',
}
IDS = ('CVE-2018-1000657', 'CVE-2018-1000810', 'CVE-2019-12083',
       'CVE-2022-21658', 'CVE-2024-24576', 'CVE-2024-43402')
TARGETS = {'wasm32-unknown-unknown': 'wasm', 'x86_64-unknown-linux-gnu': 'linux',
           'x86_64-pc-windows-msvc': 'windows', 'x86_64-unknown-redox': 'redox',
           'x86_64-apple-darwin': 'macos'}
MAX_BYTES = 2 * 1024 * 1024
_VERSION = re.compile(r'1\.(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})\Z')
_SHA = re.compile(r'[a-f0-9]{40}\Z')


class FindingsRejected(ValueError):
    """No supported source/conditional assessment; never raw response text."""


def _require(value):
    if not value:
        raise FindingsRejected('Fixed std finding/source readiness rejected')


def classify(version, channel, target, macos_version=None):
    """Per-finding historical conditions, not a supported-component/install decision."""
    try:
        _require(type(version) is str and _VERSION.fullmatch(version)
                 and type(channel) is str and channel in ('stable', 'beta', 'nightly')
                 and type(target) is str and target in TARGETS)
        v = tuple(map(int, version.split('.'))); platform = TARGETS[target]
        macos = None
        if macos_version is not None:
            _require(platform == 'macos' and type(macos_version) is str
                     and re.fullmatch(r'(0|[1-9][0-9]{0,2})\.(0|[1-9][0-9]{0,2})', macos_version))
            macos = tuple(map(int, macos_version.split('.')))
        states = ['blocked-or-unresolved'] * 6
        if channel == 'stable':
            states[0] = ('not-applicable' if v < (1, 3, 0) else
                         'addressed' if v >= (1, 22, 0) else 'blocked-or-unresolved')
            states[1] = 'addressed' if v >= (1, 29, 1) else 'blocked-or-unresolved'
            states[2] = ('not-applicable' if v < (1, 34, 0) else
                         'addressed' if v >= (1, 34, 2) else 'blocked-or-unresolved')
            residual = platform == 'redox' or platform == 'macos' and (macos is None or macos < (10, 10))
            states[3] = 'addressed' if v >= (1, 58, 1) and not residual else 'blocked-or-unresolved'
            states[4] = ('not-applicable' if platform != 'windows' else
                         'addressed' if v >= (1, 77, 2) else 'blocked-or-unresolved')
            states[5] = ('not-applicable' if platform != 'windows' else
                         'addressed' if v >= (1, 81, 0) else 'blocked-or-unresolved')
        return [{'id': identifier, 'status': state} for identifier, state in zip(IDS, states)]
    except FindingsRejected:
        raise
    except (ValueError, TypeError, KeyError):
        raise FindingsRejected('Unsupported std finding assessment inputs') from None


def validate_sources(blog, rustsec):
    """Validate provider-declared current source identities, not new source bodies."""
    try:
        _require(type(blog) is dict and blog.get('truncated') is False
                 and type(blog.get('sha')) is str and _SHA.fullmatch(blog['sha']))
        rows = blog['tree']; _require(type(rows) is list and 0 < len(rows) <= 4096)
        by_path = {}
        for row in rows:
            _require(type(row) is dict)
            path, kind, mode, sha = (row.get(k) for k in ('path', 'type', 'mode', 'sha'))
            _require(type(path) is str and 0 < len(path.encode('utf-8')) <= 1024
                     and not any(ord(c) < 32 or ord(c) == 127 for c in path)
                     and '\\' not in path and all(p not in ('', '.', '..') for p in path.split('/'))
                     and path not in by_path and type(sha) is str and _SHA.fullmatch(sha))
            _require(kind in ('blob', 'tree', 'commit') and
                     mode in {'blob': ('100644', '100755', '120000'), 'tree': ('040000',), 'commit': ('160000',)}[kind])
            by_path[path] = row
        _require(by_path.get('content', {}).get('type') == 'tree'
                 and by_path['content']['sha'] == CONTENT_SHA)
        for path, sha in STD_BLOBS.items():
            row = by_path.get('content/' + path, {})
            _require(row.get('type') == 'blob' and row.get('mode') == '100644' and row.get('sha') == sha)
        _require(type(rustsec) is dict and rustsec.get('type') == 'file'
                 and rustsec.get('path') == 'rust/std/CVE-2018-1000657.md'
                 and rustsec.get('sha') == RUSTSEC_SHA)
        return {'content_tree_sha': CONTENT_SHA, 'std_blob_shas': dict(STD_BLOBS),
                'rustsec_record_sha': RUSTSEC_SHA, 'tree_entries': len(rows)}
    except FindingsRejected:
        raise
    except (ValueError, TypeError, KeyError, UnicodeError):
        raise FindingsRejected('Unsupported std source metadata') from None


def read_document(url):
    """Two fixed authenticated-or-public metadata reads; no retry or artifacts."""
    try:
        _require(type(url) is str and url in (BLOG_URL, RUSTSEC_URL))
        token = os.environ.get('GH_TOKEN', '')
        _require(not any(ord(c) < 33 or ord(c) == 127 for c in token))
        headers = {'Accept': 'application/vnd.github+json', 'Accept-Encoding': 'identity',
                   'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'Dungeon-Mastery-std-source-readiness'}
        if token: headers['Authorization'] = 'Bearer ' + token
        request = Request(url, headers=headers, method='GET')
        with build_opener(RejectRedirect()).open(request, timeout=15) as response:
            h = response.headers
            _require(response.status == 200 and response.geturl() == url
                     and all(len(h.get_all(n, [])) <= 1 for n in ('Content-Type', 'Content-Length', 'Content-Encoding'))
                     and len(h.get_all('Content-Type', [])) == 1 and h.get_all('Link') is None
                     and h.get_content_type() in ('application/json', 'application/vnd.github+json')
                     and h.get_content_charset() in (None, 'utf-8', 'utf8')
                     and h.get('Content-Encoding', 'identity').strip().lower() == 'identity')
            length = h.get('Content-Length')
            _require(length is None or re.fullmatch(r'[0-9]+', length) and int(length) <= MAX_BYTES)
            body = response.read(MAX_BYTES + 1)
            _require(type(body) is bytes and len(body) <= MAX_BYTES and (length is None or len(body) == int(length)))
            read_json(body)
            return body
    except FindingsRejected:
        raise
    except (OSError, ValueError, TypeError, KeyError, URLError, HTTPException, RecursionError):
        raise FindingsRejected('Std source metadata unavailable or unsupported') from None


def review():
    """Fresh fixed-candidate source readiness only; no saved report/clock input."""
    stage = 'finding conditions'
    try:
        started = datetime.now(timezone.utc)
        findings = classify('1.100.1', 'stable', 'wasm32-unknown-unknown')
        _require(len(findings) == 6 and all(f['status'] in ('addressed', 'not-applicable') for f in findings))
        stage = 'blog read'; blog = read_document(BLOG_URL)
        stage = 'RustSec read'; rustsec = read_document(RUSTSEC_URL)
        stage = 'source identities'; sources = validate_sources(read_json(blog), read_json(rustsec))
        stage = 'clock'; finished = datetime.now(timezone.utc); _require(finished >= started)
        return {'profile': 'fixed-std-findings-and-source-readiness-not-install-approval',
                'version': '1.100.1', 'channel': 'stable', 'target': 'wasm32-unknown-unknown',
                'started_at': started.isoformat(), 'checked_at': finished.isoformat(),
                'findings': findings, 'sources': sources,
                'source_responses': [{'endpoint': url, 'sha256': hashlib.sha256(body).hexdigest()}
                                     for url, body in ((BLOG_URL, blog), (RUSTSEC_URL, rustsec))]}
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        raise FindingsRejected('Std finding/source readiness rejected: ' + stage) from None


def main():
    parser = argparse.ArgumentParser(description=__doc__); parser.parse_args()
    try:
        print(json.dumps(review(), sort_keys=True)); return 0
    except FindingsRejected as error:
        print('BLOCKED: ' + str(error)); return 1


if __name__ == '__main__': raise SystemExit(main())
