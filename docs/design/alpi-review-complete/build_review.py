"""Build the review-complete Lottie from the adjacent storyboard.

Requires Pillow, fonttools, and vtracer==1.0.0 (as for Daily Welcome).
"""
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter
import vtracer
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(OUT.parent / 'alpi-daily-welcome'))
from trace_parts import LottiePen, parse_path, svg_groups

BOARD = OUT / 'storyboard.png'
W, H, FRAMES = 376, 400, 144
INK = '#28170e'
WOOL = '#fff4e5'
SHADE = '#ffdfbf'
CURL = '#f4b989'
MUZZLE = '#ffdfc0'
BLUSH = '#ffae97'
HOOF = '#965a36'
HOOF_LIGHT = '#ad6c45'
WHITE = '#fffdf6'
LAYERS = []


def prop(value):
    return {'a': 0, 'k': value}


def value_track(keys, default=(.32, 0, .68, 1)):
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


def transform(x=0, y=0, factor=100):
    return {'ty': 'tr', 'p': prop([x, y]), 'a': prop([0, 0]), 's': prop([factor, factor]),
            'r': prop(0), 'o': prop(100), 'sk': prop(0), 'sa': prop(0)}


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
        {'ty':'el', 'p': prop([cx, cy]), 's': prop([2 * rx, 2 * ry]), 'd': 1},
        {'ty':'fl', 'c': prop(rgb(fill)), 'o': prop(100), 'r': 1}, transform()]}


def stacked(*items):
    return list(reversed(items))


def inked(base, *details):
    path, stroke, fill, _ = base['it']
    return stacked(
        {'ty':'gr','it':[path,fill,transform()]}, *details,
        {'ty':'gr','it':[{'ty':'sh','ks':dict(path['ks'])},stroke,transform()]})


def wrapped(shapes, x, y, factor):
    return {'ty':'gr', 'it': [*shapes, transform(x, y, factor)]}


def traced_cut(panel, box, matte, colors, clean=None):
    """Trace flat storyboard colours, preserving enclosed cream and white details."""
    x, y, right, bottom = box
    resolution = 2
    art = panel.crop(tuple(v * resolution for v in box))
    if clean:
        draw = ImageDraw.Draw(art)
        for boundary, fill in clean:
            draw.polygon([((u - x) * resolution, (v - y) * resolution) for u, v in boundary],
                         tuple(bytes.fromhex(fill[1:])))
    permitted = Image.new('L', art.size)
    ImageDraw.Draw(permitted).polygon([((u-x)*resolution, (v-y)*resolution) for u,v in matte], fill=255)
    exterior = Image.new('L', (art.width + 2, art.height + 2), 255)
    allowed = []
    for (r, g, b), limit in zip(art.get_flattened_data(), permitted.get_flattened_data()):
        allowed.append(255 if not limit or (min(r,g,b) > 224 and max(r,g,b)-min(r,g,b) < 16) else 0)
    inside = Image.new('L', art.size)
    inside.putdata(allowed)
    exterior.paste(inside, (1, 1))
    ImageDraw.floodfill(exterior, (0, 0), 120)
    alpha = exterior.crop((1, 1, art.width + 1, art.height + 1)).point(lambda v: 0 if v == 120 else 255)
    palette = Image.new('P', (1, 1))
    palette.putpalette([n for c in colors + [colors[0]] * (256 - len(colors)) for n in bytes.fromhex(c[1:])])
    flat = art.filter(ImageFilter.MedianFilter(3)).quantize(
        palette=palette, dither=Image.Dither.NONE).convert('RGBA')
    border = ImageChops.subtract(alpha,alpha.filter(ImageFilter.MinFilter(11)))
    flat.paste(INK, mask=border)
    flat.putalpha(alpha)
    config = vtracer.Config(mode='spline', hierarchical='stacked', filter_speckle=14,
                            color_precision=8, layer_difference=4, corner_threshold=60,
                            length_threshold=5, splice_threshold=45, path_precision=1)
    return wrapped(svg_groups(vtracer.convert_pixels(flat.tobytes(), *flat.size, config)), x, y, 50)


