"""Build Lesson Complete as a jointed Alpi puppet, the same way as Daily Welcome.

Body, legs, ears, tail, scarf and skull come from the Daily Welcome parts sheet
(trace_parts.py). The four expressions come from the storyboard (trace_faces.py).
Poses are measured on storyboard.png in panel pixels; the floor is y=650.
Every track is sampled per frame from authored keys, then thinned to the keys
Lottie needs. Requires Pillow, fonttools, vtracer==1.0.0, numpy and scipy.
"""
from pathlib import Path
from copy import deepcopy
import json
import math
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'alpi-daily-welcome'))
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from scipy import ndimage  # noqa: E402
import vtracer  # noqa: E402
import trace_parts as tp  # noqa: E402
from trace_parts import (trace_parts, body_between_hips, group,  # noqa: E402
                         prop, color, INK, LottiePen, parse_path)
from trace_faces import trace_faces  # noqa: E402

W, H, N, FPS = 800, 724, 120, 30
GROUND = 641  # hoof centre when standing; the sole meets the floor at y=650
LEG_NAMES = ['leg-front-near', 'leg-front-far', 'leg-hind-near', 'leg-hind-far']
HOOF = [(62.1, 167.6), (56.2, 170.8), (50.9, 171.2), (76.1, 170.9)]  # hoof centres in the cuts
LEG_W = .62  # leg width, cut px -> panel px
INK_PX = 8.5  # outline width on stage; the skull is drawn near 1:1 and already has it
EAR_W = .95  # ear width relative to its length scale


def rotate(pt, angle):
    a = math.radians(angle)
    x, y = pt
    return (x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a))


# ---------------------------------------------------------------- part artwork
# The storyboard Alpi has a bigger head than the parts sheet, so every part but
# the skull is drawn at 55-90% here. Scaled as cut, their outlines would thin
# by the same amount; each cut gets an outer ink ring that lands at INK_PX.
def thick_ink(piece, sx, sy):
    alpha = np.array(piece.getchannel('A')) > 127
    rx, ry = INK_PX / sx, INK_PX / sy
    yy, xx = np.ogrid[-math.ceil(ry):math.ceil(ry) + 1, -math.ceil(rx):math.ceil(rx) + 1]
    inner = ndimage.binary_erosion(alpha, (xx / rx) ** 2 + (yy / ry) ** 2 <= 1)
    out = piece.copy()
    out.paste(INK, mask=Image.fromarray(((alpha & ~inner) * 255).astype(np.uint8)))
    return out


STAGE_SCALE = {}  # cut name -> typical (sx, sy) on stage, filled by build()
_traced_svg = tp.traced_svg


def traced_svg(piece, name):
    if name in STAGE_SCALE:
        piece = thick_ink(piece, *STAGE_SCALE[name])
    return _traced_svg(piece, name)


tp.traced_svg = traced_svg  # trace_parts() and body_between_hips() trace through this

LEG_PAD, WIDEN, HOOF_K = 16, 1.3, 1.5


def stubby(piece, hoof):
    """The sheet's legs taper to a small hoof; the storyboard's stay thick and end in
    a big one. Widen the lower leg about the hoof, stretch the hoof down.
    Returns the new cut and its hoof centre."""
    a = np.array(piece.convert('RGBA'), float) / 255
    a[..., :3] *= a[..., 3:]
    h, w = a.shape[:2]
    hx, hy = hoof
    brown = ((np.abs(a[..., 0] * 255 - 147) < 30) & (np.abs(a[..., 1] * 255 - 89) < 25)).sum(1)
    top = int(np.argmax(brown > 12)) - 2  # first full hoof row
    h2 = round(top + (h - top) * HOOF_K)
    Y, X = np.mgrid[0:h2, 0:w + 2 * LEG_PAD].astype(float)
    src_y = np.where(Y < top, Y, top + (Y - top) / HOOF_K)
    u = np.clip((src_y - 70) / (top - 70), 0, 1)
    src_x = hx + (X - LEG_PAD - hx) / (1 + (WIDEN - 1) * u * u * (3 - 2 * u))
    out = np.stack([ndimage.map_coordinates(a[..., c], [src_y, src_x], order=1, cval=0) for c in range(4)], -1)
    out[..., :3] /= np.maximum(out[..., 3:], 1e-6)
    # Round off the small wool bumps: the storyboard legs are smooth tubes, and
    # every outline point is repeated in each bend key.
    out[..., 3] = ndimage.gaussian_filter(out[..., 3], 3) > .5
    img = Image.fromarray((np.clip(out, 0, 1) * 255).round().astype(np.uint8), 'RGBA')
    return img, (hx + LEG_PAD, top + (hy - top) * HOOF_K)


def underpaint(piece):
    """trace_parts.joint_underpainting for an in-memory cut: the limb silhouette in ink."""
    ink = Image.new('RGBA', piece.size, INK)
    ink.putalpha(piece.getchannel('A'))
    svg = vtracer.convert_pixels(ink.tobytes(), *ink.size, vtracer.Config(
        mode='spline', filter_speckle=5, path_precision=1))
    return tp.svg_groups(svg)[0]


