"""Hermetic GitHub advisory metadata responses, never package downloads."""
from datetime import datetime, timezone, timedelta
from email.message import Message
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit
from urllib.request import Request

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_advisories import AdvisoryRejected, fetch_advisories, RejectRedirect, MAX_BYTES

NOW = datetime(2026, 12, 16, 22, tzinfo=timezone.utc)
KINDS = ('reviewed', 'unreviewed', 'malware')


def row(kind='reviewed', name='lodash', ecosystem='npm', withdrawn=None, severity='high'):
    return {'ghsa_id': 'GHSA-2345-cfgh-jmpq', 'severity': severity, 'type': kind,
            'withdrawn_at': withdrawn, 'vulnerabilities': [
                {'package': {'ecosystem': ecosystem, 'name': name},
                 'vulnerable_version_range': '< 4.17.21'}]}


def response(request, body=b'[]'):
    result = Mock(); result.status = 200; result.geturl.return_value = request.full_url
    result.headers = Message(); result.headers['Content-Type'] = 'application/json; charset=utf-8'
    result.read.return_value = body
    result.__enter__ = Mock(return_value=result); result.__exit__ = Mock(return_value=False)
    return result


class AdvisoryTests(unittest.TestCase):
    def lookup(self, handler=None, *, ecosystem='npm', package='lodash', version='4.17.20', token=None):
        requests = []
        def open_request(request, timeout):
            requests.append(request)
            self.assertEqual(timeout, 15)
            return handler(request) if handler else response(request)
        opener = Mock(); opener.open.side_effect = open_request
        env = {} if token is None else {'GH_TOKEN': token}
        with patch.dict('os.environ', env, clear=True), \
             patch('dependency_advisories.build_opener', return_value=opener), \
             patch('dependency_advisories._now', return_value=NOW):
            result = fetch_advisories(ecosystem, package, version)
        return result, requests

    def test_all_types_exact_candidate_no_age_or_severity_filter_and_anonymous_read(self):
        def handle(request):
            kind = parse_qs(urlsplit(request.full_url).query)['type'][0]
            return response(request, json.dumps([row(kind=kind, severity='unknown')]
                            if kind == 'malware' else []).encode())
        result, requests = self.lookup(handle)
        self.assertEqual(len(requests), 3)
        self.assertEqual(result['findings'], [{'id':'GHSA-2345-cfgh-jmpq','severity':'unknown','type':'malware'}])
        self.assertEqual(result['checked_at'], NOW.isoformat())
        for request, kind in zip(requests, KINDS):
            self.assertEqual(request.method, 'GET')
            self.assertEqual(urlsplit(request.full_url).netloc, 'api.github.com')
            query = parse_qs(urlsplit(request.full_url).query)
            self.assertEqual(query, {'ecosystem':['npm'], 'affects':['lodash@4.17.20'],
                                    'is_withdrawn':['false'], 'type':[kind], 'per_page':['100']})
            self.assertNotIn('published', query)
            self.assertFalse(request.has_header('Authorization'))

    def test_scoped_name_encoding_and_cargo_mapping(self):
        result, requests = self.lookup(package='@example/scoped',version='1.2.3')
        self.assertIn('%40example%2Fscoped%401.2.3', requests[0].full_url)
        result, requests = self.lookup(ecosystem='cargo',package='example_crate',version='1.2.3')
        self.assertEqual(result['ecosystem'], 'cargo')
        self.assertEqual(parse_qs(urlsplit(requests[0].full_url).query)['ecosystem'], ['rust'])

    def test_withdrawn_rows_are_validated_and_filtered_even_if_api_filter_ignored(self):
        def handle(request):
            kind = parse_qs(urlsplit(request.full_url).query)['type'][0]
            return response(request,json.dumps([row(kind=kind,withdrawn='2021-10-01T22:04:28Z')]
                            if kind == 'unreviewed' else []).encode())
        self.assertEqual(self.lookup(handle)[0]['findings'], [])

    def test_token_is_sent_only_once_per_request_without_auth_fallback(self):
        _, requests = self.lookup(token='synthetic-token')
        self.assertTrue(all(r.get_header('Authorization') == 'Bearer synthetic-token' for r in requests))
        opener = Mock(); opener.open.side_effect = HTTPError('https://api.github.com/advisories',401,'private-token',{},None)
        with patch.dict('os.environ', {'GH_TOKEN':'synthetic-token'},clear=True), \
             patch('dependency_advisories.build_opener',return_value=opener), self.assertRaises(AdvisoryRejected) as caught:
            fetch_advisories('npm','lodash','4.17.20')
        self.assertEqual(opener.open.call_count,1)
        self.assertNotIn('private-token',str(caught.exception))

    def test_invalid_inputs_and_clock_fail_before_transport(self):
        for args in [('git','lodash','1.0.0'),('npm','../escape','1.0.0'),
                     ('npm','lodash','latest'),('cargo','crate/escape','1.0.0')]:
            with self.subTest(args=args), patch('dependency_advisories.build_opener') as build:
                with self.assertRaises(AdvisoryRejected): fetch_advisories(*args)
                build.assert_not_called()
        for clock in [None, datetime(2026,12,16)]:
            with patch('dependency_advisories._now',return_value=clock), patch('dependency_advisories.build_opener') as build:
                with self.assertRaises(AdvisoryRejected): fetch_advisories('npm','lodash','4.17.20')
                build.assert_not_called()

    def test_backwards_clock_rejected_and_default_clock_is_aware_real_utc(self):
        import dependency_advisories as client
        before=datetime.now(timezone.utc); observed=client._now(); after=datetime.now(timezone.utc)
        self.assertLessEqual(before,observed); self.assertLessEqual(observed,after)
        with patch('dependency_advisories._now',side_effect=[NOW,NOW-timedelta(seconds=1)]), \
             patch('dependency_advisories.build_opener') as build:
            build.return_value.open.side_effect=lambda request,timeout:response(request)
            with self.assertRaises(AdvisoryRejected): fetch_advisories('npm','lodash','4.17.20')

    def test_transport_status_origin_media_encoding_length_and_pagination_reject(self):
        for mutation in ['status','url','media','charset','encoding','length','oversize','link','empty-link','hundred']:
            def handle(request):
                r=response(request)
                if mutation=='status':r.status=302
                if mutation=='url':r.geturl.return_value='https://evil.invalid/advisories'
                if mutation in ('media','charset'):
                    r.headers.replace_header('Content-Type','text/plain' if mutation=='media' else 'application/json; charset=utf-16')
                if mutation=='encoding':r.headers['Content-Encoding']='gzip'
                if mutation=='length':r.headers['Content-Length']='3'
                if mutation=='oversize':r.read.return_value=b' '* (MAX_BYTES+1)
                if mutation in ('link','empty-link'):r.headers['Link']='' if mutation=='empty-link' else '<https://api.github.com/advisories?page=2>; rel="next"'
                if mutation=='hundred':r.read.return_value=json.dumps([row()]*100).encode()
                return r
            with self.subTest(mutation=mutation), self.assertRaises(AdvisoryRejected): self.lookup(handle)

    def test_bad_json_duplicate_keys_nonfinite_and_nonarray_reject(self):
        for body in [b'\xff',b'{',b'{}',b'null',b'[NaN]',b'[{"type":"reviewed","type":"malware"}]']:
            with self.subTest(body=body), self.assertRaises(AdvisoryRejected):
                self.lookup(lambda request:response(request,body))

    def test_numeric_overflow_cannot_hide_in_unselected_response_fields(self):
        def handle(request):
            if parse_qs(urlsplit(request.full_url).query)['type'][0] != 'reviewed':
                return response(request)
            item = row(); item['overflow'] = 1
            body = json.dumps([item]).replace('"overflow": 1', '"overflow": 1e999').encode()
            return response(request, body)
        with self.assertRaises(AdvisoryRejected): self.lookup(handle)

    def test_schema_identity_withdrawal_and_duplicate_ids_reject(self):
        rows=[]
        for key,value in [('ghsa_id','unsafe\nvalue'),('severity','not-real'),('type','malware'),
                          ('withdrawn_at','bad'),('withdrawn_at','2030-01-01T00:00:00Z'),
                          ('vulnerabilities',[])]:
            r=row();r[key]=value;rows.append([r])
        rows += [[row(name='another')],[row(ecosystem='rust')],[row(),row()]]
        r=row();del r['withdrawn_at'];rows.append([r])
        for data in rows:
            with self.subTest(data=data),self.assertRaises(AdvisoryRejected):
                self.lookup(lambda request:response(request,json.dumps(data).encode()))

    def test_service_error_timeout_and_oversized_declared_body_are_sanitized(self):
        for error in [HTTPError('https://private-token.invalid',429,'secret',{},None),
                      URLError('secret body'),TimeoutError('secret token')]:
            with patch('dependency_advisories.build_opener') as build,self.assertRaises(AdvisoryRejected) as caught:
                build.return_value.open.side_effect=error
                fetch_advisories('npm','lodash','4.17.20')
            self.assertNotIn('secret',str(caught.exception))
        def handle(request):
            r=response(request);r.headers['Content-Length']=str(MAX_BYTES+1);return r
        with self.assertRaises(AdvisoryRejected):self.lookup(handle)

    def test_redirect_handler_never_returns_followup_request(self):
        handler=RejectRedirect()
        for code in [301,302,303,307,308]:
            self.assertIsNone(handler.redirect_request(Request('https://api.github.com/advisories'),None,code,'',{},'https://evil.invalid'))


if __name__=='__main__':unittest.main()
