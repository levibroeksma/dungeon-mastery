"""Synthetic evidence for bounded architecture rules; no application execution."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from architecture_rules import analyze_cargo, analyze_frontend


def source(path, *imports, category="handwritten", tokens=None):
    return {"path": "apps/web/src/" + path,
            "imports": [{"specifier": item, "kind": "import"} for item in imports],
            "category": category, "tokens": tokens or [],
            "complexity": {"functions": 1, "branches": 2}}


def manifest(name, dependencies=""):
    return ('[package]\nname="' + name + '"\nversion="1.0.0"\n' + dependencies).encode()


class FrontendRulesTests(unittest.TestCase):
    def reasons(self, result):
        return {item["reason"] for item in result["findings"]}

    def test_public_root_and_js_resolution(self):
        result = analyze_frontend([
            source("pages/home.ts", "../domains/a", "../shared/util.js", "vue"),
            source("domains/a/index.ts", "./private"), source("domains/a/private.ts"),
            source("shared/util.ts")])
        self.assertEqual(result["findings"], [])
        self.assertEqual(len(result["edges"]), 3)

    def test_private_and_reverse_boundary_even_generated(self):
        result = analyze_frontend([
            source("domains/a/index.ts", "../b/private"),
            source("domains/b/private.ts"),
            source("shared/x.ts", "../domains/a", category="generated")])
        self.assertEqual(len(result["findings"]), 2)
        self.assertEqual(self.reasons(result), {"forbidden-frontend-boundary"})
        self.assertIn("generated", {x["category"] for x in result["complexity"]})

    def test_ambiguous_missing_alias_and_unknown_scope(self):
        result = analyze_frontend([
            source("pages/x.ts", "../shared/a", "../shared/missing", "@/shared/a"),
            source("shared/a.ts"), source("shared/a.vue"), source("misc/x.ts")])
        self.assertEqual(self.reasons(result), {
            "ambiguous-import", "unresolved-import", "unsupported-import",
            "unsupported-frontend-scope"})

    def test_cycle_includes_type_or_reexport_edges(self):
        a, b = source("shared/a.ts", "./b"), source("shared/b.ts", "./a")
        a["imports"][0]["kind"] = "type"
        b["imports"][0]["kind"] = "reexport"
        result = analyze_frontend([a, b])
        self.assertIn("dependency-cycle", self.reasons(result))

    def test_dynamic_literal_and_type_edges_obey_boundaries(self):
        page = source("pages/home.ts", "../domains/a/private")
        page["imports"][0]["kind"] = "dynamic"
        result = analyze_frontend([page, source("domains/a/private.ts")])
        self.assertIn("forbidden-frontend-boundary", self.reasons(result))

    def test_outside_and_index_ambiguity_are_rejected(self):
        result = analyze_frontend([
            source("pages/home.ts", "../../outside", "../shared/a"),
            source("shared/a.ts"), source("shared/a/index.ts")])
        self.assertEqual(self.reasons(result), {"outside-source-import", "ambiguous-import"})

    def test_duplicate_candidates_and_complexity_do_not_fail(self):
        result = analyze_frontend([
            source("shared/a.ts", tokens=["x", "=", "1", ";"]),
            source("shared/b.ts", category="fixture", tokens=["x", "=", "1", ";"])],
            duplicate_window=4)
        self.assertEqual(result["findings"], [])
        self.assertEqual(len(result["duplicates"]), 1)
        self.assertEqual(result["complexity"][0]["branches"], 2)
        self.assertEqual(result["duplicates"][0]["token_count"], 4)

    def test_outside_source_and_duplicate_inventory_rejected(self):
        result = analyze_frontend([source("../escape.ts"), source("shared/a.ts"), source("shared/a.ts")])
        self.assertEqual(self.reasons(result), {"unsupported-source-path", "duplicate-source-path"})


class CargoRulesTests(unittest.TestCase):
    def analyze(self, dependencies, role="core", extra=None, roles=None):
        manifests = {"crates/domain/Cargo.toml": manifest("domain", dependencies)}
        manifests.update(extra or {})
        role_map = {"crates/domain/Cargo.toml": {"role": role}}
        role_map.update(roles or {})
        return analyze_cargo(manifests, role_map)

    def reasons(self, result):
        return {item["reason"] for item in result["findings"]}

    def test_reviewed_pure_external_is_role_check_only(self):
        self.assertEqual(self.analyze('[dependencies]\nserde="1"\n', roles={
            "crates/domain/Cargo.toml": {"role": "core", "pure_external": ["serde"]}})["findings"], [])

    def test_provider_alias_dev_build_and_target_fail(self):
        for section in ("dependencies", "dev-dependencies", "build-dependencies",
                        "target.'cfg(target_arch = \"wasm32\")'.dependencies"):
            with self.subTest(section=section):
                result = self.analyze('[' + section + ']\nalias={package="worker",version="1"}\n')
                self.assertIn("forbidden-provider-dependency", self.reasons(result))

    def test_legacy_dependency_sections_explicitly_rejected(self):
        for section in ("dev_dependencies", "build_dependencies",
                        "target.'cfg(unix)'.dev_dependencies",
                        "target.'cfg(unix)'.build_dependencies"):
            with self.subTest(section=section):
                result = self.analyze('[' + section + ']\nworker="1"\n')
                self.assertIn("unsupported-dependency-section", self.reasons(result))

    def test_local_roles_and_cycle(self):
        extra = {"crates/rules/Cargo.toml": manifest("rules", '[dependencies]\ndomain={path="../domain"}\n')}
        result = self.analyze('[dependencies]\nrules={path="../rules"}\n', extra=extra,
                              roles={"crates/rules/Cargo.toml": {"role": "rules"}})
        self.assertIn("forbidden-backend-boundary", self.reasons(result))
        self.assertIn("dependency-cycle", self.reasons(result))
        self.assertEqual(len(result["edges"]), 2)

    def test_outer_core_rules_chain_and_core_outer_violation(self):
        manifests = {
            "apps/api/Cargo.toml": manifest("api", '[dependencies]\ndomain={path="../../crates/domain"}\n'),
            "crates/domain/Cargo.toml": manifest("domain", '[dependencies]\nrules={path="../rules"}\n'),
            "crates/rules/Cargo.toml": manifest("rules")}
        roles = {path: {"role": role} for path, role in zip(manifests, ("outer", "core", "rules"))}
        self.assertEqual(analyze_cargo(manifests, roles)["findings"], [])
        manifests["crates/domain/Cargo.toml"] = manifest("domain", '[dependencies]\napi={path="../../apps/api"}\n')
        self.assertIn("forbidden-backend-boundary", self.reasons(analyze_cargo(manifests, roles)))

    def test_outer_allows_provider_but_unknown_pure_external_blocks(self):
        self.assertEqual(self.analyze('[dependencies]\nworker="1"\n', role="outer")["findings"], [])
        self.assertIn("unreviewed-external", self.reasons(self.analyze('[dependencies]\nunknown="1"\n')))

    def test_unsupported_evidence_never_passes(self):
        for dependency in ('x={workspace=true}', 'x={path="../missing"}',
                           'serde={version="1",features=["derive"]}', 'x={git="https://invalid.test/x"}'):
            with self.subTest(dependency=dependency):
                self.assertTrue(self.analyze('[dependencies]\n' + dependency + '\n')["findings"])
        self.assertTrue(self.analyze('[features]\ndefault=[]\n')["findings"])

    def test_local_package_identity_must_match(self):
        result = self.analyze('[dependencies]\nwrong={path="../other"}\n',
                              extra={"crates/other/Cargo.toml": manifest("actual")},
                              roles={"crates/other/Cargo.toml": {"role": "rules"}})
        self.assertIn("local-package-mismatch", self.reasons(result))

    def test_unknown_role_and_invalid_toml_are_findings(self):
        self.assertTrue(analyze_cargo({"Cargo.toml": b"invalid = ["}, {})["findings"])
        self.assertIn("unsupported-backend-role", self.reasons(analyze_cargo({"Cargo.toml": manifest("x")}, {})))

    def test_malformed_role_and_local_package_do_not_crash(self):
        result = analyze_cargo({"Cargo.toml": manifest("x", '[dependencies]\ny="1"\n')},
                               {"Cargo.toml": "core"})
        self.assertIn("unsupported-backend-role", self.reasons(result))
        result = self.analyze('[dependencies]\nother={path="../other"}\n',
                              extra={"crates/other/Cargo.toml": b'package=[]\n'},
                              roles={"crates/other/Cargo.toml": {"role": "rules"}})
        self.assertIn("unsupported-cargo-package", self.reasons(result))

    def test_review_list_cannot_admit_provider_with_underscore_spelling(self):
        result = self.analyze('[dependencies]\nworker_sys="1"\n', roles={
            "crates/domain/Cargo.toml": {"role": "core", "pure_external": ["worker_sys"]}})
        self.assertIn("forbidden-provider-dependency", self.reasons(result))

    def test_review_list_cannot_admit_provider_with_case_variant(self):
        result = self.analyze('[dependencies]\nWorker="1"\n', roles={
            "crates/domain/Cargo.toml": {"role": "core", "pure_external": ["Worker"]}})
        self.assertIn("forbidden-provider-dependency", self.reasons(result))

    def test_explicit_package_workspace_source_is_rejected(self):
        result = analyze_cargo({"Cargo.toml":
            b'[package]\nname="x"\nversion="1.0.0"\nworkspace="../../../outside"\n'},
            {"Cargo.toml": {"role": "core"}})
        self.assertIn("unsupported-cargo-package", self.reasons(result))

    def test_empty_review_list_blocks_serde_and_outer_still_checks_cycles(self):
        self.assertIn("unreviewed-external", self.reasons(self.analyze('[dependencies]\nserde="1"\n')))
        result = self.analyze('[dependencies]\ndomain={path="."}\n', role="outer")
        self.assertIn("dependency-cycle", self.reasons(result))


if __name__ == "__main__":
    unittest.main()
