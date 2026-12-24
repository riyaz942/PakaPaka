# curriculum/_build/wordlist/test_n1_review.py
# -*- coding: utf-8 -*-
import copy
import unittest
from collections import Counter

from wordlist import n1_review as n1
from wordlist import testing


@unittest.skipUnless(testing.HAS_SOURCES, testing.NEEDS_SOURCES)
class N1ReviewTest(unittest.TestCase):
    """The reviewed N1 decisions against the audit of the word list that the build makes now."""

    @classmethod
    def setUpClass(cls):
        cls.audit = testing.word_list().audit
        cls.pins, cls.index = n1.load_pins(), testing.index()
        cls.units = n1.n1_units(cls.audit)

    def recount(self, audit=None, pins=None):
        return n1.recount(audit or self.audit, pins or self.pins, self.index.glosses)

    def test_counts_of_the_approved_list(self):
        got = self.recount()
        self.assertEqual({k: got[k] for k in ("denominator", "target", "baseline", "r10", "r11")},
                         {"denominator": 2665, "target": 2132, "baseline": 2173, "r10": 2226, "r11": 2225})
        self.assertEqual(Counter(r["basis"] for r in got["rows"]), {"rule": 116, "manual": 187})
        self.assertEqual(Counter(r["verdict"] for r in got["rows"]), {"C": 212, "R": 57, "P": 18, "E": 15, "X": 1})
        self.assertEqual(got["held"], [1204570])
        self.assertEqual((len(got["removed"]), len(got["recovered"])), (4, 57))

    def test_the_audit_and_the_selection_count_the_same_rows(self):
        got, (credited, rows, _) = self.recount(), testing.word_list().credit[1]
        self.assertEqual((got["baseline"], got["denominator"]), (credited, rows))

    def test_the_evidence_is_in_the_report(self):
        tables = {t["id"]: t for t in testing.word_list().report["tables"]}
        rows = [dict(zip(tables["n1-review"]["cols"], r)) for r in tables["n1-review"]["rows"]]
        self.assertEqual(len(rows), sum(len(r["requirements"]) for r in self.recount()["rows"]))
        pot = next(r for r in rows if r["Word"] == "ポット")
        self.assertEqual((pot["Card"], pot["Decided by"], pot["Decision"]), ("thermos / teapot / coffee pot", "AI review", "counts"))
        self.assertEqual([r[1] for r in tables["n1-counts"]["rows"]], [2132, 2173, 2226, 2225])

    def test_a_changed_card_stops_the_review(self):
        audit = copy.deepcopy(self.audit)
        next(u for u in audit if u["seq"] == 1006320 and u["level"] == 1)["card"] = "one party"
        with self.assertRaisesRegex(ValueError, "1006320 すんなり: needs-review"):
            self.recount(audit)

    def test_a_missing_pin_stops_the_review(self):
        with self.assertRaisesRegex(ValueError, "1006320"):
            self.recount(pins={s: p for s, p in self.pins.items() if s != 1006320})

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
