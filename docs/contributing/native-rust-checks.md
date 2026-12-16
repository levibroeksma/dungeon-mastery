# Check a dependency-free native Rust library

Use this route for the supported Rust portion of
[#15](https://github.com/levibroeksma/dungeon-mastery/issues/15). It does not
complete TypeScript/Vue setup or authorize package/tool installation. Follow
[the specification](../specifications/e01-m03-01-rust-checks.md) for profile limits
and the [development workflow](development-workflow.md) for identity and review.

With reviewed first-party sources and an already provided physical toolchain:

```sh
python3 tooling/native_rust.py --project /path/to/reviewed-library
```

The same command boundary runs in CI and locally. It requires Cargo.toml,
Cargo.lock and src/lib.rs; external dependencies or unsupported configuration
stop before native execution. Tests/examples/benches sources are also copied.
It checks a private frozen copy with these fixed commands:

```sh
cargo fmt --all -- --check
cargo clippy --frozen --offline --locked --all-targets -- -D warnings
cargo test --frozen --offline --locked --all-targets
cargo test --frozen --offline --locked --doc
```

These lines describe the stages; use the Python entry point to obtain the clean
environment, supported-input checks and unchanged-input proof. Formatting is
check-only. A failing stage stops the command; native output is not forwarded
because reviewed tests/diagnostics can still print sensitive data. The error names
the stage; use the debugging procedure and a synthetic reproduction to investigate.
Success prints hashes of exact inputs/tool binaries, observed versions and stages.
Original inputs and target directories are not modified; disposable output is
removed. Source/tool changes require a new check, not reuse of a green report.

Run the regression evidence with preinstalled tools:

```sh
python3 -m unittest discover -s tooling/tests -p 'test_native_rust.py' -v
python3 tooling/tests/test_native_rust.py
```

The first command needs only existing Python. The second runs actual native
positive/negative fixtures; missing Rust tools fail explicitly. Use an existing
physical toolchain directory on PATH, not rustup shims. This does not instruct
you to install/update a toolchain. CI uses its already present components and
must pass the real checks; a Python-only green result is insufficient.

This profile executes first-party tests and compiler tooling; it is not an
untrusted-code sandbox. Adding package dependencies, configuration, other assets,
workspace/Worker/WASM or Vue/TS scope needs separate proof under the existing
[dependency policy](../supply-chain/dependency-policy.md). No bootstrap/package
setup check is relaxed by adding this command route.