photo = Image.open(BOARD).convert('RGB').resize((2400, 800), Image.Resampling.LANCZOS)
panel = photo.crop((1680, 0, 2400, 800))
chin_edge = [(150,194),(153,197),(156,202),(159,207),(162,209),(168,212),
             (174,212),(177,214),(180,217),(186,219),(192,220),(198,223),
             (204,224),(213,225),(225,225),(234,224),(240,223),(246,222),
             (252,221),(255,220),(258,218),(261,216),(270,217),(276,215),
             (279,213),(282,207),(285,205),(291,203),(294,201),(297,195),
             (298,187),(306,182),(309,174)]
head_matte = [(130,25),(324,25),(324,171),*reversed(chin_edge),(130,189)]
head_palette = [INK, '#fff4e5', '#ffdfbf', '#f4b989', '#ffeacf', '#ffa089', BLUSH, '#f38b73', '#ffbd9f']
face_cleanup = [
    ([(166,117),(178,110),(192,109),(201,114),(200,127),(165,128)], WOOL),
    ([(246,115),(272,117),(282,134),(266,135),(244,129)], WOOL),
    ([(165,130),(197,130),(207,145),(201,162),(191,167),(170,166),(163,160)], WOOL),
    ([(241,143),(267,142),(282,148),(283,164),(246,166),(240,161)], WOOL),
    ([(203,152),(227,149),(239,154),(245,166),(244,186),(237,197),(208,203),
      (196,194),(194,176),(196,160)], WOOL),
]
head_art = traced_cut(panel, (130, 24, 326, 226), head_matte, head_palette, face_cleanup)
glyph_photo = panel.crop((370,467,490,535))
glyph_mask = Image.new('L',glyph_photo.size)
glyph_mask.putdata([255 if min(r,g,b)>184 and max(r,g,b)-min(r,g,b)<53 else 0
                    for r,g,b in glyph_photo.get_flattened_data()])
glyph_ink = Image.new('RGBA',glyph_photo.size,'#fff8ee')
glyph_ink.putalpha(glyph_mask)
glyph_svg = vtracer.convert_pixels(glyph_ink.tobytes(),*glyph_ink.size,
    vtracer.Config(mode='spline', filter_speckle=4, path_precision=1, length_threshold=3))
glyphs = wrapped(svg_groups(glyph_svg),185,233.5,50)
scarf_art = inked(
    art('M162 203 Q189 208 221 208 Q257 209 279 203 Q284 207 281 216'
        ' Q289 219 285 229 C271 252 242 274 213 285 Q181 272 160 236'
        ' Q153 225 160 217 Q157 210 162 203 Z','#874794',3.7),
    art('M161 208 Q188 217 220 216 Q257 216 281 207'
        ' Q284 217 271 225 Q243 242 253 233 L274 217'
        ' Q232 232 187 226 Q170 222 161 208 Z','#683675'),
    art('M158 223 Q160 231 172 239 Q185 247 191 249 Q172 243 164 236 Z','#6c397a'),
    art('M170 244 Q194 269 215 276 Q242 265 270 241 Q249 264 213 283'
        ' Q186 272 170 244 Z','#753e83'),
    glyphs,
)

# The boots stay on the same floor line as the torso compresses for the set-down.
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

# Pose the shoulders and the neck from the same chest track. The fleece bends
# around the planted feet, keeping the feet still throughout the weight shift.
chest_keys = [(0,164,206),(7,160,211),(15,166,206),(23,163,207),
              (30,167,202),(40,154,210),(51,121,224),(56,116,228),
              (61,118,227),(70,146,219),(79,188,208),(88,210,210),
              (96,218,212),(105,226,208),(119,231,204),(129,230,208),(144,230,208)]
stack_keys = [(0,163,226),(7,159,231),(15,164,223),(23,161,223),
              (30,165,216),(40,143,224),(50,97,243),(55,88,250),(144,88,250)]
# Alpi puts weight on one hind hoof while the other steps sideways. The
# books are on the floor before either supporting hoof moves.
left_foot = [(0,-60,0),(72,-60,0),(80,-52,-5),(87,-30,-9),
             (94,-9,-5),(100,0,0),(144,0,0)]
right_foot = [(0,-60,0),(60,-60,0),(68,-49,-6),(75,-29,-9),
              (81,-11,-5),(87,0,0),(144,0,0)]


