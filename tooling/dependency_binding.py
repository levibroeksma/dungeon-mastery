"""Compare present locked entries with registry declarations; never install approval."""
from dataclasses import dataclass

from dependency_metadata import (MetadataRejected, VersionMetadata, validate_check_clock,
                                 validate_publication_time)
from dependency_locks import (LockInventory, LockedEntry, DeclaredArtifact, LockRejected,
                              read_npm_lock, read_cargo_lock)
from dependency_graph import DeclaredNpmGraph, DeclaredCargoGraph, GraphRejected, inspect_npm_edges, inspect_cargo_edges
from dependency_registry import (RegistryEvidence, RegistryArtifactEvidence, RegistryRejected,
                                 fetch_declared_artifact, metadata_endpoint, NpmPackageEvidence,
                                 fetch_npm_declared_package, CargoPackageEvidence,
                                 fetch_cargo_declared_package)


class BindingRejected(ValueError):
    """No successful complete comparison exists for the supplied locked inputs."""


@dataclass(frozen=True)
class CheckedLockEntry:
    entry: LockedEntry
    evidence: RegistryArtifactEvidence


@dataclass(frozen=True)
class RegistryBinding:
    inventory: LockInventory
    entries: tuple


def _require(value, message):
    if not value:
        raise BindingRejected(message)


def inspect_locked_registry(ecosystem, manifest, lock, *, lookup=None):
    """Fresh default lookup; injected lookup is a test seam, not stored approval.

    Examines every present location, not resolution/graph completeness. No
    artifact bytes are fetched or verified and no installer is called.
    """
    try:
        _require(isinstance(ecosystem, str) and ecosystem in ('npm', 'cargo'),
                 'Unsupported locked ecosystem')
        parser = read_npm_lock if ecosystem == 'npm' else read_cargo_lock
        inventory = parser(manifest, lock)
        _require(lookup is None or callable(lookup), 'Registry lookup must be callable')
        fetch = fetch_declared_artifact if lookup is None else lookup
        origin = 'https://registry.npmjs.org' if ecosystem == 'npm' else 'https://crates.io'
        seen, checked = {}, []
        for entry in inventory.records:
            key = (entry.package, entry.version)
            if key not in seen:
                seen[key] = fetch(ecosystem, *key)
            evidence = seen[key]
            _require(isinstance(evidence, RegistryArtifactEvidence)
                     and isinstance(evidence.registry, RegistryEvidence)
                     and isinstance(evidence.registry.metadata, VersionMetadata)
                     and isinstance(evidence.artifact, DeclaredArtifact), 'Invalid registry evidence')
            _require(evidence.registry.endpoint == metadata_endpoint(ecosystem, *key),
                     'Registry metadata endpoint mismatch')
            metadata = evidence.registry.metadata
            _require((metadata.ecosystem, metadata.package, metadata.version, metadata.registry_url)
                     == (ecosystem, entry.package, entry.version, origin), 'Registry identity mismatch')
            retrieved = validate_check_clock(evidence.registry.retrieved_at)
            _require(validate_check_clock(metadata.checked_at) == retrieved, 'Registry clock mismatch')
            published = validate_check_clock(metadata.published_at)
            validate_publication_time(published.isoformat(), retrieved)
            _require((evidence.artifact.source, evidence.artifact.integrity)
                     == (entry.source, entry.declared_integrity), 'Registry and locked declarations differ')
            checked.append(CheckedLockEntry(entry, evidence))
        return RegistryBinding(inventory, tuple(checked))
    except BindingRejected:
        raise
    except (LockRejected, RegistryRejected, MetadataRejected):
        raise BindingRejected('Locked registry comparison unavailable or rejected') from None


@dataclass(frozen=True)
class NpmRegistryGraph:
    graph: DeclaredNpmGraph
    registry: RegistryBinding


