"""Build Lesson Complete v2 as a jointed Alpi puppet.

Parts: cut_parts_v2.py (head, ears, legs from storyboard panel 4; body, tail,
scarf from the parts sheet; faces from the storyboard). Each part turns on its
own pivot. Poses are measured on storyboard.png and registered on each panel's
floor shadow (stage x = board x - OFF[panel]). Every track is sampled per frame
from authored keys, then thinned to the keys Lottie needs (v1's method).

PYTHONPATH=<tools> python3 build_lesson_v2.py [out.json]
"""
from pathlib import Path
import json
import math
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / 'alpi-daily-welcome'))
import numpy as np  # noqa: E402
import trace_parts as tp  # noqa: E402
from trace_parts import prop, color, INK, FLEECE, LottiePen, parse_path, group  # noqa: E402
from cut_parts_v2 import all_cuts, cut_faces, thick_ink, OFF, CHEEKS, PADS, BOARD_CUTS  # noqa: E402

W, H, N, FPS = 640, 724, 120, 30
P4 = OFF[3]
FLOOR = (260, 680)  # shadow centre on stage; hoof soles meet the floor near here
CREAM, PAD, CHEEK = FLEECE[0], '#fbead4', '#fea195'


def rotate(pt, angle):
    a = math.radians(angle)
    x, y = pt
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))


def stage(board_pt, panel=3):
    return (board_pt[0] - OFF[panel], board_pt[1])


# ---------------------------------------------------------------- rest rig (panel 4)
# Board-cut parts sit at their drawn place in panel 4. Points are stage px.
HOOF_BOARD = {'front': (1693, 663), 'hind': (1893, 662)}  # hoof centres of the two leg cuts
# Legs: art, rest hip joint (high inside the torso, so a squash tilts the leg only a
# little), rest hoof. Order is back to front for painting.
LEGS = {
    'hind-far': ('hind', (300, 520), (300, 655)),
    'front-far': ('front', (250, 520), (250, 665)),
    'hind-near': ('hind', (362, 520), (362, 662)),
    'front-near': ('front', (163, 520), (162, 663)),
}
TORSO_REST = (254, 513.5, 340 / 331, 1.0, 0)  # centre x, y, scale x, y, tilt (parts body, mirrored)
TAIL_REST = (374, 452, 100 / 141)  # centre x, y, scale
TAIL_BASE = (42, 116)  # in the tail cut: lower left, inside the rump


# ---------------------------------------------------------------- storyboard poses
# torso: centre x, y, scale x, y, tilt.  head: neck x, y, scale x, y, tilt (the head
# art is the panel-4 head, pivot under the chin).  ears: turn relative to the head.
# tail: turn, scale, offset x, y from the rump.  scarf: left corner, right corner, tip, print centre.
# hooves: centres, back-to-front order of LEGS.  shadow: width, height, opacity.
REST_SCARF = ((111, 448), (312, 430), (189, 560), (191, 498))  # purple extent + outline
POSES = {
    'crouch': dict(torso=(286, 554, 1.07, .9, 0), head=(221.3, 510.3, 1.06, .97, -5.6), ears=(12, 58),
                   tail=(-6, .74, 4, -10), scarf=((112, 517), (328, 484), (195, 619), (194, 564)),
                   hooves=((316, 657), (264, 666), (392, 663), (147, 664)), shadow=(365, 37, 100)),
    'hop': dict(torso=(282, 430, .95, 1.06, -2), head=(257.4, 356.3, 1.02, .98, 0), ears=(5, 14),
                tail=(-12, .7, 10, 0), scarf=((147, 366), (356, 348), (223, 467), (227, 409)),
                hooves=((316, 546), (241, 576), (387, 560), (159, 558)), shadow=(256, 32, 70)),
    'land': dict(torso=(286, 567, 1.12, .92, 0), head=(223.5, 532.2, 1.05, .97, -5), ears=(15, 68),
                 tail=(8, .72, 0, -28), scarf=((115, 538), (330, 508), (195, 633), (195, 582)),
                 hooves=None, shadow=(358, 37, 100)),
    'final': dict(torso=TORSO_REST, head=None, ears=(0, 0), tail=(0, TAIL_REST[2], 0, 0), scarf=REST_SCARF,
                  hooves=None, shadow=(348, 38, 100)),
}
PANEL = {'crouch': 0, 'hop': 1, 'land': 2, 'final': 3}


