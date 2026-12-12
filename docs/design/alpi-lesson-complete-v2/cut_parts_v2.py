"""Cut the v2 puppet parts and the four faces; write them to ./parts/.

Parts sheet (../alpi-rig/parts.png): head, body, tail, scarf. They fit the
v2 view. The sheet's ears and legs do not: the board's ears are 0.7x the sheet
ears (a scaled sheet ear would get a thin inner line) and the board's legs are
short thick columns with big hooves. Those come from storyboard panel 4.

Each board cut keeps the visible drawing and adds a hidden extension (cream
fill) that runs under the head or the body, so a turned part never shows a
cut edge. Then the outer ink ring is redrawn at INK_PX.

Faces come from the storyboard, as in v1's trace_faces.py: ink and the
colours it encloses only; the fleece is dropped.

Never calls trace_parts.trace_parts(): that rewrites ../alpi-daily-welcome/parts/.
"""
from pathlib import Path
import math
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
import vtracer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'alpi-daily-welcome'))
import trace_parts as tp  # noqa: E402
from trace_parts import INK, FLEECE, svg_groups  # noqa: E402

PARTS = HERE / 'parts'
BOARD = HERE / 'storyboard.png'
INK_PX = 8.5  # outline width on stage, like the skull
CREAM = FLEECE[0]
# Board x - OFF[panel] = stage x: every panel is registered on its floor shadow centre.
OFF = (-24, 469, 978, 1531)


def thick_ink(piece, sx=1.0, sy=1.0):
    """Redraw the outer ink ring so it lands at INK_PX on stage (part drawn at sx, sy)."""
    alpha = np.array(piece.getchannel('A')) > 127
    rx, ry = INK_PX / sx, INK_PX / sy
    yy, xx = np.ogrid[-math.ceil(ry):math.ceil(ry) + 1, -math.ceil(rx):math.ceil(rx) + 1]
    inner = ndimage.binary_erosion(alpha, (xx / rx) ** 2 + (yy / ry) ** 2 <= 1)
    out = piece.copy()
    out.paste(INK, mask=Image.fromarray(((alpha & ~inner) * 255).astype(np.uint8)))
    return out


# ------------------------------------------------------------ board cuts
# Cheeks (found by colour on the board) and muzzle pad: centre x, y, radius x, y, board px.
CHEEKS = [[(85, 442, 20, 13), (231, 463, 20, 13)], [(633, 276, 20, 14), (784, 290, 20, 14)],
          [(1095, 457, 20, 13), (1244, 473, 20, 14)], [(1653, 370, 20, 13), (1804, 372, 20, 14)]]
PADS = [(152, 440, 38, 32), (706, 290, 44, 46), (1170, 468, 44, 46), (1727, 360, 40, 32)]

# Ears: the ink-free regions at the seeds (rim, pink, back), grown over their
# outline. Legs: the keep polygon. extend: hidden polygon under the head/body,
# painted cream; its top edge sits on the head's scallop ink so that line is
# not carried by the ear. pivot: the joint. All board px.
BOARD_CUTS = {
    # The skull, with the face painted out (faces are their own layers).
    'head': dict(box=(1584, 176, 1894, 462), seeds=[(1740, 228)], extend=[], clear_face=True,
                 pivot=(1738, 440)),
    'ear-left': dict(
        box=(1596, 140, 1722, 310), seeds=[(1632, 220), (1652, 220), (1690, 200), (1640, 180)],
        extend=[(1616, 276), (1636, 260), (1652, 250), (1664, 234), (1676, 218), (1694, 208),
                (1706, 203), (1700, 250), (1680, 272), (1640, 280)],
        pivot=(1630, 266)),  # left end of the base: a clockwise turn sinks the base into the head
    'ear-right': dict(
        box=(1782, 140, 1900, 310), seeds=[(1855, 210), (1872, 235), (1862, 180), (1824, 200)],
        # Continues the ear's left edge smoothly down to the base (no notch to show on a turn).
        extend=[(1799, 206), (1791, 230), (1798, 258), (1820, 278), (1850, 284), (1874, 278),
                (1868, 266), (1850, 262), (1832, 248), (1820, 232), (1808, 214)],
        pivot=(1830, 262)),
    'leg-front': dict(
        box=(1640, 500, 1746, 700), keep=[(1644, 614), (1742, 614), (1742, 696), (1644, 696)],
        extend=[(1652, 618), (1735, 618), (1735, 500), (1652, 500)],
        pivot=(1694, 586)),
    'leg-hind': dict(
        box=(1852, 500, 1944, 700), keep=[(1857, 614), (1940, 614), (1940, 696), (1857, 696)],
        extend=[(1862, 618), (1925, 618), (1925, 500), (1862, 500)],
        pivot=(1893, 586)),
}


