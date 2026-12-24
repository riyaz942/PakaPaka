# curriculum/_build/import/test_build_decomposition.py
# -*- coding: utf-8 -*-
import json
import os
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

IMPORT_DIR = os.path.dirname(os.path.abspath(__file__))
BUILD_DIR = os.path.dirname(IMPORT_DIR)
sys.path[:0] = [IMPORT_DIR, BUILD_DIR]

import build_decomposition as bd  # noqa: E402
import radical_split as rs  # noqa: E402
import shape_check  # noqa: E402
from wordlist import testing  # noqa: E402

PREVIEW = Path(BUILD_DIR).parents[1] / ".workbench/level-preview/preview.html"
MOBILE = Path(BUILD_DIR).parents[1] / "mobile"
FONT = MOBILE / "node_modules/@expo-google-fonts/noto-sans-jp/500Medium/NotoSansJP_500Medium.ttf"
# The radical review of 24 December 2026 (spec §35): the parts that it corrected, and the radicals that it named again. 礻: the operator, §37.2.
CORRECTED_PARTS = set("感減威笑妖茂抑収拳勝騰舗挿互蒸声眉繊亀縄蝿壺確鶴師候")
NEW_NAMES = set("召参倉申甫尃尞氐壬戊禹莫𢦏支丞蒦辟卂戍亶豸丘耒必之乃疋㓁广斗礻")
DRAWN_BY_THE_DEVICE = set("㑒业乡戋电龶龷")  # no bundled font has them; the released app shows them with the device's font
HAS_KANJIVG = os.path.exists(rs.KVG_ZIP)


def read(name):
    return json.loads(Path(BUILD_DIR, name).read_text(encoding="utf-8"))


def covered(nodes, visible):
    """(shapes found, strokes) of the visible parts, in the tree that load_kanjivg reads on its own."""
    found, count = set(), 0
    for raw, children, strokes in nodes:
        form = bd.FORM_ALIASES.get(raw, raw)
        names = set(bd.FORM_EXPANSIONS.get(form, [form]))
        if names <= visible:
            found |= names
            count += strokes
        else:
            inner, n = covered(children, visible)
            found |= inner
            count += n
    return found, count


