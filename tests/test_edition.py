"""Offline checks for the distributed teaching material."""
from pathlib import Path
import hashlib
import json
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Edition(unittest.TestCase):
    def test_method_contract(self):
        data = json.loads((ROOT / 'validation/website.json').read_text(encoding='utf-8'))
        files = data['files_sha256']
        self.assertEqual(set(files), set(data['required']))
        for path, digest in files.items():
            self.assertTrue((ROOT / path).resolve().is_relative_to(ROOT))
            self.assertEqual(hashlib.sha256((ROOT / path).read_bytes()).hexdigest(), digest, path)
        for prompt in ('master', 'website'):
            self.assertEqual(files['prompts/' + prompt + '.md'], data[prompt + '_sha256'])

    def test_plain_prompt(self):
        text = (ROOT / 'prompts/website.md').read_text(encoding='utf-8')
        self.assertNotRegex(text, r'[#*]')
        self.assertRegex(text, r'^(Help me |Build a financial model from |Evaluate whether |Prepare my data room )')
        for rule in ('standalone mode', 'human approval', 'below 9 pt', 'cached results',
                     'hex 3B82F6', 'validation/website.json', 'full commit SHA'):
            self.assertIn(rule, text)
        contract = json.loads((ROOT / 'validation/website.json').read_text(encoding='utf-8'))
        self.assertIn('https://github.com/jagdeepisb/' + contract['repository'] + ' ', text)
        self.assertEqual(re.findall(r'^- ([\w/.-]+\.(?:md|json))$', text, re.M), contract['required'])

    def test_markdown_links(self):
        for path in ROOT.rglob('*.md'):
            if any(part.startswith('.') for part in path.relative_to(ROOT).parts):
                continue
            for link in re.findall(r'\]\(([^)]+)\)', path.read_text(encoding='utf-8')):
                if '://' in link or link.startswith(('#', 'mailto:')):
                    continue
                target = (path.parent / link.split('#')[0]).resolve()
                self.assertTrue(target.is_relative_to(ROOT) and target.exists(), (path, link))
