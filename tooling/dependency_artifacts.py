"""Match bounded supplied bytes to a declaration; never download or install."""
import base64
from dataclasses import dataclass
import hashlib
import hmac

from dependency_locks import DeclaredArtifact, LockRejected, validate_declared_artifact

MAX_ARTIFACT_BYTES = 16 * 1024 * 1024


class ArtifactRejected(ValueError):
    """Supplied bytes/declaration cannot establish a supported checksum match."""


@dataclass(frozen=True)
class ArtifactByteMatch:
    ecosystem: str
    package: str
    version: str
    declaration: DeclaredArtifact
    byte_count: int
    sha256: str


def _require(condition, message):
    if not condition:
        raise ArtifactRejected(message)


def match_artifact_bytes(ecosystem, package, version, source, integrity, body):
    """Pure checksum equality for exact immutable inputs, not trusted provenance.

    A successful result does not validate archive contents or authorize any
    download, extraction, execution, installation or evidence-cache reuse.
    """
    _require(type(body) is bytes and len(body) <= MAX_ARTIFACT_BYTES,
             'Artifact input must be bounded immutable bytes')
    _require(all(type(value) is str for value in (ecosystem, package, version, source, integrity)),
             'Candidate and declaration must be plain strings')
    try:
        declaration = validate_declared_artifact(ecosystem, package, version, source, integrity)
    except LockRejected:
        raise ArtifactRejected('Artifact declaration malformed or unsupported') from None
    sha256 = hashlib.sha256(body).hexdigest()
    actual = ('sha512-' + base64.b64encode(hashlib.sha512(body).digest()).decode('ascii')
              if ecosystem == 'npm' else sha256)
    _require(hmac.compare_digest(actual, declaration.integrity), 'Artifact checksum mismatch')
    return ArtifactByteMatch(ecosystem, package, version, declaration, len(body), sha256)