def build_keys():
    """(frame, pose name) keys. Checkpoint: the four still poses only."""
    return [(0, 'crouch'), (15, 'crouch'), (29, 'hop'), (44, 'land'), (60, 'final'), (N - 1, 'final')]


# ---------------------------------------------------------------- sampling (v1)
def interp(rows, t):
    """Monotone cubic through (t, *values) rows."""
    if t <= rows[0][0]:
        return rows[0][1:]
    if t >= rows[-1][0]:
        return rows[-1][1:]
    j = next(i for i in range(len(rows) - 1) if t <= rows[i + 1][0])
    a, b = rows[j:j + 2]
    u = (t - a[0]) / (b[0] - a[0])

    def slope(i, k):
        if i in (0, len(rows) - 1):
            return 0
        lft, mid, rgt = rows[i - 1:i + 2]
        v = (mid[k] - lft[k]) / (mid[0] - lft[0])
        w = (rgt[k] - mid[k]) / (rgt[0] - mid[0])
        return 2 * v * w / (v + w) if v * w > 0 else 0
    d = b[0] - a[0]
    return tuple((1 + 2 * u) * (1 - u) ** 2 * a[k] + u * (1 - u) ** 2 * d * slope(j, k)
                 + u * u * (3 - 2 * u) * b[k] - u * u * (1 - u) * d * slope(j + 1, k)
                 for k in range(1, len(a)))


def thin(values, tol):
    """Frames whose linear interpolation reproduces every per-frame sample within tol."""
    keep = {0, len(values) - 1}

    def split(a, b):
        worst, at = 0, None
        for t in range(a + 1, b):
            u = (t - a) / (b - a)
            err = max(abs(values[t][k] - (values[a][k] + (values[b][k] - values[a][k]) * u))
                      for k in range(len(values[t])))
            if err > worst:
                worst, at = err, t
        if at is not None and worst > tol:
            keep.add(at)
            split(a, at)
            split(at, b)
    split(0, len(values) - 1)
    return sorted(keep)


LINEAR = {'o': {'x': [0], 'y': [0]}, 'i': {'x': [1], 'y': [1]}}
HOLD_KEY = {'h': 1}


def track(values, tol=.6):
    """values: per-frame tuples -> static or linear-key Lottie property."""
    values = [tuple(round(v, 2) for v in val) for val in values]
    if all(v == values[0] for v in values):
        return prop(list(values[0]))
    out = []
    frames = thin(values, tol)
    for j, t in enumerate(frames):
        k = {'t': t, 's': list(values[t])}
        if j < len(frames) - 1:
            k.update(LINEAR)
        out.append(k)
    return {'a': 1, 'k': out}


def curve(keys, tol=.5):
    """(frame, *values) keys -> sampled, thinned track."""
    return track([interp(keys, t) for t in range(N)], tol)


# ---------------------------------------------------------------- lottie helpers
LAYERS = []


def layer(name, shapes, a=(0, 0), p=(0, 0), s=(100, 100), r=0, o=100, parent=None, ip=0, op=N):
    def value(v):
        if isinstance(v, dict):
            return v
        return prop(list(v) + [0] * (3 - len(v))) if isinstance(v, (tuple, list)) else prop(v)
    lay = {'ddd': 0, 'ind': len(LAYERS) + 1, 'ty': 4 if shapes is not None else 3, 'nm': name, 'sr': 1,
           'ks': {'a': value(a), 'p': value(p), 's': value(s), 'r': value(r), 'o': value(o)},
           'ao': 0, 'bm': 0, 'ip': ip, 'op': op, 'st': 0}
    if shapes is not None:
        lay['shapes'] = shapes
    if parent:
        lay['parent'] = parent['ind']
    LAYERS.append(lay)
    return lay


