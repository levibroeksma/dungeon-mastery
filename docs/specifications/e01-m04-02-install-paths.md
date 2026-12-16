# Locked dependency installation paths — #21

Status: pending owner acceptance. Base: main `cf3f9128` including #62/#63.
This slice connects the existing graph/registry/byte predicates to native npm
and Cargo commands. The [dependency policy](../supply-chain/dependency-policy.md),
identity gate and owner merge authority remain mandatory. Real package changes
stay blocked until the end test and this evidence receive owner review.

## Observable criteria

- **INSTALL-1:** The public CLI requires reviewed manifest/lock SHA-256 values.
  Missing evidence or changed input bytes fail before registry/download/native
  commands. Each invocation checks fresh canonical registry evidence for the
  entire supported exact graph before downloading any archive. No serialized
  report, cache or synthetic clock can bypass that CLI path.
- **INSTALL-2:** Download only canonical npm tarballs or static.crates.io archives
  after metadata/age/edge/source checks. Reject redirects, missing/unavailable
  proof, encoded/oversized/truncated responses, wrong hashes, unsafe archive
  paths/types, expanded-size overflow or embedded manifest/graph mismatches
  before the first installer process, including cache seeding.
- **INSTALL-3:** Invoke fixed offline commands with private HOME/cache/config and
  a copied frozen manifest/lock. npm uses native cache seeding followed by
  `npm ci --offline --ignore-scripts --no-audit --no-fund --bin-links=false`.
  Cargo uses generated verified directory sources and
  `cargo fetch --frozen --offline --locked`, then `cargo metadata` with the same
  frozen/offline/locked flags. No package compilation, install/build scripts or procedural macros run;
  Cargo may query the trusted preinstalled rustc for version/cfg metadata. Preinstalled tool version probes occur after proof.
- **INSTALL-4:** Publish a new dependency-only workspace only after native success
  and unchanged staged inputs. Record exact input hashes, archive identity/hashes,
  registry endpoint/publication/check times, fixed mode, platform and actual
  native/Python versions and gate source hash. Changed inputs invalidate reuse. Repeated unchanged
  inputs reuse exact locked versions, not a floating resolver; fresh metadata
  and fresh isolated caches are required, not stale offline approval.
- **INSTALL-5:** Local and CI use the same function/command boundary. Generate
  direct+transitive synthetic packages at runtime outside the repository. Run
  both native paths twice, compare input hashes/verified archives/installed
  payloads and prove package install hooks do not execute. Changed manifest/lock,
  altered bytes, missing metadata/hash evidence, young or mismatched transitive
  declarations stop with zero native subprocess calls and no output workspace.
  Native tests fail if a required preinstalled tool is missing; never skip green.

## Supported profile and limits

The existing conservative exact-pin graph readers remain authoritative. Only Linux is currently supported. Root npm
allows name/version and normal/dev exact declarations; optional dependencies and
platform-dependent archives are rejected. Root Cargo allows name/version/edition
and normal/dev/build exact declarations, without options/features/targets or
source overrides. Archives must have matching declared graph/identity and only
bounded regular files/directories. No symlinks, archive checksum/config overrides,
workspace/alias/peer/range/mirror/local-source fallback or arbitrary native args.
Cargo vendor checksums bind the original crate SHA-256 and every extracted file.
Native Cargo must be a physical preinstalled binary, not a rustup download shim;
ancestor Cargo configs are rejected. User configuration/credential env is absent
from native processes. No resolver is used to create or change a lockfile.

The result contains dependencies and minimal root metadata; it is not an app
checkout or permission to compile/execute packages. Native tools themselves must
already be trusted under the toolchain policy. This wrapper cannot prevent a
human from running an arbitrary shell command. CI runs bootstrap checks to make
new real package setup visible/failing until a separately reviewed change lifts
that block. Future real npm/Cargo CI/local installation commands must use this
entry point and provide reviewed hashes, rather than calling installers directly.

Registry freshness depends on the system UTC clock and HTTPS trust; it is not
publisher attestation. Requests have 15-second socket timeouts, not a total
wall-clock download deadline. Bounds are 2 MiB per input, 16 MiB per compressed
archive, 64 MiB aggregate compressed archives and extracted file payloads, a separate
64 MiB cap per complete decompressed tar stream (including metadata), 128 locked
locations and 5,000 archive members per package. Native processes have a 120-second command timeout;
output is stored privately on disk and rejected above 2 MiB after exit. These
limits can reject legitimate packages. No vulnerability acceptance, wider feature
coverage, general Cargo build mode or root framework/package changes are claimed.

## Verification

```sh
python3 -m unittest discover -s tooling/tests -v
python3 tooling/tests/test_dependency_install.py npm cargo
sh tooling/verify-bootstrap.sh
```

The native fixture replaces only registry/artifact acquisition functions inside
the test process with synthetic canonical-shaped data. All production graph,
age, archive, byte, configuration and native command code runs unchanged. The
CLI has no fixture/skip/check-disable flag. Tests make no live package requests.
A mock-only result does not satisfy native criteria. Record actual native CI
results and any local missing tool in the PR evidence; do not infer Cargo passed
from the Python-only suite.
