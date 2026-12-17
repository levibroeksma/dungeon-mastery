"""Read explicit installed peer declarations only, never graph/install approval."""
from dependency_locks import LockRejected, validate_npm_name
from dependency_npm_requirements import RequirementRejected, matches_peer_requirement


class PeerRejected(ValueError):
    """Unsupported peer declaration or optional metadata."""


def _require(condition, message):
    if not condition:
        raise PeerRejected(message)


def read_npm_peers(entry):
    """Return sorted (name, raw requirement, optional) tuples; preserve absences.

    Root declarations remain forbidden by the caller's root/installed profile.
    Optional peers are constraints when present, not permission to install one.
    """
    try:
        _require(isinstance(entry, dict), 'Expected installed npm declaration object')
        peers = entry.get('peerDependencies', {})
        meta = entry.get('peerDependenciesMeta', {})
        _require(isinstance(peers, dict) and isinstance(meta, dict), 'Malformed npm peer maps')
        _require(meta.keys() <= peers.keys(), 'Metadata for undeclared npm peer')
        result = []
        for name, requirement in peers.items():
            validate_npm_name(name)
            # Validate the syntax even for absent optional peers. The boolean
            # result against this synthetic candidate does not select a provider.
            matches_peer_requirement(requirement, '0.0.0')
            optional = False
            if name in meta:
                value = meta[name]
                _require(isinstance(value, dict) and value.keys() == {'optional'}
                         and type(value['optional']) is bool, 'Unsupported npm peer metadata')
                optional = value['optional']
            result.append((name, requirement, optional))
        return tuple(sorted(result))
    except PeerRejected:
        raise
    except (LockRejected, RequirementRejected, TypeError, ValueError):
        raise PeerRejected('Unsupported npm peer declaration') from None