# ---------------------------------------------------------------- storyboard poses
# head, torso: centre x, y, width, height, clockwise tilt.  tail: centre x, y,
# diameter, tilt.  ears: (pin, tip) for the screen-left and screen-right ear.
# scarf: left corner, right corner, tip, centre of the print.  legs: joint,
# hoof centre and wrist bend for front-near (screen right), front-far,
# hind-near and hind-far.
POSES = {
    'run': dict(head=(345, 322, 290, 245, -4),
                ears=(((272, 250), (168, 222)), ((350, 206), (268, 172))),
                scarf=((245, 425), (428, 452), (352, 548), (352, 490)),
                torso=(262, 515, 320, 175, -6), tail=(150, 405, 98, -10),
                legs=((392, 520, 460, 582, -50), (335, 560, 368, GROUND, 0),
                      (205, 555, 145, GROUND, 0), (150, 530, 72, 566, 0))),
    'crouch': dict(head=(275, 320, 290, 250, -6),
                   ears=(((200, 268), (125, 198)), ((330, 232), (292, 160))),
                   scarf=((205, 440), (385, 435), (322, 560), (305, 503)),
                   torso=(290, 572, 306, 178, 0), tail=(135, 548, 82, -5),
                   legs=((385, 470, 452, 425, -20), (180, 440, 100, 422, 20),
                         (345, 578, 320, GROUND, 0), (195, 578, 165, GROUND, 0))),
    'hop': dict(head=(333, 222, 285, 245, -8),
                ears=(((240, 170), (165, 100)), ((395, 135), (352, 62))),
                scarf=((235, 330), (425, 342), (355, 448), (348, 390)),
                torso=(262, 432, 340, 180, -4), tail=(125, 325, 95, -15),
                legs=((383, 410, 432, 462, 45), (325, 435, 347, 505, 35),
                      (195, 480, 172, 535, 0), (140, 465, 100, 505, 0))),
    'final': dict(head=(295, 287, 290, 265, -5),
                  ears=(((212, 235), (145, 160)), ((362, 200), (322, 122))),
                  scarf=((215, 415), (402, 410), (342, 532), (328, 470)),
                  torso=(270, 520, 290, 200, -3), tail=(138, 445, 88, -8),
                  legs=((432, 515, 446, 428, 10), (305, 575, 305, GROUND, 0),
                        (155, 575, 150, GROUND, 0), (205, 575, 207, GROUND, 0))),
}
# Expressions switch on fast actions: brake, anticipation and landing.
FACE_WINDOWS = [(0, 22), (22, 37), (37, 65), (65, N)]
FACE_POSE = ['run', 'crouch', 'hop', 'final']
# Muzzle pad and cheeks, centre x, y, radius x, y, measured per panel.
PADS = [(428, 375, 36, 38), (321, 373, 44, 58), (372, 264, 43, 57), (334, 335, 43, 46)]
CHEEKS = [[(328, 383, 22, 14), (468, 371, 8, 11)], [(228, 380, 22, 14), (384, 352, 18, 13)],
          [(283, 272, 23, 15), (442, 250, 20, 15)], [(247, 353, 23, 15), (405, 325, 20, 14)]]


def carry(pose, dx=0, dy=0, rot=0, feet=False, head=(0, 0, 0)):
    """Move the upper body as one piece about the torso centre; hooves stay put unless feet."""
    cx, cy = pose['torso'][:2]

    def move(x, y):
        rx, ry = rotate((x - cx, y - cy), rot)
        return (cx + rx + dx, cy + ry + dy)
    p = deepcopy(pose)
    hx, hy = move(*pose['head'][:2])
    p['head'] = (hx + head[0], hy + head[1], *pose['head'][2:4], pose['head'][4] + rot + head[2])

    def move_with_head(x, y):
        # Ears ride on the skull, including its own nod.
        x, y = move(x, y)
        rx, ry = rotate((x - hx, y - hy), head[2])
        return (hx + head[0] + rx, hy + head[1] + ry)
    p['ears'] = tuple(tuple(move_with_head(*pt) for pt in ear) for ear in pose['ears'])
    p['scarf'] = tuple(move(*pt) for pt in pose['scarf'])
    p['torso'] = (cx + dx, cy + dy, *pose['torso'][2:4], pose['torso'][4] + rot)
    p['tail'] = (*move(*pose['tail'][:2]), pose['tail'][2], pose['tail'][3] + rot)
    p['legs'] = tuple((*move(jx, jy), *(move(fx, fy) if feet else (fx, fy)), b)
                      for jx, jy, fx, fy, b in pose['legs'])
    return p


def hooves(pose, **legs):
    """Replace hoof targets: fn=(x, y, bend), or (joint x, y, x, y, bend); keys fn, ff, hn, hf."""
    p = deepcopy(pose)
    order = ['fn', 'ff', 'hn', 'hf']
    new = list(p['legs'])
    for key, value in legs.items():
        i = order.index(key)
        new[i] = tuple(value) if len(value) == 5 else (*new[i][:2], *value)
    p['legs'] = tuple(new)
    return p


def resize(pose, torso=(1, 1)):
    p = deepcopy(pose)
    x, y, w, h, a = p['torso']
    p['torso'] = (x, y, w * torso[0], h * torso[1], a)
    return p


# ---------------------------------------------------------------- head space
def head_space(head, x, y):
    """Panel point -> coordinates of the atlas skull cut (284 x 298, centre 142, 149)."""
    cx, cy, w, h, a = head
    dx, dy = rotate((x - cx, y - cy), -a)
    return (142 + dx * 284 / w, 149 + dy * 298 / h)


EAR_JOINT = [(82, 144), (41, 145)]
EAR_TIP = [(54, 5), (69, 5)]


def ear_fit(head, i, pin, tip):
    px, py = head_space(head, *pin)
    ex, ey = head_space(head, *tip)
    vx, vy = EAR_TIP[i][0] - EAR_JOINT[i][0], EAR_TIP[i][1] - EAR_JOINT[i][1]
    k = math.hypot(ex - px, ey - py) / math.hypot(vx, vy)
    ang = math.degrees(math.atan2(ey - py, ex - px) - math.atan2(vy, vx))
    return (px, py, (ang + 180) % 360 - 180, k)


