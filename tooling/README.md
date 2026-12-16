# Tooling

- `sh tooling/verify-bootstrap.sh`: offline E01-M01-01 import acceptance. Checks
  layout, ignore rules and the absence of framework/dependency setup. Adapted
  from the supplied pre-commit check for this already initialized repository.
- `python3 tooling/verify-identity.py`: live read-only identity/access gate before
  commits, pushes and GitHub mutations; stop on any failure.
- `python3 -m unittest discover -s tooling/tests -v`: dependency-free tests of
  identity rejection and the independent PR workflow using synthetic API data.
- [Identity setup and limitations](identity.md): local configuration and hooks.

These checks use existing Git, POSIX shell, Python and GitHub CLI. No dependency
is installed. Application commands follow later Epic 1 tasks and the dependency
gate; this directory does not authorize framework generators.

For a task that needs npm/Cargo dependencies, use the
[locked installation procedure](../docs/supply-chain/locked-installation.md).
`dependency_install.py` is the guarded entry point; native fixture tests exercise
real offline npm/Cargo commands. Real package changes remain blocked pending #21
end-test review. Do not substitute direct package-manager commands.

For a supported dependency-free native Rust library, use the
[native Rust check route](../docs/contributing/native-rust-checks.md).
Local/CI share `python3 tooling/native_rust.py --project PATH`; no toolchain
is downloaded, and missing/unsupported tools or external dependencies block.
