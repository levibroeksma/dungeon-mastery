"""Bounded structural bindings for reviewed tool-only npm inputs, not install approval."""
import hashlib
from pathlib import Path
import re

MAX_INPUT_BYTES = 2 * 1024 * 1024


def verify_inputs(root, manifest_sha256, lock_sha256):
    root = Path(root).absolute()
    if not root.is_dir() or any(path.is_symlink() for path in (root, *root.parents)):
        raise ValueError('Regular toolchain directory required')
    for name, expected in (('package.json', manifest_sha256), ('package-lock.json', lock_sha256)):
        if type(expected) is not str or not re.fullmatch('[0-9a-f]{64}', expected):
            raise ValueError('Literal toolchain binding required')
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError('Regular toolchain input required')
        with path.open('rb') as stream:
            data = stream.read(MAX_INPUT_BYTES + 1)
        if len(data) > MAX_INPUT_BYTES or hashlib.sha256(data).hexdigest() != expected:
            raise ValueError('Toolchain input differs from reviewed binding')
    return root