def interpolate(rows, t):
    """Shape-preserving cubic Hermite interpolation with a shared knot velocity."""
    if t <= rows[0][0]:
        return rows[0][1:]
    if t >= rows[-1][0]:
        return rows[-1][1:]
    j = next(i for i in range(len(rows)-1) if t <= rows[i+1][0])
    def slope(i, col):
        if i == 0 or i == len(rows)-1:
            return 0
        a, b, c = rows[i-1:i+2]
        v = (b[col]-a[col]) / (b[0]-a[0])
        w = (c[col]-b[col]) / (c[0]-b[0])
        return 2*v*w/(v+w) if v*w > 0 else 0

    a, b = rows[j:j+2]
    dt = b[0]-a[0]
    u = (t-a[0])/dt
    return tuple((1+2*u)*(1-u)**2*a[k] + u*(1-u)**2*dt*slope(j,k)
                 + u*u*(3-2*u)*b[k] - u*u*(1-u)*dt*slope(j+1,k)
                 for k in range(1,len(a)))


def samples(fn, times):
    # A straight temporal handle preserves velocity through intermediate poses.
    return value_track([(t, fn(t)) for t in times], default=(.333,.333,.667,.667))


def times_for(rows):
    return sorted({t for t in range(rows[0][0], rows[-1][0]+1, 2)} | {row[0] for row in rows})


def moving(rows):
    return samples(lambda t: [*[round(v,3) for v in interpolate(rows,t)],0], times_for(rows))


def on_body(x, y, t):
    cx, cy = interpolate(chest_keys, t)
    weight = (351-y)/(351-208)
    lx,ly = interpolate(left_foot,t)
    rx,ry = interpolate(right_foot,t)
    side = max(0,min(1,(x-202)/43))
    foot_x = lx+(rx-lx)*side
    foot_y = ly+(ry-ly)*side
    return (x+(cx-225)*weight+foot_x*(1-weight),
            y+(cy-208)*weight+foot_y*(1-weight))


def bend(path, t):
    def vector(x, y):
        x1, y1 = on_body(x,y,t)
        return [round(x1,2), round(y1,2)]
    vertices = [vector(*v) for v in path['v']]
    def handles(kind):
        result = []
        for (x,y),(dx,dy),(px,py) in zip(path['v'], path[kind], vertices):
            ex,ey = vector(x+dx,y+dy)
            result.append([round(ex-px,2), round(ey-py,2)])
        return result
    return {'c':path['c'], 'v':vertices, 'i':handles('i'), 'o':handles('o')}


def animated_shape(fn, times):
    # Keep only knots needed to reproduce the sampled contour within a fifth
    # of a pixel. Check the absolute Bézier controls as well as the vertices.
    poses = [fn(t) for t in times]
    def controls(pose):
        return [coord for v,i,o in zip(pose['v'],pose['i'],pose['o'])
                for axis in (0,1) for coord in (v[axis],v[axis]+i[axis],v[axis]+o[axis])]
    coords = [controls(pose) for pose in poses]

    def simplify(first,last):
        worst, split = .18, None
        for j in range(first+1,last):
            u = (times[j]-times[first])/(times[last]-times[first])
            error = max(abs(c-(a+(b-a)*u)) for a,b,c in zip(coords[first],coords[last],coords[j]))
            if error > worst:
                worst, split = error,j
        if split is None:
            return [first]
        return simplify(first,split)+simplify(split,last)

    retained = simplify(0,len(times)-1)+[len(times)-1]
    return value_track([(times[i],[poses[i]]) for i in retained],default=(.333,.333,.667,.667))


layer('Ground • Alpi', [oval(221,367,76,9,'#d6b098')], p=moving([(t,(interpolate(left_foot,t)[0]+interpolate(right_foot,t)[0])/2,0)
                for t in times_for(left_foot)]), opacity=38)
layer('Ground • stack', [oval(0,0,45,6,'#d6b098')],
      p=moving([(t,x,369) for t,x,y in stack_keys]),
      opacity=value_track([(0,14),(30,13),(49,25),(55,38)]))
layer('Tail • follow-through', tail_art, a=(283,301,0),
      p=samples(lambda t:[*on_body(283,301,t),0], times_for(chest_keys)),
      r=value_track([(0,0),(10,-7),(22,4),(30,0),(54,-7),(66,5),
                     (79,-9),(91,4),(104,0),(119,5),(129,-2),(140,0)]))
