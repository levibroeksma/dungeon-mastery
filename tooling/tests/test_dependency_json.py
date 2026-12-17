"""Strict data syntax rejects ambiguous keys and nonfinite numeric literals."""
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from dependency_json import loads


class JsonTests(unittest.TestCase):
    def test_finite_objects_lists_and_utf8_are_retained(self):
        self.assertEqual(loads('{"name":"é","values":[1,1.25,true,null]}'.encode()),
                         {'name': 'é', 'values': [1, 1.25, True, None]})

    def test_ambiguous_malformed_or_nonfinite_input_rejects(self):
        for body in (b'{"a":1,"a":2}', b'{"a":{"b":1,"b":2}}', b'[NaN]', b'[Infinity]',
                     b'[-Infinity]', b'[1e999]', b'[-1e999]', b'"\xff"', b'{} trailing'):
            with self.subTest(body=body), self.assertRaises(ValueError): loads(body)


if __name__ == '__main__': unittest.main()
