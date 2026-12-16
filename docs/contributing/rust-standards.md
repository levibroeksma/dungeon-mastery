# Rust conventions

Canonical language rules, extracted from accepted E01-M01-04 standards without
changing their requirements. Use [shared standards](coding-standards.md) for the
applicable contracts, security, UTC/logging, complexity and exception invariants.
These rules do not install a toolchain or activate a workspace.

Rust uses idiomatic snake_case functions/modules and PascalCase types/variants;
keep domain names precise. Model expected failures with typed Result values and
explicit error enums; use Option for real absence rather than a magic value.
Propagate/map errors at the responsible boundary. Do not unwrap/expect external
input or routine provider errors into panics. A proven invariant/panic exception
needs a reason and focused test; assertions in tests are different from user
input handling. Use ownership/borrowing deliberately; clone only when needed.
Formatting/lint commands and exact toolchain belong to gated setup/M03 tasks.
