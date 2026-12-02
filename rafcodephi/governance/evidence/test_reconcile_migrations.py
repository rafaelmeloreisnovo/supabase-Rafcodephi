# SPDX-License-Identifier: Apache-2.0
import unittest
from reconcile_migrations import reconcile

RULES = {'example_v1': 'example_v1.sql', 'other_v1': 'other_v1.DRAFT.sql'}


class CrosswalkTests(unittest.TestCase):
    def record(self, name='unknown', version='20260101000000'):
        return {'name': name, 'version': version}

    def test_all_known(self):
        records = [self.record(name, f'2026010100{i:04d}') for i, name in enumerate(RULES)]
        out = reconcile(records, RULES)
        self.assertEqual(out['name_matches'], len(RULES))
        self.assertTrue(all(r['ddl_equivalence'] == 'NOT_TESTED' for r in out['rows']))

    def test_unknown_and_near_match(self):
        out = reconcile([self.record(next(iter(RULES)) + '_v2')], RULES)
        self.assertIsNone(out['rows'][0]['source_candidate'])
        self.assertEqual(out['rows'][0]['state'], 'TOKEN_VAZIO_SOURCE_REF')

    def test_duplicate_version(self):
        with self.assertRaises(ValueError):
            reconcile([self.record(), self.record('other')], RULES)

    def test_invalid_input(self):
        for row in (None, {}, self.record('../private'), self.record(version='x')):
            with self.subTest(row=row), self.assertRaises(ValueError):
                reconcile([row], RULES)

    def test_invalid_rules(self):
        for mapping in ({'example': '../private.sql'}, {'bad/name': 'ok.sql'}, None):
            with self.subTest(mapping=mapping), self.assertRaises(ValueError):
                reconcile([], mapping)

    def test_empty(self):
        self.assertEqual(reconcile([], RULES)['total'], 0)

    def test_no_claim_promotion(self):
        out = reconcile([{**self.record(next(iter(RULES))), 'claim_allowed': True}], RULES)
        self.assertFalse(out['claim_allowed'])
        self.assertFalse(out['rows'][0]['claim_allowed'])


if __name__ == '__main__':
    unittest.main()
