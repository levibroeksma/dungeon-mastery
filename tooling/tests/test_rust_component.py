"""Synthetic official-format component review; no real tool install or execution."""
from datetime import datetime, timezone, timedelta
import hashlib
import gzip
import io
import json
from pathlib import Path
import sys
import tarfile
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

NOW = datetime(2026, 12, 1, tzinfo=timezone.utc)
COMMIT = '20ddd01716a87c0fcf06ae4752d85a4abc15bcdf'


def fixture():
    import rust_component as rc
    top = rc.ARCHIVE_ROOT
    component = rc.COMPONENT
    names = [f'lib/rustlib/{rc.TARGET}/lib/lib{x}-fixture.rlib' for x in ('core','alloc','std','compiler_builtins')]
    files = {'version':rc.COMPILER.encode(),'git-commit-hash':COMMIT.encode(),
             'git-commit-info':(COMMIT+'\n20ddd0171\n2026-11-25\n').encode(),
             'components': (component+'\n').encode(), 'rust-installer-version': b'3\n',
             component+'/manifest.in': ''.join('file:'+name+'\n' for name in names).encode(),
             **{component+'/'+name: b'synthetic never executed library' for name in names}}
    raw = io.BytesIO()
    with tarfile.open(fileobj=raw, mode='w:') as tar:
        for name, body in files.items():
            info=tarfile.TarInfo(top+'/'+name);info.size=len(body);tar.addfile(info,io.BytesIO(body))
    artifact=gzip.compress(raw.getvalue(),mtime=0)
    manifest=(f'date="2026-11-27"\n[pkg.rustc]\nversion="{rc.COMPILER}"\n'
              f'[pkg.rust-std]\nversion="{rc.COMPILER}"\n[pkg.rust-std.target.{rc.TARGET}]\n'
              f'available=true\nurl="{rc.ARTIFACT_URL}"\nhash="{hashlib.sha256(artifact).hexdigest()}"\n').encode()
    release=json.dumps({'id':rc.RELEASE_ID,'tag_name':rc.VERSION,'draft':False,'prerelease':False,
                        'published_at':rc.PUBLISHED,'html_url':rc.RELEASE_PAGE}).encode()
    return release,manifest,artifact


class RustComponentTests(unittest.TestCase):
    def setUp(self):
        import rust_component as rc
        self.rc=rc;self.release,self.manifest,self.artifact=fixture()
        self.enterContext(patch.object(rc,'MANIFEST_SHA256',hashlib.sha256(self.manifest).hexdigest()))
        self.enterContext(patch.object(rc,'ARTIFACT_SHA256',hashlib.sha256(self.artifact).hexdigest()))

    def run_review(self, release=None, manifest=None, artifact=None):
        rc=self.rc
        documents={rc.RELEASE_URL:self.release if release is None else release,
                   rc.MANIFEST_URL:self.manifest if manifest is None else manifest,
                   rc.ARTIFACT_URL:self.artifact if artifact is None else artifact}
        with patch.object(rc,'_read',side_effect=lambda url,limit: documents[url]) as read, patch.object(rc,'_now',return_value=NOW):
            report=rc.review_component()
        return report,read

    def test_complete_synthetic_component_review_never_starts_native_process(self):
        with patch('subprocess.run') as native:
            report,read=self.run_review()
        self.assertEqual(report['status'],'read-only-component-inventory-not-install-approval')
        self.assertEqual(len(report['library_files']),4)
        self.assertEqual(read.call_count,3)
        native.assert_not_called()

    def test_invalid_metadata_stops_before_artifact_acquisition(self):
        rc=self.rc
        mutations=[self.release.replace(b'"draft": false',b'"draft": true'),
                   self.release.replace(rc.PUBLISHED.encode(),b'2026-12-02T00:00:00Z'),
                   self.release.replace(rc.PUBLISHED.encode(),b'2026-11-30T00:01:00Z'),b'{}']
        for release in mutations:
            with self.subTest(release=release),patch.object(rc,'_read',side_effect=[release,self.manifest]) as read,patch.object(rc,'_now',return_value=NOW):
                with self.assertRaises(rc.ComponentRejected):rc.review_component()
                self.assertLessEqual(read.call_count,2)
        with patch.object(rc,'_read',side_effect=[self.release,self.manifest+b'\n']) as read,patch.object(rc,'_now',return_value=NOW):
            with self.assertRaises(rc.ComponentRejected):rc.review_component()
            self.assertEqual(read.call_count,2)

    def test_exact_age_boundary_is_enforced_before_artifact_acquisition(self):
        rc=self.rc
        published=datetime.fromisoformat(rc.PUBLISHED.replace('Z','+00:00'))
        for delta,allowed in ((timedelta(hours=47,minutes=59),False),(timedelta(hours=48),True)):
            with self.subTest(delta=delta),patch.object(rc,'_read',side_effect=[self.release,self.manifest,self.artifact]) as read,patch.object(rc,'_now',return_value=published+delta):
                if allowed:
                    self.assertEqual(rc.review_component()['status'],'read-only-component-inventory-not-install-approval')
                    self.assertEqual(read.call_count,3)
                else:
                    with self.assertRaises(rc.ComponentRejected):rc.review_component()
                    self.assertEqual(read.call_count,2)

    def test_changed_artifact_bytes_stop_before_archive_inspection(self):
        rc=self.rc
        with patch.object(rc,'inspect_archive') as inspect:
            with self.assertRaises(rc.ComponentRejected):self.run_review(artifact=self.artifact+b'changed')
            inspect.assert_not_called()

    def test_clock_moving_backward_after_acquisition_blocks_review(self):
        rc=self.rc
        with patch.object(rc,'_read',side_effect=[self.release,self.manifest,self.artifact]),patch.object(rc,'_now',side_effect=[NOW,NOW-timedelta(seconds=1)]):
            with self.assertRaises(rc.ComponentRejected):rc.review_component()