layer('Supporting hind hoof • left', left_boot, p=moving(left_foot))
layer('Supporting hind hoof • right', right_boot, p=moving(right_foot))
# This transform is affine. Lottie can interpolate the Bézier handles exactly
# between poses, so only the chest timing needs to be sampled.
for group in body:
    for item in group['it']:
        if item['ty'] == 'sh':
            path = item['ks']['k']
            item['ks'] = animated_shape(lambda t: bend(path,t), times_for(chest_keys))
layer('Fleece • torso', body)


# The two grips travel with opposite edges of the stack up to the contact
# hold. After release the far hoof clears the top along the outside edge.
left_offsets = [(0,-42,49),(30,-42,49),(55,-42,44),(61,-42,44)]
right_offsets = [(0,41,51),(30,41,51),(55,41,56),(61,41,56)]


def grip_keys(offsets, free):
    rows = []
    for t in sorted({t for t,*_ in stack_keys if t<=61} | {t for t,*_ in offsets}):
        x,y = interpolate(stack_keys,t)
        dx,dy = interpolate(offsets,t)
        rows.append((t,x+dx,y+dy))
    return rows+free


left_keys = grip_keys(left_offsets, [
    (65,41,270),(70,53,231),(76,78,206),(82,100,184),(88,118,165),
    (93,137,155),(96,142,153),(101,136,165),(106,134,187),
    (111,140,213),(116,157,237),(123,169,263),(130,173,276),(144,173,276)])
right_keys = grip_keys(right_offsets, [
    (65,141,305),(71,171,302),(77,205,292),(85,243,280),
    (93,266,278),(102,275,277),(108,288,276),(114,304,260),
    (121,312,232),(125,313,228),(133,312,231),(144,312,231)])

# Shrug the near shoulder into the wipe and dip the forehead to the hoof.
# These offsets are relative to the chest so they travel with the side step.
left_shoulder = [(0,-53,31),(55,-53,31),(65,-57,26),(77,-60,16),
                 (87,-65,14),(96,-65,14),(105,-63,13),(116,-61,23),
                 (128,-58,36),(144,-58,36)]
right_shoulder = [(0,52,30),(61,52,30),(78,55,30),(102,51,29),
                  (118,52,25),(129,51,26),(144,51,26)]
left_elbow = [(0,91,259),(32,94,258),(55,42,269),(65,41,261),
              (74,58,238),(82,76,216),(94,107,198),(101,112,196),
              (112,126,225),(125,138,254),(144,140,254)]
right_elbow = [(0,240,262),(32,240,253),(55,191,288),(65,194,289),
               (77,232,289),(92,278,262),(106,296,258),(113,304,265),
               (123,299,259),(144,297,258)]


# Draw each tuft at its model-sheet size. The forearm and upper arm only
# translate and rotate. Overlap at the elbow supplies the foreshortening.
# Both pieces use the distal joint as origin. Local -Y points up the limb.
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


def arm_transforms(shoulders, elbows, wrists):
    upper_rows, cuff_rows = [], []
    for t in range(FRAMES+1):
        cx,cy = interpolate(chest_keys,t)
        sx,sy = interpolate(shoulders,t)
        sx,sy = cx+sx,cy+sy
        wx,wy = interpolate(wrists,t)
        gx,gy = interpolate(elbows,t)
        dx,dy = wx-sx,wy-sy
        length = math.hypot(dx,dy)
        ux,uy = dx/length,dy/length
        # Pick a point in reach of both joints, on the side of the pose guide.
        along = max(length-32,min(42,length*.55))
        transverse = (gy-sy)*ux-(gx-sx)*uy
        bend_limit = math.sqrt(max(0,min(42**2-along**2,32**2-(length-along)**2)))
        bend = max(-bend_limit,min(bend_limit,transverse))
        ex,ey = sx+ux*along-uy*bend,sy+uy*along+ux*bend
        for rows,x,y,px,py in [(upper_rows,ex,ey,sx,sy),(cuff_rows,wx,wy,ex,ey)]:
            angle = math.degrees(math.atan2(px-x,y-py))
            if rows:
                angle = rows[-1][3]+(angle-rows[-1][3]+180)%360-180
            if rows is cuff_rows:
                radians = math.radians(angle)
                x += 2*math.sin(radians)
                y -= 2*math.cos(radians)
            rows.append((t,round(x,3),round(y,3),round(angle,3)))
    return upper_rows,cuff_rows