def inspect_npm_registry_graph(manifest, lock, *, lookup=None, runtime_caret=False, runtime_peers=False):
    """Fresh npm graph/declaration evidence, never installation approval."""
    try:
        _require(type(runtime_caret) is bool and type(runtime_peers) is bool
                 and (not runtime_peers or runtime_caret), 'Explicit npm requirement profile required')
        graph = inspect_npm_edges(manifest, lock, runtime_caret=runtime_caret, runtime_peers=runtime_peers)
        _require(lookup is None or callable(lookup), 'Registry lookup must be callable')
        packages = {}

        def declarations(ecosystem, name, version):
            if lookup is None:
                record = fetch_npm_declared_package(name, version, runtime_caret=runtime_caret, runtime_peers=runtime_peers)
            else:
                record = (lookup(ecosystem, name, version, npm_runtime_caret=True, npm_runtime_peers=True) if runtime_peers
                          else lookup(ecosystem, name, version, npm_runtime_caret=True) if runtime_caret
                          else lookup(ecosystem, name, version))
            _require(isinstance(record, NpmPackageEvidence), 'Invalid npm package evidence')
            packages[(name, version)] = record
            return record.declaration

        registry = inspect_locked_registry('npm', manifest, lock, lookup=declarations)
        _require(graph.inventory == registry.inventory, 'Graph and registry inputs differ')
        declarations = dict(graph.declarations)
        expected = {checked.entry: declarations[checked.entry.location] for checked in registry.entries}
        _require_matching_registry_edges(registry, packages, expected)
        peers = dict(graph.peer_declarations)
        for checked in registry.entries:
            entry = checked.entry
            actual = packages[(entry.package, entry.version)].peers
            _require(isinstance(actual, tuple) and actual == peers.get(entry.location, ()),
                     'Registry and locked peer declarations differ')
        return NpmRegistryGraph(graph, registry)
    except BindingRejected:
        raise
    except (GraphRejected, RegistryRejected):
        raise BindingRejected('npm registry graph unavailable or rejected') from None


def _require_matching_registry_edges(registry, packages, expected):
    for checked in registry.entries:
        entry = checked.entry
        declared = packages[(entry.package, entry.version)].dependencies
        _require(isinstance(declared, tuple) and declared == tuple(sorted(expected[entry])),
                 'Registry and locked dependency edges differ')


@dataclass(frozen=True)
class CargoRegistryGraph:
    graph: DeclaredCargoGraph
    registry: RegistryBinding


def inspect_cargo_registry_graph(manifest, lock, *, lookup=None):
    """Fresh canonical Cargo declaration correlation, never installation approval."""
    try:
        graph = inspect_cargo_edges(manifest, lock)
        _require(lookup is None or callable(lookup), 'Registry lookup must be callable')
        packages = {}

        def declarations(ecosystem, name, version):
            record = (fetch_cargo_declared_package(name, version) if lookup is None
                      else lookup(ecosystem, name, version))
            _require(isinstance(record, CargoPackageEvidence), 'Invalid Cargo package evidence')
            packages[(name, version)] = record
            return record.declaration

        registry = inspect_locked_registry('cargo', manifest, lock, lookup=declarations)
        _require(graph.inventory == registry.inventory, 'Graph and registry inputs differ')
        outgoing = {node: set() for node in graph.nodes}
        for parent, child in graph.edges:
            outgoing[parent].add(child)
        expected = {}
        for checked in registry.entries:
            entry = checked.entry
            key = (entry.package, entry.version)
            record = packages[key]
            _require(type(record.version_id) is int and record.version_id > 0
                     and record.dependency_endpoint == metadata_endpoint('cargo', *key) + '/dependencies',
                     'Cargo dependency identity/endpoint mismatch')
            retrieved = validate_check_clock(record.dependencies_retrieved_at)
            _require(retrieved >= validate_check_clock(checked.evidence.registry.retrieved_at),
                     'Cargo dependency clock mismatch')
            expected[entry] = outgoing[key]
        _require_matching_registry_edges(registry, packages, expected)
        return CargoRegistryGraph(graph, registry)
    except BindingRejected:
        raise
    except (GraphRejected, RegistryRejected, MetadataRejected):
        raise BindingRejected('Cargo registry graph unavailable or rejected') from None
