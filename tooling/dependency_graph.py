"""Check declared lock edges only; never resolution or install approval."""
from dataclasses import dataclass
import tomllib

from dependency_locks import LockInventory, LockRejected, read_cargo_lock, read_npm_lock
from dependency_json import loads as read_json
from dependency_metadata import MetadataRejected, validate_exact_candidate
from dependency_npm_requirements import RequirementRejected, matches_stable_requirement, matches_peer_requirement
from dependency_npm_peers import PeerRejected, read_npm_peers


class GraphRejected(ValueError):
    """The supplied declared graph is unsupported or structurally inconsistent."""


@dataclass(frozen=True)
class DeclaredCargoGraph:
    inventory: LockInventory
    root: tuple
    nodes: tuple
    edges: tuple


def _require(condition, message):
    if not condition:
        raise GraphRejected(message)


def _require_reachable(root, outgoing):
    reached, pending = set(), [root]
    while pending:
        node = pending.pop()
        if node not in reached:
            reached.add(node)
            pending.extend(outgoing[node] - reached)
    _require(reached == set(outgoing), 'Unreachable locked entries')


def read_cargo_exact_pin(name, requirement):
    """Pure explicit Cargo pin check shared by local and registry declarations."""
    _require(isinstance(requirement, str) and requirement.startswith('='),
             'Cargo dependencies require exact pins')
    version = requirement[1:]
    validate_exact_candidate(name, version)
    return version


def read_cargo_exact_pins(manifest):
    """Supported exact declaration union; no native resolution or execution."""
    _require(isinstance(manifest, dict), 'Expected Cargo declaration object')
    _require(not any(k in manifest for k in ('features', 'target')),
             'Cargo feature/target selection unsupported')
    pins = set()
    for scope in ('dependencies', 'dev-dependencies', 'build-dependencies'):
        declarations = manifest.get(scope, {})
        _require(isinstance(declarations, dict), 'Malformed Cargo dependency declarations')
        for name, declaration in declarations.items():
            if isinstance(declaration, dict):
                _require(declaration.keys() == {'version'}, 'Cargo dependency options unsupported')
                declaration = declaration['version']
            version = read_cargo_exact_pin(name, declaration)
            pins.add((name, version))
    return pins


def _resolve(reference, nodes, by_name):
    _require(isinstance(reference, str), 'Malformed Cargo edge reference')
    parts = reference.split(' ')
    _require(len(parts) in (1, 2) and all(parts), 'Unsupported Cargo edge reference')
    if len(parts) == 2:
        node = tuple(parts)
        _require(node in nodes, 'Missing Cargo edge version')
        return node
    matches = by_name.get(parts[0], ())
    _require(len(matches) == 1, 'Missing or ambiguous Cargo edge')
    return matches[0]


def inspect_cargo_edges(manifest, lock):
    """Immutable input-bound declared structure; does not authenticate omitted edges."""
    try:
        inventory = read_cargo_lock(manifest, lock)
        m, data = tomllib.loads(manifest.decode('utf-8')), tomllib.loads(lock.decode('utf-8'))
        root = (m['package']['name'], m['package']['version'])
        entries = data['package']
        nodes = {(entry['name'], entry['version']) for entry in entries}
        _require(len(nodes) == len(entries), 'Duplicate Cargo graph node')
        by_name = {}
        for node in nodes:
            by_name.setdefault(node[0], []).append(node)
        edges, outgoing = set(), {node: set() for node in nodes}
        for entry in entries:
            parent = (entry['name'], entry['version'])
            references = entry.get('dependencies', [])
            _require(isinstance(references, list), 'Malformed Cargo dependency list')
            for reference in references:
                child = _resolve(reference, nodes, by_name)
                edge = (parent, child)
                _require(edge not in edges, 'Duplicate Cargo edge')
                edges.add(edge)
                outgoing[parent].add(child)
        _require(outgoing[root] == read_cargo_exact_pins(m), 'Cargo root pins and edges differ')
        _require_reachable(root, outgoing)
        return DeclaredCargoGraph(inventory, root, tuple(sorted(nodes)), tuple(sorted(edges)))
    except GraphRejected:
        raise
    except (LockRejected, MetadataRejected, ValueError, UnicodeError, RecursionError):
        raise GraphRejected('Cargo declared graph malformed or unsupported') from None


@dataclass(frozen=True)
class DeclaredNpmGraph:
    inventory: LockInventory
    root: tuple
    nodes: tuple
    edges: tuple
    declarations: tuple = ()
    peer_declarations: tuple = ()
    peer_edges: tuple = ()