def tr(a=(0, 0), p=(0, 0), s=(100, 100), r=0, o=100, sk=0):
    def value(v):
        return v if isinstance(v, dict) else prop(list(v) if isinstance(v, (tuple, list)) else v)
    return {'ty': 'tr', 'a': value(a), 'p': value(p), 's': value(s), 'r': value(r), 'o': value(o),
            'sk': value(sk), 'sa': prop(0)}


def fill(hex_value, o=100):
    return {'ty': 'fl', 'c': prop(color(hex_value)), 'o': prop(o), 'r': 1}


def stroke(hex_value, width, o=100):
    return {'ty': 'st', 'c': prop(color(hex_value)), 'o': prop(o), 'w': prop(width), 'lc': 2, 'lj': 2}


def ellipse_group(items, hex_value):
    shapes = [{'ty': 'el', 'p': prop([x, y]), 's': prop([2 * rx, 2 * ry]), 'd': 1} for x, y, rx, ry in items]
    return {'ty': 'gr', 'it': [*shapes, fill(hex_value), tr()]}


def path(points, closed=False, smooth=True):
    """Catmull-Rom spline through points, as one Lottie path."""
    n = len(points)
    vi, vo = [], []
    for j, (x, y) in enumerate(points):
        if not smooth:
            vi.append([0, 0])
            vo.append([0, 0])
            continue
        a = points[(j - 1) % n] if (closed or j > 0) else points[j]
        b = points[(j + 1) % n] if (closed or j < n - 1) else points[j]
        tx, ty = (b[0] - a[0]) / 6, (b[1] - a[1]) / 6
        vi.append([round(-tx, 2), round(-ty, 2)])
        vo.append([round(tx, 2), round(ty, 2)])
    return {'ty': 'sh', 'ks': prop({'v': [[round(x, 2), round(y, 2)] for x, y in points], 'i': vi, 'o': vo, 'c': closed})}


def svg_shape(d):
    pen = LottiePen()
    parse_path(d, pen)
    return [{'ty': 'sh', 'ks': prop(pth)} for pth in pen.paths]


def trace(img, name, scale=None):
    if scale:
        img = thick_ink(img, *scale)
    return tp.svg_groups(tp.traced_svg(img, name))


# ---------------------------------------------------------------- effects artwork
def star_points(r_out, r_in, n=5, turn=-90):
    pts = []
    for j in range(2 * n):
        r = r_out if j % 2 == 0 else r_in
        a = math.radians(turn + j * 180 / n)
        pts.append((r * math.cos(a), r * math.sin(a)))
    return pts


def sparkle_shape(h, w):
    """Four-point sparkle with concave sides."""
    t, s = h / 2, w / 2
    k = .2  # how far the side bulges in toward the centre
    d = (f'M0 {-t} C{s * k} {-t * k} {s * k} {-t * k} {s} 0 C{s * k} {t * k} {s * k} {t * k} 0 {t} '
         f'C{-s * k} {t * k} {-s * k} {t * k} {-s} 0 C{-s * k} {-t * k} {-s * k} {-t * k} 0 {-t}Z')
    return svg_shape(d)


def hanamaru_paths():
    """Spiral (inside out) and the five-petal outline, stage px. Fitted to the red
    stroke in panel 4 (overlap score on the parts Alpi does not cover)."""
    cx, cy = stage((1982.9, 225.7))
    spiral = []
    for j in range(60):
        u = j / 59
        ang = math.radians(512.2 - 671 * u)  # inner end, unwinding outward
        r = 7.6 + (106.3 - 7.6) * u ** 1.26
        spiral.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    fx, fy = stage((1973.6, 199.7))
    rc, reach, first = 106.1, 178.6, 167.5  # cusp radius, petal reach, first cusp angle
    c, s = rc * math.cos(math.radians(36)), rc * math.sin(math.radians(36))
    dc = (reach * reach - c * c - s * s) / (2 * (reach - c))  # petal circle centre distance
    rl = reach - dc
    petals = []
    for lobe in range(5):  # from the lower-left cusp, which is behind Alpi's head
        c0 = math.radians(first + 72 * lobe)
        mid, c1 = c0 + math.radians(36), c0 + math.radians(72)
        lx, ly = fx + dc * math.cos(mid), fy + dc * math.sin(mid)
        a0 = math.atan2(fy + rc * math.sin(c0) - ly, fx + rc * math.cos(c0) - lx)
        a1 = math.atan2(fy + rc * math.sin(c1) - ly, fx + rc * math.cos(c1) - lx)
        sweep = (a1 - a0) % (2 * math.pi)  # the long way round, through the outside
        for j in range(12):
            a = a0 + sweep * j / 12
            petals.append((lx + rl * math.cos(a), ly + rl * math.sin(a)))
    petals.append(petals[0])
    return spiral, petals


