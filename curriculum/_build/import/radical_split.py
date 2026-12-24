# -*- coding: utf-8 -*-
"""Split a kanji into radicals by the strokes of its KanjiVG glyph.

A split is used only when its parts hold every stroke of the kanji. A radical that very few kanji need is split again, so
the learner meets fewer radicals. A part that comes twice (林 = 木 木) is shown twice and taught once."""
from collections import Counter
from dataclasses import dataclass
import os
import xml.etree.ElementTree as ET
from zipfile import ZipFile

KVG_ZIP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "kanjivg-main.zip")
KVG_NS = "{http://kanjivg.tagaini.net}"
SVG_NS = "{http://www.w3.org/2000/svg}"
ELEMENT, PART, NUMBER, PATH = KVG_NS + "element", KVG_NS + "part", KVG_NS + "number", SVG_NS + "path"
# A radical with at most `uses` kanji is split when the kanji then has at most `parts` different radicals.
SPLIT_LIMITS = ({"parts": 3, "uses": 2}, {"parts": 4, "uses": 1})


@dataclass
class Piece:
    form: str
    groups: tuple = ()  # the SVG groups of the part in this kanji; empty for a hand split


def _labelled(group):
    """The nearest named groups. Each group stays apart, so a repeated part is not one part."""
    for child in group:
        if child.get(ELEMENT):
            yield child
        elif child.tag != PATH:
            yield from _labelled(child)


def children(piece, named):
    """The parts of a piece, or None when they do not hold every stroke or a part has no name."""
    from build_decomposition import FORM_ALIASES, FORM_EXPANSIONS
    grouped, fragments = [], {}
    for parent in piece.groups:
        nodes = list(_labelled(parent))
        paths = set(parent.iter(PATH))  # 气 has two bare strokes below 𠂉: no named group holds them
        if not paths or paths != {p for node in nodes for p in node.iter(PATH)}:
            return None
        for node in nodes:
            raw = node.get(ELEMENT)
            form = FORM_ALIASES.get(raw, raw)
            if not node.get(PART):
                grouped.append(Piece(form, (node,)))
                continue
            key = (raw, node.get(NUMBER))  # 隹 in 準 is written in two parts: one radical
            if key not in fragments:
                fragments[key] = Piece(form)
                grouped.append(fragments[key])
            fragments[key].groups += (node,)
    result = []
    for child in grouped:
        if len(child.form) != 1:  # a shape with no character of its own: use its parts
            inner = children(child, named)
            if not inner:
                return None
            result += inner
        elif child.form in FORM_EXPANSIONS:
            if sum(len(list(g.iter(PATH))) for g in child.groups) != 3:
                return None
            result += [Piece(f) for f in FORM_EXPANSIONS[child.form]]
        else:
            result.append(child)
    return result if result and all(named(p.form) for p in result) else None


def expand(pieces, form, named):
    """The pieces with `form` replaced by its own parts, or None when that split is not complete."""
    out = []
    for piece in pieces:
        if piece.form != form:
            out.append(piece)
            continue
        parts = children(piece, named)
        if not parts or any(p.form == form or (len(p.groups) == 1 and p.groups[0].get(PART)) for p in parts):
            return None
        out += parts
    return out


def build_pieces(kanji, named, shapes) -> dict:
    """kanji -> [Piece] in writing order. `named` says if a part has a name; `shapes` holds the splits that the review accepted."""
    from build_decomposition import KANJI_OVERRIDES
    pieces = {}
    with ZipFile(KVG_ZIP) as archive:
        files = {n.rsplit("/", 1)[-1]: n for n in archive.namelist()}
        for k in kanji:
            if k in KANJI_OVERRIDES:
                pieces[k] = [Piece(c) for c in KANJI_OVERRIDES[k]]
                continue
            code = f"{ord(k):05x}"
            root = ET.fromstring(archive.read(files[f"{code}.svg"])).find(f".//*[@id='kvg:{code}']") if f"{code}.svg" in files else None
            pieces[k] = (children(Piece(k, (root,)), named) if root is not None else None) or [Piece(k)]
    for limit in SPLIT_LIMITS:
        changed = True
        while changed:
            changed = False
            uses = Counter(f for ps in pieces.values() for f in {p.form for p in ps})
            for k, ps in pieces.items():
                for form in dict.fromkeys(p.form for p in ps):
                    if form in pieces or uses[form] > limit["uses"]:  # a radical that is also a kanji stays
                        continue
                    split = expand(ps, form, named)
                    if split and len({p.form for p in split}) <= limit["parts"]:
                        pieces[k], changed = split, True
                        break
    pieces.update({k: [Piece(c) for c in shapes[k]] for k in pieces if k in shapes})
    if nameless := {p.form for ps in pieces.values() for p in ps if not named(p.form)}:
        raise ValueError(f"these radicals have no name; add them to HAND_NAMED: {' '.join(sorted(nameless))}")
    return pieces
