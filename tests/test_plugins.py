import importlib.util
import gzip
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class PluginTests(unittest.TestCase):
    def setUp(self):
        script = ROOT / 'scripts/build-plugins.py'
        self.assertTrue(script.exists(), 'plugin generator must exist')
        spec = importlib.util.spec_from_file_location('plugins', script)
        self.module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.module)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.out = Path(self.temp.name) / 'plugin'

    def test_catalog_source_order_and_stock_safety(self):
        guide = (ROOT / 'references/catalog-navigation.md').read_text()
        for term in ['只做一次', '不寫自動化程式', '沒有合適的才建立', '不代表同意排程']:
            self.assertIn(term, guide)
        for term in ['同一份來源設定', '重新取得最新資料', '不取詳情或上架', '不自動公開', '保存位置']:
            self.assertIn(term, guide)
        steps = ['這次做完就好，還是以後會常做？', '用戶提供的檔案', '管理後台批次匯出', '已授權的官方 API 或 MCP', 'DOM 擷取是最後手段', '後台仍缺資料才到來源前台']
        positions = [guide.index(step) for step in steps]
        self.assertEqual(positions, sorted(positions))
        for term in ['空白新增範本', '商品 ID 加規格 ID', '明確的 0 才能寫零', 'slimweb_products_inventory_compare', 'slimweb_products_inventory_update', 'expected_stock']:
            self.assertIn(term, guide)
        for path in ['guides/overview.md', 'plugins/saas/skills/slimweb-mcp/SKILL.md', 'plugins/lujiu/skills/slimweb-mcp/SKILL.md']:
            entry = (ROOT / path).read_text()
            self.assertIn('catalog-navigation', entry)
            self.assertIn('這次做完就好，還是以後會常做？', entry)
            self.assertIn('不寫自動化程式，確認常做才建立或重用', entry)
            self.assertLess(entry.index('管理後台找Excel'), entry.index('DOM擷取是最後手段'))
            self.assertIn('先後台，前台只補', entry)
            for feature in ['取得商品資訊', '取得商品列表與庫存', '上架商品', 'tokens']:
                self.assertIn(feature, entry)
                self.assertIn(feature, guide)

    def test_search_setup(self):
        skill = (ROOT / 'SKILL.md').read_text()
        for term in ['reporting', 'platform-managed', 'admin_url', 'resubmit=true', 'pending', 'indexing']:
            self.assertIn(term, skill)
        guide = (ROOT / 'references/reporting.md').read_text()
        for term in ['slimweb_sitemap_get', 'slimweb_search_console_status', 'submit=true', 'resubmit=true', 'refresh=true']:
            self.assertIn(term, guide)

    def test_targets_manifests_and_thin_skill(self):
        for target, url in self.module.TARGETS.items():
            out = self.out / target
            self.module.generate(out, 'slimweb-' + target, url)
            portable = json.loads((out / 'mcp.json').read_text())['mcpServers']['slimweb']
            self.assertEqual(portable['url'], url)
            self.assertEqual(portable['type'], 'streamable-http')
            self.assertEqual(portable, {'type': 'streamable-http', 'url': url})
            self.assertEqual(json.loads((out / '.mcp.json').read_text())['mcpServers']['slimweb'], {'type':'http','url':url})
            self.assertEqual(json.loads((out / 'plugin.json').read_text())['name'], 'slimweb-' + target)
            guide = (out / 'skills/slimweb-mcp/SKILL.md').read_text()
            for term in ['storefront_style_hooks', 'background', 'protected_shell', 'shared_shell_contract', 'fragments.shared_shell', 'primary_images', 'content_images', '規格圖', '延遲圖片', '前台實際載入']:
                self.assertIn(term, guide)
            public = out / 'skills/slimweb-commerce-api'
            self.assertTrue(public.is_dir())
            api_guide = (public / 'SKILL.md').read_text()
            for term in ['no hosting preference', 'ChatGPT Sites', 'Cloudflare Pages', 'external link',
                         'SEO, AEO and GEO', 'brand.website', 'brand.logo_url', 'Facebook and Threads', 'head_url']:
                self.assertIn(term, api_guide)
            for url in ('https://www.fab.com/sellers/Quixel%20Megascans',
                        'https://dev.epicgames.com/documentation/en-us/fab/purchasing-and-downloading-assets-in-fab',
                        'https://www.fab.com/eula'):
                self.assertIn('](' + url + ')', api_guide)
            version = '1.1.31' if target == 'saas' else '1.1.27'
            self.assertEqual(json.loads((out / 'plugin.json').read_text())['version'], version)
            for path in ['SKILL.md', 'agents/openai.yaml', 'references/commerce.md',
                         'references/member.md', 'scripts/discover.py', 'README.md']:
                source = ROOT / 'skills/slimweb-commerce-api' / path
                self.assertEqual((public / path).read_bytes(), source.read_bytes())
                self.assertEqual((ROOT / 'plugins' / target / 'skills/slimweb-commerce-api' / path).read_bytes(), source.read_bytes())
            if target == 'saas':
                self.assertEqual(guide, (ROOT / 'SKILL.md').read_text())
                for term in ['中文預設繁體', 'diagnostics.expected_tools', 'catalog_version', 'slimweb_auth_status', 'slimweb_sites_list', '不重裝', 'https://slimweb.tw/dashboard', 'Web後台', '訂閱管理', '取消訂閱', '無須先登入官網']:
                    self.assertIn(term, guide)
            else:
                self.assertNotIn('slimweb.tw/dashboard', guide)
                self.assertEqual(guide, (ROOT / 'plugins' / target / 'skills/slimweb-mcp/SKILL.md').read_text())
            self.assertFalse((out / 'skills/slimweb-mcp/references').exists())
            self.assertEqual([p.name for p in (out / 'skills/slimweb-mcp').iterdir()], ['SKILL.md'])
            self.assertLess(len((out / 'skills/slimweb-mcp/SKILL.md').read_text().split()), 400)

    def test_codex_portable_http_server_has_only_supported_fields(self):
        # Codex 0.167 rejects unknown fields such as extensions before OAuth starts.
        self.module.generate(self.out, 'slimweb-test', self.module.TARGETS['saas'])
        config = json.loads((self.out / 'mcp.json').read_text())
        for server in config['mcpServers'].values():
            self.assertEqual(set(server) - {'type', 'url', 'headers'}, set())
            self.assertEqual(server['type'], 'streamable-http')
        self.assertEqual(json.loads((self.out / 'plugin.json').read_text())['version'], '1.1.31')

    def test_brand_icons_are_packaged_and_resolve(self):
        self.module.generate(self.out, 'slimweb-test', self.module.TARGETS['saas'])
        manifest = json.loads((self.out / 'plugin.json').read_text())
        interface = manifest['extensions']['com.openai']['interface']
        for key in ['logo', 'composerIcon']:
            icon = (self.out / interface[key]).resolve()
            self.assertTrue(icon.is_relative_to(self.out.resolve()))
            self.assertEqual(icon.read_bytes(), (ROOT / 'assets/slimweb-logo.png').read_bytes())

    def test_exact_custom_url_and_determinism(self):
        url = 'https://merchant.example/mcp?domain=shop.example&tenant=a%2Fb'
        self.module.generate(self.out, 'slimweb-custom', url)
        before = {str(p.relative_to(self.out)):p.read_bytes() for p in self.out.rglob('*') if p.is_file()}
        self.module.generate(self.out, 'slimweb-custom', url, refresh=True)
        self.assertEqual(before, {str(p.relative_to(self.out)):p.read_bytes() for p in self.out.rglob('*') if p.is_file()})
        self.assertEqual(json.loads((self.out / '.mcp.json').read_text())['mcpServers']['slimweb']['url'], url)

    def test_rejects_unsafe_urls_and_names(self):
        for url in ['http://example.com/mcp','https://user:pass@example.com/mcp','https://example.com/mcp#x','https://','https://example.com/mcp?token=secret','https://example.com/ mcp']:
            with self.subTest(url=url), self.assertRaises(ValueError):
                self.module.generate(self.out, 'slimweb-test', url)
        with self.assertRaises(ValueError):
            self.module.generate(self.out, '../escape', 'https://example.com/mcp')

    def test_never_overwrites_arbitrary_directory(self):
        self.out.mkdir()
        marker = self.out / 'user-file'
        marker.write_text('keep')
        for refresh in [False, True]:
            with self.assertRaises(FileExistsError):
                self.module.generate(self.out, 'slimweb-test', 'https://example.com/mcp', refresh=refresh)
        self.assertEqual(marker.read_text(), 'keep')

    def test_refresh_preserves_extra_files_and_rejects_target_change(self):
        self.module.generate(self.out, 'slimweb-test', 'https://example.com/mcp')
        extra = self.out / 'user-notes.txt'
        extra.write_text('preserve')
        self.module.generate(self.out, 'slimweb-test', 'https://example.com/mcp', refresh=True)
        self.assertEqual(extra.read_text(), 'preserve')
        with self.assertRaises(FileExistsError):
            self.module.generate(self.out, 'slimweb-test', 'https://other.example/mcp', refresh=True)

    def test_refresh_removes_obsolete_generated_references(self):
        self.module.generate(self.out, 'slimweb-test', 'https://example.com/mcp')
        old = self.out / 'skills/slimweb-mcp/references'
        old.mkdir(exist_ok=True)
        source = next((ROOT / 'references').glob('*.md'))
        (old / source.name).write_bytes(source.read_bytes())
        self.module.generate(self.out, 'slimweb-test', 'https://example.com/mcp', refresh=True)
        self.assertFalse(old.exists())

    def test_refresh_accepts_unchanged_previous_release_references(self):
        self.module.generate(self.out, 'slimweb-test', 'https://example.com/mcp')
        old = self.out / 'skills/slimweb-mcp/references'
        old.mkdir()
        for source in (ROOT / 'tests/fixtures/full-skill-1.0.1').glob('*.md.gz'):
            data = gzip.decompress(source.read_bytes())
            name = source.name[:-3]
            (old / name).write_bytes(data)
            self.assertNotEqual(data, (ROOT / 'references' / name).read_bytes())
        self.module.generate(self.out, 'slimweb-test', 'https://example.com/mcp', refresh=True)
        self.assertFalse(old.exists())

    def test_refresh_rejects_edited_previous_release_reference(self):
        self.module.generate(self.out, 'slimweb-test', 'https://example.com/mcp')
        old = self.out / 'skills/slimweb-mcp/references'
        old.mkdir()
        source = ROOT / 'tests/fixtures/full-skill-1.0.1/capability-map.md.gz'
        user_file = old / 'capability-map.md'
        edited = gzip.decompress(source.read_bytes()) + b'User customization\n'
        user_file.write_bytes(edited)
        with self.assertRaises(FileExistsError):
            self.module.generate(self.out, 'slimweb-test', 'https://example.com/mcp', refresh=True)
        self.assertEqual(user_file.read_bytes(), edited)

    def test_refresh_preserves_modified_obsolete_references(self):
        self.module.generate(self.out, 'slimweb-test', 'https://example.com/mcp')
        old = self.out / 'skills/slimweb-mcp/references'
        old.mkdir()
        note = old / 'user.md'
        note.write_text('user edit')
        with self.assertRaises(FileExistsError):
            self.module.generate(self.out, 'slimweb-test', 'https://example.com/mcp', refresh=True)
        self.assertEqual(note.read_text(), 'user edit')

    def test_rejects_symlink_in_generated_tree(self):
        self.module.generate(self.out, 'slimweb-test', 'https://example.com/mcp')
        external = Path(self.temp.name) / 'external.json'
        external.write_text('keep')
        destination = self.out / 'plugin.json'
        destination.unlink()
        destination.symlink_to(external)
        with self.assertRaises(FileExistsError):
            self.module.generate(self.out, 'slimweb-test', 'https://example.com/mcp', refresh=True)
        self.assertEqual(external.read_text(), 'keep')

if __name__ == '__main__':
    unittest.main()
