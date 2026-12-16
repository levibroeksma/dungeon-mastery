"""Pure selected-version metadata checks; never an installation permit.

Caller-supplied origins/documents are not transport/provenance evidence. This
module cannot discover omitted dependencies or validate a complete lock graph.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import re
from urllib.parse import urlsplit


class MetadataRejected(ValueError):
    """Selected candidate lacks the specific metadata evidence checked here."""


@dataclass(frozen=True)
class Candidate:
    ecosystem: str
    package: str
    version: str
    registry_url: str
    document: object


@dataclass(frozen=True)
class VersionMetadata:
    ecosystem: str
    package: str
    version: str
    registry_url: str
    published_at: datetime
    checked_at: datetime


_NUMBER = r'(?:0|[1-9][0-9]*)'
_PRE = r'(?:0|[1-9][0-9]*|[0-9A-Za-z-]*[A-Za-z-][0-9A-Za-z-]*)'
_VERSION = re.compile(rf'{_NUMBER}\.{_NUMBER}\.{_NUMBER}(?:-{_PRE}(?:\.{_PRE})*)?'
                      r'(?:\+[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?\Z')
_TIMESTAMP = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}'
                        r'(?:\.[0-9]{1,6})?(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])\Z')


def _require(condition, message):
    if not condition:
        raise MetadataRejected(message)


def _object(value):
    _require(isinstance(value, dict), 'Registry response shape is invalid')
    return value


def validate_exact_candidate(package, version):
    """Validate identifiers only; no existence or install authorization proof."""
    _require(isinstance(package, str) and bool(package) and package == package.strip()
             and not any(ord(c) < 32 or ord(c) == 127 for c in package),
             'Exact package name required')
    _require(isinstance(version, str) and _VERSION.fullmatch(version),
             'Exact semantic version required')


def _origin(value, host):
    _require(isinstance(value, str), 'Canonical declared registry origin required')
    try:
        parsed = urlsplit(value)
    except ValueError:
        raise MetadataRejected('Canonical declared registry origin required') from None
    _require(parsed.scheme == 'https' and parsed.netloc == host
             and parsed.path in ('', '/') and not parsed.query and not parsed.fragment
             and value in ('https://' + host, 'https://' + host + '/'),
             'Canonical declared registry origin required')
    return 'https://' + host


def validate_check_clock(value):
    """Normalize a supplied aware check instant; does not attest clock accuracy."""
    _require(isinstance(value, datetime) and value.tzinfo is not None
             and value.utcoffset() is not None, 'Timezone-aware check clock required')
    try:
        return value.astimezone(timezone.utc)
    except (ValueError, OverflowError):
        raise MetadataRejected('Check clock cannot be represented as UTC') from None


def validate_publication_time(value, checked_at):
    """Validate a timestamp and 48-hour age against a supplied aware clock."""
    _require(isinstance(value, str) and _TIMESTAMP.fullmatch(value),
             'Explicit publication timestamp required')
    _require(not value.endswith('-00:00'), 'Publication timezone offset is unknown')
    try:
        published = datetime.fromisoformat(value.replace('Z', '+00:00')).astimezone(timezone.utc)
    except (ValueError, OverflowError):
        raise MetadataRejected('Publication timestamp is malformed') from None
    _require(published <= checked_at, 'Publication timestamp is in the future')
    _require(checked_at - published >= timedelta(hours=48),
             'Selected version is younger than 48 elapsed hours')
    return published


def validate_npm_version(document, *, package, version, registry_url, checked_at):
    """Read one exact npm packument version/time entry; no network or install."""
    validate_exact_candidate(package, version)
    origin = _origin(registry_url, 'registry.npmjs.org')
    checked = validate_check_clock(checked_at)
    data = _object(document)
    _require(data.get('name') == package, 'npm package name mismatch')
    record = _object(_object(data.get('versions')).get(version))
    _require(record.get('name') == package and record.get('version') == version,
             'npm version identity mismatch')
    published = validate_publication_time(_object(data.get('time')).get(version), checked)
    return VersionMetadata('npm', package, version, origin, published, checked)


def validate_cargo_version(document, *, package, version, registry_url, checked_at):
    """Read the crates.io version endpoint's version record, not crate updates."""
    validate_exact_candidate(package, version)
    origin = _origin(registry_url, 'crates.io')
    checked = validate_check_clock(checked_at)
    record = _object(_object(document).get('version'))
    _require(record.get('crate') == package and record.get('num') == version,
             'Cargo version identity mismatch')
    _require(record.get('yanked') is False, 'Cargo version is yanked or state unknown')
    published = validate_publication_time(record.get('created_at'), checked)
    return VersionMetadata('cargo', package, version, origin, published, checked)


def validate_selected_versions(candidates, *, checked_at):
    """Check every supplied entry. This does not assert that none were omitted."""
    checked = validate_check_clock(checked_at)
    _require(isinstance(candidates, (list, tuple)) and bool(candidates),
             'Nonempty selected candidate set required')
    validators = {'npm': validate_npm_version, 'cargo': validate_cargo_version}
    records = []
    for candidate in candidates:
        _require(isinstance(candidate, Candidate), 'Selected candidate shape is invalid')
        _require(isinstance(candidate.ecosystem, str) and candidate.ecosystem in validators,
                 'Unsupported candidate ecosystem')
        records.append(validators[candidate.ecosystem](
            candidate.document, package=candidate.package, version=candidate.version,
            registry_url=candidate.registry_url, checked_at=checked))
    return tuple(records)
