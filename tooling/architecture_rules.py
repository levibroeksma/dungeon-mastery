"""Pure, bounded architecture checks over inventoried parser/manifest evidence.

No source execution, dependency resolution, installation authority, semantic API
approval or transitive external-package safety claim is supplied by this module.
"""

import posixpath
import tomllib
from collections import defaultdict


SOURCE_ROOT = "apps/web/src/"
PROVIDERS = frozenset({"worker", "worker-sys", "worker-macros", "sqlx", "sqlx-core",
                       "tokio-postgres", "postgres", "postgres-types", "reqwest",
                       "hyper", "axum", "neon", "neon-client", "tokio", "tower"})
DEPENDENCY_SECTIONS = ("dependencies", "dev-dependencies", "build-dependencies")
LEGACY_DEPENDENCY_SECTIONS = frozenset({"dev_dependencies", "build_dependencies"})


def _finding(findings, reason, path, target=""):
    findings.append({"reason": reason, "path": path, "target": target})


def _finish(result, edges):
    result["edges"] = [list(edge) for edge in sorted(edges)]
    result["findings"] = sorted(result["findings"],
                                key=lambda f: (f["path"], f["reason"], f["target"]))
    return result


def _cycles(edges, findings):
    """Find deterministic DFS back edges without relying on recursion depth."""
    graph = defaultdict(set)
    for source, target in edges:
        graph[source].add(target)
    state = {}
    for root in sorted(graph):
        if state.get(root):
            continue
        state[root] = 1
        stack = [(root, iter(sorted(graph[root])))]
        while stack:
            node, children = stack[-1]
            target = next(children, None)
            if target is None:
                state[node] = 2
                stack.pop()
            elif state.get(target) == 1:
                _finding(findings, "dependency-cycle", node, target)
            elif not state.get(target):
                state[target] = 1
                stack.append((target, iter(sorted(graph.get(target, ())))))


def _relative_path(path):
    return (isinstance(path, str) and bool(path) and "\\" not in path
            and not path.startswith("/") and posixpath.normpath(path) == path
            and not path.startswith("../"))


def _scope(path):
    parts = path.removeprefix(SOURCE_ROOT).split("/")
    if len(parts) >= 3 and parts[0] == "domains" and parts[1]:
        return "domain", parts[1]
    if len(parts) >= 2 and parts[0] in {"shared", "design-system", "pages", "layouts"}:
        return parts[0], ""
    return "unsupported", ""


def _frontend_allowed(source, target):
    origin, domain = _scope(source)
    destination, other_domain = _scope(target)
    if "unsupported" in {origin, destination}:
        return True  # Reported separately; never claim this path was covered.
    if origin == "domain":
        return (destination in {"shared", "design-system"} or
                destination == "domain" and (domain == other_domain or
                    target == SOURCE_ROOT + "domains/" + other_domain + "/index.ts"))
    if origin in {"pages", "layouts"}:
        return (destination in {"shared", "design-system", "pages", "layouts"} or
                destination == "domain" and
                target == SOURCE_ROOT + "domains/" + other_domain + "/index.ts")
    if origin == "design-system":
        return destination in {"design-system", "shared"}
    return destination == "shared"


def _resolve_import(path, specifier, inventory):
    if not isinstance(specifier, str) or not specifier.startswith("."):
        return None, "unsupported-import"
    if "\\" in specifier or "?" in specifier or "#" in specifier:
        return None, "unsupported-import"
    candidate = posixpath.normpath(posixpath.join(posixpath.dirname(path), specifier))
    if not candidate.startswith(SOURCE_ROOT):
        return None, "outside-source-import"
    if candidate.endswith(".js"):
        candidates = [candidate[:-3] + ".ts"]
    elif candidate.endswith((".ts", ".vue")):
        candidates = [candidate]
    elif not posixpath.splitext(candidate)[1]:
        candidates = [candidate + ".ts", candidate + ".vue", candidate + "/index.ts"]
    else:
        return None, "unsupported-import"
    matches = [item for item in candidates if item in inventory]
    if len(matches) != 1:
        return None, "ambiguous-import" if matches else "unresolved-import"
    return matches[0], None


