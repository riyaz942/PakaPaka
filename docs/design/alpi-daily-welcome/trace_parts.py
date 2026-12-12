"""Rebuild the transparent cuts and traced Lottie artwork from the original atlas.

python3 -m pip install 'vtracer==1.0.0' Pillow fonttools
python3 build_welcome.py   # invokes this module, then animates the traces
"""
from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFilter
from fontTools.pens.basePen import BasePen
from fontTools.svgLib.path import parse_path
import vtracer
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / 'alpi-rig' / 'parts.png'
# Each box isolates a physical cut, including the two halves of every expression.
BOXES = {
    'head': (55, 15, 385, 365), 'ear-left': (447, 88, 596, 287),
    'ear-right': (669, 91, 812, 290), 'body': (861, 72, 1220, 357),
    'tail': (1280, 128, 1450, 299), 'leg-front-near': (126, 380, 271, 602),
    'leg-front-far': (374, 380, 520, 602), 'leg-hind-near': (622, 380, 789, 602),
    'leg-hind-far': (890, 380, 1057, 602), 'bandana': (1160, 385, 1455, 610),
    'eyes-open-left': (150, 637, 271, 791), 'eyes-open-right': (332, 637, 449, 791),
    'eyes-happy-left': (610, 637, 741, 792), 'eyes-happy-right': (775, 637, 908, 792),
    'eyes-wide-left': (1072, 635, 1180, 793), 'eyes-wide-right': (1240, 635, 1345, 793),
    'muzzle-smile': (146, 833, 346, 1000), 'muzzle-laugh': (482, 833, 684, 1000),
    'muzzle-o': (815, 833, 1018, 1000), 'muzzle-smirk': (1158, 833, 1367, 1000),
}
INK = '#281509'
FLEECE = ['#fff1e2', '#ffdab9', '#ffbd8e']
def head_matte():
    # Follow the drawn upper wool scallops where the atlas ears meet the head.
    points = [(39, 155)]
    for c1, c2, end in [
        ((36, 133), (51, 117), (73, 113)), ((72, 96), (89, 83), (105, 82)),
        ((101, 64), (116, 51), (137, 55)), ((149, 31), (183, 31), (200, 55)),
        ((217, 51), (233, 65), (232, 82)), ((250, 85), (263, 97), (263, 113)),
        ((283, 118), (298, 132), (296, 155)),
    ]:
        start = points[-1]
        for step in range(1, 25):
            t = step / 24
            points.append(tuple((1-t)**3*a + 3*t*(1-t)**2*b + 3*t*t*(1-t)*c + t**3*d
                                for a,b,c,d in zip(start,c1,c2,end)))
    mask = Image.new('L', (330,350))
    ImageDraw.Draw(mask).polygon(points + [(330,155),(330,350),(0,350),(0,155)],fill=255)
    return mask

def cut(atlas, name, box):
    piece = atlas.crop(box).convert('RGB')
    # Only flood the exterior. White glints and the cream-white scarf lettering
    # are enclosed by coloured ink and must stay opaque.
    exterior = Image.new('L',piece.size)
    exterior.putdata([255 if min(rgb) > 211 and max(rgb)-min(rgb) < 17 else 0
                      for rgb in piece.get_flattened_data()])
    ImageDraw.floodfill(exterior, (0,0), 120)
    alpha = exterior.point(lambda v: 0 if v == 120 else 255)
    if name == 'head':
        from PIL import ImageChops
        alpha = ImageChops.multiply(alpha, head_matte())
    piece.putalpha(alpha)
    piece = piece.crop(alpha.getbbox())
    return piece

def palette_for(name):
    if name.startswith('eyes'):
        return [INK, '#fffefd']
    if name.startswith('muzzle'):
        return [INK, '#ffd8b5'] + (['#eb826f', '#ffa99a'] if name in ('muzzle-laugh','muzzle-o') else [])
    if name == 'bandana':
        return [INK, '#80488a', '#623066', '#fffaff']
    if name.startswith('leg'):
        return [INK, *FLEECE[:2], '#935931']
    if name.startswith('ear'):
        return [INK, FLEECE[0], '#ffa589']
    return [INK, *FLEECE]