class ArchiveRejectionTests(unittest.TestCase):
    def archive(self, extra=None, omitted=None, renamed=None, overrides=None):
        import rust_component as rc
        _,_,original=fixture()
        entries=[]
        with tarfile.open(fileobj=io.BytesIO(gzip.decompress(original)),mode='r:') as source:
            for row in source:
                if row.name==omitted:continue
                body=source.extractfile(row).read()
                if renamed:
                    old,new=renamed
                    if row.name==old:
                        row.name=new
                        row.pax_headers.pop('path',None)
                    body=body.replace(old.split('/',2)[2].encode(),new.split('/',2)[2].encode())
                    row.size=len(body)
                if overrides and row.name in overrides:
                    body=overrides[row.name];row.size=len(body)
                entries.append((row,body))
        raw=io.BytesIO()
        with tarfile.open(fileobj=raw,mode='w:') as out:
            for row,body in entries:out.addfile(row,io.BytesIO(body))
            if extra is not None:
                row,body=extra;out.addfile(row,io.BytesIO(body))
        return gzip.compress(raw.getvalue(),mtime=0)

    def test_compiler_version_full_commit_and_commit_info_must_correlate(self):
        import rust_component as rc
        for name,bad in (('version',b'1.100.2'),('git-commit-hash',b'f'*40),
                         ('git-commit-info',b'unknown release')):
            with self.subTest(name=name),self.assertRaises(rc.ComponentRejected):
                rc.inspect_archive(self.archive(overrides={rc.ARCHIVE_ROOT+'/'+name:bad}))

    def test_arbitrary_nested_library_layout_is_not_admitted(self):
        import rust_component as rc
        old=rc.ARCHIVE_ROOT+'/'+rc.COMPONENT+'/lib/rustlib/'+rc.TARGET+'/lib/libstd-fixture.rlib'
        new=old.replace('/libstd-fixture.rlib','/unchecked/libstd-fixture.rlib')
        with self.assertRaises(rc.ComponentRejected):rc.inspect_archive(self.archive(renamed=(old,new)))

    def test_decompression_budget_stops_before_tar_parser(self):
        import rust_component as rc
        with patch.object(rc,'MAX_EXPANDED',1024),patch.object(rc.tarfile,'open') as parser:
            with self.assertRaises(rc.ComponentRejected):rc.inspect_archive(gzip.compress(b'x'*4096,mtime=0))
            parser.assert_not_called()

    def test_invalid_compression_is_a_fixed_rejection(self):
        import rust_component as rc
        with self.assertRaises(rc.ComponentRejected):rc.inspect_archive(b'not gzip')

    def test_links_traversal_duplicates_and_unknown_payload_are_rejected(self):
        import rust_component as rc
        for kind in ('link','traversal','duplicate','unknown'):
            with self.subTest(kind=kind):
                name=rc.ARCHIVE_ROOT+'/unexpected'
                if kind=='traversal':name=rc.ARCHIVE_ROOT+'/../escaped'
                if kind=='duplicate':name=rc.ARCHIVE_ROOT+'/components'
                row=tarfile.TarInfo(name);body=b'x';row.size=1
                if kind=='link':row.type=tarfile.SYMTYPE;row.linkname='/outside';row.size=0;body=b''
                with self.assertRaises(rc.ComponentRejected):rc.inspect_archive(self.archive((row,body)))

    def test_omitted_library_or_undeclared_file_blocks_complete_inventory(self):
        import rust_component as rc
        missing=rc.ARCHIVE_ROOT+'/'+rc.COMPONENT+'/lib/rustlib/'+rc.TARGET+'/lib/libstd-fixture.rlib'
        with self.assertRaises(rc.ComponentRejected):rc.inspect_archive(self.archive(omitted=missing))
        row=tarfile.TarInfo(rc.ARCHIVE_ROOT+'/'+rc.COMPONENT+'/lib/rustlib/'+rc.TARGET+'/lib/extra.rlib');row.size=1
        with self.assertRaises(rc.ComponentRejected):rc.inspect_archive(self.archive((row,b'x')))


if __name__=='__main__':unittest.main()