def flat(pose):
    f = {'head': pose['head'], 'torso': pose['torso'], 'tail': pose['tail'],
         'scarf': sum(pose['scarf'], ())}
    for i, (pin, tip) in enumerate(pose['ears']):
        f[f'ear{i}'] = ear_fit(pose['head'], i, pin, tip)
    for i, leg in enumerate(pose['legs']):
        f[f'leg{i}'] = leg
    return f


# ---------------------------------------------------------------- timing
def travel(t):
    """Root x offset: gallop in from off screen, skid from 16 and stop dead at 22."""
    u = min(t, 22) - 16  # the skid covers 3 * SPEED and stops at 120 at frame 22
    return 120 - 3 * SPEED + SPEED * u - (SPEED / 12 * u * u if u > 0 else 0)


CYCLE, STANCE, SPEED = 8, .32, 33  # frame 0 starts fully off stage
# Gait per leg: stance start (cycle fraction; the board drawing is at .5), touchdown
# ahead of the resting joint, lift height, wrist fold during the swing.
GAIT = [(.60, 52, 40, -70), (.45, 45, 30, 0), (.25, 0, 26, 0), (.13, 10, 46, 0)]


def gallop(t):
    run = POSES['run']
    u = ((t - 12) / CYCLE + .5) % 1
    bob = 7 * (math.cos(2 * math.pi * (u - .5)) - 1)
    pitch = 4 * math.sin(2 * math.pi * (u - .5))
    # The head counters the pitch a little and nods a frame later.
    nod = -2.5 * math.sin(2 * math.pi * (u - .62))
    pose = carry(run, 0, bob, pitch, head=(0, 0, nod - pitch * .6))
    legs = []
    sweep = SPEED * STANCE * CYCLE
    for i, (start, reach, lift, fold) in enumerate(GAIT):
        jx, jy = pose['legs'][i][:2]
        touch = run['legs'][i][0] + reach
        s = (u - start) % 1
        if s < STANCE:
            hx, hy, bend = touch - SPEED * s * CYCLE, GROUND, 0
        else:
            k = (s - STANCE) / (1 - STANCE)
            e = k * k * (3 - 2 * k)
            hx = touch - sweep + sweep * e
            peak = .35 if i >= 2 else .6  # hind hooves kick up early, fore hooves reach late
            arc = math.sin(math.pi * min(1, k / peak) / 2) if k < peak else math.cos(math.pi * (k - peak) / (1 - peak) / 2)
            hy = GROUND - lift * arc
            bend = fold * math.sin(math.pi * k)
        legs.append((jx, jy, hx, hy, bend))
    pose['legs'] = tuple(legs)
    return pose


def hop_height(t):
    """Body lift above the landing pose: takeoff 40, apex 51, contact 63."""
    return 0 if t <= 40 or t >= 63 else 108 * (1 - ((t - 51.5) / 11.5) ** 2)


def build_keys():
    run, crouch, hop, final = (POSES[k] for k in ('run', 'crouch', 'hop', 'final'))
    keys = [(t, gallop(t)) for t in range(0, 17)]
    # Brake: forehooves brace ahead, hind hooves come under, rump drops, head carries on.
    brake = carry(run, -14, 12, -8, head=(10, 2, 6))
    keys.append((19, hooves(brake, fn=(482, GROUND, 0), ff=(446, GROUND, 0),
                             hn=(258, GROUND, 0), hf=(226, GROUND, 0))))
    skid = carry(run, -22, 18, -11, head=(18, 8, 10))
    keys.append((21, hooves(skid, fn=(490, GROUND, 0), ff=(452, GROUND, 0),
                             hn=(272, GROUND, 0), hf=(238, GROUND, 0))))
    # The far forehoof swings behind the chest to become the screen-left arm. The
    # hind hooves hop off the skid marks and land square under the crouch at 25.
    turn = carry(crouch, 26, -6, 3, head=(22, 4, 4))
    keys.append((23, hooves(resize(turn, (1.12, 1.04)), fn=(470, 560, -30), ff=(230, 470, 175, 520, -20),
                             hn=(296, GROUND - 20, 0), hf=(202, GROUND - 22, 0))))
    # The surprise pops the forehooves up past the drawing, then they settle.
    keys.append((25, hooves(carry(crouch, 0, -8, 0, head=(0, -10, -4)),
                             fn=(466, 392, -10), ff=(84, 392, 10))))
    keys.append((28, hooves(carry(crouch, 0, 2, 0, head=(0, 3, 1)), fn=(450, 432, -24), ff=(102, 430, 24))))
    keys.append((30, crouch))
    keys.append((33, hooves(carry(crouch, 0, -2, 0, head=(0, -2, -3)), fn=(456, 414, -16), ff=(96, 412, 16))))
    keys.append((35, carry(crouch, 0, 0, 0, head=(0, 0, 1))))
    # Anticipation: squash low, forehooves swing down and back.
    keys.append((36, hooves(resize(carry(crouch, -1, 5, 0, head=(0, 7, 2)), (1.02, .96)),
                            fn=(445, 470, -28), ff=(110, 470, 28))))
    antic = resize(carry(crouch, -4, 16, 0, head=(0, 22, 3)), (1.06, .88))
    keys.append((38, hooves(antic, fn=(430, 560, -40), ff=(130, 560, 40))))
    # Push-off: stretched; the hind hooves kick off the crouch marks and trail.
    push = resize(carry(hop, 8, 108 - 46, 6, head=(0, -6, 4)), (.94, 1.08))
    keys.append((40, hooves(push, fn=(450, 470, -10), ff=(380, 490, -5),
                            hn=(250, GROUND - 18, 0), hf=(200, GROUND - 18, 0))))
    for t in (43, 47, 51, 55, 59):
        lift = 108 - hop_height(t)
        p = carry(hop, 0, lift, (t - 51) * .5, feet=True, head=(0, 0, (51 - t) * .25))
        if t >= 55:  # reach for the floor, over the landing marks by 59
            reach = (t - 51) / 8
            p = hooves(p, fn=(432 - 22 * reach, 462 + lift + 60 * reach, 45 * (1 - reach)),
                       ff=(347 - 42 * reach, 505 + lift + 55 * reach, 35 * (1 - reach)),
                       hn=(172 - 22 * reach, 535 + lift + 40 * reach, 0),
                       hf=(100 + 107 * reach, 505 + lift + 50 * reach, 0))
        keys.append((t, p))
    # Contact on all four, then squash; ears, head and tail land after the body.
    land = hooves(carry(final, -2, 8, 1, head=(0, -10, -2)), fn=(398, 500, 410, GROUND, 0))
    keys.append((63, land))
    keys.append((66, hooves(resize(carry(final, 0, 22, 0, head=(0, 30, 3)), (1.06, .88)), fn=(400, 520, 412, GROUND, 0))))
    # The forehoof sweeps out low with the wrist curled, then punches up into the flex.
    keys.append((69, hooves(carry(final, 0, -5, 0, head=(0, -8, -2)), fn=(414, 510, 482, 560, -50))))
    keys.append((72, hooves(carry(final, 0, -3, 0, head=(0, -4, -4)), fn=(430, 512, 472, 455, -30))))
    keys.append((75, hooves(carry(final, 0, 1, 0, head=(0, 2, -6)), fn=(436, 510, 452, 414, 4))))
    keys.append((78, final))
    # A slow weight shift under the held flex; the raised hoof rides along.
    for t, dx, rot, nod in [(92, 4, .8, 1.5), (106, -2, -.4, -1)]:
        keys.append((t, hooves(carry(final, dx, 0, rot, head=(dx * .6, 0, nod)), fn=(446 + dx * 1.3, 428, 10))))
    keys.append((114, final))
    keys.append((N - 1, final))
    return keys


