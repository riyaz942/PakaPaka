"""Build the perfect-review Lottie from the adjacent storyboard.

Alpi spots a star overhead, hugs it, somersaults with it held to the chest,
lands with a small compression, then waves and raises the star. The last
frame is the reduced-motion still.

Head, ears, eyes, mouths and bandana are traced from the shared parts sheet.
The upright fleece torso, boots, tail and foreleg rig copy the Review Complete
drawings so both review clips share one standing pose.

Requires Pillow, fonttools and vtracer==1.0.0 (as for Daily Welcome).
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parent
PARTS = OUT.parent / 'alpi-daily-welcome' / 'parts'
sys.path.insert(0, str(OUT.parent / 'alpi-daily-welcome'))
from trace_parts import LottiePen, parse_path, svg_groups, traced_svg

W, H, FRAMES = 460, 500, 132
# World coordinates match the Review Complete rig (floor at y 367). The stage
# null moves them onto this taller canvas, which has room for the star and flip.
STAGE = (12, 110)
INK = '#28170e'
WOOL = '#fff4e5'
SHADE = '#ffdfbf'
CURL = '#f4b989'
BLUSH = '#ffa28c'
HOOF = '#965a36'
HOOF_LIGHT = '#ad6c45'
WHITE = '#fffdf6'
GOLD = '#ffd43b'
GOLD_DARK = '#f5a623'
GOLD_INK = '#a8650c'
RAY = '#f9c623'
TEAR = '#bfe7f7'
ARC = '#b9a1d9'
LAYERS = []


def prop(value):
    return {'a': 0, 'k': value}


def value_track(keys, default=(.28, 0, .65, 1)):
    result = []
    for i, (t, value, *ease) in enumerate(keys):
        key = {'t': t, 's': list(value) if isinstance(value, (list, tuple)) else [value]}
        if i + 1 < len(keys):
            xo, yo, xi, yi = ease[0] if ease else default
            key.update(o={'x': [xo], 'y': [yo]}, i={'x': [xi], 'y': [yi]})
        result.append(key)
    return {'a': 1, 'k': result}


def position(keys):
    return value_track([(t, (x, y, 0), *ease) for t, x, y, *ease in keys])


def scale(keys):
    return value_track([(t, (x, y, 100)) for t, x, y in keys])


def holds(keys):
    """Step keys: each value holds until the next key."""
    return {'a': 1, 'k': [{'t': t, 's': [v], 'h': 1} for t, v in keys]}


def static_or_animated(value):
    return value if isinstance(value, dict) and 'a' in value else prop(value)


def layer(name, shapes=(), *, opacity=100, p=(0, 0, 0), a=(0, 0, 0),
          r=0, s=(100, 100, 100), parent=None, ip=0, op=FRAMES):
    idx = len(LAYERS) + 1
    entry = {'ddd': 0, 'ind': idx, 'ty': 4 if shapes else 3, 'nm': name, 'sr': 1,
             'ks': {'o': static_or_animated(opacity), 'p': static_or_animated(p),
                    'a': prop(a), 'r': static_or_animated(r), 's': static_or_animated(s)},
             'ao': 0, 'ip': ip, 'op': op, 'st': 0, 'bm': 0}
    if shapes:
        entry['shapes'] = list(shapes)
    if parent:
        entry['parent'] = parent
    LAYERS.append(entry)
    return idx


def rgb(hex_value):
    return [round(n / 255, 4) for n in bytes.fromhex(hex_value.strip('#'))]


def transform(x=0, y=0, factor=100, ax=0, ay=0, sy=None, rot=0):
    return {'ty': 'tr', 'p': prop([x, y]), 'a': prop([ax, ay]),
            's': prop([factor, factor if sy is None else sy]),
            'r': prop(rot), 'o': prop(100), 'sk': prop(0), 'sa': prop(0)}


def shape(paths, fill=None, stroke=None, width=3.1):
    items = [{'ty': 'sh', 'ks': static_or_animated(p)} for p in paths]
    if stroke:
        items.append({'ty': 'st', 'c': prop(rgb(stroke)), 'o': prop(100), 'w': prop(width),
                      'lc': 2, 'lj': 2, 'ml': 4})
    if fill:
        items.append({'ty': 'fl', 'c': prop(rgb(fill)), 'o': prop(100), 'r': 1})
    return {'ty': 'gr', 'it': items + [transform()]}


def paths(d):
    pen = LottiePen()
    parse_path(d, pen)
    return pen.paths


def art(d, fill=None, sw=0, stroke=INK):
    return shape(paths(d), fill, stroke if sw else None, sw)


def oval(cx, cy, rx, ry, fill):
    return {'ty': 'gr', 'it': [
        {'ty': 'el', 'p': prop([cx, cy]), 's': prop([2 * rx, 2 * ry]), 'd': 1},
        {'ty': 'fl', 'c': prop(rgb(fill)), 'o': prop(100), 'r': 1}, transform()]}


def stacked(*items):
    return list(reversed(items))


def inked(base, *details):
    path, stroke, fill, _ = base['it']
    return stacked(
        {'ty': 'gr', 'it': [path, fill, transform()]}, *details,
        {'ty': 'gr', 'it': [{'ty': 'sh', 'ks': dict(path['ks'])}, stroke, transform()]})


def part(name, anchor, at, width, height=None, rot=0):
    """A traced parts-sheet cut, registered by an anchor in its own pixels."""
    piece = Image.open(PARTS / f'{name}.png').convert('RGBA')
    sx = 100 * width / piece.width
    sy = sx if height is None else 100 * height / piece.height
    return {'ty': 'gr', 'it': [*svg_groups(traced_svg(piece, name)),
                               transform(*at, sx, *anchor, sy=sy, rot=rot)]}


def interpolate(rows, t):
    """Shape-preserving cubic Hermite interpolation with a shared knot velocity."""
    if t <= rows[0][0]:
        return rows[0][1:]
    if t >= rows[-1][0]:
        return rows[-1][1:]
    j = next(i for i in range(len(rows) - 1) if t <= rows[i + 1][0])

    def slope(i, col):
        if i == 0 or i == len(rows) - 1:
            return 0
        a, b, c = rows[i - 1:i + 2]
        v = (b[col] - a[col]) / (b[0] - a[0])
        w = (c[col] - b[col]) / (c[0] - b[0])
        return 2 * v * w / (v + w) if v * w > 0 else 0

    a, b = rows[j:j + 2]
    dt = b[0] - a[0]
    u = (t - a[0]) / dt
    return tuple((1 + 2 * u) * (1 - u) ** 2 * a[k] + u * (1 - u) ** 2 * dt * slope(j, k)
                 + u * u * (3 - 2 * u) * b[k] - u * u * (1 - u) * dt * slope(j + 1, k)
                 for k in range(1, len(a)))


def samples(fn, times):
    # A straight temporal handle preserves velocity through intermediate poses.
    return value_track([(t, fn(t)) for t in times], default=(.333, .333, .667, .667))


def times_for(rows, step=2):
    return sorted(set(range(rows[0][0], rows[-1][0] + 1, step)) | {row[0] for row in rows})


def moving(rows):
    return samples(lambda t: [*[round(v, 3) for v in interpolate(rows, t)], 0], times_for(rows))


def track(rows):
    return samples(lambda t: round(interpolate(rows, t)[0], 3), times_for(rows))


# ---------------------------------------------------------------- timing
# Beats (30 fps): on four legs, star appears 4, amazed 10–30, rear up and catch
# 30–44, hug 44–58,
# crouch 58–66, somersault 66–88, landing 88–96, release and raise 94–106,
# wave 106–124, final hold 124–131.
chest_keys = [(0, 225, 208), (8, 225, 208), (12, 225, 201), (18, 225, 207),
              (30, 225, 206), (36, 225, 200), (44, 223, 211), (50, 228, 208),
              (56, 222, 209), (60, 225, 216), (65, 225, 222), (68, 225, 202),
              (86, 225, 204), (89, 225, 224), (93, 225, 219), (99, 225, 205),
              (104, 225, 207), (131, 225, 207)]
# Body centre used as the somersault pivot. The jump and flip move it only.
PIVOT = (225, 205)
TAKEOFF, TOUCHDOWN, APEX = 66, 88, 82


def jump_height(t):
    # One ballistic arc: takeoff 66, apex 77, first hoof contact 88.
    u = min(1, max(0, (t - TAKEOFF) / (TOUCHDOWN - TAKEOFF)))
    return -4 * APEX * u * (1 - u)


# On four legs the forelegs stand under the chest and the hind legs sit back
# at screen-left (three-quarter view). Rearing up, the hind hooves step forward.
feet = [(0, -48, -6), (32, -48, -6), (36, -42, -8), (40, -24, -10), (44, -6, -3),
        (47, 0, 0), (131, 0, 0)]

# ---------------------------------------------------------------- rig layers
stage = layer('Stage', p=(*STAGE, 0))
root = layer('Somersault pivot', a=(*PIVOT, 0), parent=stage,
             p=samples(lambda t: [PIVOT[0], PIVOT[1] + round(jump_height(t), 3), 0],
                       range(TAKEOFF, TOUCHDOWN + 1)),
             # A single key pair: the turn never stops between takeoff and contact.
             r=value_track([(TAKEOFF, 0, (.4, .12, .6, .88)), (TOUCHDOWN, 360)]))

layer('Ground • Alpi', [oval(225, 367, 80, 9, '#d6b098')], parent=stage,
      s=scale([(0, 112, 100), (32, 112, 100), (46, 100, 100), (66, 100, 100), (77, 55, 55), (88, 100, 100)]),
      a=(225, 367, 0), p=position([(0, 200, 367), (32, 200, 367), (46, 225, 367)]),
      opacity=value_track([(0, 38), (66, 38), (77, 16), (88, 38)]))


def on_body(x, y, t):
    """Points near the feet stay planted while the chest compresses or rises."""
    cx, cy = interpolate(chest_keys, t)
    weight = (351 - y) / (351 - 208)
    fx, fy = interpolate(feet, t)
    rest = 1 - min(1, max(0, weight))
    return x + (cx - 225) * weight + fx * rest, y + (cy - 208) * weight + fy * rest


def bend(path, t):
    def vector(x, y):
        x1, y1 = on_body(x, y, t)
        return [round(x1, 2), round(y1, 2)]
    vertices = [vector(*v) for v in path['v']]

    def handles(kind):
        result = []
        for (x, y), (dx, dy), (px, py) in zip(path['v'], path[kind], vertices):
            ex, ey = vector(x + dx, y + dy)
            result.append([round(ex - px, 2), round(ey - py, 2)])
        return result
    return {'c': path['c'], 'v': vertices, 'i': handles('i'), 'o': handles('o')}


def animated_shape(fn, times):
    # Keep only knots needed to reproduce the sampled contour within a fifth of a pixel.
    poses = [fn(t) for t in times]

    def controls(pose):
        return [coord for v, i, o in zip(pose['v'], pose['i'], pose['o'])
                for axis in (0, 1) for coord in (v[axis], v[axis] + i[axis], v[axis] + o[axis])]
    coords = [controls(pose) for pose in poses]

    def simplify(first, last):
        worst, split = .18, None
        for j in range(first + 1, last):
            u = (times[j] - times[first]) / (times[last] - times[first])
            error = max(abs(c - (a + (b - a) * u)) for a, b, c in zip(coords[first], coords[last], coords[j]))
            if error > worst:
                worst, split = error, j
        if split is None:
            return [first]
        return simplify(first, split) + simplify(split, last)

    retained = simplify(0, len(times) - 1) + [len(times) - 1]
    return value_track([(times[i], [poses[i]]) for i in retained], default=(.333, .333, .667, .667))


# Upright torso, boots and tail: copied from the Review Complete drawings.
body = inked(
    art('M159 226 C164 214 181 208 202 210 L249 207 C267 209 283 220 284 239'
        ' C294 252 290 264 288 273 C296 285 294 295 290 303 C298 315 291 328 282 333'
        ' C287 342 279 352 272 354 C266 358 254 358 246 354 C236 350 232 344 232 335'
        ' C226 332 220 334 213 332 C212 343 204 354 196 354 C186 359 174 356 169 351'
        ' C161 346 161 339 160 332 C152 328 148 319 151 309 C144 302 143 288 151 280'
        ' C147 269 148 259 155 251 C152 243 155 232 159 226 Z', WOOL, 4.8),
    art('M166 317 C162 331 167 341 174 345 C179 351 190 353 199 349'
        ' Q196 355 189 355 C172 356 164 351 163 336 L160 332 C155 329 152 320 152 312 Z', SHADE),
    art('M185 314 C194 325 211 325 222 324 Q227 327 233 324'
        ' C235 342 245 347 250 350 C260 355 272 350 278 343 Q278 350 269 353'
        ' C257 356 243 355 236 348 Q234 341 232 330 Q223 331 213 329'
        ' C207 339 204 345 197 347 C200 335 195 329 188 326 Q186 321 185 314 Z', SHADE),
    art('M286 268 C286 274 290 279 289 285 C288 300 279 307 280 315'
        ' Q278 325 270 328 Q269 335 265 340 Q275 339 280 330 Q289 323 287 307'
        ' Q292 291 286 268 Z', SHADE),
    art('M168 286 C161 301 169 307 177 306 C172 301 166 300 168 286 Z', CURL),
    art('M265 289 C267 302 260 305 254 305 C252 312 246 312 241 310'
        ' C247 308 249 306 251 301 C259 301 263 297 265 289 Z', CURL),
)
left_boot = inked(
    art('M169 346 Q184 347 204 346 Q207 355 201 363 Q193 370 175 367 Q166 366 167 358 Z', HOOF, 4.3),
    art('M170 355 C178 356 193 355 201 352 Q200 356 199 358 C192 361 180 361 170 359 Z', HOOF_LIGHT),
    art('M181 359 Q180 362 180 366', sw=3.1),
)
right_boot = inked(
    art('M237 348 Q253 349 275 345 Q278 353 272 364 Q268 369 251 368 Q239 369 237 360 Z', HOOF, 4.3),
    art('M240 355 Q259 357 273 352 Q272 356 271 358 Q258 363 240 359 Z', HOOF_LIGHT),
    art('M252 359 Q251 364 252 367', sw=3.1),
)
tail_art = inked(
    art('M277 292 C282 293 291 285 297 287 C305 283 313 290 312 296'
        ' C319 300 318 309 312 313 C313 321 304 326 299 325 C292 331 286 326 279 322 Z', WOOL, 4.4),
    art('M298 320 Q302 313 300 306 C309 311 315 306 315 300'
        ' Q318 309 310 313 Q310 322 302 322 Q293 329 286 323 Z', SHADE),
)

rump = [(0, -4, -46), (32, -4, -46), (40, -2, -20), (46, 0, 0), (131, 0, 0)]
layer('Tail • follow-through', tail_art, a=(283, 301, 0), s=(-100, 100, 100), parent=root,
      p=samples(lambda t: [*(a + b for a, b in zip(on_body(167, 301, t), interpolate(rump, t))), 0],
                times_for(chest_keys)),
      r=value_track([(0, 0), (12, -8), (22, 5), (32, 0), (46, 6), (54, -5), (62, 0),
                     (72, 14), (84, -10), (92, 8), (100, -6), (110, 4), (120, 0)]))
layer('Hind hoof • left', left_boot, parent=root, p=moving(feet))
layer('Hind hoof • right', right_boot, parent=root, p=moving(feet))
for group in body:
    for item in group['it']:
        if item['ty'] == 'sh':
            path = item['ks']['k']
            item['ks'] = animated_shape(lambda t: bend(path, t), times_for(chest_keys))
layer('Fleece • torso', body, parent=root)

# Head tilt: look up at the star, lean into the hug, tuck for the flip, beam at the end.
head_turn = [(0, 0), (8, -2), (14, 3), (24, -2), (32, 0), (40, 10), (46, 15), (51, 10),
             (56, 14), (62, 6), (68, 0), (88, 0), (92, -4), (100, 3), (110, -4),
             (118, -2), (124, -4), (131, -4)]
head_lift = [(0, 0), (6, 0), (10, -5), (28, -4), (34, 0), (131, 0)]


def head_point(t):
    x, y = interpolate(chest_keys, t)
    return [round(x, 3), round(y + interpolate(head_lift, t)[0], 3), 0]


layer('Bandana • 学ぶ', [part('bandana', (133, 9), (222, 203), 126)], parent=root,
      a=(225, 208, 0), p=moving(chest_keys),
      r=value_track([(t, round(v * .45, 2)) for t, v in head_turn]))
head = layer('Head pivot', a=(225, 208, 0), parent=root,
             p=samples(head_point, times_for(chest_keys)), r=value_track(head_turn))

# Ears sit behind the crown. Their tips perk up on the surprise and lag the flip.
for side, anchor, at, rest in [('left', (82, 144), (186, 106), -27), ('right', (41, 145), (262, 106), 27)]:
    sign = -1 if side == 'left' else 1
    layer(f'Ear • {side}', [part(f'ear-{side}', anchor, (0, 0), 64, 88)], parent=head,
          p=(*at, 0),
          r=value_track([(0, rest), (8, rest), (12, rest - sign * 8), (20, rest + sign * 3),
                         (28, rest), (44, rest + sign * 6), (58, rest + sign * 4),
                         (68, rest + sign * 14), (80, rest + sign * 22), (89, rest - sign * 6),
                         (96, rest + sign * 5), (104, rest), (131, rest)]))
layer('Head • fleece', [part('head', (142, 298), (224, 224), 172, 160)], parent=head)
for cx in (176, 272):
    layer('Cheek blush', [oval(cx, 180, 13, 9, BLUSH)], parent=head)


def face(name, shapes, visible):
    """One expression drawing, shown in the windows listed by `visible`."""
    keys = []
    for start, end in visible:
        keys += [(start, 100), (end, 0)]
    if visible[0][0] > 0:
        keys.insert(0, (0, 0))
    layer(name, shapes, parent=head, opacity=holds(keys))


EYES = {'left': (187, 152), 'right': (261, 152)}
OPEN = [(0, 10)]
STAR = [(10, 38)]
HAPPY = [(38, 60), (88, FRAMES)]
SQUEEZE = [(60, 88)]
for side, (cx, cy) in EYES.items():
    face(f'Eye open • {side}', [part(f'eyes-open-{side}', (45 if side == 'left' else 44, 95), (cx, cy), 34)], OPEN)
    face(f'Eye happy • {side}', [part(f'eyes-happy-{side}', (51 if side == 'left' else 50, 88), (cx, cy), 38)], HAPPY)
    # Star pupils: a big dark eye with a white four-point sparkle, as on the board.
    sparkle = ('M0 -9 Q1.6 -1.6 9 0 Q1.6 1.6 0 9 Q-1.6 1.6 -9 0 Q-1.6 -1.6 0 -9 Z')
    face(f'Eye star • {side}', [{'ty': 'gr', 'it': [
        *stacked(oval(0, 0, 15, 17, INK), art(sparkle, WHITE), oval(7, -9, 2.6, 2.6, WHITE)),
        transform(cx, cy)]}], STAR)
    sign = -1 if side == 'left' else 1
    squeeze = f'M{cx - sign * 11} {cy - 9} L{cx + sign * 7} {cy} L{cx - sign * 11} {cy + 9}'
    face(f'Eye squeeze • {side}', [art(squeeze, sw=4.2)], SQUEEZE)
    # Raised brows for the surprise and the squeeze; the atlas eyes bring their own.
    brow = f'M{cx - 11} {cy - 30} Q{cx} {cy - 38} {cx + 11} {cy - 30}'
    face(f'Brow • {side}', [art(brow, sw=3.2)], [(10, 38), (60, 88)])

MUZZLE = (221, 182)
face('Mouth • smile', [part('muzzle-smile', (81, 67), MUZZLE, 56)], [(0, 10), (38, 60)])
face('Mouth • wow', [part('muzzle-o', (88, 70), MUZZLE, 56)], [(10, 38)])
face('Mouth • laugh', [part('muzzle-laugh', (86, 69), MUZZLE, 58)], [(60, FRAMES)])

# Happy tears roll from the outer eye corners during the hug.
drop = stacked(art('M0 -7 C-2 -3 -5 1 -4 4 Q-2 8 2 6 Q6 4 4 0 Z', TEAR, 1.9),
               art('M-1 -2 Q-3 1 -2 3', sw=1.2, stroke=WHITE))
for i, (start, x, y, dx) in enumerate([(44, 164, 158, -4), (49, 284, 158, 5), (54, 166, 160, -3)]):
    layer(f'Tear • {i + 1}', drop, parent=head, ip=start, op=start + 12,
          p=position([(start, x, y), (start + 11, x + dx, y + 22)]),
          s=scale([(start, 40, 40), (start + 3, 100, 100), (start + 11, 85, 95)]),
          opacity=value_track([(start, 0), (start + 2, 100), (start + 8, 100), (start + 11, 0)]))

# ---------------------------------------------------------------- star
STAR_PATH = ('M0 -34 C4 -34 6 -31 8 -26 L13 -14 L27 -13 C34 -12 36 -6 31 -1 L21 8'
             ' L24 22 C26 30 20 34 14 30 L0 22 L-14 30 C-20 34 -26 30 -24 22 L-21 8'
             ' L-31 -1 C-36 -6 -34 -12 -27 -13 L-13 -14 L-8 -26 C-6 -31 -4 -34 0 -34 Z')
star_art = inked(
    art(STAR_PATH, GOLD, 3.6, GOLD_INK),
    art('M21 8 L24 22 C26 30 20 34 14 30 L0 22 L-14 30 C-20 34 -26 30 -24 22 L-21 8'
        ' Q0 24 21 8 Z', GOLD_DARK),
    art('M-4 -26 Q0 -31 4 -26 L7 -17 Q0 -12 -9 -17 Z', '#fff6c4'),
    art('M-22 -6 Q-17 -9 -12 -8 Q-15 -2 -20 -2 Z', '#fff6c4'),
)
# Star keys hold it overhead, drop it into the hug, keep it at the chest through
# the flip (pivot space keeps the grip fixed), then lift it in the raised hoof.
HUG = (188, 220)
RAISED = (322, 112)
star_keys = [(0, 225, -20), (16, 225, -26), (24, 225, -16), (30, 225, -24),
             (36, 160, 140), (42, *HUG), (48, HUG[0] + 3, HUG[1] - 2), (56, *HUG),
             (60, HUG[0], HUG[1] + 7), (65, HUG[0], HUG[1] + 13), (68, HUG[0], HUG[1] - 6),
             (86, HUG[0], HUG[1] - 4), (89, HUG[0], HUG[1] + 15), (93, HUG[0], HUG[1] + 11),
             (97, 252, 226), (101, 304, 168), (104, RAISED[0], RAISED[1] - 6),
             (108, *RAISED), (131, *RAISED)]
star_glow = {'ty': 'gr', 'it': [*stacked(oval(0, 0, 52, 52, '#fff3b0')), transform()]}
star_root = layer('Star • carried', parent=root, p=moving(star_keys),
                  r=value_track([(4, -40), (12, 8), (18, 0), (36, -12), (42, -18), (58, -14),
                                 (96, -14), (104, 14), (110, 8), (131, 8)]),
                  s=scale([(4, 0, 0), (9, 118, 118), (13, 96, 96), (16, 100, 100),
                           (38, 100, 100), (42, 118, 118), (58, 118, 118), (88, 112, 112), (98, 104, 104),
                           (104, 116, 116), (110, 104, 104), (131, 104, 104)]))
layer('Star • glow', [star_glow], parent=star_root, ip=4,
      opacity=value_track([(4, 0), (10, 55), (24, 30), (36, 0), (100, 0), (108, 50), (131, 35)]))

rays = []
for k in range(8):
    angle = math.radians(k * 45 + 22.5)
    x0, y0 = 50 * math.cos(angle), 50 * math.sin(angle)
    x1, y1 = 66 * math.cos(angle), 66 * math.sin(angle)
    rays.append(f'M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f}')
ray_art = [shape([p for d in rays for p in paths(d)], None, RAY, 5.2)]
for name, start, end in [('Star • rays overhead', 6, 34), ('Star • rays raised', 100, FRAMES)]:
    layer(name, ray_art, parent=star_root, ip=start, op=end,
          s=scale([(start, 60, 60), (start + 6, 112, 112), (start + 12, 96, 96),
                   (start + 20, 104, 104), (start + 28, 98, 98)]),
          opacity=value_track([(start, 0), (start + 3, 100)] +
                              ([(end - 4, 100), (end, 0)] if end < FRAMES else [])))
layer('Star • art', star_art, parent=star_root, ip=4)

# ---------------------------------------------------------------- forelegs
# The upper wool and cuff only translate and rotate; overlap at the elbow
# supplies the foreshortening. Both pieces use the distal joint as origin.
upper_wool = ('M-10 -43 C-16 -40 -21 -32 -20 -24 '
              'C-24 -18 -22 -11 -19 -8 C-22 0 -15 9 -6 11 '
              'C1 16 12 12 16 6 C21 1 21 -6 18 -12 '
              'C21 -23 16 -35 10 -40 Q0 -48 -10 -43 Z')
cuff_wool = ('M-11 -33 C-17 -33 -22 -27 -20 -21 '
             'C-25 -17 -24 -9 -20 -7 C-21 -1 -15 3 -10 1 '
             'C-8 6 -1 6 2 2 C7 6 13 3 14 -1 '
             'C22 0 24 -8 20 -13 C24 -20 20 -28 15 -29 '
             'C12 -36 4 -37 0 -34 Q-6 -37 -11 -33 Z')
cuff_shade = ('M-19 -17 Q-20 -10 -15 -9 Q-16 -2 -10 -4 '
              'Q-6 1 -1 -4 Q5 -1 9 -6 Q14 -4 18 -10 '
              'Q19 -5 14 -4 Q12 1 6 0 Q3 3 0 0 Q-5 4 -9 -1 '
              'Q-16 2 -17 -5 Q-22 -8 -19 -17 Z')
cuff_fold = 'M-15 -23 Q-12 -28 -7 -26 Q-4 -29 -1 -27'

# Shoulders are relative to the chest. Wrists are absolute in pivot space;
# both grips follow the star from the catch until the release at 94.
left_shoulder = [(0, -26, 75), (30, -26, 75), (36, -46, 40), (40, -52, 30), (131, -52, 30)]
right_shoulder = [(0, 30, 75), (30, 30, 75), (36, 48, 40), (40, 52, 30), (96, 52, 30), (104, 54, 16), (131, 54, 16)]


def grip(dx, dy, rows):
    return [(t, x + dx, y + dy) for t, x, y in rows]


held = [row for row in star_keys if 42 <= row[0] <= 93]
left_wrist = ([(0, 204, 352), (30, 204, 352),
               (36, 175, 220)] + grip(-30, 14, held) +
              [(97, 150, 262), (101, 128, 252), (106, 126, 238), (112, 122, 224),
               (118, 128, 244), (124, 124, 232), (131, 124, 232)])
right_wrist = ([(0, 258, 352), (12, 258, 352), (15, 260, 340), (18, 258, 352), (21, 260, 342),
                (24, 258, 352), (30, 258, 352),
                (36, 262, 220)] + grip(32, 18, held) +
               [(97, 282, 248), (101, 306, 206), (104, RAISED[0] - 8, RAISED[1] + 42),
                (108, RAISED[0] - 8, RAISED[1] + 48), (131, RAISED[0] - 8, RAISED[1] + 48)])
left_elbow = [(0, 190, 318), (30, 190, 318), (36, 140, 230), (42, 160, 280), (93, 160, 280), (100, 140, 290),
              (131, 140, 285)]
right_elbow = [(0, 268, 318), (30, 268, 318), (36, 312, 230), (42, 285, 290), (93, 285, 290), (100, 320, 230),
               (131, 325, 220)]


def arm_transforms(shoulders, elbows, wrists):
    upper_rows, cuff_rows = [], []
    for t in range(FRAMES + 1):
        cx, cy = interpolate(chest_keys, t)
        sx, sy = interpolate(shoulders, t)
        sx, sy = cx + sx, cy + sy
        wx, wy = interpolate(wrists, t)
        gx, gy = interpolate(elbows, t)
        dx, dy = wx - sx, wy - sy
        length = math.hypot(dx, dy)
        ux, uy = dx / length, dy / length
        # Pick a point in reach of both joints, on the side of the pose guide.
        along = max(length - 32, min(42, length * .55))
        transverse = (gy - sy) * ux - (gx - sx) * uy
        bend_limit = math.sqrt(max(0, min(42 ** 2 - along ** 2, 32 ** 2 - (length - along) ** 2)))
        bend_amount = max(-bend_limit, min(bend_limit, transverse))
        ex, ey = sx + ux * along - uy * bend_amount, sy + uy * along + ux * bend_amount
        for rows, x, y, px, py in [(upper_rows, ex, ey, sx, sy), (cuff_rows, wx, wy, ex, ey)]:
            angle = math.degrees(math.atan2(px - x, y - py))
            if rows:
                angle = rows[-1][3] + (angle - rows[-1][3] + 180) % 360 - 180
            if rows is cuff_rows:
                radians = math.radians(angle)
                x += 2 * math.sin(radians)
                y -= 2 * math.cos(radians)
            rows.append((t, round(x, 3), round(y, 3), round(angle, 3)))
    return upper_rows, cuff_rows


def foreleg_art(shoulders, elbows, wrists):
    upper, cuff = arm_transforms(shoulders, elbows, wrists)

    def pose(items, rows):
        tr = transform()
        # Every second frame keeps the clip under its 500 KB budget.
        times = sorted(set(range(0, len(rows), 2)) | {len(rows) - 1})
        tr['p'] = samples(lambda t: [rows[t][1], rows[t][2], 0], times)
        tr['r'] = samples(lambda t: rows[t][3], times)
        return {'ty': 'gr', 'it': [*items, tr]}
    # Both outlines sit beneath both fills so the fleece bunches at the elbow.
    return stacked(pose([art(upper_wool, sw=8.4)], upper),
                   pose([art(cuff_wool, sw=8.4)], cuff),
                   pose([art(upper_wool, WOOL)], upper),
                   pose(stacked(art(cuff_wool, WOOL), art(cuff_shade, SHADE),
                                art(cuff_fold, sw=2.35, stroke='#83533b')), cuff))


layer('Left foreleg • fleece', foreleg_art(left_shoulder, left_elbow, left_wrist), parent=root)
layer('Right foreleg • fleece', foreleg_art(right_shoulder, right_elbow, right_wrist), parent=root)

grasp = ('M-8 8 C-11 6 -12 2 -11 -2 C-11 -5 -10 -8 -7 -9 '
         'C-5 -11 -3 -11 -1 -10 C1 -12 4 -12 6 -10 '
         'C8 -10 10 -8 10 -6 C13 -3 13 2 11 5 '
         'C10 9 6 11 2 11 C-2 12 -5 11 -8 8 Z')
split = 'M-3 -9 C-1 -9 0 -7 0 -4'
hoof = stacked(art(grasp, HOOF, 3.9), art(split, sw=2.2))
# Flat standing hooves while on four legs; they curl into grips as the legs lift.
front_boot = inked(
    art('M-16 -1 Q0 0 16 -1 Q19 7 14 14 Q6 17 -6 16 Q-16 16 -17 9 Z', HOOF, 4.3),
    art('M-15 7 C-6 8 7 8 16 5 Q15 9 14 11 C6 13 -6 13 -15 11 Z', HOOF_LIGHT),
    art('M-3 10 Q-4 13 -4 16', sw=3.1),
)
LIFT = 33
for side, wrist in [('left', left_wrist), ('right', right_wrist)]:
    layer(f'Front hoof • {side} standing', front_boot, parent=root, p=moving(wrist), op=LIFT)
layer('Left hoof • hug then wave', hoof, parent=root, p=moving(left_wrist), ip=LIFT,
      r=value_track([(0, 0), (30, 0), (36, 160), (42, 70), (93, 70), (100, 120), (106, 150),
                     (112, 170), (118, 140), (124, 160), (131, 160)]))
layer('Right hoof • hug then raise', hoof, parent=root, p=moving(right_wrist), ip=LIFT,
      r=value_track([(0, 0), (30, 0), (36, 200), (42, 290), (93, 290), (100, 230), (106, 200),
                     (131, 200)]))

# ---------------------------------------------------------------- accents
# Flip arcs stay in stage space and trail the turn on screen-right.
arc = [art('M70 -120 Q150 -70 135 40', sw=4.6, stroke=ARC),
       art('M92 -78 Q132 -40 124 16', sw=3.4, stroke=ARC)]
layer('Somersault • motion arcs', arc, parent=stage, ip=70, op=90,
      p=(262, 200, 0),
      opacity=value_track([(70, 0), (74, 90), (84, 90), (89, 0)]))
twinkle = art('M0 -8 Q1.3 -1.3 8 0 Q1.3 1.3 0 8 Q-1.3 1.3 -8 0 Q-1.3 -1.3 0 -8 Z', '#ffe066', 1.6, GOLD_INK)
for i, (start, x, y, size) in enumerate([(102, 360, 96, 100), (108, 258, 82, 80),
                                         (113, 372, 182, 70), (119, 330, 60, 90)]):
    layer(f'Sparkle • {i + 1}', [twinkle], parent=stage, ip=start, op=min(start + 14, FRAMES),
          p=(x, y, 0), r=value_track([(start, 0), (start + 14, 90)]),
          s=scale([(start, 0, 0), (start + 5, size, size), (start + 13, 0, 0)]))
land_marks = art('M-58 -2 L-70 -8 M-56 4 L-66 6 M58 -2 L70 -8 M56 4 L66 6', sw=2.4, stroke='#a66b4b')
layer('Landing • dust marks', [land_marks], parent=stage, ip=88, op=98, p=(225, 366, 0),
      s=scale([(88, 80, 60), (93, 110, 100), (97, 125, 100)]),
      opacity=value_track([(88, 0), (90, 85), (97, 0)]))

clip = {'v': '5.7.4', 'fr': 30, 'ip': 0, 'op': FRAMES, 'w': W, 'h': H, 'nm': 'Alpi · perfect review',
        'ddd': 0, 'assets': [], 'layers': LAYERS[::-1],
        'markers': [{'tm': t, 'cm': name, 'dr': d} for t, name, d in [
            (0, 'Star appears', 10), (10, 'Star eyes', 20), (30, 'Catch the star', 12),
            (42, 'Hug with happy tears', 16), (58, 'Crouch', 8), (66, 'Somersault', 22),
            (88, 'Land and compress', 8), (94, 'Release and raise the star', 12),
            (106, 'Wave', 18), (124, 'Hold final pose', 7)]]}
OUT.joinpath('alpi-perfect-review.json').write_text(
    json.dumps(clip, ensure_ascii=False, separators=(',', ':')) + '\n')
print('Lottie bytes:', OUT.joinpath('alpi-perfect-review.json').stat().st_size)