def foreleg_art(shoulders,elbows,wrists):
    upper,cuff = arm_transforms(shoulders,elbows,wrists)
    def pose(items,rows):
        tr = transform()
        tr['p'] = samples(lambda t:[rows[t][1],rows[t][2],0],range(len(rows)))
        tr['r'] = samples(lambda t:rows[t][3],range(len(rows)))
        return {'ty':'gr','it':[*items,tr]}
    # Both outlines sit underneath both fills. This lets the fleece bunch at
    # the elbow without drawing a dark ring where the two volumes overlap.
    return stacked(pose([art(upper_wool, sw=8.4)],upper),
                   pose([art(cuff_wool, sw=8.4)],cuff),
                   pose([art(upper_wool,WOOL)],upper),
                   pose(stacked(art(cuff_wool,WOOL),art(cuff_shade,SHADE),
                                art(cuff_fold,sw=2.35,stroke='#83533b')),cuff))


left_arm = foreleg_art(left_shoulder,left_elbow,left_keys)
right_arm = foreleg_art(right_shoulder,right_elbow,right_keys)
layer('Left foreleg • fleece', left_arm)
layer('Right foreleg • fleece', right_arm)

head_turn = [(0,-3),(8,2),(17,-2),(25,0),(32,1),(47,-6),(55,-10),
             (63,-8),(79,-5),(87,-6),(94,-6),(105,-2),(120,-3),(133,0)]
head_position = moving(chest_keys)
layer('Bandana • 学ぶ', scarf_art, a=(225,208,0), p=head_position,
      r=value_track([(t,round(turn*.55,2)) for t,turn in head_turn]))
head = layer('Head pivot', a=(225,208,0), p=moving([(t,*((x,y+interpolate([(0,0),(73,0),(87,7),(96,8),(109,0),(144,0)],t)[0])))
                       for t in times_for(chest_keys) for x,y in [interpolate(chest_keys,t)]]),
             r=value_track(head_turn))
layer('Head • fleece, ears and blush', [head_art], parent=head)
layer('Muzzle • peach fleece', [oval(220,175,23,24,MUZZLE)], parent=head)

nose = art('M214 160 C216 157 218 161 221 162 C224 161 227 158 229 161'
           ' C230 165 225 168 221 169 C218 169 212 164 214 160 Z', INK)
worried_mouth = art('M221 167 L221 173 M207 176 C209 171 217 169 222 174'
                    ' Q227 169 234 175 C239 179 237 185 230 182 Q221 177 212 182 Q206 185 207 176 Z',
                    '#fff4e8', 2.4)
effort_mouth = [
    art('M221 167 L221 173 Q215 179 209 175 M221 173 Q226 178 232 176', sw=2.6),
    art('M222 177 Q228 175 230 171 C236 161 245 173 237 179 Q230 184 222 177 Z', '#f99585', 2.3),
    art('M233 177 Q236 174 236 172', sw=1.3),
]
relief_mouth = [
    art('M221 167 L221 173 Q216 178 211 173 M221 173 Q226 179 231 174', sw=2.5),
    art('M214 177 Q221 179 229 177 Q228 189 221 190 Q215 189 214 177 Z', '#ef8a77', 2.4),
]
smile = art('M221 167 L220 174 C218 181 207 181 206 173 M220 174 C224 183 234 183 236 174', sw=2.8)
layer('Muzzle • nose', [nose], parent=head)
def morph(poses):
    keys = []
    for frame, path in poses:
        keys.append({'t':frame, 's':[paths(path)[0]],
                     'o':{'x':[.32],'y':[0]}, 'i':{'x':[.68],'y':[1]}})
    return {'a':1, 'k':keys}