def traced_svg(piece, name):
    # Flatten the subtly textured scan before tracing. Work at source resolution.
    palette = palette_for(name)
    rgb = [tuple(bytes.fromhex(h[1:])) for h in palette]
    im = piece.convert('RGB').filter(ImageFilter.MedianFilter(3))
    # PIL's palette quantizer would otherwise assign spare palette indices
    # to black. Pad them with the ink instead.
    lookup = Image.new('P',(1,1))
    lookup.putpalette([n for col in rgb+[rgb[0]]*(256-len(rgb)) for n in col])
    flat = im.quantize(palette=lookup, dither=Image.Dither.NONE).convert('RGBA')
    alpha = piece.getchannel('A')
    if name == 'head':
        # Close the two ink breaks left by the atlas ear overlaps at the crown.
        from PIL import ImageChops
        border = ImageChops.subtract(alpha, alpha.filter(ImageFilter.MinFilter(15)))
        border.paste(0, (0,105,piece.width,piece.height))
        flat.paste(INK, mask=border)
    if name in ('leg-front-near','leg-hind-near','leg-front-far'):
        # Open the ink at the joint. The proximal wool overlaps the torso,
        # while the distal side contours and hoof keep their original ink.
        ink = tuple(rgb[0])
        fleece = tuple(bytes.fromhex(FLEECE[0][1:]))+(255,)
        pixels = flat.load()
        matte = alpha.load()
        for y in range(67):
            for x in range(flat.width):
                if pixels[x,y][:3] == ink and y < 55 + 11*x/flat.width:
                    matte[x,y] = 0
                elif y < 43:
                    pixels[x,y] = fleece
    flat.putalpha(alpha)
    cfg = vtracer.Config(mode='spline', hierarchical='stacked', filter_speckle=5,
                         color_precision=8, layer_difference=4, corner_threshold=60,
                         length_threshold=4, splice_threshold=45, path_precision=1)
    return vtracer.convert_pixels(flat.tobytes(), *flat.size, cfg)

def point(p):
    return [round(v,1) for v in p]

class LottiePen(BasePen):
    """Translate SVG cubic contours into Bodymovin's relative tangent vectors."""
    def __init__(self):
        super().__init__(None)
        self.paths = []
    def _moveTo(self,p):
        self.path = {'v':[point(p)], 'i':[[0,0]], 'o':[[0,0]], 'c':False}
        self.paths.append(self.path)
    def _lineTo(self,p):
        self.path['v'].append(point(p))
        self.path['i'].append([0,0])
        self.path['o'].append([0,0])
    def _curveToOne(self,c1,c2,p):
        start = self.path['v'][-1]
        self.path['o'][-1] = point([a-b for a,b in zip(c1,start)])
        self._lineTo(p)
        self.path['i'][-1] = point([a-b for a,b in zip(c2,p)])
    def _closePath(self):
        path = self.path
        path['c'] = True
        if len(path['v']) > 1 and math.dist(path['v'][0],path['v'][-1]) < .15:
            path['i'][0] = path['i'][-1]
            for key in ['v','i','o']:
                path[key].pop()
    def _endPath(self):
        pass

def prop(value):
    return {'a':0,'k':value}

def color(hex_value):
    return [round(c/255,4) for c in bytes.fromhex(hex_value.lstrip('#'))]

def group(paths, fill):
    items = [{'ty':'sh','ks':prop(p)} for p in paths]
    items.append({'ty':'fl','c':prop(color(fill)),'o':prop(100),'r':1})
    items.append({'ty':'tr','p':prop([0,0]),'a':prop([0,0]),'s':prop([100,100]),
                  'r':prop(0),'o':prop(100),'sk':prop(0),'sa':prop(0)})
    return {'ty':'gr','it':items}

def svg_groups(svg):
    groups = []
    for path in ElementTree.fromstring(svg):
        assert path.tag.endswith('path') and 'transform' not in path.attrib
        pen = LottiePen()
        parse_path(path.attrib['d'], pen)
        groups.append(group(pen.paths,path.attrib['fill']))
    return groups[::-1]  # Lottie paints the last shape first.

def joint_underpainting(name):
    # A limb's outer ink sits below the torso colour, like an outline on a
    # traditional cut-out puppet. This exposes ink only outside the body.
    piece = Image.open(HERE/'parts'/(name+'.png')).convert('RGBA')
    ink = Image.new('RGBA',piece.size,INK)
    ink.putalpha(piece.getchannel('A'))
    svg = vtracer.convert_pixels(ink.tobytes(),*ink.size,vtracer.Config(
        mode='spline', filter_speckle=5, path_precision=1))
    return svg_groups(svg)[0]

