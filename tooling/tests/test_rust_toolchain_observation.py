"""Data parsing and mocked negative boundaries; never native qualification."""
import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rust_toolchain_observation import ObservationRejected, parse_versions, inspect_linker, observe

RUST = """rustc 1.100.1 (20ddd0171 2026-11-25)
binary: rustc
commit-hash: 20ddd01716a87c0fcf06ae4752d85a4abc15bcdf
commit-date: 2026-11-25
host: x86_64-unknown-linux-gnu
release: 1.100.1
LLVM version: 21.1.8
"""
CARGO = """cargo 1.100.1 (3acc79c0c 2026-11-05)
release: 1.100.1
commit-hash: 3acc79c0c0000000000000000000000000000000
commit-date: 2026-11-05
host: x86_64-unknown-linux-gnu
libgit2: 1.9.1 (vendored)
libcurl: 8.14.1 (ssl: OpenSSL)
ssl: OpenSSL fixture
os: synthetic host description
"""

class ObservationTests(unittest.TestCase):
    def test_strict_known_records_and_missing_libraries_are_self_reports(self):
        r=parse_versions('rustc',RUST);self.assertEqual(r['commit-hash'],'20ddd01716a87c0fcf06ae4752d85a4abc15bcdf')
        c=parse_versions('cargo',CARGO);self.assertNotIn('os',c);self.assertEqual(c['libraries']['libgit2'],'1.9.1 (vendored)')
        minimal='\n'.join(l for l in CARGO.splitlines() if not l.startswith(('libgit2:','libcurl:','ssl:','os:')))+'\n'
        self.assertEqual(parse_versions('cargo',minimal)['libraries'],dict.fromkeys(('libgit2','libcurl','ssl'),'not-self-reported'))

    def test_schema_identity_controls_and_unknown_modes_reject(self):
        for body in (RUST+'release: 1.100.1\n',RUST+'future: text\n',RUST.replace('1.100.1','1.100.1-nightly'),RUST.replace('x86_64-unknown-linux-gnu','other-host'),RUST.replace('20ddd01716a87','30ddd01716a87'),RUST+'\n',RUST+'\x1b',RUST.replace('LLVM version: 21.1.8','LLVM version: unknown'),RUST+'x'*16385):
            with self.subTest(body=body[:22]),self.assertRaises(ObservationRejected):parse_versions('rustc',body)
        with self.assertRaises(ObservationRejected):parse_versions('other',RUST)

    def test_linker_observation_never_follows_or_executes_inputs(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);p=root/'lib/rustlib/x86_64-unknown-linux-gnu/bin/rust-lld';p.parent.mkdir(parents=True)
            self.assertEqual(inspect_linker(root)['status'],'missing')
            foreign=root/'other';foreign.write_bytes(b'\x7fELFfixture');foreign.chmod(0o700);p.symlink_to(foreign)
            self.assertEqual(inspect_linker(root)['status'],'unsupported');p.unlink()
            p.write_bytes(b'not-ELF');p.chmod(0o700)
            self.assertEqual(inspect_linker(root)['status'],'unsupported')
            p.write_bytes(b'\x7fELFfixture')
            with patch('subprocess.run') as process:
                info=inspect_linker(root);self.assertEqual(info['status'],'physical-elf-file-observed-not-execution-approval');self.assertEqual(len(info['sha256']),64);process.assert_not_called()

    def test_real_ancestor_configs_and_linker_bounds_are_rejected(self):
        from rust_toolchain_observation import _check_ancestors, MAX_TOOL
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);work=root/'project';work.mkdir()
            for relative in ('Cargo.toml','.cargo/config','.cargo/config.toml'):
                path=root/relative;path.parent.mkdir(exist_ok=True);path.write_text('synthetic')
                with self.assertRaises(ObservationRejected):_check_ancestors(work)
                path.unlink()
            path=root/'lib/rustlib/x86_64-unknown-linux-gnu/bin/rust-lld';path.parent.mkdir(parents=True)
            path.write_bytes(b'\x7fELFfixture');path.chmod(0o700)
            with path.open('r+b') as stream:stream.truncate(MAX_TOOL+1)
            self.assertEqual(inspect_linker(root)['status'],'unsupported')

    def test_native_failure_has_only_fixed_stage_without_raw_error(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for name in ('cargo','rustc'):
                path=root/name;path.write_bytes(b'\x7fELFsynthetic-'+name.encode());path.chmod(0o700)
            from rust_toolchain_observation import TOOL_HASHES
            with patch('rust_toolchain_observation._fingerprint',side_effect=lambda p:TOOL_HASHES[p.name]),patch('rust_toolchain_observation.run_captured',side_effect=OSError('synthetic raw text must stay private')):
                with self.assertRaisesRegex(ObservationRejected,'cargo self-report') as caught:
                    observe(root/'cargo',root/'rustc')
                self.assertNotIn('synthetic raw',str(caught.exception))

    def test_unknown_tools_start_no_process(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            for n in ('cargo','rustc'):
                p=root/n;p.write_bytes(b'\x7fELFsynthetic-'+n.encode());p.chmod(0o700)
            with patch('rust_toolchain_observation.run_captured') as process:
                with self.assertRaises(ObservationRejected):observe(root/'cargo',root/'rustc')
                process.assert_not_called()

    def test_negative_runs_use_clean_environment_and_fixed_commands(self):
        for mode in ('foreign-sysroot','output','changed-tool','linked-tool','ancestor-config'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory() as temp:
                root=Path(temp);bin=root/'bin';bin.mkdir()
                for n in ('cargo','rustc'):
                    p=bin/n;p.write_bytes(b'\x7fELFsynthetic-'+n.encode());p.chmod(0o700)
                calls=[]
                def native(command,*,cwd,env,timeout,max_output_bytes,strip_output):
                    calls.append(command);self.assertNotIn('GH_TOKEN',env);self.assertNotIn('RUSTC_WRAPPER',env);self.assertFalse(strip_output)
                    self.assertEqual(timeout,30);self.assertEqual(max_output_bytes,16384)
                    if command[1:]==['--version','--verbose']:return CARGO if command[0].endswith('/cargo') else RUST
                    self.assertEqual(command[1:],['--print=sysroot'])
                    if mode=='output':(cwd/'unexpected').touch()
                    if mode=='linked-tool':
                        replacement=root/'replacement';replacement.write_bytes(b'\x7fELFsynthetic-cargo');replacement.chmod(0o700)
                        (bin/'cargo').unlink();(bin/'cargo').symlink_to(replacement)
                    return ('/foreign' if mode=='foreign-sysroot' else str(root))+'\n'
                from rust_toolchain_observation import TOOL_HASHES
                count=[0]
                def fingerprint(path):
                    count[0]+=1
                    return '0'*64 if mode=='changed-tool' and count[0]>2 else TOOL_HASHES[path.name]
                def ancestors(path):
                    if mode=='ancestor-config':raise ObservationRejected('fixed failure')
                with patch('rust_toolchain_observation._fingerprint',side_effect=fingerprint),patch('rust_toolchain_observation.run_captured',side_effect=native),patch('rust_toolchain_observation._check_ancestors',side_effect=ancestors):
                    with self.assertRaises(ObservationRejected):observe(bin/'cargo',bin/'rustc')
                    if mode=='ancestor-config':self.assertEqual(calls,[])
                    else:self.assertEqual(len(calls),3)

if __name__=='__main__':unittest.main()
