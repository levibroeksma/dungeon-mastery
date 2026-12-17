"""Fresh materialization of the fixed official Vue typechecking graph."""
import argparse
import json
from pathlib import Path

from dependency_install import install_locked
from toolchain_inputs import verify_inputs

ROOT = Path(__file__).resolve().parent / 'vue-typecheck'
MANIFEST_SHA256 = 'f55420f9f1bbbade6e3102213b12555874132401b3f1f0af5dc87ec92966bd2b'
LOCK_SHA256 = 'f0e61d8d2eb23fa881364e37940add0eba9310db36612c05080be033e9f33a34'


class ToolchainRejected(ValueError):
    """Fixed inputs or fresh proof could not be established."""


def verify_toolchain():
    """Offline input binding only, never permission to acquire or execute."""
    try:
        return verify_inputs(ROOT, MANIFEST_SHA256, LOCK_SHA256)
    except (OSError, ValueError):
        raise ToolchainRejected('Vue typecheck toolchain inputs unavailable or changed') from None


def materialize(output):
    """Every invocation repeats repository review and the complete install gate."""
    try:
        root = verify_toolchain()
        installation = install_locked('npm', root, output, manifest_sha256=MANIFEST_SHA256,
                                      lock_sha256=LOCK_SHA256, npm_runtime_caret=True, npm_runtime_peers=True)
        verify_toolchain()
        return {'profile': 'vue-official-typechecking', 'security': installation['security'],
                'installation': {key: value for key, value in installation.items() if key != 'security'}}
    except (OSError, ValueError, KeyError, TypeError):
        raise ToolchainRejected('Vue typecheck inputs or fresh evidence rejected') from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--output', type=Path)
    mode.add_argument('--verify-toolchain', action='store_true')
    args = parser.parse_args()
    try:
        report = (materialize(args.output) if args.output is not None
                  else {'toolchain_inputs': str(verify_toolchain())})
    except ToolchainRejected as error:
        print('BLOCKED: ' + str(error)); return 1
    print(json.dumps(report, sort_keys=True)); return 0


if __name__ == '__main__':
    raise SystemExit(main())