def _duplicates(records, window):
    chunks = defaultdict(list)
    for record in records:
        tokens = record.get("tokens", [])
        for offset in range(len(tokens) - window + 1):
            chunks[tuple(tokens[offset:offset + window])].append({
                "path": record["path"], "offset": offset,
                "category": record.get("category", "handwritten")})
    return [{"token_count": window, "occurrences": occurrences}
            for _, occurrences in sorted(chunks.items()) if len(occurrences) > 1]


def analyze_frontend(records, duplicate_window=40):
    """Check all import kinds equally; parser diagnostics remain caller-owned.

    Tokens are parser-normalized tokens. Exact windows are review candidates,
    including repeats within one file; no semantic abstraction claim is made.
    """
    if not isinstance(duplicate_window, int) or duplicate_window < 1:
        raise ValueError("duplicate_window must be a positive integer")
    result = {"findings": [], "duplicates": [], "complexity": []}
    inventory = {}
    for record in records:
        path = record["path"]
        if not (_relative_path(path) and path.startswith(SOURCE_ROOT)
                and path.endswith((".ts", ".vue"))):
            _finding(result["findings"], "unsupported-source-path", path)
        elif path in inventory:
            _finding(result["findings"], "duplicate-source-path", path)
        else:
            inventory[path] = record
    edges = set()
    for path, record in sorted(inventory.items()):
        if _scope(path)[0] == "unsupported":
            _finding(result["findings"], "unsupported-frontend-scope", path)
        result["complexity"].append({"path": path,
            "category": record.get("category", "handwritten"),
            "functions": record.get("complexity", {}).get("functions", 0),
            "branches": record.get("complexity", {}).get("branches", 0)})
        for imported in record.get("imports", []):
            specifier = imported.get("specifier")
            if specifier == "vue":
                continue
            target, reason = _resolve_import(path, specifier, inventory)
            if reason:
                _finding(result["findings"], reason, path, specifier or "")
                continue
            edges.add((path, target))
            if not _frontend_allowed(path, target):
                _finding(result["findings"], "forbidden-frontend-boundary", path, target)
    _cycles(edges, result["findings"])
    result["duplicates"] = _duplicates([inventory[p] for p in sorted(inventory)], duplicate_window)
    return _finish(result, edges)


def _dependency_tables(document, path, findings):
    tables = []
    for section in sorted(LEGACY_DEPENDENCY_SECTIONS.intersection(document)):
        _finding(findings, "unsupported-dependency-section", path, section)
    for section in DEPENDENCY_SECTIONS:
        if section in document:
            tables.append(document[section])
    target = document.get("target", {})
    if not isinstance(target, dict):
        _finding(findings, "unsupported-cargo-declaration", path, "target")
    else:
        for selector, configuration in sorted(target.items()):
            if not isinstance(configuration, dict):
                _finding(findings, "unsupported-cargo-declaration", path, "target." + selector)
                continue
            for section in sorted(LEGACY_DEPENDENCY_SECTIONS.intersection(configuration)):
                _finding(findings, "unsupported-dependency-section", path,
                         "target." + selector + "." + section)
            if set(configuration) - set(DEPENDENCY_SECTIONS) - LEGACY_DEPENDENCY_SECTIONS:
                _finding(findings, "unsupported-cargo-declaration", path, "target." + selector)
                continue
            tables.extend(configuration[s] for s in DEPENDENCY_SECTIONS if s in configuration)
    for table in tables:
        if not isinstance(table, dict):
            _finding(findings, "unsupported-cargo-declaration", path)
        else:
            yield from sorted(table.items())


