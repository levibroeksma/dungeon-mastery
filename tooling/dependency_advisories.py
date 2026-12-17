"""Bounded GitHub global advisory lookup, not safety or installation approval.

Exact-version matching relies on GitHub's affects filter, not a local semver
parser. All returned active findings block the caller, including unknown severity.
"""
from datetime import datetime, timezone
from http.client import HTTPException
import os
import re
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, build_opener

from dependency_json import loads as read_json
from dependency_metadata import validate_check_clock
from dependency_registry import RejectRedirect, metadata_endpoint

MAX_BYTES = 2 * 1024 * 1024
TIMEOUT = 15  # Socket timeout; not an overall lookup deadline.
KINDS = ('reviewed', 'unreviewed', 'malware')
SEVERITIES = ('unknown', 'low', 'medium', 'high', 'critical')


class AdvisoryRejected(ValueError):
    """No complete supported advisory result is available; messages are fixed."""


def _require(value, message):
    if not value:
        raise AdvisoryRejected(message)


def _now():
    return datetime.now(timezone.utc)


def _read(endpoint, token):
    headers = {'Accept': 'application/vnd.github+json', 'Accept-Encoding': 'identity',
               'X-GitHub-Api-Version': '2022-11-28',
               'User-Agent': 'Dungeon-Mastery-dependency-advisories'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    request = Request(endpoint, headers=headers, method='GET')
    # Defaults preserve system TLS verification and inherited proxy/CA behavior.
    with build_opener(RejectRedirect()).open(request, timeout=TIMEOUT) as response:
        _require(response.status == 200 and response.geturl() == endpoint,
                 'Unexpected advisory status or endpoint')
        h = response.headers
        _require(h.get_all('Link') is None, 'Advisory pagination unsupported')
        _require(h.get_content_type() in ('application/json', 'application/vnd.github+json')
                 and h.get_content_charset() in (None, 'utf-8', 'utf8'),
                 'Unsupported advisory media type or charset')
        _require(h.get('Content-Encoding', 'identity').strip().lower() == 'identity',
                 'Encoded advisory response unsupported')
        for name in ('Content-Length', 'Content-Encoding', 'Content-Type'):
            _require(len(h.get_all(name, [])) <= 1, 'Duplicate advisory response header')
        length = h.get('Content-Length')
        _require(length is None or (re.fullmatch(r'[0-9]+', length) and int(length) <= MAX_BYTES),
                 'Invalid advisory response length')
        body = response.read(MAX_BYTES + 1)
        _require(type(body) is bytes and len(body) <= MAX_BYTES
                 and (length is None or len(body) == int(length)), 'Advisory response length mismatch')
    rows = read_json(body)
    _require(isinstance(rows, list) and len(rows) < 100, 'Advisory array missing or pagination unsupported')
    return rows


def _withdrawn(value, checked):
    if value is None:
        return False
    _require(isinstance(value, str) and re.fullmatch(
        r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?Z', value),
        'Malformed advisory withdrawal timestamp')
    instant = validate_check_clock(datetime.fromisoformat(value.replace('Z', '+00:00')))
    _require(instant <= checked, 'Advisory withdrawal timestamp is in the future')
    return True


def _finding(row, kind, ecosystem, package, checked):
    _require(isinstance(row, dict), 'Malformed advisory record')
    identifier, severity = row.get('ghsa_id'), row.get('severity')
    _require(isinstance(identifier, str) and re.fullmatch(r'GHSA-[a-z0-9]{4}(?:-[a-z0-9]{4}){2}', identifier),
             'Malformed advisory identifier')
    _require(row.get('type') == kind and severity in SEVERITIES, 'Advisory type or severity mismatch')
    _require('withdrawn_at' in row, 'Advisory withdrawal state missing')
    vulnerabilities = row.get('vulnerabilities')
    _require(isinstance(vulnerabilities, list) and bool(vulnerabilities), 'Advisory association missing')
    associated = False
    for vulnerability in vulnerabilities:
        _require(isinstance(vulnerability, dict) and isinstance(vulnerability.get('package'), dict),
                 'Malformed advisory package association')
        identity = vulnerability['package']
        _require(all(isinstance(identity.get(k), str) and identity[k] for k in ('ecosystem', 'name'))
                 and isinstance(vulnerability.get('vulnerable_version_range'), str)
                 and bool(vulnerability['vulnerable_version_range']), 'Malformed advisory vulnerability')
        associated |= identity['ecosystem'] == ecosystem and identity['name'] == package
    _require(associated, 'Advisory candidate association mismatch')
    # GitHub can return withdrawn rows despite is_withdrawn=false; never count
    # them active, but malformed/unknown withdrawal evidence cannot become empty.
    return None if _withdrawn(row['withdrawn_at'], checked) else {
        'id': identifier, 'severity': severity, 'type': kind}


def fetch_advisories(ecosystem, package, version):
    """Return all active selected-version findings from three bounded queries.

    cargo/rust query GitHub's rust ecosystem; the report retains caller ecosystem.
    Missing GH_TOKEN uses public anonymous reads by design. Supplied credentials
    are used unchanged for the lookup; an auth failure never retries anonymously.
    """
    try:
        _require(isinstance(ecosystem, str) and ecosystem in ('npm', 'cargo', 'rust'),
                 'Unsupported advisory ecosystem')
        metadata_endpoint('npm' if ecosystem == 'npm' else 'cargo', package, version)
        source_ecosystem = 'npm' if ecosystem == 'npm' else 'rust'
        token = os.environ.get('GH_TOKEN', '')
        _require(not any(ord(c) < 33 or ord(c) == 127 for c in token), 'Malformed advisory credential')
        checked = validate_check_clock(_now())
        endpoints, findings, seen = [], [], set()
        for kind in KINDS:
            endpoint = 'https://api.github.com/advisories?' + urlencode({
                'ecosystem': source_ecosystem, 'affects': package + '@' + version,
                'is_withdrawn': 'false', 'type': kind, 'per_page': '100'})
            rows = _read(endpoint, token)
            retrieved = validate_check_clock(_now())
            _require(retrieved >= checked, 'Advisory lookup clock moved backward')
            checked = retrieved
            endpoints.append(endpoint)
            for row in rows:
                finding = _finding(row, kind, source_ecosystem, package, checked)
                identifier = row['ghsa_id']
                _require(identifier not in seen, 'Duplicate advisory identifier')
                seen.add(identifier)
                if finding is not None:
                    findings.append(finding)
        return {'ecosystem': ecosystem, 'package': package, 'version': version,
                'endpoints': endpoints, 'checked_at': checked.isoformat(),
                'findings': sorted(findings, key=lambda row: (row['id'], row['type']))}
    except AdvisoryRejected:
        raise
    except (OSError, URLError, HTTPException, ValueError, TypeError, KeyError, RecursionError, OverflowError):
        raise AdvisoryRejected('Advisory metadata unavailable or malformed') from None
