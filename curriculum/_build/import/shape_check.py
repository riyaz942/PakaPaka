# -*- coding: utf-8 -*-
"""Every part on a kanji card must look like the shape in the kanji. The build stops on a shape that no review has accepted.

shape_reviewed.json is hand-kept. A part passes when its strokes match the radical's own glyph, or when the file lists it:
  names  the stroke source's name -> the radical, for two names of one shape (⻌ -> 辶)
  drawn  radical -> the ways it is drawn inside kanji (stroke types), each compared as a picture (竹 is shorter on top of 筆)
  hand   kanji -> the split that the review wrote, compared as a picture
"""
import json
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

import radical_split as rs

REVIEWED = Path(__file__).resolve().parents[1] / 'shape_reviewed.json'
FAR = .2  # mean distance of one stroke, as a share of the part's size; above it, the drawing needs its own entry
LIKE = str.maketrans('㇏㇀㇙㇚㇓', '㇔㇐㇑㇑㇒')  # stroke endings that only the position changes


def outline(d):
    """Points along an SVG path (KanjiVG uses only M, L, C and S)."""
    tok, i, x, y, cmd, pts, ctrl = re.findall(r'[A-Za-z]|-?\d*\.?\d+', d), 0, 0., 0., '', [], None
    while i < len(tok):
        if tok[i].isalpha(): cmd, i = tok[i], i + 1
        n = {'M': 2, 'L': 2, 'C': 6, 'S': 4, 'Z': 0}[cmd.upper()]
        a, i = [float(t) for t in tok[i:i + n]], i + n
        if cmd.islower(): a = [v + (x, y)[j % 2] for j, v in enumerate(a)]
        if n == 2: pts.append((a[0], a[1])); ctrl = None; cmd = {'M': 'L', 'm': 'l'}.get(cmd, cmd)
        elif n:
            if n == 4: a = ([2 * x - ctrl[0], 2 * y - ctrl[1]] if ctrl else [x, y]) + a
            for t in (.2, .4, .6, .8, 1.):
                u = 1 - t; pts.append(tuple(u**3 * p + 3 * u * u * t * a[j] + 3 * u * t * t * a[2 + j] + t**3 * a[4 + j] for j, p in enumerate((x, y))))
            ctrl = (a[2], a[3])
        if n: x, y = pts[-1]
    return pts


def evenly(pts, n=10):
    at = [0.]
    for a, b in zip(pts, pts[1:]): at.append(at[-1] + math.dist(a, b))
    out, j = [], 0
    for s in range(n):
        t = at[-1] * s / (n - 1)
        while j < len(at) - 2 and at[j + 1] < t: j += 1
        f = (t - at[j]) / ((at[j + 1] - at[j]) or 1)
        out.append(tuple(pts[j][k] + f * (pts[j + 1][k] - pts[j][k]) for k in (0, 1)))
    return out


def drawing(paths):
    """(stroke types, strokes scaled to a unit box)."""
    st = [evenly(outline(p.get('d'))) for p in paths]
    xs, ys = [q[0] for s in st for q in s], [q[1] for s in st for q in s]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    w, h, cx, cy = max(w, .25 * h), max(h, .25 * w), (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    return ''.join(re.sub('[a-z0-9]|/.*', '', p.get(rs.KVG_NS + 'type') or '?') for p in paths), [[((a - cx) / w, (b - cy) / h) for a, b in s] for s in st]


def far(a, b):
    return max(sum(math.dist(p, q) for p, q in zip(s, t)) / len(s) for s, t in zip(a, b))


def unread(pieces, reviewed, shapes):
    """[(kanji, radical, reason, the entry that would accept it)]. shapes: the splits that the review wrote and compared."""
    out, own = [], {}
    with ZipFile(rs.KVG_ZIP) as z:
        files = set(z.namelist())
        def glyph(c):
            f = f'kanji/{ord(c):05x}.svg'
            return drawing(list(ET.fromstring(z.read(f)).find(f".//*[@id='kvg:{ord(c):05x}']").iter(rs.PATH))) if f in files else None
        for k, ps in pieces.items():
            split = ''.join(p.form for p in ps)
            if split == k or shapes.get(k) == split: continue
            if not all(p.groups for p in ps):
                if reviewed['hand'].get(k) != split: out.append((k, split, 'hand split', split))
                continue
            for p in ps:
                names = {g.get(rs.ELEMENT) for g in p.groups}
                if any(n != p.form and reviewed['names'].get(n) != p.form for n in names if len(n) == 1):
                    out.append((k, p.form, 'another shape: ' + '/'.join(names), None)); continue
                if p.form not in own: own[p.form] = glyph(p.form)
                types, st = drawing([x for g in p.groups for x in g.iter(rs.PATH)])
                std = own[p.form]
                if std and types.translate(LIKE) == std[0].translate(LIKE) and far(st, std[1]) <= FAR: continue
                entry = types + ('' if not std or len(std[1]) != len(st) or far(st, std[1]) <= FAR else ' ' + k)
                if entry not in reviewed['drawn'].get(p.form, []): out.append((k, p.form, 'drawn in another way', entry))
    return out


def require(pieces, shapes):
    bad = unread(pieces, json.loads(REVIEWED.read_text(encoding='utf-8')), shapes)
    if bad: raise ValueError('Read these shapes by eye, then correct the split or add them to shape_reviewed.json: ' + '; '.join(f'{k}: {p} ({why}, {entry})' for k, p, why, entry in bad[:20]))
