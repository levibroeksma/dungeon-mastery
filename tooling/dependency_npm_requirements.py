"""Compare supplied stable versions only; never resolve a graph or permit install."""
from dependency_metadata import MetadataRejected, validate_exact_candidate

MAX_VERSION_LENGTH = 256
MAX_SAFE_INTEGER = 9007199254740991


class RequirementRejected(ValueError):
    """The requirement/candidate is outside this deliberately bounded profile."""


def _stable(value):
    if not isinstance(value, str) or len(value) > MAX_VERSION_LENGTH:
        raise RequirementRejected('Bounded stable version text required')
    try:
        validate_exact_candidate('npm-requirement', value)
    except MetadataRejected:
        raise RequirementRejected('Canonical full stable version required') from None
    if '-' in value or '+' in value:
        raise RequirementRejected('Prerelease/build versions are unsupported')
    parts = tuple(int(part) for part in value.split('.'))
    if any(part > MAX_SAFE_INTEGER for part in parts):
        raise RequirementRejected('Version component exceeds npm safe-integer limit')
    return parts


def matches_stable_requirement(requirement, selected):
    """Exact or full ^M.m.p requirement against an already exact stable candidate.

    Unsupported syntax rejects instead of guessing. False denotes a supported
    interval mismatch, never a request to select/install a replacement version.
    Comparison alone grants no admission; the gate requires its explicit validated profile.
    """
    if not isinstance(requirement, str):
        raise RequirementRejected('Explicit requirement text required')
    caret = requirement.startswith('^')
    minimum = _stable(requirement[1:] if caret else requirement)
    candidate = _stable(selected)
    if not caret:
        return candidate == minimum
    pivot = 0 if minimum[0] else 1 if minimum[1] else 2
    if minimum[pivot] == MAX_SAFE_INTEGER:
        raise RequirementRejected('Caret upper bound exceeds npm safe-integer limit')
    # Stable carets cannot change the first nonzero component or an earlier one.
    # For ^0.0.p this includes the patch, so only that stable patch can match.
    return candidate >= minimum and candidate[:pivot + 1] == minimum[:pivot + 1]


def matches_peer_requirement(requirement, selected):
    """Peer-only stable subset; no provider selection or install permission.

    Reuse exact/caret semantics. Add only literal *, >=M.m.p and <M for the
    observed Vue/Volar peers. Runtime requirements retain their stricter API.
    """
    if not isinstance(requirement, str) or len(requirement) > MAX_VERSION_LENGTH:
        raise RequirementRejected('Bounded peer requirement text required')
    candidate = _stable(selected)
    if requirement == '*':
        return True
    if requirement.startswith('>='):
        return candidate >= _stable(requirement[2:])
    if requirement.startswith('<'):
        return candidate[0] < _stable(requirement[1:] + '.0.0')[0]
    return matches_stable_requirement(requirement, selected)
