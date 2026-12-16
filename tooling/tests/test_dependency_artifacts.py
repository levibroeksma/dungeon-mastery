"""Known-answer synthetic byte vectors; no package/archive download or execution."""
import base64
from dataclasses import FrozenInstanceError
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dependency_artifacts import ArtifactRejected, MAX_ARTIFACT_BYTES, match_artifact_bytes

SHA256_ABC='ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad'
SHA512_ABC=('ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a'
            '2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f')
SRI_ABC='sha512-'+base64.b64encode(bytes.fromhex(SHA512_ABC)).decode()
NPM='https://registry.npmjs.org/example/-/example-1.0.0.tgz'
CARGO='registry+https://github.com/rust-lang/crates.io-index'


class ArtifactByteTests(unittest.TestCase):
    def test_fixed_npm_and_cargo_vectors_bind_supplied_bytes(self):
        for ecosystem,source,digest in [('npm',NPM,SRI_ABC),('cargo',CARGO,SHA256_ABC)]:
            with self.subTest(ecosystem=ecosystem):
                result=match_artifact_bytes(ecosystem,'example','1.0.0',source,digest,b'abc')
                self.assertEqual((result.ecosystem,result.package,result.version),
                                 (ecosystem,'example','1.0.0'))
                self.assertEqual(result.declaration.source,source)
                self.assertEqual(result.declaration.integrity,digest)
                self.assertEqual(result.byte_count,3)
                self.assertEqual(result.sha256,SHA256_ABC)
                with self.assertRaises(FrozenInstanceError):result.sha256='changed'

    def test_changed_truncated_or_appended_bytes_reject(self):
        for body in [b'abd',b'ab',b'abcd',b'',b'abc\n',b' abc',b'\x00abc']:
            for ecosystem,source,digest in [('npm',NPM,SRI_ABC),('cargo',CARGO,SHA256_ABC)]:
                with self.subTest(body=body,ecosystem=ecosystem),self.assertRaises(ArtifactRejected):
                    match_artifact_bytes(ecosystem,'example','1.0.0',source,digest,body)

    def test_empty_known_answer_vectors_are_hash_matches_not_archive_proof(self):
        sha256='e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'
        sha512=('cf83e1357eefb8bdf1542850d66d8007d620e4050b5715dc83f4a921d36ce9ce'
                '47d0d13c5d85f2b0ff8318d2877eec2f63b931bd47417a81a538327af927da3e')
        for ecosystem,source,digest in [('cargo',CARGO,sha256),
                ('npm',NPM,'sha512-'+base64.b64encode(bytes.fromhex(sha512)).decode())]:
            with self.subTest(ecosystem=ecosystem):
                result=match_artifact_bytes(ecosystem,'example','1.0.0',source,digest,b'')
                self.assertEqual((result.byte_count,result.sha256),(0,sha256))

    def test_invalid_declarations_reject_before_hashing(self):
        cases=[('npm','example','1.0.0',NPM+'?token=secret',SRI_ABC),
               ('npm','example','1.0.0',NPM,'sha256-'+SHA256_ABC),
               ('npm','example','1.0.0',NPM,'sha512-bad'),
               ('npm','example','2.0.0',NPM,SRI_ABC),
               ('npm','../example','1.0.0',NPM,SRI_ABC),
               ('cargo','example','1.0.0','https://mirror.invalid',SHA256_ABC),
               ('cargo','example','1.0.0',CARGO,SHA256_ABC.upper()),
               ('cargo','example','latest',CARGO,SHA256_ABC),
               ('pip','example','1.0.0',CARGO,SHA256_ABC)]
        with patch('dependency_artifacts.hashlib.sha256') as hash_bytes:
            for args in cases:
                with self.subTest(ecosystem=args[0]),self.assertRaises(ArtifactRejected):
                    match_artifact_bytes(*args,b'abc')
            hash_bytes.assert_not_called()

    def test_mutable_views_subclasses_and_nonbytes_reject(self):
        class BytesSubclass(bytes):
            def __len__(self):return 0
        for body in [bytearray(b'abc'),memoryview(b'abc'),BytesSubclass(b'abc'),None,'abc',7]:
            with self.subTest(kind=type(body).__name__),self.assertRaises(ArtifactRejected):
                match_artifact_bytes('npm','example','1.0.0',NPM,SRI_ABC,body)
        class StringSubclass(str):pass
        for index,value in enumerate([None,17,[],{},StringSubclass(SRI_ABC)]):
            args=['npm','example','1.0.0',NPM,SRI_ABC]
            args[index]=value
            with self.subTest(field=index),self.assertRaises(ArtifactRejected):match_artifact_bytes(*args,b'abc')

    def test_real_limit_vector_and_oversize_rejection(self):
        # Literal independently checked with pre-existing OpenSSL, not calculated by this API.
        digest='5b6ff2e19d0da0fe323061018fc381393492884e74af8296c81ab9cb2694783a'
        body=b'a'*(16*1024*1024)
        self.assertEqual(len(body),MAX_ARTIFACT_BYTES)
        result=match_artifact_bytes('cargo','example','1.0.0',CARGO,digest,body)
        self.assertEqual((result.byte_count,result.sha256),(len(body),digest))
        with patch('dependency_artifacts.hashlib.sha256') as hash_bytes:
            with self.assertRaises(ArtifactRejected):
                match_artifact_bytes('cargo','example','1.0.0',CARGO,digest,body+b'a')
            hash_bytes.assert_not_called()

    def test_errors_do_not_include_supplied_payload_or_source(self):
        for source,body in [('https://secret.invalid/token',b'abc'),(NPM,b'NOT_A_SECRET')]:
            with self.assertRaises(ArtifactRejected) as result:
                match_artifact_bytes('npm','example','1.0.0',source,SRI_ABC,body)
            self.assertNotIn('secret.invalid',str(result.exception))
            self.assertNotIn('NOT_A_SECRET',str(result.exception))

    def test_scoped_npm_identity_uses_the_canonical_declaration(self):
        source='https://registry.npmjs.org/@team/example/-/example-1.0.0.tgz'
        result=match_artifact_bytes('npm','@team/example','1.0.0',source,SRI_ABC,b'abc')
        self.assertEqual((result.package,result.declaration.source,result.sha256),
                         ('@team/example',source,SHA256_ABC))

if __name__=='__main__':unittest.main()