def font_characters(path):
    """The characters that a TrueType font can draw (its cmap table, formats 4 and 12)."""
    data = Path(path).read_bytes()
    u16, u32 = (lambda at: int.from_bytes(data[at:at + 2], "big")), (lambda at: int.from_bytes(data[at:at + 4], "big"))
    cmap = next(u32(12 + 16 * i + 8) for i in range(u16(4)) if data[12 + 16 * i:16 + 16 * i] == b"cmap")
    out = set()
    for i in range(u16(cmap + 2)):
        t = cmap + u32(cmap + 4 + 8 * i + 4)
        if u16(t) == 12:
            for g in range(u32(t + 12)):
                out |= set(range(u32(t + 16 + 12 * g), u32(t + 20 + 12 * g) + 1))
        elif u16(t) == 4:
            n = u16(t + 6)
            for s in range(n // 2):
                end, start = u16(t + 14 + 2 * s), u16(t + 16 + n + 2 * s)
                delta, at = u16(t + 16 + 2 * n + 2 * s), t + 16 + 3 * n + 2 * s
                for c in range(start, end + 1):
                    glyph = c + delta if not u16(at) else u16(at + u16(at) + 2 * (c - start))
                    if glyph & 0xFFFF and c != 0xFFFF:
                        out.add(c)
    return {chr(c) for c in out if c < 0x110000}


@unittest.skipUnless(HAS_KANJIVG, "needs fetch_sources.sh")
class SplitTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kanji = [c for _, c in bd.load_corpus()]
        cls.gloss = staticmethod(bd.glosses())
        cls.natural = cls.split(shapes={})  # without the hand splits of revision 14
        cls.pieces = cls.split()

    @classmethod
    def split(cls, shapes=None):
        return rs.build_pieces(cls.kanji, lambda c: cls.gloss(c) is not None, bd.SHAPE_PARTS if shapes is None else shapes)

    def parts(self, kanji, pieces=None):
        return "".join(p.form for p in (pieces or self.pieces)[kanji])

    def test_complete_and_incomplete_splits(self):
        for k, want in {"気": "气乂", "汽": "氵气", "物": "牛勿", "易": "日勿", "決": "氵夬", "語": "言五口", "体": "亻本", "擁": "扌亠乡隹",
                        "降": "⻖夅", "乞": "𠂉乙", "塞": "宀井一八土", "膝": "月桼", "漆": "氵桼"}.items():
            self.assertEqual(self.parts(k), want, k)

    def test_repeated_and_interrupted_parts(self):
        for k, want in {"準": "氵隹十", "修": "攸彡", "戚": "戊上小", "充": "亠厶儿", "随": "⻖有辶", "武": "一弋止", "林": "木木",
                        "品": "口口口", "棚": "木月月", "唱": "口日日"}.items():
            self.assertEqual(self.parts(k), want, k)

    def test_the_shapes_are_the_shapes_in_the_kanji(self):
        for k, want in {"学": "⺍冖子", "光": "⺍一儿", "着": "⺷丿目", "尊": "丷酉寸", "冬": "夂丶丶"}.items():
            self.assertEqual(self.parts(k), want, k)

    def test_an_unknown_part_or_a_missing_stroke_blocks_a_split(self):
        svg = f'<g xmlns="{rs.SVG_NS[1:-1]}" xmlns:kvg="{rs.KVG_NS[1:-1]}"><g kvg:element="一"><path/></g>{{}}</g>'
        piece = lambda extra: rs.Piece("二", (ET.fromstring(svg.format(extra)),))  # noqa: E731
        self.assertIsNone(rs.children(piece("<path/>"), bool))
        self.assertIsNone(rs.children(piece(""), lambda f: False))
        self.assertIsNone(rs.expand([piece(""), piece("<path/>")], "二", bool))

    def test_every_split_accounts_for_every_stroke(self):
        tree, strokes = bd.load_kanjivg()
        count = {"⺍": 3, "⺤": 4, "⺷": 6, "⺦": 3, "⺗": 4, "㔾": 2, "𠔉": 6, "卂": 3, "业": 5, "卬": 4, "𢦏": 6, "丩": 2, "𠂤": 6}
        drawn = {"瞬": 1, "爵": -1, "壺": -1}  # 舛 has one stroke more in 瞬, 艮 one less in 爵, 亞 one less in 壺
        bad = []
        for k, pieces in self.pieces.items():
            split = [p.form for p in pieces]
            if split == [k] or k in bd.REPEATED_COMPONENT:
                continue
            if k in bd.SHAPE_PARTS or k in bd.KANJI_OVERRIDES:
                ok = sum(count.get(c) or bd.HAND_STROKES.get(c) or strokes(c) for c in split) + drawn.get(k, 0) == strokes(k)
            else:
                ok = covered(tree(k), set(split)) == (set(split), strokes(k))
            if not ok:
                bad.append(k + "".join(split))
        self.assertEqual(bad, [])

    def test_an_unread_shape_stops_the_build(self):
        reviewed = read("shape_reviewed.json")
        self.assertEqual(shape_check.unread(self.pieces, reviewed, bd.SHAPE_PARTS), [])
        with self.assertRaisesRegex(ValueError, "尊: 八酉寸"):
            shape_check.require({"尊": [rs.Piece(c) for c in "八酉寸"]}, bd.SHAPE_PARTS)

    def test_the_check_finds_a_folded_shape(self):
        folded = {"学": [rs.Piece("小", p.groups) if p.form == "⺍" else p for p in self.natural["学"]]}
        self.assertEqual([(k, form) for k, form, *_ in shape_check.unread(folded, read("shape_reviewed.json"), {})][:1], [("学", "小")])

    def test_the_splits_equal_the_approved_preview(self):
        want = testing.golden()["dec"]
        got = {k: list(dict.fromkeys(p.form for p in ps)) for k, ps in self.pieces.items()}
        self.assertEqual({k for k in got if got[k] != want.get(k)}, CORRECTED_PARTS | {"愁"})  # 愁 is new, for 郷愁


class DecompositionFileTest(unittest.TestCase):
    data = read("decomposition.json")

    def test_a_repeated_part_is_shown_each_time_and_taught_once(self):
        self.assertEqual((self.data["decomposition"]["林"], self.data["display"]["林"]), (["木"], ["木", "木"]))
        self.assertEqual({k: list(dict.fromkeys(v)) for k, v in self.data["display"].items()}, {k: self.data["decomposition"][k] for k in self.data["display"]})

    def test_the_radicals(self):
        from wordlist.baseline import load_baseline
        used = {c for parts in self.data["decomposition"].values() for c in parts}
        taught = bd.load_authored()
        names = {r["form"]: r["meaning"] for r in self.data["radicals"]}
        self.assertEqual(used, set(names) | (set(taught) & used))
        self.assertEqual(len(used), 701)
        today = {i["form"]: i["slug"] for i in load_baseline().items if i["kind"] == "radical"}
        self.assertEqual(len(set(today) - used - {"爿"}), 145)
        slugs = {r["form"]: r["slug"] for r in self.data["radicals"]}
        self.assertEqual({c for c, s in slugs.items() if today.get(c, s) != s}, set())
        self.assertEqual(slugs["⺦"], today["爿"])

    @unittest.skipUnless(testing.HAS_SOURCES, testing.NEEDS_SOURCES)
    def test_every_radical_has_its_own_name(self):
        gloss = bd.glosses()
        used = {c for parts in self.data["decomposition"].values() for c in parts}
        names = Counter(gloss(c).strip().lower() for c in used)
        self.assertEqual([n for n, times in names.items() if times > 1], [])
        self.assertEqual([gloss(c) for c in "⺍勿耂卯"], ["sparks", "ban", "old man", "rabbit"])

    @unittest.skipUnless(PREVIEW.exists(), "needs the approved preview")
    def test_the_names_equal_the_approved_preview(self):
        page = json.loads(PREVIEW.read_text(encoding="utf-8").split("const D = ")[1].split(";\n")[0])
        gloss = bd.glosses()
        self.assertEqual({r[1] for r in page["rows"] if r[0] == "r" and gloss(r[1]) != r[2]}, NEW_NAMES)

    @unittest.skipUnless(FONT.exists(), "needs npm ci in mobile/")
    def test_the_app_can_draw_every_radical(self):
        outlines = set(re.findall(r"^  '(.+)':", (MOBILE / "src/constants/drawnGlyphs.ts").read_text(encoding="utf-8"), re.M))
        used = {c for parts in self.data["decomposition"].values() for c in parts}
        self.assertEqual(used - font_characters(FONT) - outlines, DRAWN_BY_THE_DEVICE)


if __name__ == "__main__":
    unittest.main()
