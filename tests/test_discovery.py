import importlib.util
import unittest
from pathlib import Path

script = Path(__file__).resolve().parents[1] / 'skills/slimweb-commerce-api/scripts/discover.py'
spec = importlib.util.spec_from_file_location('discovery', script)
d = importlib.util.module_from_spec(spec)
spec.loader.exec_module(d)


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.origin = 'https://shop.example'
        self.base = self.origin + '/sites/swcb_test'
        api = self.base + '/api/commerce/v1'
        self.responses = {
            self.origin + '/': '<a href="https://other.example/sites/b">other</a><a href="/sites/swcb_test/p">product</a>',
            self.base + '/commerce.md': 'Base URL ' + api,
            api + '/store': '{"name":"Tea","currency":"TWD"}',
            api + '/products?limit=20': '{"items":[],"next_cursor":"42"}',
        }

    def test_homepage_and_deep_link(self):
        for url in [self.origin, self.base + '/products/2?q=ignore#detail']:
            result = d.discover(url, self.responses.__getitem__)
            self.assertEqual(result['store_url'], self.base)
            self.assertEqual(result['first_page']['next_cursor'], '42')

    def test_no_cross_store(self):
        self.responses[self.origin + '/'] += '<form action="/sites/second/cart">'
        self.responses[self.base + '/commerce.md'] = 'Base URL https://other.example/api/commerce/v1'
        for url in [self.origin, self.base, 'http://shop.example', 'https://a:b@shop.example']:
            with self.assertRaises(ValueError):
                d.discover(url, self.responses.__getitem__)
