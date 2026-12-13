import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

spec=importlib.util.spec_from_file_location('ecosystem',Path(__file__).resolve().parents[1]/'scripts/ecosystem.py')
ecosystem=importlib.util.module_from_spec(spec);spec.loader.exec_module(ecosystem)

class MarkdownOwnershipTest(unittest.TestCase):
    def test_vendor_submodule_links_belong_to_upstream(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            subprocess.run(['git','init','-q',str(root)],check=True)
            vendor=root/'third_party/core';vendor.mkdir(parents=True)
            (vendor/'.git').write_text('gitdir: ../../.git/modules/core\n')
            (vendor/'README.md').write_text('[upstream-only](absent.md)')
            subprocess.run(['git','-C',str(root),'update-index','--add','--cacheinfo','160000,'+'a'*40+',third_party/core'],check=True)
            self.assertEqual([],ecosystem.check_markdown_links(root))
            (root/'README.md').write_text('[application-owned](missing.md)')
            errors=ecosystem.check_markdown_links(root)
            self.assertEqual(1,len(errors));self.assertIn('missing.md',errors[0])


class MarkdownAnchorsTest(unittest.TestCase):
    def test_headings_duplicates_references_and_html_assets(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            (root/'README.md').write_text('# Main\n[OK](guide.md#same-1)\n[ref]: guide.md#same\n<img src="logo.svg" />\n')
            (root/'guide.md').write_text('# Same\n# Same\n<a id="explicit"></a>\n')
            (root/'logo.svg').write_text('<svg/>')
            self.assertEqual([],ecosystem.check_markdown_links(root))
            (root/'README.md').write_text('[missing](guide.md#gone)\n[local](#absent)')
            self.assertEqual(2,len(ecosystem.check_markdown_links(root)))

    def test_code_examples_are_not_live_links_or_headings(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            (root/'README.md').write_text('```md\n# Fake\n[example](absent.md)\n```\n`[inline](absent.md)`\n# Real\n[ok](#real)')
            self.assertEqual([],ecosystem.check_markdown_links(root))
            self.assertNotIn('fake',ecosystem.heading_anchors((root/'README.md').read_text()))

    def test_historical_repository_alias_is_explicit(self):
        import copy,json
        data=copy.deepcopy(ecosystem.load_manifest())
        component=next(c for c in data['components']if c['id']=='libinfinistream')
        component['repository_aliases']=['https://github.com/gretchycat/libinfinistream']
        self.assertEqual([],ecosystem.validate_manifest(data))
        component['repository_aliases']=['https://example.com/other']
        self.assertTrue(ecosystem.validate_manifest(data))

if __name__=='__main__':unittest.main()
