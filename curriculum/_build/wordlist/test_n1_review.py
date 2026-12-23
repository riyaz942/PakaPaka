# curriculum/_build/wordlist/test_n1_review.py
# -*- coding: utf-8 -*-
import copy
import json
import unittest
from collections import Counter
from pathlib import Path

from wordlist import n1_review as n1

BUILD = Path(__file__).resolve().parents[1]
AUDIT = BUILD.parents[1] / ".workbench/level-preview/data/jlpt_audit.json"


@unittest.skipUnless(AUDIT.exists() and (BUILD / "data/JMdict_e.gz").exists(), "needs the local preview and JMdict")
class N1ReviewTest(unittest.TestCase):
    """The reviewed N1 decisions against the audit of the approved list."""

    @classmethod
    def setUpClass(cls):
        from wordlist.index import JmdictIndex
        cls.audit = json.loads(AUDIT.read_text(encoding="utf-8"))
        cls.pins, cls.index = n1.load_pins(), JmdictIndex()
        cls.units = n1.n1_units(cls.audit)

    def recount(self, audit=None, pins=None):
        return n1.recount(audit or self.audit, pins or self.pins, self.index.glosses)

    def test_counts_of_the_approved_list(self):
        got = self.recount()
        self.assertEqual({k: got[k] for k in ("denominator", "target", "baseline", "r10", "r11")},
                         {"denominator": 2666, "target": 2133, "baseline": 2158, "r10": 2195, "r11": 2192})
        self.assertEqual(Counter(r["basis"] for r in got["rows"]), {"rule": 106, "manual": 179})
        self.assertEqual(Counter(r["verdict"] for r in got["rows"]), {"C": 191, "X": 4, "P": 21, "R": 40, "E": 29})
        self.assertEqual(got["held"], [1204570, 1236080, 1636530])
        self.assertEqual((len(got["removed"]), len(got["recovered"])), (6, 43))

    def test_a_changed_card_stops_the_review(self):
        audit = copy.deepcopy(self.audit)
        next(u for u in audit if u["seq"] == 1407370 and u["level"] == 1)["card"] = "one party"
        with self.assertRaisesRegex(ValueError, "1407370 他方: needs-review"):
            self.recount(audit)

    def test_a_missing_pin_stops_the_review(self):
        with self.assertRaisesRegex(ValueError, "1407370"):
            self.recount(pins={s: p for s, p in self.pins.items() if s != 1407370})

    def test_each_field_of_each_pin_is_checked(self):
        for seq, pin in self.pins.items():
            units, senses = self.units[seq], self.index.glosses(seq)
            n1.validate(seq, units, senses, pin)
            for i in range(len(units)):
                for field in n1.FIELDS:
                    changed = copy.deepcopy(units)
                    changed[i][field] = "changed"
                    with self.assertRaises(ValueError, msg=(seq, field)):
                        n1.validate(seq, changed, senses, pin)
            with self.assertRaises(ValueError):
                n1.validate(seq, units, senses + [["new"]], pin)
            with self.assertRaises(ValueError):
                n1.validate(seq, units[:-1], senses, pin)


if __name__ == "__main__":
    unittest.main()