# Secondary motion and acting on top of the poses: (frame, value) keys.
OFFSETS = {
    # Ears trail the body: back in the run, forward on the brake, flop on landing.
    'ear0 wag': [(0, -6), (4, 6), (8, -6), (12, 0), (16, -8), (19, 22), (22, 8), (25, -14), (28, 4), (31, -3),
             (35, 0), (38, 18), (41, -20), (46, -6), (51, 0), (57, -12), (63, -10), (66, 24), (70, -10),
             (74, 4), (78, 0), (82, 6), (85, -2), (88, 6), (92, 0), (98, 0), (100, 10), (103, -3), (106, 0),
             (N - 1, 0)],
    'ear1 wag': [(0, -8), (4, 4), (8, -8), (12, 0), (16, -10), (19, 18), (22, 6), (25, -10), (28, 6), (31, -2),
             (35, 0), (38, 14), (41, -18), (46, -4), (51, 0), (57, -10), (63, -8), (66, 20), (70, -8),
             (74, 3), (78, 0), (99, 0), (101, 14), (104, -4), (107, 0), (N - 1, 0)],
    'tail wag': [(0, 12), (4, -10), (8, 12), (12, -4), (16, 14), (19, -16), (22, 12), (26, -10), (30, 6), (34, -4),
             (38, 10), (41, -18), (47, 6), (53, -6), (59, 4), (63, 16), (67, -14), (71, 10), (76, -6),
             (82, 8), (88, -6), (94, 6), (100, -4), (106, 3), (112, 0), (N - 1, 0)],
    'scarf wag': [(0, 3), (4, -4), (8, 3), (12, 0), (16, 4), (19, -6), (22, 4), (26, -3), (30, 0), (38, 3),
              (41, -6), (51, 0), (60, 3), (63, -3), (66, 5), (70, -3), (75, 1), (80, 0), (N - 1, 0)],
    # Acting in the hold: two flex pumps, a breath, a blink, a brow lift.
    'pump': [(0, 0), (78, 0), (81, 1), (84, -.2), (87, 1), (91, 0), (N - 1, 0)],
    'breath': [(0, 0), (78, 0), (90, 1), (102, 0), (112, .6), (117, 0), (N - 1, 0)],
    'nod': [(0, 0), (78, 0), (82, -4), (85, 1), (88, -4), (92, 0), (100, 2), (110, 0), (N - 1, 0)],
}
BLINK = [(0, 100), (101, 100), (103, 12), (105, 100), (N - 1, 100)]
BROW = [(0, 0), (80, 0), (83, -6), (95, -6), (99, 0), (N - 1, 0)]


# ---------------------------------------------------------------- sampling
def interp(rows, t):
    """Monotone cubic through (t, *values) rows; travel never stops at a key."""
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


def unwrap(rows, index):
    """Keep angle column `index` continuous across keys."""
    out = [list(rows[0])]
    for r in rows[1:]:
        r = list(r)
        while r[index] - out[-1][index] > 180:
            r[index] -= 360
        while r[index] - out[-1][index] < -180:
            r[index] += 360
        out.append(r)
    return [tuple(r) for r in out]