def cloud(cx, cy, k):
    """Dust puff: ink circles under cream circles, so the union has one even outline."""
    bumps = [(-22, 4, 17), (0, -8, 22), (22, 3, 17), (-8, 12, 15), (10, 12, 15)]
    ink = [(cx + x * k, cy + y * k, r * k + 3.5, r * k + 3.5) for x, y, r in bumps]
    fleece = [(cx + x * k, cy + y * k, r * k - 3.5, r * k - 3.5) for x, y, r in bumps]
    return [ellipse_group(fleece, '#fff3e6'), ellipse_group(ink, INK)]


# ---------------------------------------------------------------- checks
FLOOR_Y = {name: hoof[1] for name, (_, _, hoof) in LEGS.items()}
SCALE_IN = 10  # frames 0-10: Alpi grows from nothing about the floor point


def assert_planted(leg_frames):
    """A hoof on the floor never slides: between two frames where it touches the floor,
    its centre stays put on stage (the scale-in is the only exception)."""
    for (name, _), rows in zip(LEGS.items(), leg_frames):
        floor = FLOOR_Y[name]
        for t in range(N - 1):
            (x0, y0), (x1, y1) = rows[t][:2], rows[t + 1][:2]
            assert y0 < floor + 3, f'{name} below the floor at {t}'
            if t >= SCALE_IN and y0 > floor - 3 and y1 > floor - 3:
                assert abs(x1 - x0) < .5, f'{name} slides {x1 - x0:.1f} px at {t}'  # lifting is fine