def eye_contour(cx, cy, pose):
    # Four cubics with corresponding corners throughout the entire performance.
    curves = {
        'open':  [(-14,0),(-14,-9),(-9,-16),(0,-16),(9,-16),(14,-9),(14,0),
                  (14,9),(8,16),(0,16),(-8,16),(-14,9),(-14,0)],
        'focus': [(-15,-6),(-12,-6),(-5,-5),(0,-5),(5,-5),(12,-6),(15,-7),
                  (14,3),(8,13),(0,13),(-8,13),(-13,7),(-15,-6)],
        'shut':  [(-15,1),(-11,2),(-5,7),(0,7),(5,7),(11,3),(15,0),
                  (11,7),(5,11),(0,11),(-6,11),(-12,7),(-15,1)],
        'wink':  [(-15,7),(-11,1),(-6,-5),(0,-5),(6,-5),(12,-2),(15,5),
                  (10,3),(5,0),(0,0),(-6,0),(-10,4),(-15,7)],
    }
    pts = [f'{cx+x} {cy+y}' for x,y in curves[pose]]
    return 'M'+pts[0]+' C'+' '.join(pts[1:])+' Z'


for side,cx,cy in [('left',187,148),('right',261,149)]:
    sequence = [(0,'open'),(15,'open'),(29,'focus'),(59,'focus'),(70,'shut'),
                (93,'shut'),(105,'open')]
    if side == 'right':
        sequence += [(110,'open'),(121,'wink')]
    outline = morph([(t,eye_contour(cx,cy,state)) for t,state in sequence])
    glint = oval(0,0,4.5,4.5,WHITE)
    layer(f'Eye • {side}',[shape([outline],INK)],parent=head)
    layer(f'Catchlight • {side}',[glint],parent=head,
          p=position([(0,cx-2,cy-6),(13,cx-4,cy-3),(29,cx-3,cy+1),
                      (59,cx-3,cy+1),(68,cx-3,cy+7),(93,cx-3,cy+7),(105,cx-3,cy-6)]),
          s=scale([(0,100,100),(29,80,75),(59,80,75),(66,35,0),(94,35,0),
                   (105,100,100)]+([(110,100,100),(120,30,0)] if side=='right' else [])))
    sign = -1 if side=='left' else 1
    def lashes(edge):
        x,y = cx+sign*13,cy+edge
        return f'M{x} {y} q{sign*3} -1 {sign*5} -4'
    lash_paths = [morph([(t,lashes({'open':-5,'focus':-6,'shut':2,'wink':3}[state]+offset))
                  for t,state in sequence]) for offset in (0,3)]
    layer(f'Lashes • {side}',[shape(lash_paths,None,INK,2.6)],parent=head)
    brow_shapes = (['M176 120 Q187 118 194 110','M176 117 Q185 122 195 123','M176 122 Q186 114 196 118']
                   if side=='left' else
                   ['M251 110 Q259 119 272 120','M251 124 Q263 122 273 117','M252 119 Q263 115 274 124'])
    layer(f'Brow • {side}', [shape([morph([(0,brow_shapes[0]),(16,brow_shapes[0]),
             (30,brow_shapes[1]),(59,brow_shapes[1]),(75,brow_shapes[2])])],None,INK,3.2)],parent=head)

# A short dissolve at each shared, contracted mouth pose avoids a drawing pop.
for name, artwork, start, end, sizes in [
    ('Grimace',[worried_mouth],0,24,[(0,100,100),(17,100,100),(24,86,54)]),
    ('Effort',stacked(*effort_mouth),18,69,[(18,86,54),(26,100,100),(59,100,100),(69,86,54)]),
    ('Exhale',stacked(*relief_mouth),62,104,[(62,86,54),(74,103,106),(94,100,100),(104,86,54)]),
    ('Smile',[smile],98,144,[(98,86,54),(108,100,100)])]:
    visibility = ([(start,0),(start+6,100)] if start else [(0,100)])
    if end < FRAMES:
        visibility += [(end-6,100),(end,0)]
    layer(name,artwork,parent=head,ip=start,op=end,a=(221,168,0),p=(221,168,0),
          s=scale(sizes),opacity=value_track(visibility))