def sample_landmarks():
    keys = [(t, flat(p)) for t, p in build_keys()]
    frames = [dict() for _ in range(N)]
    for name in keys[0][1]:
        rows = [(t, *f[name]) for t, f in keys]
        if name.startswith('ear'):
            rows = unwrap(rows, 3)
        for t in range(N):
            frames[t][name] = interp(rows, t)
    for name, track in OFFSETS.items():
        for t in range(N):
            frames[t][name] = interp(track, t)[0]
    return frames


def thin(values, tol, max_step=None):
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
        if (b - a > 1 and max_step and worst <= tol
                and max(abs(values[b][k] - values[a][k]) for k in range(len(values[a]))) > max_step):
            worst, at = tol * 2, (a + b) // 2  # too far apart to morph linearly
        if at is not None and worst > tol:
            keep.add(at)
            split(a, at)
            split(at, b)
    split(0, len(values) - 1)
    return sorted(keep)


LINEAR = {'o': {'x': [0], 'y': [0]}, 'i': {'x': [1], 'y': [1]}}


def track(values, tol=.8):
    """values: per-frame tuples -> static or linear-key Lottie property.

    0.8 px / degree / percent of this 800 px stage is about 0.3 px on a phone.
    """
    tol = max(tol, .8)
    values = [tuple(round(v, 1) for v in val) for val in values]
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


# ---------------------------------------------------------------- layers
LAYERS = []


def layer(name, shapes, a=(0, 0), p=(0, 0), s=(100, 100), r=0, o=100, parent=None, ip=0, op=N):
    value = (lambda v: v if isinstance(v, dict) else prop(list(v) + [0] * (3 - len(v)) if isinstance(v, (tuple, list)) else v))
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
    value = (lambda v: v if isinstance(v, dict) else prop(list(v) if isinstance(v, (tuple, list)) else v))
    return {'ty': 'tr', 'a': value(a), 'p': value(p), 's': value(s), 'r': value(r), 'o': value(o),
            'sk': value(sk), 'sa': prop(0)}


def ellipse_group(items, fill):
    shapes = [{'ty': 'el', 'p': prop([x, y]), 's': prop([2 * rx, 2 * ry]), 'd': 1} for x, y, rx, ry in items]
    return {'ty': 'gr', 'it': [*shapes, {'ty': 'fl', 'c': prop(color(fill)), 'o': prop(100), 'r': 1}, tr()]}


def ink_path(d, fill=INK):
    pen = LottiePen()
    parse_path(d, pen)
    return group(pen.paths, fill)


def solve_leg(i, size, jx, jy, fx, fy, bend):
    """Two-bone foreleg/hindleg: pin at the joint, bend at the wrist, rigid hoof."""
    w, _ = size
    ax, ay = w * .5, 43
    hx, hy = HOOF[i]
    wx, wy = (ax + hx) / 2, (ay + hy) / 2
    ex, ey = rotate((hx - wx, hy - wy), bend)
    vx, vy = ex + wx - ax, ey + wy - ay
    d = math.hypot(fx - jx, fy - jy)
    sy = math.sqrt(max(1e-6, d * d - (vx * LEG_W) ** 2)) / vy if vy > 1 else LEG_W
    sy = min(max(sy, .32), .82)
    ang = math.degrees(math.atan2(fy - jy, fx - jx) - math.atan2(vy * sy, vx * LEG_W))
    hx, hy = rotate((vx * LEG_W, vy * sy), ang)
    return ang, sy, (jx + hx, jy + hy)


def assert_planted(leg_frames):
    """A hoof on the floor stays put on stage, except in the skid (16-22)."""
    for i, rows in enumerate(leg_frames):
        for t in range(N - 1):
            (x0, y0), (x1, y1) = rows[t][5], rows[t + 1][5]
            assert y0 < GROUND + 3, f'leg {i} below the floor at {t}'
            if y0 > GROUND - 2 and y1 > GROUND - 2 and not 16 <= t < 22:
                slide = x1 + travel(t + 1) - x0 - travel(t)
                assert abs(slide) < 1.5, f'leg {i} slides {slide:.1f} px at {t}'


def bend_paths(groups, wrist, keyed):
    """Bend the fleece across the wrist, keep the hoof rigid; keyed = [(t, degrees)]."""
    wx, wy = wrist
    for g in groups:
        for item in g['it']:
            if item['ty'] != 'sh':
                continue
            base = item['ks']['k']
            if max(y for _, y in base['v']) < wy - 20:
                continue

            def drawing(degrees):
                def point(x, y):
                    u = min(1, max(0, (y - wy + 20) / 40))
                    dx, dy = rotate((x - wx, y - wy), degrees * u * u * (3 - 2 * u))
                    return wx + dx, wy + dy
                pts = [point(x, y) for x, y in base['v']]
                out = {'v': [[round(x), round(y)] for x, y in pts], 'c': base['c']}
                for key in ('i', 'o'):
                    out[key] = []
                    for (x, y), (dx, dy), (px, py) in zip(base['v'], base[key], pts):
                        cx, cy = point(x + dx, y + dy)
                        out[key].append([round(cx - px), round(cy - py)])
                return out
            if len(keyed) == 1:
                item['ks'] = prop(drawing(keyed[0][1]))
                continue
            k = []
            for j, (t, deg) in enumerate(keyed):
                key = {'t': t, 's': [drawing(deg)]}
                if j < len(keyed) - 1:
                    key.update(LINEAR)
                k.append(key)
            item['ks'] = {'a': 1, 'k': k}


