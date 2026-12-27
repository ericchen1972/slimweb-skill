import json
import importlib.util
import unittest
from urllib.error import HTTPError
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
            self.base + '/commerce.md': '# SlimWeb Commerce v1\nBase URL ' + api,
            api + '/store': '{"name":"Tea","currency":"TWD"}',
            api + '/products?limit=20': '{"items":[],"next_cursor":"42"}',
        }

    def read(self, url):
        if url not in self.responses:
            raise HTTPError(url, 404, 'missing', {}, None)
        return self.responses[url]

    def test_optional_external_head_capabilities(self):
        endpoint = self.base + '/api/commerce/v1/store'
        self.responses[endpoint] = json.dumps({'name': 'Tea', 'currency': 'TWD',
                                              'brand': {'website': self.origin, 'logo_url': self.origin + '/media/tea.webp',
                                                        'seo': {'title': 'Tea'}}})
        legacy = d.discover(self.base, self.read)
        self.assertFalse(legacy['supports_runs'])
        self.assertFalse(legacy['supports_head_url'])
        self.responses[self.base + '/commerce.md'] += '\nPOST /runs once.\nPOST /checkouts accepts optional head_url alongside items.'
        current = d.discover(self.base, self.read)
        self.assertTrue(current['supports_runs'])
        self.assertTrue(current['supports_head_url'])
        self.assertEqual(current['store']['brand']['website'], self.origin)
        self.assertEqual(current['store']['brand']['logo_url'], self.origin + '/media/tea.webp')
        self.assertEqual(current['api'], self.base + '/api/commerce/v1')

    def test_homepage_and_deep_link(self):
        for url in [self.origin, self.base + '/products/2?q=ignore#detail']:
            result = d.discover(url, self.read)
            self.assertEqual(result['store_url'], self.base)
            self.assertEqual(result['first_page']['next_cursor'], '42')

    def test_no_cross_store(self):
        self.responses[self.origin + '/'] += '<form action="/sites/second/cart">'
        self.responses[self.base + '/commerce.md'] = 'Base URL https://other.example/api/commerce/v1'
        for url in [self.origin, self.base, 'http://shop.example', 'https://a:b@shop.example']:
            with self.assertRaises(ValueError):
                d.discover(url, self.read)

    def test_url_first_and_capabilities_independent_of_path(self):
        for base in [self.origin, self.origin + '/shop', self.base]:
            for sharing in ['popup-v1', 'other', None]:
                api = base + '/custom/v1'
                replies = {
                    base + '/commerce.md': '# SlimWeb Commerce v1\nBase URL ' + api,
                    api + '/store': json.dumps(dict(name='A',currency='JPY',limits={'page':5},member_sharing=sharing)),
                    api + '/products?limit=5': '{"items":[]}',
                }
                calls = []
                def read(url):
                    calls.append(url)
                    return replies[url]
                result = d.discover(base + '/?ref=x', read)
                self.assertEqual(calls, list(replies))
                self.assertEqual(result['member_mode'], 'popup-v1' if sharing == 'popup-v1' else 'guest')

    def test_bad_guide_does_not_trigger_requests(self):
        for api in ['https://foreign.example/api', self.base + '2/api', self.base + '/../api',
                    self.base + '/api?x=1', self.base + '/api\nBase URL ' + self.base + '/api']:
            responses = {self.base + '/commerce.md': '# SlimWeb Commerce v1\nBase URL ' + api}
            with self.assertRaises(ValueError):
                d.discover(self.base + '/commerce.md', responses.__getitem__)

    def test_no_fallback_on_rate_limit(self):
        def limited(url):
            self.assertEqual(url, self.origin + '/commerce.md')
            raise HTTPError(url, 429, 'busy', {}, None)
        with self.assertRaises(HTTPError):
            d.discover(self.origin, limited)
