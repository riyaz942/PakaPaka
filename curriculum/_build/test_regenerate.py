# curriculum/_build/test_regenerate.py
import json
import os
import sys
import tempfile
import unittest

BUILD_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BUILD_DIR)

import regenerate  # noqa: E402


class RegenerateTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        os.makedirs(os.path.join(self.root, "radicals"))
        self.path = os.path.join(self.root, "radicals", "mnemonics.json")
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(
                {"ichi": {"mnemonic_text": "x", "_meta": {"review_status": "reviewed"}},
                 "ni": {"mnemonic_text": "y"}},
                f,
            )

    def entries(self):
        with open(self.path, encoding="utf-8") as f:
            return json.load(f)

    def test_mark_then_list_then_clear(self):
        regenerate.mark("radicals", "visual_mnemonic_url", ["ichi", "ni"], self.root)
        self.assertEqual(regenerate.marked("radicals", "visual_mnemonic_url", self.root), ["ichi", "ni"])
        # another field is a different mark, and the review status is kept
        self.assertEqual(regenerate.marked("radicals", "mnemonic_text", self.root), [])
        self.assertEqual(self.entries()["ichi"]["_meta"]["review_status"], "reviewed")
        regenerate.clear("radicals", "visual_mnemonic_url", ["ichi"], self.root)
        self.assertEqual(regenerate.marked("radicals", "visual_mnemonic_url", self.root), ["ni"])

    def test_clear_last_mark_leaves_no_empty_list_or_meta(self):
        regenerate.mark("radicals", "visual_mnemonic_url", ["ni"], self.root)
        regenerate.clear("radicals", "visual_mnemonic_url", ["ni"], self.root)
        self.assertEqual(self.entries()["ni"], {"mnemonic_text": "y", "_meta": {}})

    def test_two_fields_on_one_slug_clear_independently(self):
        regenerate.mark("radicals", "visual_mnemonic_url", ["ichi"], self.root)
        regenerate.mark("radicals", "mnemonic_text", ["ichi"], self.root)
        regenerate.clear("radicals", "visual_mnemonic_url", ["ichi"], self.root)
        self.assertEqual(self.entries()["ichi"]["_meta"]["regenerate"], ["mnemonic_text"])

    def test_unknown_slug_or_field_refuses_and_writes_nothing(self):
        before = self.entries()
        with self.assertRaises(SystemExit):
            regenerate.mark("radicals", "visual_mnemonic_url", ["ichi", "nope"], self.root)
        with self.assertRaises(SystemExit):
            regenerate.mark("radicals", "image", ["ichi"], self.root)
        self.assertEqual(self.entries(), before)


if __name__ == "__main__":
    unittest.main()
