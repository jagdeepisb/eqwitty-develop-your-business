from pathlib import Path
import unittest


class PreviewSelection(unittest.TestCase):
    def test_public_fallback(self):
        root = Path(__file__).resolve().parents[1]
        prompt = (root / "prompts/website.md").read_text(encoding="utf-8")
        self.assertIn("Honour an explicit revision first", prompt)
        self.assertIn("latest published non-draft, non-prerelease", prompt)
        self.assertIn("exact published educational release v0.1.0-preview.3", prompt)
        self.assertIn("If you cannot confirm publication, use standalone mode", prompt)
        self.assertIn("label it as a preview", prompt)
        self.assertNotIn("only if I supplied an exact revision", prompt)