def trace_parts():
    folder = HERE/'parts'
    folder.mkdir(exist_ok=True)
    atlas = Image.open(SOURCE)
    parts = {}
    for name,box in BOXES.items():
        piece = cut(atlas,name,box)
        piece.save(folder/(name+'.png'),optimize=True)
        parts[name] = (*piece.size,svg_groups(traced_svg(piece,name)))
    return parts


def curve_polygon(d, project=lambda x,y:(x,y)):
    """Sample a drawn cubic boundary to cut a registered atlas variant."""
    pen=LottiePen()
    parse_path(d,pen)
    contour=pen.paths[0]
    vertices=contour['v']
    polygon=[]
    for i,start in enumerate(vertices):
        j=(i+1)%len(vertices)
        end=vertices[j]
        cp1=[a+b for a,b in zip(start,contour['o'][i])]
        cp2=[a+b for a,b in zip(end,contour['i'][j])]
        for step in range(20):
            t=step/20
            xy=[(1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
                for a,b,c,d in zip(start,cp1,cp2,end)]
            polygon.append(project(*xy))
    return polygon


def profile_head(project):
    """Extend the atlas silhouette to the bridge, lip and chin of a left profile."""
    from PIL import ImageChops
    head=Image.open(HERE/'parts/head.png').convert('RGBA')
    pad=(48,16)
    im=Image.new('RGBA',(head.width+64,head.height+32))
    im.paste(head,pad)
    def registered(x,y):
        u,v=project(x,y)
        return (u+pad[0],v+pad[1])
    shell=Image.new('L', im.size)
    edge=('M113 73 C104 69 96 69 90 74 C81 68 70 73 67 80 '
          'C51 79 43 91 48 102 C50 107 51 109 53 110 '
          'C47 116 43 123 41 135 C40 139 33 137 28 142 '
          'C24 145 25 149 24 151 C21 157 23 163 27 166 '
          'C27 177 30 184 34 189 C35 197 44 202 55 205 '
          'C62 215 77 218 87 213 C96 220 110 220 120 213 '
          'L128 194 L117 174 L119 132 L139 101 L131 82 Z')
    ImageDraw.Draw(shell).polygon(curve_polygon(edge,registered),fill=255)
    original=im.getchannel('A')
    alpha=ImageChops.lighter(original,shell)
    interior=alpha.filter(ImageFilter.MinFilter(13))
    added=ImageChops.subtract(alpha,original)
    old_edge=ImageChops.subtract(original,original.filter(ImageFilter.MinFilter(21)))
    im.paste(FLEECE[0],mask=ImageChops.lighter(added,ImageChops.multiply(shell,old_edge)))
    # In profile the warm muzzle pad meets the exterior ink along the whole jaw.
    pad_mask=Image.new('L',im.size)
    pad_path='M38 138 C54 135 57 151 55 167 C54 185 47 195 38 196 L21 185 L19 150Z'
    ImageDraw.Draw(pad_mask).polygon(curve_polygon(pad_path,registered),fill=255)
    im.paste('#ffdab9',mask=ImageChops.multiply(pad_mask,interior))
    im.paste(INK,mask=ImageChops.subtract(alpha,interior))
    im.putalpha(alpha)
    shapes=svg_groups(traced_svg(im,'profile-head'))
    return shapes,pad


def body_between_hips():
    """Open the two short atlas leg sockets into one continuous fleece belly."""
    from PIL import ImageChops
    im=Image.open(HERE/'parts/body.png').convert('RGBA')
    mask=Image.new('L',im.size)
    belly=('M0 0 H331 V166 L316 169 C320 190 307 204 286 207 '
           'C277 222 256 224 241 216 C228 227 209 228 194 220 '
           'C182 230 161 231 150 222 C138 230 116 228 110 219 '
           'C95 226 79 222 72 215 C55 224 36 216 31 202 '
           'C16 201 11 182 13 169 L0 164Z')
    ImageDraw.Draw(mask).polygon(curve_polygon(belly),fill=255)
    alpha=ImageChops.multiply(im.getchannel('A'),mask)
    border=ImageChops.subtract(alpha,alpha.filter(ImageFilter.MinFilter(15)))
    border.paste(0,(0,0,im.width,167))
    im.paste(INK,mask=border)
    im.putalpha(alpha)
    return svg_groups(traced_svg(im,'body')),alpha
