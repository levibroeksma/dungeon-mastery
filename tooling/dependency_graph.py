"""Check declared Cargo lock edges only; never resolution or install approval."""
from dataclasses import dataclass
import tomllib

from dependency_locks import LockInventory, LockRejected, read_cargo_lock
from dependency_metadata import MetadataRejected, validate_exact_candidate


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


def _root_pins(manifest):
    _require(not any(k in manifest for k in ('features', 'target')),
             'Cargo feature/target selection unsupported')
    pins = set()
    for scope in ('dependencies', 'dev-dependencies', 'build-dependencies'):
        for name, declaration in manifest.get(scope, {}).items():
            if isinstance(declaration, dict):
                _require(declaration.keys() == {'version'}, 'Cargo dependency options unsupported')
                declaration = declaration['version']
            _require(isinstance(declaration, str) and declaration.startswith('='),
                     'Cargo root dependencies require exact pins')
            version = declaration[1:]
            validate_exact_candidate(name, version)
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
        _require(outgoing[root] == _root_pins(m), 'Cargo root pins and edges differ')
        reached, pending = set(), [root]
        while pending:
            node = pending.pop()
            if node not in reached:
                reached.add(node)
                pending.extend(outgoing[node] - reached)
        _require(reached == nodes, 'Unreachable Cargo locked entries')
        return DeclaredCargoGraph(inventory, root, tuple(sorted(nodes)), tuple(sorted(edges)))
    except GraphRejected:
        raise
    except (LockRejected, MetadataRejected, ValueError, UnicodeError, RecursionError):
        raise GraphRejected('Cargo declared graph malformed or unsupported') from None