def scarf_fit(sc):
    lx, ly, rx, ry, tx, ty, px, py = sc
    cx, cy = (lx + rx) / 2, (ly + ry) / 2
    a = math.degrees(math.atan2(ry - ly, rx - lx))
    dx, dy = rotate((tx - cx, ty - cy), -a)
    pdx, pdy = rotate((px - cx, py - cy), -a)
    width = math.hypot(rx - lx, ry - ly)
    # Pinned at cut y=25, not the corners at y=9: the sheet's neckline sags in the
    # middle, and this tucks it under the chin instead of opening a gap.
    return (cx, cy), a, width / 252 * 100, dy / 164 * 100, -math.degrees(math.atan2(dx, dy)), (pdx, pdy), width


def build():
    F = sample_landmarks()
    T = range(N)
    med = (lambda vals: float(np.median(list(vals))))
    head_k = med((F[t]['head'][2] / 284 + F[t]['head'][3] / 298) / 2 for t in T)
    fits = [scarf_fit(F[t]['scarf']) for t in T]
    STAGE_SCALE.update({
        'body': (med(F[t]['torso'][2] / 331 for t in T), med(F[t]['torso'][3] / 257 for t in T)),
        'tail': (med(F[t]['tail'][2] / 141 for t in T),) * 2,
        'bandana': (med(f[2] / 100 for f in fits), med(f[3] / 100 for f in fits)),
    })
    for i, name in enumerate(['ear-left', 'ear-right']):
        k = med(F[t][f'ear{i}'][3] for t in T) * head_k
        STAGE_SCALE[name] = (k * EAR_W, k)
    parts = trace_parts()
    faces = trace_faces()
    legs = {}
    for i, name in enumerate(LEG_NAMES):
        img, HOOF[i] = stubby(Image.open(tp.HERE / 'parts' / f'{name}.png'), HOOF[i])
        legs[name] = img
        parts[name] = (*img.size, None)  # traced below, once the leg scale is known

    root = layer('Alpi', None, a=(0, 0), p=track([(travel(t), 0) for t in T], .2))

    # Shadow narrows and fades while Alpi is in the air.
    def lift(t):
        return max(0, 520 - F[t]['torso'][1]) if 40 < t < 63 else 0
    shadow = [ellipse_group([(0, 0, 160, 11)], '#b8a49b')]
    shadow_layer = dict(p=track([(F[t]['torso'][0] + 10, 652) for t in T], .3),
                        s=track([(100 * (1 - lift(t) / 300), 100 * (1 - lift(t) / 400)) for t in T], .3),
                        o=track([(32 - lift(t) / 9,) for t in T], .3))

    # ---- head and face
    def head_tr(t):
        cx, cy, w, h, a = F[t]['head']
        a += F[t]['nod']
        nx, ny = rotate((0, 106 * h / 298), a)
        return (cx + nx, cy + ny), (w / 284 * 100, h / 298 * 100), a
    head_p = track([head_tr(t)[0] for t in T])
    head_s = track([head_tr(t)[1] for t in T], .3)
    head_r = track([(head_tr(t)[2],) for t in T], .2)

    face_layers = []
    for k, (start, end) in enumerate(FACE_WINDOWS):
        hd = POSES[FACE_POSE[k]]['head']
        cs = (284 / hd[2] * 100, 298 / hd[3] * 100)
        face = faces[k]
        for name in ['mouth', 'brow-l', 'brow-r', 'eye-l', 'eye-r']:
            if name not in face:
                continue
            feat = face[name]
            cx, cy = feat['centre']
            anchor, pos = (0, 0), head_space(hd, cx, cy)
            kw = {}
            if name.startswith('eye') and k == 3:
                top = feat['top']
                anchor, pos = (0, top - cy), head_space(hd, cx, top)
                kw['s'] = track([(cs[0], cs[1] * interp(BLINK, t)[0] / 100) for t in T], .3)
            if name.startswith('brow') and k == 3:
                kw['p'] = track([(pos[0], pos[1] + interp(BROW, t)[0] * (1.4 if name == 'brow-r' else .5))
                                 for t in T], .2)
            face_layers.append((f'{k + 1} {name}', [{'ty': 'gr', 'it': [*feat['shapes'], tr()]}],
                                dict(a=anchor, p=kw.get('p', pos), s=kw.get('s', cs), r=-hd[4], ip=start, op=end)))
        # Pad and cheeks live in panel units, registered like the features.
        px, py, prx, pry = PADS[k]
        pad = ellipse_group([(0, 0, prx, pry)], '#fce6d2')
        cheeks = ellipse_group([(x - px, y - py, rx, ry) for x, y, rx, ry in CHEEKS[k]], '#feb5a3')
        face_layers.append((f'{k + 1} cheeks and muzzle', [cheeks, pad],
                            dict(p=head_space(hd, px, py), s=cs, r=-hd[4], ip=start, op=end)))

    # ---- legs (solved per frame), torso and joint underpainting
    leg_frames = []
    for i, name in enumerate(LEG_NAMES):
        size = parts[name][:2]
        rows = []  # joint x, y, angle, length scale, wrist bend, hoof centre
        for t in T:
            jx, jy, fx, fy, bend = F[t][f'leg{i}']
            if i == 0:  # the flex pumps fold the raised forehoof further
                pump = F[t]['pump']
                fy -= 16 * pump
            ang, sy, hoof = solve_leg(i, size, jx, jy, fx, fy, bend)
            rows.append((jx, jy, ang, sy, bend, hoof))
        # Keep the shortest arc through ±180.
        for t in range(1, N):
            a = rows[t][2]
            while a - rows[t - 1][2] > 180:
                a -= 360
            while a - rows[t - 1][2] < -180:
                a += 360
            rows[t] = (*rows[t][:2], a, *rows[t][3:])
        leg_frames.append(rows)
        STAGE_SCALE[name] = (LEG_W, med(r[3] for r in rows))
        parts[name] = (*legs[name].size, tp.svg_groups(traced_svg(legs[name], name)))
    assert_planted(leg_frames)

    def leg_ks(i):
        w, _ = parts[LEG_NAMES[i]][:2]
        rows = leg_frames[i]
        return dict(a=(w * .5, 43), p=track([r[:2] for r in rows], .4),
                    s=track([(LEG_W * 100, r[3] * 100) for r in rows], .6),
                    r=track([(r[2],) for r in rows], .4))

    def leg_bends(i):
        bends = [(r[4],) for r in leg_frames[i]]
        # Path keys are the expensive ones: every second frame in the gallop.
        if all(b == bends[0] for b in bends):
            return [(0, bends[0][0])]
        run = range(0, 17, 2) if i == 0 else [0, 16]  # the far foreleg is behind the torso
        frames = sorted({*run, *(t for t in thin(bends, 10, max_step=40) if t > 16)})
        return [(t, bends[t][0]) for t in frames]

    def wrist(i):
        w, _ = parts[LEG_NAMES[i]][:2]
        ax, ay = w * .5, 43
        return ((ax + HOOF[i][0]) / 2, (ay + HOOF[i][1]) / 2)

    leg_art, leg_ink = {}, {}
    for i, name in enumerate(LEG_NAMES):
        art = deepcopy(parts[name][2])
        keyed = leg_bends(i)
        bend_paths(art, wrist(i), keyed)
        leg_art[i] = [{'ty': 'gr', 'it': [*art, tr()]}]
        if i == 3:
            continue
        ink = underpaint(legs[name])
        bend_paths([ink], wrist(i), keyed)
        if i == 1:
            # The far foreleg passes behind the torso in the turn, so it is painted
            # there all the time and carries its own outline.
            leg_art[i].append({'ty': 'gr', 'it': [ink, tr()]})
        else:
            ks = leg_ks(i)
            leg_ink[i] = {'ty': 'gr', 'it': [ink, tr(a=ks['a'], p=ks['p'], s=ks['s'], r=ks['r'])]}

    body_src, _ = body_between_hips()

    def torso_vals(t):
        x, y, w, h, a = F[t]['torso']
        h *= 1 + .015 * F[t]['breath']
        return (x, y), (-w / 331 * 100, h / 257 * 100), a
    torso_group = {'ty': 'gr', 'it': [*body_src, tr(a=(165.5, 128.5), p=track([torso_vals(t)[0] for t in T]),
                                                   s=track([torso_vals(t)[1] for t in T], .3),
                                                   r=track([(torso_vals(t)[2],) for t in T], .2))]}

    # ---- tail: wags about its base on the rump
    def tail_vals(t):
        x, y, d, a = F[t]['tail']
        k = d / 141
        bx, by = rotate((38 * k, 40 * k), a)  # base offset from the centre
        return (x + bx, y + by), (k * 100, k * 100), a + F[t]['tail wag']
    tail_shapes = [{'ty': 'gr', 'it': [*parts['tail'][2], tr()]}]

    # ---- scarf: cloth triangle on three pins, print kept in the plane of the cloth
    cloth, letters = [], []
    for g in parts['bandana'][2]:
        fill = next(s['c']['k'] for s in g['it'] if s['ty'] == 'fl')
        (letters if min(fill) > .94 else cloth).append(g)
    scarf_layer = dict(p=track([f[0] for f in fits]), r=track([(f[1] + F[t]['scarf wag'],) for t, f in zip(T, fits)], .2))
    cloth_tr = tr(a=(133, 25), s=track([(f[2], f[3]) for f in fits], .3), sk=track([(f[4],) for f in fits], .3))
    print_tr = tr(a=(133, 93), p=track([f[5] for f in fits]),
                  s=track([(f[6] / 252 * 82, f[6] / 252 * 74) for f in fits], .3))

    # ---- ears
    ear_layers = []
    for i, name in enumerate(['ear-left', 'ear-right']):
        vals = [F[t][f'ear{i}'] for t in T]
        ear_layers.append((name, parts[name][2], dict(
            a=EAR_JOINT[i], p=track([(v[0], v[1]) for v in vals]),
            s=track([(v[3] * EAR_W * 100, v[3] * 100) for v in vals], .3),
            r=track([(v[2] + F[t][f'ear{i} wag'],) for t, v in zip(T, vals)], .3))))

    # ---- accents
    accents = []
    for n, d in enumerate(['M28 406 Q52 395 78 393', 'M54 379 Q78 372 100 371', 'M28 433 Q54 427 71 426']):
        accents.append((f'Speed line {n + 1}', [stroke(d)], dict(o=track([(min(100, max(0, (21 - t) * 25)),) for t in T], 1),
                                                                    ip=0, op=22)))
    for n, d in enumerate(['M31 618 Q57 613 90 612', 'M52 594 L98 591', 'M65 639 L109 637']):
        accents.append((f'Skid line {n + 1}', [stroke(d)],
                        dict(o=track([(0 if t < 20 else min(100, (t - 19) * 40, max(0, (34 - t) * 20)),) for t in T], 1),
                             ip=20, op=35)))

    def marks(name, centre, points, start, end, glow):
        """Short ink strokes radiating from centre, popping in with the beat."""
        for n, (x, y) in enumerate(points):
            pop = [(start, 30), (start + 2, 115 - 8 * n), (start + 4, 100), (end, 100)]
            accents.append((f'{name} {n + 1}', [ink_path(MARK)], dict(
                p=(x, y), r=math.degrees(math.atan2(x - centre[0], centre[1] - y)),
                s=curve([(t + n, v * 2, v * 2) for t, v in pop]), o=curve(glow), ip=start, op=end)))
    marks('Surprise mark', (275, 320), [(440, 200), (462, 238), (420, 170)], 23, 34,
          [(23, 0), (25, 100), (31, 100), (34, 0)])
    marks('Flex mark', (446, 428), [(484, 402), (494, 436), (468, 382)], 80, 96,
          [(80, 0), (81, 100), (84, 35), (87, 100), (92, 100), (96, 0)])

    def dust(name, x, start, peak, end, sign, size):
        shapes = [ink_path(DUST_SHADE, '#edc29f'), ink_path(DUST, '#fff4e7')]
        shapes[-1]['it'].insert(-2, {'ty': 'st', 'c': prop(color('#51301b')), 'o': prop(100), 'w': prop(5.5),
                                     'lc': 2, 'lj': 2})
        accents.append((name, shapes, dict(
            p=curve([(start, x, 652), (peak, x + sign * 18 * size, 650), (end, x + sign * 48 * size, 640)]),
            s=curve([(start, 10 * sign * size, 16 * size), (peak, 101 * sign * size, 84 * size),
                     (end, 124 * sign * size, 99 * size)]),
            o=curve([(start, 0), (start + 2, 100), (peak, 100), (end, 0)]), ip=start, op=end)))
    dust('Skid dust', 236, 19, 25, 33, -1, .55)
    dust('Landing dust left', 128, 63, 67, 75, -1, .45)
    dust('Landing dust right', 430, 63, 67, 75, 1, .4)

    # ---- assemble, top of the stack first. The head is created before its
    # children so they can reference it; layers are renumbered at the end.
    order = []
    head = layer('Head', [{'ty': 'gr', 'it': [*parts['head'][2], tr()]}], a=(142, 255),
                 p=head_p, s=head_s, r=head_r, parent=root)
    for name, shapes, kw in face_layers:
        order.append(layer(name, shapes, parent=head, **kw))
    order.append(head)
    for name, shapes, kw in ear_layers:
        order.append(layer(name, shapes, parent=head, **kw))
    # Shaded neck behind the neckline: fills the sliver between chin and cloth.
    neck = ellipse_group([(0, -4, .28 * fits[0][6], 12)], tp.FLEECE[1])
    order.append(layer('Scarf', [{'ty': 'gr', 'it': [*letters, print_tr]}, {'ty': 'gr', 'it': [*cloth, cloth_tr]}, neck],
                       parent=root, **scarf_layer))
    for i in (0, 2):
        order.append(layer(LEG_NAMES[i], leg_art[i], parent=root, **leg_ks(i)))
    order.append(layer('Torso', [torso_group, leg_ink[0], leg_ink[2]], parent=root))
    for i in (1, 3):
        order.append(layer(LEG_NAMES[i], leg_art[i], parent=root, **leg_ks(i)))
    tv = [tail_vals(t) for t in T]
    order.append(layer('Tail', tail_shapes, a=(70 + 38, 72 + 40), p=track([v[0] for v in tv]),
                       s=track([v[1] for v in tv], .3), r=track([(v[2],) for v in tv], .3), parent=root))
    for name, shapes, kw in accents:
        order.append(layer(name, shapes, parent=root, **kw))
    order.append(layer('Shadow', shadow, parent=root, **shadow_layer))
    order.append(root)
    # Lottie paints the first layer on top; renumber after reordering.
    remap = {lay['ind']: n + 1 for n, lay in enumerate(order)}
    for lay in order:
        lay['ind'] = remap[lay['ind']]
        if 'parent' in lay:
            lay['parent'] = remap[lay['parent']]
    return order