# ---------------------------------------------------------------- build
def build():
    cuts = all_cuts()
    faces = cut_faces()

    def origin(name):  # stage position of a board cut's top-left corner, panel 4
        return stage(cuts[name][2])

    # ---- per-frame pose landmarks
    keys = build_keys()
    names = ['torso', 'head', 'ears', 'tail', 'scarf', 'shadow']

    def flat(name):
        p = POSES[name]
        head = p['head'] or (*stage((BOARD_CUTS['head']['pivot'][0], BOARD_CUTS['head']['pivot'][1])), 1, 1, 0)
        f = {'torso': p['torso'], 'head': head, 'ears': p['ears'], 'tail': p['tail'],
             'scarf': sum(p['scarf'], ()), 'shadow': p['shadow']}
        rest = [hoof for _, _, hoof in LEGS.values()]
        f['hooves'] = sum(p['hooves'] or rest, ())
        return f
    rows = {n: [(t, *flat(name)[n]) for t, name in keys] for n in names + ['hooves']}
    F = [{n: interp(rows[n], t) for n in rows} for t in range(N)]
    T = range(N)

    # ---- torso: mirrored parts body; maps rest stage points to the current pose
    def torso_map(t, pt):
        cx, cy, sx, sy, a = F[t]['torso']
        rx, ry, rsx, rsy, ra = TORSO_REST
        u, v = rotate((pt[0] - rx, pt[1] - ry), -ra)
        u, v = u / rsx * sx, v / rsy * sy
        u, v = rotate((u, v), a)
        return (cx + u, cy + v)

    root = layer('Alpi', None, a=FLOOR, p=FLOOR)
    order = []

    # ---- head and face
    hcut, hpivot, _ = cuts['head']
    head_art = trace(hcut, 'skull')
    head = layer('Head', [{'ty': 'gr', 'it': [*head_art, tr()]}], a=hpivot,
                 p=track([F[t]['head'][:2] for t in T]), s=track([(F[t]['head'][2] * 100, F[t]['head'][3] * 100) for t in T], .3),
                 r=track([(F[t]['head'][4],) for t in T], .2), parent=root)

    def head_local(pose, pt):
        """Stage point drawn in a panel -> head art coords, for that panel's head pose."""
        nx, ny, sx, sy, a = pose
        u, v = rotate((pt[0] - nx, pt[1] - ny), -a)
        return (hpivot[0] + u / sx, hpivot[1] + v / sy)

    face_layers = []
    windows = {0: (0, 22), 1: (22, 37), 2: (37, 52), 3: (52, N)}
    for k, (start, end) in windows.items():
        pose = flat([n for n, i in PANEL.items() if i == k][0])['head']
        sx, sy, a = pose[2], pose[3], pose[4]
        cs = (100 / sx, 100 / sy)
        for name in ['mouth', 'brow-l', 'brow-r', 'eye-l', 'eye-r']:
            if name not in faces[k]:
                continue
            feat = faces[k][name]
            pos = head_local(pose, stage(feat['centre'], k))
            face_layers.append((f'{k + 1} {name}', [{'ty': 'gr', 'it': [*feat['shapes'], tr()]}],
                                dict(p=pos, s=cs, r=-a, ip=start, op=end)))
        px, py, prx, pry = PADS[k]
        pad = ellipse_group([(0, 0, prx, pry)], PAD)
        cheeks = ellipse_group([(x - px, y - py, rx, ry) for x, y, rx, ry in CHEEKS[k]], CHEEK)
        face_layers.append((f'{k + 1} cheeks and muzzle', [cheeks, pad],
                            dict(p=head_local(pose, stage((px, py), k)), s=cs, r=-a, ip=start, op=end)))

    # ---- ears ride on the head
    ear_layers = []
    for i, name in enumerate(['ear-left', 'ear-right']):
        img, pivot, _ = cuts[name]
        rest_head = flat('final')['head']
        pin = head_local(rest_head, (pivot[0] + origin(name)[0], pivot[1] + origin(name)[1]))
        ear_layers.append((name, trace(img, name), dict(
            a=pivot, p=pin, r=track([(F[t]['ears'][i],) for t in T], .3))))

    # ---- scarf: cloth triangle on three pins, print kept flat in the cloth plane (v1)
    def scarf_fit(sc):
        lx, ly, rx, ry, tx, ty, px, py = sc
        cx, cy = (lx + rx) / 2, (ly + ry) / 2
        a = math.degrees(math.atan2(ry - ly, rx - lx))
        dx, dy = rotate((tx - cx, ty - cy), -a)
        pdx, pdy = rotate((px - cx, py - cy), -a)
        width = math.hypot(rx - lx, ry - ly)
        return (cx, cy), a, width / 252 * 100, dy / 164 * 100, -math.degrees(math.atan2(dx, dy)), (pdx, pdy), width
    fits = [scarf_fit(F[t]['scarf']) for t in T]
    med = (lambda vals: float(np.median(list(vals))))
    # The cloth is shortest in the hop and the landing; ink for between that and the median.
    mid = (lambda vals: (min(vals) + med(vals)) / 2)
    bandana = trace(cuts['bandana'][0], 'bandana', (mid([f[2] / 100 for f in fits]), mid([f[3] / 100 for f in fits])))
    cloth, letters = [], []
    for g in bandana:
        c = next(s['c']['k'] for s in g['it'] if s['ty'] == 'fl')
        (letters if min(c) > .94 else cloth).append(g)
    cloth_tr = tr(a=(133, 25), s=track([(f[2], f[3]) for f in fits], .3), sk=track([(f[4],) for f in fits], .3))
    print_tr = tr(a=(133, 93), p=track([f[5] for f in fits]), s=track([(f[6] / 252 * 88,) * 2 for f in fits], .3))
    neck = ellipse_group([(0, -6, .3 * fits[-1][6], 16)], FLEECE[1])  # fleece behind the neckline
    scarf = dict(p=track([f[0] for f in fits]), r=track([(f[1],) for f in fits], .2))

    # ---- torso
    body_k = (med(F[t]['torso'][2] for t in T), med(F[t]['torso'][3] for t in T))
    body_art = trace(cuts['body'][0], 'body', body_k)
    torso = dict(a=(165.5, 128.5), p=track([F[t]['torso'][:2] for t in T]),
                 s=track([(-F[t]['torso'][2] * 100, F[t]['torso'][3] * 100) for t in T], .3),
                 r=track([(F[t]['torso'][4],) for t in T], .2))

    # ---- tail: turns about its base on the rump
    tail_k = med(F[t]['tail'][1] for t in T)
    tail_art = trace(cuts['tail'][0], 'tail', (tail_k, tail_k))
    rest_base = (TAIL_REST[0] + (TAIL_BASE[0] - 70.5) * TAIL_REST[2], TAIL_REST[1] + (TAIL_BASE[1] - 72.5) * TAIL_REST[2])
    tail = dict(a=TAIL_BASE, p=track([np.add(torso_map(t, rest_base), F[t]['tail'][2:4]) for t in T]),
                s=track([(F[t]['tail'][1] * 100,) * 2 for t in T], .3), r=track([(F[t]['tail'][0],) for t in T], .3))

    # ---- legs: rigid; each turns at its top joint, which rides on the torso
    leg_art = {}
    for kind in ('front', 'hind'):
        img, pivot, org = cuts['leg-' + kind]
        hoof = (HOOF_BOARD[kind][0] - org[0], HOOF_BOARD[kind][1] - org[1])
        # 1:1 cuts, but tracing and turning thin the leg sides; re-ink a touch heavier.
        leg_art[kind] = (trace(img, 'leg-' + kind, (.92, .92)), pivot, hoof)
    leg_frames, leg_layers = [], []
    for i, (name, (kind, joint0, hoof0)) in enumerate(LEGS.items()):
        art, pivot, hoof = leg_art[kind]
        base = math.atan2(pivot[1] - hoof[1], pivot[0] - hoof[0])
        rows_ = []
        for t in T:
            hx, hy = F[t]['hooves'][2 * i:2 * i + 2]
            jx, jy = torso_map(t, joint0)
            ang = math.degrees(math.atan2(jy - hy, jx - hx) - base)
            rows_.append((hx, hy, ang, math.hypot(jx - hx, jy - hy)))
        leg_frames.append(rows_)
        # The art (with its hidden column) must reach up to the hip in every frame.
        assert max(r[3] for r in rows_) < hoof[1] - 4, f'{name}: leg art does not reach the hip'
        leg_layers.append(('Leg ' + name, [{'ty': 'gr', 'it': [*art, tr()]}],
                           dict(a=hoof, p=track([r[:2] for r in rows_], .3), r=track([(r[2],) for r in rows_], .3))))

    assert_planted(leg_frames)

    # ---- effects (stage px). Checkpoint: shown in full at their storyboard frames.
    fx_back, fx_front = [], []
    spiral, petals = hanamaru_paths()
    for nm, pts in (('Hanamaru spiral', spiral), ('Hanamaru petals', petals)):
        fx_back.append((nm, [{'ty': 'gr', 'it': [path(pts), stroke('#e92e26', 21), tr()]}], dict(ip=52)))
    for n, (x, y, size) in enumerate([(754, 48, 30), (948, 151, 29), (542, 154, 28), (929, 277, 27), (533, 281, 25)]):
        sx_, sy_ = stage((x, y), 1)
        shape = path(star_points(size, size * .5), closed=True, smooth=False)
        fx_front.append((f'Star {n + 1}', [{'ty': 'gr', 'it': [shape, stroke(INK, 5), fill('#fccc43'), tr()]}],
                         dict(p=(sx_, sy_), ip=22, op=40)))
    marks = [((565, 359), -35), ((545, 384), -70), ((949, 405), 65), ((950, 438), 90)]
    for n, ((x, y), ang) in enumerate(marks):
        d = 'M-4 12 Q-5 0 -2 -14 Q0 -18 3 -14 Q5 0 4 12 Q0 16 -4 12Z'
        fx_front.append((f'Action mark {n + 1}', [{'ty': 'gr', 'it': [*svg_shape(d), fill('#fcb40c'), tr()]}],
                         dict(p=stage((x, y), 1), r=ang, ip=22, op=40)))
    # Puff centre and two ticks (start, end), board px, panel 3.
    puffs = [((1034, 642), [((1000, 590), (1012, 600)), ((1022, 577), (1035, 597))]),
             ((1450, 647), [((1472, 582), (1457, 602)), ((1492, 595), (1475, 610))])]
    for n, ((x, y), lines) in enumerate(puffs):
        cx, cy = stage((x, y), 2)
        ticks = {'ty': 'gr', 'it': [*(path([stage(a, 2), stage(b, 2)], smooth=False) for a, b in lines),
                                    stroke(INK, 7), tr()]}
        fx_front.append((f'Dust {n + 1}', [ticks, *cloud(cx, cy, 1.1)], dict(ip=37, op=56)))
    for n, (x, y, h) in enumerate([(1684, 88, 88), (2022, 423, 82), (1591, 477, 74)]):
        fx_front.append((f'Sparkle {n + 1}', [{'ty': 'gr', 'it': [*sparkle_shape(h, h * .82), stroke('#e69a0a', 6),
                                                                  fill('#fef1db'), tr()]}],
                         dict(p=stage((x, y)), ip=52)))
    shadow = dict(p=FLOOR, s=track([(F[t]['shadow'][0] / 3.48, F[t]['shadow'][1] / .38) for t in T], .3),
                  o=track([(F[t]['shadow'][2] * .42,) for t in T], .5))

    # ---- assemble, top of the stack first; renumber at the end
    for nm, shapes, kw in fx_front:
        order.append(layer(nm, shapes, parent=root, **kw))
    for nm, shapes, kw in face_layers:
        order.append(layer(nm, shapes, parent=head, **kw))
    order.append(head)
    for nm, shapes, kw in ear_layers:
        order.append(layer(nm, [{'ty': 'gr', 'it': [*shapes, tr()]}], parent=head, **kw))
    order.append(layer('Scarf', [{'ty': 'gr', 'it': [*letters, print_tr]}, {'ty': 'gr', 'it': [*cloth, cloth_tr]}, neck],
                       parent=root, **scarf))
    order.append(layer('Tail', [{'ty': 'gr', 'it': [*tail_art, tr()]}], parent=root, **tail))
    order.append(layer('Torso', [{'ty': 'gr', 'it': [*body_art, tr()]}], parent=root, **torso))
    for nm, shapes, kw in reversed(leg_layers):
        order.append(layer(nm, shapes, parent=root, **kw))
    for nm, shapes, kw in fx_back:
        order.append(layer(nm, shapes, parent=root, **kw))
    order.append(layer('Shadow', [ellipse_group([(0, 0, 174, 19)], '#9a6e56')], parent=root, **shadow))
    order.append(root)
    remap = {lay['ind']: n + 1 for n, lay in enumerate(order)}
    for lay in order:
        lay['ind'] = remap[lay['ind']]
        if 'parent' in lay:
            lay['parent'] = remap[lay['parent']]
    return order, leg_frames


if __name__ == '__main__':
    layers, _ = build()
    clip = {'v': '5.7.4', 'fr': FPS, 'ip': 0, 'op': N, 'w': W, 'h': H, 'nm': 'Alpi · lesson complete v2',
            'ddd': 0, 'assets': [], 'layers': layers}
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'alpi-lesson-complete-v2.json'
    out.write_text(json.dumps(clip, ensure_ascii=False, separators=(',', ':')) + '\n')
    size = out.stat().st_size
    print(f'{out.name}: {len(layers)} layers, {size:,} bytes')
    assert size < 500_000, 'over the 500 KB budget'