stack_root = layer('Stack • carried then planted', p=moving(stack_keys))
piece_art = inked(
    art('M-38 0 L-25 -8 H37 V4 L27 11.8 H-38 Z', '#fff5e5', 2.6),
    art('M-37 0 H27 L36 -7 H-25 Z', '#fffaf0'),
    art('M27 0 L36 -7 V4 L27 11 Z', '#edcfb1'),
    art('M-38 0 H27 L37 -8 M27 0 V11.8', sw=1.9),
    art('M-33 7.5 H23', sw=1.4, stroke='#e6cab4'),
)
wobble = [
    [(0,-12,-6,-11),(7,-14,-6,-17),(16,2,-1,7),(23,-3,-2,-4),(30,0,0,0)],
    [(0,-4,-3,7),(8,3,-3,10),(16,-3,0,-6),(23,1,0,3),(30,0,0,0)],
    [(0,0,0,-2),(9,-2,0,-4),(17,2,0,3),(24,0,0,-1),(30,0,0,0)],
]
for i in reversed(range(10)):
    y = i * 11.8
    if i < len(wobble):
        motion = wobble[i]
        pl = position([(t,x,y + dy) for t,x,dy,_ in motion])
        angle = value_track([(t,r) for t,_,_,r in motion])
    else:
        pl = (0,y,0)
        angle = 0
    layer(f'Stack • piece {i+1:02d}', piece_art, parent=stack_root, p=pl, r=angle)

# Corresponding knots let the outer lobe of the hoof uncurl into the final
# thumbs-up. The crease and the silhouette stay attached throughout the turn.
grasp = ('M-8 8 C-11 6 -12 2 -11 -2 C-11 -5 -10 -8 -7 -9 '
         'C-5 -11 -3 -11 -1 -10 C1 -12 4 -12 6 -10 '
         'C8 -10 10 -8 10 -6 C13 -3 13 2 11 5 '
         'C10 9 6 11 2 11 C-2 12 -5 11 -8 8 Z')
thumb = ('M-9 8 C-12 6 -13 3 -12 0 C-13 -3 -12 -7 -9 -9 '
         'C-7 -11 -5 -11 -4 -12 C-3 -17 -4 -24 1 -25 '
         'C6 -26 8 -22 6 -13 C14 -13 17 -7 16 0 '
         'C16 8 11 14 4 14 C0 15 -6 13 -9 8 Z')
split = 'M-3 -9 C-1 -9 0 -7 0 -4'
fold = 'M6 -12 C-1 -14 -6 -10 -3 -6'
crease = art('M-3 -6 Q-1 -4 5 -4 M-4 0 Q-2 3 4 3', sw=1.85)
grip = [art(grasp, HOOF, 3.9), art(split, sw=2.2)]
layer('Left hoof • grip and brow wipe', stacked(*grip), p=moving(left_keys),
      r=value_track([(0,-30),(30,-25),(55,-23),(65,-38),(80,-5),(91,29),
                     (101,5),(117,-48),(132,-66)]))
thumb_joint = layer('Right hoof • grip to thumbs-up', stacked(
    shape([morph([(0,grasp),(109,grasp),(122,thumb)])],HOOF,INK,3.9),
    shape([morph([(0,split),(109,split),(122,fold)])],None,INK,2.4)),
    p=moving(right_keys), r=value_track([(0,15),(30,18),(56,18),(72,3),
              (87,-32),(104,-36),(113,-17),(123,5),(132,0)]))

layer('Thumb • folded fingers', [crease], parent=thumb_joint, ip=110,
      opacity=value_track([(110,0),(117,35),(123,100)]))

drop_art = stacked(
    art('M0 -8 C-2 -4 -5 0 -4 4 Q-2 8 2 6 Q6 4 4 0 Z', '#d9f2fa', 1.75),
    art('M-1 -3 Q-3 0 -2 2', sw=1.25, stroke=WHITE),
)
for i, start in enumerate([3, 7]):
    x = 250 + i * 9
    y = 113 + i * 14
    layer(f'Sweat • {i+1}', drop_art, ip=start, op=start+11,
          p=position([(start,x,y),(start+5,x+7,y+3),(start+10,x+10,y+12)]),
          s=scale([(start,65,65),(start+4,100,100),(start+9,78,78)]),
          opacity=value_track([(start,0),(start+2,100),(start+7,100),(start+10,0)]))
wobble_marks = stacked(
    art('M-55 -4 Q-65 5 -60 16 M-62 -5 Q-72 5 -68 14', sw=2.4))
layer('Wobble • motion marks', wobble_marks,
      p=position([(0,163,221),(7,159,226),(15,164,218),(23,161,218)]),
      opacity=value_track([(0,85),(6,100),(11,55),(16,75),(22,0)]), op=23)
