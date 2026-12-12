"""Cut the eyes, brows and mouths from the four Lesson Complete storyboard panels.

The parts sheet has no determined brows (panel 1) or half-closed smug eyes
(panel 4), so every expression comes from the board itself. Only ink and the
colours it encloses (glints, mouth, tongue) are kept; the fleece is dropped.
"""
from pathlib import Path
import sys
import numpy as np
from PIL import Image
from scipy import ndimage
import vtracer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'alpi-daily-welcome'))
from trace_parts import INK, svg_groups  # noqa: E402

UP = 3  # trace at 3x; the board's features are small
PANEL = 543
# Per panel: (region, split y) per eye. Ink above the split is the brow. The
# run brows touch the eyes and never move on their own, so they stay joined.
EYES = [
    [((305, 292, 398, 378), None), ((402, 292, 470, 368), None)],
    [((205, 275, 290, 366), 302), ((325, 258, 388, 348), 282)],
    [((260, 178, 337, 252), 208), ((390, 163, 447, 234), 192)],
    [((218, 253, 307, 337), 285), ((343, 236, 407, 320), 262)],
]
MOUTHS = [(393, 344, 478, 405), (293, 318, 357, 420), (333, 213, 412, 310), (298, 293, 367, 360)]
MOUTH_COLORS = ['#fb9d87', '#fec1ae']


def _cut(panel, region, keep):
    """Return (rgba at UP scale, origin) for interior ink rows chosen by keep(y)."""
    x0, y0, x1, y1 = region
    crop = panel.crop(region).resize(((x1 - x0) * UP, (y1 - y0) * UP), Image.Resampling.LANCZOS)
    rgb = np.asarray(crop, dtype=float)
    lum = rgb.mean(axis=2)
    strict, _ = ndimage.label(lum < 95, structure=np.ones((3, 3)))
    chosen = np.zeros(lum.shape, bool)
    for index, sl in enumerate(ndimage.find_objects(strict), start=1):
        part = strict[sl] == index
        touches = sl[0].start == 0 or sl[1].start == 0 or sl[0].stop == lum.shape[0] or sl[1].stop == lum.shape[1]
        if not touches and part.sum() > 6 * UP * UP:
            chosen[sl] |= part
    # A brow can touch its eye; split them by row rather than by component.
    rows = y0 + np.arange(lum.shape[0]) / UP
    chosen &= np.array([keep(y) for y in rows])[:, None]
    # Grow back to the drawn edge (mid-grey), but only next to chosen ink.
    near = ndimage.binary_dilation(chosen, iterations=2 * UP)
    ink = (lum < 150) & near
    holes = ndimage.binary_fill_holes(ink) & ~ink
    out = np.zeros((*lum.shape, 4), np.uint8)
    out[ink] = (*bytes.fromhex(INK[1:]), 255)
    if holes.any():
        # Enclosed colour: glint white, or the two mouth pinks.
        options = np.array([list(bytes.fromhex(c[1:])) for c in ['#fffefd', *MOUTH_COLORS]], float)
        nearest = np.argmin(((rgb[holes][:, None, :] - options[None]) ** 2).sum(-1), axis=1)
        out[holes, :3] = options[nearest].astype(np.uint8)
        out[holes, 3] = 255
    return Image.fromarray(out), (x0, y0)


def _trace(rgba, origin, centre):
    cfg = vtracer.Config(mode='spline', hierarchical='stacked', filter_speckle=4 * UP,
                         color_precision=8, layer_difference=4, corner_threshold=60,
                         length_threshold=4, splice_threshold=45, path_precision=1)
    groups = svg_groups(vtracer.convert_pixels(rgba.tobytes(), *rgba.size, cfg))
    ox, oy = origin[0] - centre[0], origin[1] - centre[1]
    for g in groups:
        for item in g['it']:
            if item['ty'] != 'sh':
                continue
            path = item['ks']['k']
            path['v'] = [[round(x / UP + ox, 1), round(y / UP + oy, 1)] for x, y in path['v']]
            for key in ('i', 'o'):
                path[key] = [[round(x / UP, 1), round(y / UP, 1)] for x, y in path[key]]
    return groups


def _feature(panel, region, keep):
    rgba, origin = _cut(panel, region, keep)
    box = rgba.getchannel('A').getbbox()
    assert box, f'nothing cut in {region}'
    centre = (origin[0] + (box[0] + box[2]) / 2 / UP, origin[1] + (box[1] + box[3]) / 2 / UP)
    return {'centre': centre, 'size': ((box[2] - box[0]) / UP, (box[3] - box[1]) / UP),
            'top': origin[1] + box[1] / UP, 'shapes': _trace(rgba, origin, centre), 'image': rgba}


def trace_faces():
    """faces[panel] = {'brow-l','eye-l','brow-r','eye-r','mouth'}: centre/size in panel px, shapes."""
    board = Image.open(HERE / 'storyboard.png').convert('RGB')
    faces = []
    for index in range(4):
        panel = board.crop((index * PANEL, 0, (index + 1) * PANEL, 724))
        face = {}
        for side, (region, split) in zip('lr', EYES[index]):
            if split is None:
                face['eye-' + side] = _feature(panel, region, lambda y: True)
                continue
            face['brow-' + side] = _feature(panel, region, lambda y, s=split: y < s)
            face['eye-' + side] = _feature(panel, region, lambda y, s=split: y >= s)
        face['mouth'] = _feature(panel, MOUTHS[index], lambda y: True)
        faces.append(face)
    return faces


if __name__ == '__main__':
    # Contact sheet of every cut on a fleece background, for inspection.
    faces = trace_faces()
    names = ['brow-l', 'eye-l', 'brow-r', 'eye-r', 'mouth']
    cell = 100 * UP
    sheet = Image.new('RGB', (cell * len(names), cell * 4), '#fef4e9')
    for row, face in enumerate(faces):
        for col, name in enumerate(names):
            if name not in face:
                continue
            im = face[name]['image']
            box = im.getchannel('A').getbbox()
            im = im.crop(box)
            sheet.paste(im, (col * cell + 6, row * cell + 6), im)
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'face-cuts.png'
    sheet.save(out)
    print('wrote', out)
