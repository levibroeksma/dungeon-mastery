"""Data and mocked transport boundaries; no live sources, compilers or artifacts."""
from copy import deepcopy
from datetime import datetime, timezone
from email.message import Message
import hashlib
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from urllib.error import HTTPError
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from rust_std_findings import (FindingsRejected, classify, validate_sources, read_document,
    review, BLOG_URL, RUSTSEC_URL, CONTENT_SHA, STD_BLOBS, RUSTSEC_SHA)


def sources():
    rows=[{'path':'content','type':'tree','mode':'040000','sha':CONTENT_SHA}]
    rows += [{'path':'content/'+p,'type':'blob','mode':'100644','sha':s} for p,s in STD_BLOBS.items()]
    return ({'sha':'a'*40,'truncated':False,'tree':rows},
            {'type':'file','path':'rust/std/CVE-2018-1000657.md','sha':RUSTSEC_SHA})


class Response:
    def __init__(self,body=b'{}',url=BLOG_URL):
        self.body=body;self.url=url;self.status=200;self.headers=Message()
        self.headers['Content-Type']='application/json';self.headers['Content-Length']=str(len(body))
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def geturl(self):return self.url
    def read(self,n):return self.body[:n]


class FindingTests(unittest.TestCase):
    def test_fixed_candidate_and_per_finding_statuses_are_not_an_install_permit(self):
        r=classify('1.100.1','stable','wasm32-unknown-unknown')
        self.assertEqual(len(r),6);self.assertEqual(len({x['id'] for x in r}),6)
        self.assertTrue(all(x['status'] in ('addressed','not-applicable') for x in r))
        self.assertEqual(classify('1.2.0','stable','x86_64-unknown-linux-gnu')[0]['status'],'not-applicable')
        with patch('rust_std_findings.read_document',side_effect=[json.dumps(x).encode() for x in sources()]) as reader:
            report=review();self.assertEqual(report['version'],'1.100.1')
            self.assertIn('not-install',report['profile']);self.assertEqual(reader.call_count,2)
            self.assertEqual([c.args[0] for c in reader.call_args_list],[BLOG_URL,RUSTSEC_URL])
            self.assertIsNotNone(datetime.fromisoformat(report['checked_at']).utcoffset())
            # Mocked DATA fixture only, never proof of a live source response.
            payloads=[json.dumps(x).encode() for x in sources()]
            self.assertEqual(report['source_responses'],
                [{'endpoint':url,'sha256':hashlib.sha256(body).hexdigest()}
                 for url,body in zip((BLOG_URL,RUSTSEC_URL),payloads)])

    def test_backwards_real_clock_withholds_even_complete_source_fixture_report(self):
        started=datetime(2026,12,21,4,0,tzinfo=timezone.utc)
        finished=datetime(2026,12,21,3,59,tzinfo=timezone.utc)
        with patch('rust_std_findings.read_document',side_effect=[json.dumps(x).encode() for x in sources()]) as reader, \
             patch('rust_std_findings.datetime') as clock:
            clock.now.side_effect=[started,finished]
            with self.assertRaisesRegex(FindingsRejected,'clock'):review()
            self.assertEqual(reader.call_count,2)

    def test_review_failure_labels_are_fixed_and_never_forward_source_error_text(self):
        with patch('rust_std_findings.read_document',side_effect=FindingsRejected('synthetic private source text')) as reader:
            with self.assertRaisesRegex(FindingsRejected,'blog read') as caught:review()
            self.assertNotIn('synthetic',str(caught.exception))
            self.assertEqual(reader.call_count,1)

    def test_known_affected_versions_block_independently_of_age_or_hash(self):
        cases=[('1.20.0','CVE-2018-1000657'),('1.29.0','CVE-2018-1000810'),
               ('1.34.1','CVE-2019-12083'),('1.58.0','CVE-2022-21658')]
        for version,identifier in cases:
            with self.subTest(version=version):
                rows={x['id']:x for x in classify(version,'stable','x86_64-unknown-linux-gnu')}
                self.assertEqual(rows[identifier]['status'],'blocked-or-unresolved')

    def test_channel_residual_platforms_and_incomplete_windows_fix_remain_blocked(self):
        for channel in ('nightly','beta'):
            self.assertTrue(all(x['status']=='blocked-or-unresolved' for x in classify('1.100.1',channel,'wasm32-unknown-unknown')))
        for target,macos in [('x86_64-unknown-redox',None),('x86_64-apple-darwin',None),('x86_64-apple-darwin','10.9')]:
            rows={x['id']:x for x in classify('1.100.1','stable',target,macos_version=macos)}
            self.assertEqual(rows['CVE-2022-21658']['status'],'blocked-or-unresolved')
        self.assertEqual({x['id']:x for x in classify('1.100.1','stable','x86_64-apple-darwin',macos_version='10.10')}['CVE-2022-21658']['status'],'addressed')
        r={x['id']:x for x in classify('1.77.2','stable','x86_64-pc-windows-msvc')}
        self.assertEqual(r['CVE-2024-24576']['status'],'addressed')
        self.assertEqual(r['CVE-2024-43402']['status'],'blocked-or-unresolved')
        self.assertEqual({x['id']:x for x in classify('1.34.2','stable','wasm32-unknown-unknown')}['CVE-2019-12083']['status'],'addressed')

    def test_malformed_or_unsupported_inputs_do_not_produce_assessments(self):
        for args in [('1.100.1-nightly','stable','wasm32-unknown-unknown'),('01.2.3','stable','wasm32-unknown-unknown'),
                     ('1.2.3','other','wasm32-unknown-unknown'),('1.2.3','stable','unknown-target'),(True,'stable','wasm32-unknown-unknown')]:
            with self.subTest(args=args),self.assertRaises(FindingsRejected):classify(*args)
        with self.assertRaises(FindingsRejected):classify('1.100.1','stable','x86_64-apple-darwin',macos_version='old')
        with self.assertRaises(FindingsRejected):classify('1.100.1','stable','wasm32-unknown-unknown',macos_version='10.9')

    def test_reviewed_source_metadata_is_literal_bound_complete_and_unique(self):
        b,r=sources();self.assertEqual(validate_sources(b,r)['content_tree_sha'],CONTENT_SHA)
        for mode in ('truncated','missing','changed-content','changed-blob','duplicate','bad-path','unknown-type','oversized','record-sha','record-path'):
            blog,record=deepcopy(b),deepcopy(r)
            if mode=='truncated':blog['truncated']=True
            if mode=='missing':blog['tree'].pop()
            if mode=='changed-content':blog['tree'][0]['sha']='b'*40
            if mode=='changed-blob':blog['tree'][1]['sha']='b'*40
            if mode=='duplicate':blog['tree'].append(deepcopy(blog['tree'][0]))
            if mode=='bad-path':blog['tree'][0]['path']='../content'
            if mode=='unknown-type':blog['tree'][0]['type']='future'
            if mode=='oversized':blog['tree']*=1000
            if mode=='record-sha':record['sha']='b'*40
            if mode=='record-path':record['path']='another'
            with self.subTest(mode=mode),self.assertRaises(FindingsRejected):validate_sources(blog,record)

    def test_transport_rejects_before_open_and_never_retries_auth_failure(self):
        with patch('rust_std_findings.build_opener') as opener:
            for url in ('https://outside.invalid/',BLOG_URL+'&extra=1','http://api.github.com/',RUSTSEC_URL+'#fragment'):
                with self.assertRaises(FindingsRejected):read_document(url)
            opener.assert_not_called()
        with patch.dict('os.environ',{'GH_TOKEN':'synthetic-fixture'}),patch('rust_std_findings.build_opener') as opener:
            opener.return_value.open.side_effect=HTTPError(BLOG_URL,401,'synthetic',{},None)
            with self.assertRaises(FindingsRejected) as caught:read_document(BLOG_URL)
            self.assertNotIn('synthetic',str(caught.exception))
            self.assertEqual(opener.return_value.open.call_count,1)
            request=opener.return_value.open.call_args.args[0]
            self.assertEqual(request.get_header('Authorization'),'Bearer synthetic-fixture')

    def test_transport_checks_required_headers_shapes_lengths_and_json(self):
        for mode in ('good','missing-type','duplicate-type','duplicate-length','duplicate-encoding','wrong-status','wrong-media','wrong-charset','link','encoding','redirect','length','oversized','duplicate-json','malformed-json'):
            response=Response()
            if mode=='missing-type':del response.headers['Content-Type']
            if mode=='duplicate-type':response.headers['Content-Type']='application/json'
            if mode=='duplicate-length':response.headers['Content-Length']='2'
            if mode=='duplicate-encoding':
                response.headers['Content-Encoding']='identity';response.headers['Content-Encoding']='identity'
            if mode=='wrong-status':response.status=403
            if mode=='wrong-media':response.headers.replace_header('Content-Type','text/plain')
            if mode=='wrong-charset':response.headers.replace_header('Content-Type','application/json; charset=latin1')
            if mode=='link':response.headers['Link']='next'
            if mode=='encoding':response.headers['Content-Encoding']='gzip'
            if mode=='redirect':response.url=RUSTSEC_URL
            if mode=='length':response.headers.replace_header('Content-Length','100')
            if mode=='oversized':response.body=b'x'*(2*1024*1024+1);response.headers.replace_header('Content-Length',str(len(response.body)))
            if mode=='duplicate-json':response.body=b'{"a":1,"a":2}';response.headers.replace_header('Content-Length',str(len(response.body)))
            if mode=='malformed-json':response.body=b'not-json';response.headers.replace_header('Content-Length',str(len(response.body)))
            with self.subTest(mode=mode),patch('rust_std_findings.build_opener') as opener:
                opener.return_value.open.return_value=response
                if mode=='good':self.assertEqual(read_document(BLOG_URL),b'{}')
                else:
                    with self.assertRaises(FindingsRejected):read_document(BLOG_URL)
                self.assertEqual(opener.return_value.open.call_count,1)

if __name__=='__main__':unittest.main()