def _cargo_dependency(path, alias, declaration, documents, roles, result, edges):
    findings = result["findings"]
    if isinstance(declaration, str):
        declaration = {"version": declaration}
    if (not isinstance(declaration, dict) or not declaration
            or set(declaration) - {"version", "package", "path"}
            or not all(isinstance(v, str) and v for v in declaration.values())):
        _finding(findings, "unsupported-cargo-dependency", path, alias)
        return
    package = declaration.get("package", alias)
    source_role = roles.get(path, {}).get("role")
    if "path" in declaration:
        raw = declaration["path"]
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), raw, "Cargo.toml"))
        if "\\" in raw or raw.startswith("/") or not _relative_path(target) or target not in documents:
            _finding(findings, "unresolved-cargo-path", path, target)
            return
        edges.add((path, target))
        actual = documents[target].get("package", {})
        if not isinstance(actual, dict):
            actual = {}
        if package != actual.get("name"):
            _finding(findings, "local-package-mismatch", path, target)
        if "version" in declaration and declaration["version"].removeprefix("=") != actual.get("version"):
            _finding(findings, "unsupported-local-version", path, target)
        target_role = roles.get(target, {}).get("role")
        if (source_role == "core" and target_role == "outer" or
                source_role == "rules" and target_role in {"core", "outer"}):
            _finding(findings, "forbidden-backend-boundary", path, target)
    else:
        if "version" not in declaration:
            _finding(findings, "unsupported-cargo-dependency", path, alias)
            return
        reviewed = package in roles.get(path, {}).get("pure_external", [])
        result["externals"].append({"path": path, "target": package,
                                    "role": source_role, "reviewed": reviewed})
        if source_role in {"core", "rules"}:
            if package.lower().replace("_", "-") in PROVIDERS:
                _finding(findings, "forbidden-provider-dependency", path, package)
            elif not reviewed:
                _finding(findings, "unreviewed-external", path, package)


def analyze_cargo(manifests, roles):
    """Inspect direct declarations only; roles are reviewed repository metadata.

    roles maps manifest paths to {role: core|rules|outer, pure_external?: [name]}.
    An explicit pure_external entry is an architecture review, never permission
    to install a dependency or evidence about its features/transitive graph.
    """
    result = {"findings": [], "duplicates": [], "complexity": [], "externals": []}
    documents = {}
    valid_roles = {}
    for path, raw in sorted(manifests.items()):
        if not _relative_path(path) or posixpath.basename(path) != "Cargo.toml":
            _finding(result["findings"], "unsupported-manifest-path", path)
            continue
        try:
            document = tomllib.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, tomllib.TOMLDecodeError, AttributeError):
            _finding(result["findings"], "invalid-cargo-manifest", path)
            continue
        documents[path] = document
        role = roles.get(path, {})
        if (not isinstance(role, dict) or role.get("role") not in {"core", "rules", "outer"}
                or set(role) - {"role", "pure_external"}
                or not isinstance(role.get("pure_external", []), list)
                or not all(isinstance(name, str) and name for name in role.get("pure_external", []))):
            _finding(result["findings"], "unsupported-backend-role", path)
        else:
            valid_roles[path] = role
        package = document.get("package", {})
        if (not isinstance(package, dict) or not isinstance(package.get("name"), str)
                or not isinstance(package.get("version"), str)
                or "workspace" in package
                or any(isinstance(value, dict) and "workspace" in value for value in package.values())):
            _finding(result["findings"], "unsupported-cargo-package", path)
        for key in ("workspace", "patch", "replace", "features"):
            if key in document:
                _finding(result["findings"], "unsupported-cargo-declaration", path, key)
    edges = set()
    for path, document in sorted(documents.items()):
        for alias, declaration in _dependency_tables(document, path, result["findings"]):
            _cargo_dependency(path, alias, declaration, documents, valid_roles, result, edges)
    _cycles(edges, result["findings"])
    return _finish(result, edges)