def _exterior(rgb):
    """Paper, the floor shadow, and the red hanamaru stroke behind the right ear."""
    r, g, b = (rgb[..., k].astype(int) for k in range(3))
    lo, hi = rgb.min(2).astype(int), rgb.max(2).astype(int)
    white = (lo > 211) & (hi - lo < 17)
    shadow = (hi + lo > 300) & (hi + lo < 456) & (hi - lo < 45) & (r < 238)
    red = (r > 170) & (g < 140) & (b < 140) & (r - g > 70)
    return white | shadow | red


def board_cut(spec):
    board = Image.open(BOARD).convert('RGB')
    x0, y0, x1, y1 = spec['box']
    rgb = np.asarray(board.crop(spec['box']))
    h, w = rgb.shape[:2]

    def poly(points):
        m = Image.new('L', (w, h))
        ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in points], fill=255)
        return np.asarray(m) > 0
    lab, _ = ndimage.label(_exterior(rgb))
    outside = np.isin(lab, np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
    outside &= lab > 0
    if 'seeds' in spec:
        lab, _ = ndimage.label((rgb.mean(2) > 110) & ~outside)
        ids = {lab[y - y0, x - x0] for x, y in spec['seeds']}
        assert 0 not in ids, f'a seed sits on ink: {spec["seeds"]}'
        interior = np.isin(lab, list(ids))
        # Grow over the outline ink only, so the edge stops where the paper or a
        # neighbouring part begins.
        drawn = interior | (ndimage.binary_dilation(interior, iterations=10) & (rgb.mean(2) < 160) & ~outside)
    else:
        drawn = poly(spec['keep']) & ~outside
        lab, n = ndimage.label(ndimage.binary_opening(drawn))
        drawn = lab == (1 + int(np.argmax(ndimage.sum(drawn, lab, range(1, n + 1)))))
    extend = poly(spec['extend']) if spec['extend'] else np.zeros((h, w), bool)
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = rgb
    if spec.get('clear_face'):
        # Eyes, brows, mouth and cheeks: anything dark or pink well inside the outline.
        inside = ndimage.binary_erosion(ndimage.binary_fill_holes(drawn), iterations=16)
        face = Image.new('L', (w, h))
        for cx, cy, rx, ry in CHEEKS[3] + [PADS[3]]:
            ImageDraw.Draw(face).ellipse((cx - rx - x0 - 4, cy - ry - y0 - 4, cx + rx - x0 + 4, cy + ry - y0 + 4), fill=255)
        face = (np.asarray(face) > 0) | ndimage.binary_dilation(rgb.mean(2) < 170, iterations=3)
        out[face & inside, :3] = list(bytes.fromhex(CREAM[1:]))
    out[extend, :3] = list(bytes.fromhex(CREAM[1:]))
    out[..., 3] = ndimage.binary_fill_holes(drawn | extend) * 255
    img = thick_ink(Image.fromarray(out, 'RGBA'))
    box = img.getchannel('A').getbbox()
    img = img.crop(box)
    px, py = spec['pivot']
    return img, (px - x0 - box[0], py - y0 - box[1]), (x0 + box[0], y0 + box[1])


# ------------------------------------------------------------ faces
UP = 3  # trace at 3x; the board's features are small
# Per panel, board px: (region, split y) per eye; ink above the split is the brow.
# Only the panel-4 open eye blinks, so only it is split from its brow.
EYES = [
    [((64, 338, 140, 432), None), ((188, 358, 262, 452), None)],
    [((612, 182, 690, 258), None), ((735, 192, 815, 272), None)],
    [((1076, 364, 1150, 438), None), ((1196, 376, 1272, 452), None)],
    [((1632, 268, 1704, 362), 300), ((1750, 272, 1832, 354), None)],
]
MOUTHS = [(122, 415, 188, 468), (668, 242, 748, 332), (1132, 424, 1210, 520), (1692, 332, 1762, 386)]
MOUTH_COLORS = ['#fb9d87', '#fec1ae']


def _face_cut(board, region, keep):
    x0, y0, x1, y1 = region
    crop = board.crop(region).resize(((x1 - x0) * UP, (y1 - y0) * UP), Image.Resampling.LANCZOS)
    rgb = np.asarray(crop, dtype=float)
    lum = rgb.mean(axis=2)
    strict, _ = ndimage.label(lum < 95, structure=np.ones((3, 3)))
    chosen = np.zeros(lum.shape, bool)
    for index, sl in enumerate(ndimage.find_objects(strict), start=1):
        part = strict[sl] == index
        touches = sl[0].start == 0 or sl[1].start == 0 or sl[0].stop == lum.shape[0] or sl[1].stop == lum.shape[1]
        if not touches and part.sum() > 6 * UP * UP:
            chosen[sl] |= part
    rows = y0 + np.arange(lum.shape[0]) / UP
    chosen &= np.array([keep(y) for y in rows])[:, None]
    near = ndimage.binary_dilation(chosen, iterations=2 * UP)
    ink = (lum < 150) & near
    holes = ndimage.binary_fill_holes(ink) & ~ink
    out = np.zeros((*lum.shape, 4), np.uint8)
    out[ink] = (*bytes.fromhex(INK[1:]), 255)
    if holes.any():
        options = np.array([list(bytes.fromhex(c[1:])) for c in ['#fffefd', *MOUTH_COLORS]], float)
        nearest = np.argmin(((rgb[holes][:, None, :] - options[None]) ** 2).sum(-1), axis=1)
        out[holes, :3] = options[nearest].astype(np.uint8)
        out[holes, 3] = 255
    return Image.fromarray(out), (x0, y0)


def _face_trace(rgba, origin, centre):
    cfg = vtracer.Config(mode='spline', hierarchical='stacked', filter_speckle=4 * UP,
                         color_precision=8, layer_difference=4, corner_threshold=60,
                         length_threshold=4, splice_threshold=45, path_precision=1)
    groups = svg_groups(vtracer.convert_pixels(rgba.tobytes(), *rgba.size, cfg))
    ox, oy = origin[0] - centre[0], origin[1] - centre[1]
    for g in groups:
        for item in g['it']:
            if item['ty'] == 'sh':
                path = item['ks']['k']
                path['v'] = [[round(x / UP + ox, 1), round(y / UP + oy, 1)] for x, y in path['v']]
                for key in ('i', 'o'):
                    path[key] = [[round(x / UP, 1), round(y / UP, 1)] for x, y in path[key]]
    return groups


def _feature(board, region, keep):
    rgba, origin = _face_cut(board, region, keep)
    box = rgba.getchannel('A').getbbox()
    assert box, f'nothing cut in {region}'
    centre = (origin[0] + (box[0] + box[2]) / 2 / UP, origin[1] + (box[1] + box[3]) / 2 / UP)
    return {'centre': centre, 'top': origin[1] + box[1] / UP,
            'shapes': _face_trace(rgba, origin, centre), 'image': rgba.crop(box)}


def cut_faces():
    """faces[panel][name] = centre (board px), top, traced shapes, image."""
    board = Image.open(BOARD).convert('RGB')
    faces = []
    for k in range(4):
        face = {}
        for side, (region, split) in zip('lr', EYES[k]):
            if split is None:
                face['eye-' + side] = _feature(board, region, lambda y: True)
            else:
                face['brow-' + side] = _feature(board, region, lambda y, s=split: y < s)
                face['eye-' + side] = _feature(board, region, lambda y, s=split: y >= s)
        face['mouth'] = _feature(board, MOUTHS[k], lambda y: True)
        faces.append(face)
    return faces


# ------------------------------------------------------------ parts sheet
SHEET = ['body', 'tail', 'bandana']


def sheet_cuts():
    """The four parts-sheet cuts, made with trace_parts.cut() but saved here."""
    atlas = Image.open(tp.SOURCE)
    return {name: tp.cut(atlas, name, tp.BOXES[name]) for name in SHEET}


def belly(body):
    """trace_parts.body_between_hips() on our own cut: one continuous fleece belly."""
    from PIL import ImageChops, ImageFilter
    im = body.copy()
    mask = Image.new('L', im.size)
    d = ('M0 0 H331 V166 L316 169 C320 190 307 204 286 207 '
         'C277 222 256 224 241 216 C228 227 209 228 194 220 '
         'C182 230 161 231 150 222 C138 230 116 228 110 219 '
         'C95 226 79 222 72 215 C55 224 36 216 31 202 '
         'C16 201 11 182 13 169 L0 164Z')
    ImageDraw.Draw(mask).polygon(tp.curve_polygon(d), fill=255)
    alpha = ImageChops.multiply(im.getchannel('A'), mask)
    border = ImageChops.subtract(alpha, alpha.filter(ImageFilter.MinFilter(15)))
    border.paste(0, (0, 0, im.width, 167))
    im.paste(INK, mask=border)
    im.putalpha(alpha)
    return im


def all_cuts():
    """name -> (image, pivot in cut px or None, board origin or None)."""
    PARTS.mkdir(exist_ok=True)
    cuts = {}
    for name, img in sheet_cuts().items():
        if name == 'body':
            img = belly(img)
        cuts[name] = (img, None, None)
    for name, spec in BOARD_CUTS.items():
        cuts[name] = board_cut(spec)
    for name, (img, _, _) in cuts.items():
        img.save(PARTS / f'{name}.png', optimize=True)
    return cuts


if __name__ == '__main__':
    cuts = all_cuts()
    faces = cut_faces()
    # Contact sheet of every cut on a blue background, for inspection.
    ims = [c[0] for c in cuts.values()]
    sheet = Image.new('RGB', (sum(i.width for i in ims) + 10 * len(ims), max(i.height for i in ims) + 420),
                      '#cfe8ff')
    x = 0
    for (name, (img, pivot, _)) in cuts.items():
        sheet.paste(img, (x, 0), img)
        if pivot:
            ImageDraw.Draw(sheet).ellipse((x + pivot[0] - 4, pivot[1] - 4, x + pivot[0] + 4, pivot[1] + 4), fill='red')
        x += img.width + 10
    x = 0
    for k, face in enumerate(faces):
        y = max(i.height for i in ims) + 10
        for name in ['brow-l', 'eye-l', 'brow-r', 'eye-r', 'mouth']:
            if name in face:
                im = face[name]['image']
                im = im.resize((im.width // UP, im.height // UP))
                sheet.paste(im, (x, y), im)
                y += im.height + 4
        x += 120
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else PARTS / 'contact-sheet.png'
    sheet.save(out)
    print('wrote', out, {n: c[0].size for n, c in cuts.items()})
