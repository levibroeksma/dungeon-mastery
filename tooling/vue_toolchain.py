"""Materialize the fixed Vue compiler graph without loading package code."""
import argparse
import json
from pathlib import Path

from dependency_install import InstallRejected, install_locked
from security_review import ReviewRejected, require_clean_review
from toolchain_inputs import verify_inputs

ROOT = Path(__file__).resolve().parent / 'vue'
MANIFEST_SHA256 = '7bc2443642eef24afc17d723cef165dedc10ee9459cbe6839c2e2e348fd8df4d'
LOCK_SHA256 = 'fd0bc805322770792738a1c5c7918d55dbc29be3a90b9e1b36dfe777699cdd35'


class ToolchainRejected(ValueError):
    """The selected inputs or fresh evidence cannot authorize materialization."""


def verify_toolchain():
    """Structural binding only; no network, artifact acquisition or install."""
    try:
        return verify_inputs(ROOT, MANIFEST_SHA256, LOCK_SHA256)
    except (OSError, ValueError):
        raise ToolchainRejected('Vue toolchain inputs unavailable or changed') from None


def materialize(output):
    """Every call repeats whole-repository preflight and the full install gate."""
    try:
        root = verify_toolchain()
        review = require_clean_review(ROOT.parent.parent, npm_runtime_caret=True, npm_runtime_peers=True)
        installation = install_locked('npm', root, output, manifest_sha256=MANIFEST_SHA256,
                                      lock_sha256=LOCK_SHA256, npm_runtime_caret=True)
        verify_toolchain()
        return {'profile': 'vue-compiler-dependency-only', 'security': review,
                'installation': installation}
    except (OSError, ValueError, InstallRejected, ReviewRejected):
        raise ToolchainRejected('Vue toolchain inputs or fresh evidence rejected') from None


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