MARK = 'M-2 0 Q-3 -5 -2 -15 Q0 -19 2 -15 L2 0 Q0 3 -2 0Z'
# Daily Welcome's hand-drawn dust puff: one scalloped silhouette and a shade.
DUST = ('M2 -3 C13 -7 22 -10 32 -16 C23 -35 44 -47 59 -38 C56 -71 103 -78 111 -48 '
        'C134 -52 146 -26 128 -16 C138 1 109 9 93 -2 C80 8 66 6 56 0 C36 3 20 3 2 2Z')
DUST_SHADE = 'M28 -9 Q51 -20 63 -15 Q50 -16 37 -8Z'


def curve(keys, tol=.5):
    """(frame, *values) keys -> sampled, thinned track."""
    return track([interp(keys, t) for t in range(N)], tol)


def stroke(d, width=4.2):
    g = ink_path(d)
    g['it'][-2] = {'ty': 'st', 'c': prop(color(INK)), 'o': prop(100), 'w': prop(width), 'lc': 2, 'lj': 2}
    return g


if __name__ == '__main__':
    layers = build()
    clip = {'v': '5.7.4', 'fr': FPS, 'ip': 0, 'op': N, 'w': W, 'h': H, 'nm': 'Alpi · lesson complete',
            'ddd': 0, 'assets': [], 'layers': layers,
            'markers': [{'tm': t, 'cm': name, 'dr': 0} for t, name in
                        [(12, 'storyboard 1 · run'), (30, 'storyboard 2 · crouch'), (51, 'storyboard 3 · hop'),
                         (63, 'landing contact'), (78, 'storyboard 4 · final')]]}
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / 'alpi-lesson-complete.json'
    out.write_text(json.dumps(clip, ensure_ascii=False, separators=(',', ':')) + '\n')
    size = out.stat().st_size
    print(f'{out.name}: {len(layers)} layers, {N / FPS:.1f}s, {size:,} bytes')
    assert size < 500_000, 'over the 500 KB budget'