def read_npm_requirements(entry, *, include_dev=True, runtime_caret=False, runtime_peers=False):
    """Select root dev edges only; installed packages exclude their publisher tools.

    Runtime carets are explicit and installed-only; root pins stay exact.
    This pure declaration check is not registry authenticity or install proof.
    """
    _require(isinstance(entry, dict), 'Expected npm declaration object')
    _require(all(type(value) is bool for value in (include_dev, runtime_caret, runtime_peers))
             and (not runtime_peers or runtime_caret), 'Explicit npm root/installed profile required')
    unsupported = ('bundleDependencies', 'bundledDependencies', 'workspaces')
    if not runtime_peers or include_dev:
        unsupported += ('peerDependencies', 'peerDependenciesMeta')
    _require(not any(key in entry for key in unsupported), 'Unsupported npm edge semantics')
    if runtime_peers and not include_dev:
        try:
            read_npm_peers(entry)
        except PeerRejected:
            raise GraphRejected('Unsupported npm peer declaration') from None
    if 'overrides' in entry:
        _require(not include_dev, 'Root npm overrides unsupported')
        overrides = entry['overrides']
        _require(isinstance(overrides, dict)
                 and all(isinstance(key, str) and key for key in overrides),
                 'Malformed unselected npm overrides')
        # Installed publishers' overrides do not affect npm tree resolution.
        # The existing root/installed context also controls dev edge selection.
    pins = {}
    for group in ('dependencies', 'devDependencies', 'optionalDependencies'):
        declarations = entry.get(group, {})
        _require(isinstance(declarations, dict), 'Malformed npm edge declarations')
        _require(not runtime_caret or group != 'optionalDependencies' or not declarations,
                 'Optional npm requirements unsupported in caret mode')
        if group == 'devDependencies' and not include_dev:
            _require(all(isinstance(name, str) and name and isinstance(value, str) and value
                         for name, value in declarations.items()), 'Malformed unselected npm dev declarations')
            continue
        for name, version in declarations.items():
            if runtime_caret and not include_dev and isinstance(version, str) and version.startswith('^'):
                validate_exact_candidate(name, version[1:])
                try:
                    _require(matches_stable_requirement(version, version[1:]), 'Unsupported npm caret')
                except RequirementRejected:
                    raise GraphRejected('Unsupported npm runtime requirement') from None
            else:
                validate_exact_candidate(name, version)
            _require(name not in pins or pins[name] == version, 'Conflicting npm exact pins')
            pins[name] = version
    return pins


def read_npm_exact_pins(entry, *, include_dev=True):
    """Legacy exact-only interface; caret support is never implicit."""
    return read_npm_requirements(entry, include_dev=include_dev)


def _npm_container(location):
    return location.rsplit('/node_modules/', 1)[0] if '/node_modules/' in location else ''


def _npm_target(parent, name, records, *, required=True):
    while True:
        location = (parent + '/' if parent else '') + 'node_modules/' + name
        if location in records:
            return records[location]
        if not parent:
            _require(not required, 'Missing npm locked edge')
            return None
        parent = _npm_container(parent)


def inspect_npm_edges(manifest, lock, *, runtime_caret=False, runtime_peers=False):
    """Check supplied nearest candidates; never select versions or permit install."""
    try:
        _require(type(runtime_caret) is bool and type(runtime_peers) is bool
                 and (not runtime_peers or runtime_caret), 'Explicit npm requirement profile required')
        inventory = read_npm_lock(manifest, lock)
        # The shared reader has already checked byte bounds, JSON keys and source syntax.
        m, data = read_json(manifest), read_json(lock)
        read_npm_exact_pins(m)
        root = ('', m.get('name'), m.get('version'))
        validate_exact_candidate(root[1], root[2])
        records = {record.location: record for record in inventory.records}
        edges, declarations = set(), []
        peer_edges, peer_declarations = set(), []
        for parent, entry in data['packages'].items():
            requirements = read_npm_requirements(entry, include_dev=(parent == ''),
                                                 runtime_caret=runtime_caret, runtime_peers=runtime_peers)
            declarations.append((parent, tuple(sorted(requirements.items()))))
            for name, version in requirements.items():
                target = _npm_target(parent, name, records)
                matches = (matches_stable_requirement(version, target.version)
                           if version.startswith('^') else target.version == version)
                _require(target.package == name and matches, 'Nearest npm locked candidate differs')
                edges.add((parent, target.location))
            if runtime_peers:
                peers = read_npm_peers(entry) if parent else ()
                peer_declarations.append((parent, peers))
                for name, requirement, optional in peers:
                    _require(parent + '/node_modules/' + name not in records,
                             'Peer provider inside dependent is unsupported')
                    target = _npm_target(_npm_container(parent), name, records, required=False)
                    if target is None:
                        _require(optional, 'Missing required npm peer provider')
                        continue
                    _require(target.package == name and matches_peer_requirement(requirement, target.version),
                             'Nearest npm peer provider differs')
                    peer_edges.add((parent, target.location))
        edges.update(peer_edges)
        outgoing = {location: set() for location in data['packages']}
        for parent, child in edges:
            outgoing[parent].add(child)
        _require_reachable('', outgoing)
        nodes = (root, *sorted((r.location, r.package, r.version) for r in inventory.records))
        return DeclaredNpmGraph(inventory, root, nodes, tuple(sorted(edges)), tuple(sorted(declarations)),
                                tuple(sorted(peer_declarations)), tuple(sorted(peer_edges)))
    except GraphRejected:
        raise
    except (LockRejected, MetadataRejected, RequirementRejected, PeerRejected, ValueError, UnicodeError, RecursionError):
        raise GraphRejected('npm declared graph malformed or unsupported') from None
