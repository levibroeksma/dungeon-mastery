"""Capture fixed native commands; callers own command authorization."""
import subprocess
import tempfile


class NativeProcessRejected(ValueError):
    """Fixed reason/message only; never forwards native output or provider errors."""

    def __init__(self, reason):
        self.reason = reason
        super().__init__({'exit': 'Native command failed',
                          'output': 'Native output exceeds limit',
                          'unavailable': 'Native process unavailable or rejected'}[reason])


def run_captured(command, *, cwd, env, timeout=120, max_output_bytes=2 * 1024 * 1024,
                 strip_output=True):
    """Return strict UTF-8 output (stripped by default) from a successful fixed command.

    Output goes to a temporary file to limit memory use. The size cap is checked
    after process exit: it is not a disk quota, process sandbox or containment of
    descendants. Output bounds/decoding take precedence over nonzero exit so an
    invalid capture cannot count as expected negative execution evidence.
    Command selection/environment authorization belong to callers.
    """
    try:
        with tempfile.TemporaryFile() as output:
            result = subprocess.run(command, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                                    stdout=output, stderr=output, check=False, timeout=timeout)
            if output.seek(0, 2) > max_output_bytes:
                raise NativeProcessRejected('output')
            output.seek(0)
            body = output.read(max_output_bytes + 1)
            if len(body) > max_output_bytes:
                raise NativeProcessRejected('output')
            text = body.decode('utf-8', errors='strict')
            if result.returncode != 0:
                raise NativeProcessRejected('exit')
            return text.strip() if strip_output else text
    except (OSError, UnicodeError, subprocess.SubprocessError):
        raise NativeProcessRejected('unavailable') from None
