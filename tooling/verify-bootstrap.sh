#!/bin/sh
# E01-M01-01 import acceptance check. No network or package installs.
set -eu
cd "$(dirname "$0")/.."
fail() { printf '%s\n' "FAIL: $*" >&2; exit 1; }
for f in README.md AGENTS.md .gitignore .env.example \
  docs/planning/dnd-dm-tool-project-blueprint.md \
  docs/planning/dnd-dm-tool-epic-01-development-foundation.md \
  docs/planning/dnd-dm-tool-epics-02-08-global-task-roadmap.md \
  docs/planning/approved-scope-notes.md tooling/README.md \
  apps/web/README.md apps/api/README.md crates/README.md db/README.md infra/README.md; do
  [ -s "$f" ] || fail "Missing or empty: $f"
done
[ "$(git rev-parse --show-toplevel)" = "$(pwd -P)" ] || fail "Not a standalone Git project"
for f in .env .env.local apps/web/.env.production db/.env infra/terraform.tfstate \
  apps/web/node_modules/example.js apps/web/dist/app.js crates/target/debug/foo \
  apps/api/.wrangler/state/test .codex/auth.json tooling/tests/__pycache__/test.pyc; do
  git check-ignore -q --no-index -- "$f" || fail "Not ignored: $f"
done
if git check-ignore -q --no-index -- .env.example; then fail "Placeholder file is ignored"; fi
[ -z "$(find . -path './.git' -prune -o \( -name package.json -o -name Cargo.toml -o -name node_modules -o -name Cargo.lock -o -name package-lock.json \) ! -path './tooling/typescript/package.json' ! -path './tooling/typescript/package-lock.json' ! -path './tooling/vue/package.json' ! -path './tooling/vue/package-lock.json' ! -path './tooling/vue-typecheck/package.json' ! -path './tooling/vue-typecheck/package-lock.json' ! -path './crates/domain/Cargo.toml' ! -path './crates/domain/Cargo.lock' -print)" ] || fail "Only bound toolchains and the dependency-free foundation core are supported"
# Structural binding only: actual compiler execution always repeats the full gate.
printf '%s\n' \
  'ed166c8f7366920550e1ba32af0ece99395e809571edbab0ef0a90949fb5c284  crates/domain/Cargo.toml' \
  'a6cc8fae5f21f5d881a5b9cc0c2d3ccbfc7bff2eaafc2e5ebe0b06e4df8bba5a  crates/domain/Cargo.lock' | sha256sum --check --status || fail "Foundation core manifest/lock binding changed"
python3 tooling/native_typescript.py --verify-toolchain
python3 tooling/vue_toolchain.py --verify-toolchain
python3 tooling/vue_typecheck_toolchain.py --verify-toolchain
grep -q 'levibroeksma' AGENTS.md || fail "Missing required GitHub identity"
grep -q 'E01-M01-07' AGENTS.md || fail "Missing identity prerequisite"
printf '%s\n' "PASS: bootstrap structure, ignore policy, identity instructions and bound TypeScript/Vue tools and dependency-free foundation core; no unqualified application packages."