set_down_marks = stacked(
    art('M-44 -1 L-51 -5 M-43 2 L-47 3 M42 -1 L49 -5 M42 2 L46 3', sw=2, stroke='#a66b4b'))
layer('Stack • contact marks', set_down_marks, p=(88,368,0), ip=55, op=64,
      s=scale([(55,94,65),(59,106,100),(63,116,100)]),
      opacity=value_track([(55,0),(57,75),(63,0)]))
puff = stacked(
    art('M15 -2 L6 0 C8 -7 0 -10 -5 -7 Q-9 -7 -10 -2 C-19 -2 -18 8 -12 8'
        ' Q-10 13 -3 10 Q2 8 1 4 L13 3', '#fff8ed', 2.2),
)
layer('Relief • exhale', puff, ip=79, op=99,
      p=position([(79,116,190),(88,100,185),(98,76,182)]),
      s=scale([(79,45,45),(89,100,100),(98,115,115)]),
      opacity=value_track([(79,0),(85,100),(90,76),(98,0)]))
thumb_marks = stacked(art('M0 2 L7 -9 M9 10 L20 2 M13 19 L26 17', sw=3))
layer('Thumbs-up • motion marks', thumb_marks, ip=119, op=140, p=(330,193,0),
      s=scale([(119,65,65),(126,100,100),(139,106,106)]),
      opacity=value_track([(119,0),(124,100),(131,100),(139,0)]))

clip = {'v':'5.7.4', 'fr':30, 'ip':0, 'op':FRAMES, 'w':W, 'h':H, 'nm':'Alpi · review complete',
        'ddd':0, 'assets':[], 'layers':LAYERS[::-1],
        'markers':[{'tm': t, 'cm': name, 'dr': duration} for t, name, duration in [
            (0,'Wobble',23),(23,'Steady the stack',7),(30,'Carry and set down',25),
            (55,'Stack contacts floor',6),(61,'Release the stack',18),(79,'Wipe brow',25),
            (109,'Wink and thumbs-up',35)]]}
# Use Daily Welcome's cubic-bezier(.32, 0, .68, 1) over complete actions.
# Invert the curve to place every sampled pose on the new clock. A shared
# mapping preserves the grip, elbow, scarf and floor contacts across layers.
# Each pair gives the authored frame and its frame in the shorter playback.
# Release, side step, brow contact and arm recovery share one eased action.
# Interior pose guides retain velocity instead of easing to rest at each guide.
ACTION_TIMING = [(0,0),(7,5),(15,10),(23,15),(30,20),(55,36),(61,40),
                 (109,75),(125,90),(144,108)]


def playback_time(frame):
    if frame <= 0:
        return 0
    if frame >= FRAMES:
        return ACTION_TIMING[-1][1]
    for (source_start,start),(source_end,end) in zip(ACTION_TIMING,ACTION_TIMING[1:]):
        if frame <= source_end:
            fraction = (frame-source_start)/(source_end-source_start)
            low,high = 0.0,1.0
            # The vertical component is 3u²-2u³ for the Welcome handles.
            for _ in range(32):
                u = (low+high)/2
                if u*u*(3-2*u) < fraction:
                    low = u
                else:
                    high = u
            u = (low+high)/2
            progress = 3*(1-u)**2*u*.32 + 3*(1-u)*u*u*.68 + u**3
            return round(start+(end-start)*progress,5)


def retime_animation(obj, seen):
    if not isinstance(obj,(dict,list)) or id(obj) in seen:
        return
    seen.add(id(obj))
    if isinstance(obj,list):
        for item in obj:
            retime_animation(item,seen)
        return
    if 'tm' in obj and 'dr' in obj:
        end = playback_time(obj['tm']+obj['dr'])
        obj['tm'] = playback_time(obj['tm'])
        obj['dr'] = round(end-obj['tm'],5)
    for key,value in obj.items():
        if key in ('t','ip','op') and isinstance(value,(int,float)):
            obj[key] = playback_time(value)
        else:
            retime_animation(value,seen)


retime_animation(clip,set())
OUT.joinpath('alpi-review-complete.json').write_text(json.dumps(clip, ensure_ascii=False, separators=(',', ':')) + '\n')
print('Lottie bytes:', OUT.joinpath('alpi-review-complete.json').stat().st_size)
