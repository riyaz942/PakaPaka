"""Trace the four actual Lesson Complete drawings into registered vector parts.

Pillow, fonttools and vtracer==1.0.0 are also used by the existing Alpi tools.
No generated substitute drawing or generic atlas rig is used here.
"""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import vtracer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'alpi-daily-welcome'))
from trace_parts import svg_groups, LottiePen, parse_path
from xml.etree import ElementTree

COLORS = ['#28180e', '#fff3e3', '#ffddbb', '#ffc29b', '#9a6039', '#6e4028',
          '#8d5094', '#693970', '#ffa68f', '#e7806c', '#fffefd', '#ffe4cb']
NECK = [[(244,421),(276,443),(350,455),(412,456),(443,444),(480,419)],
        [(180,421),(216,448),(285,464),(358,451),(397,428)],
        [(224,316),(257,338),(330,352),(395,349),(438,323)],
        [(202,395),(232,418),(299,433),(363,422),(408,399)]]
SCARF = [[(242,418),(428,437),(436,467),(400,511),(356,553),(297,517),(266,478)],
         [(208,440),(386,433),(388,483),(356,529),(320,564),(274,537),(238,498)],
         [(233,327),(424,336),(429,375),(393,421),(349,452),(302,421),(270,383)],
         [(205,410),(401,405),(406,447),(379,497),(346,536),(289,509),(245,470)]]
MUZZLES = [(426,373,38,42),(321,373,44,60),(374,264,43,59),(334,335,43,46)]
CHEEKS = [[(328,383,23,15),(469,373,12,13)],[(227,380,22,15),(384,353,18,14)],
          [(284,274,23,16),(443,250,21,16)],[(247,355,25,16),(405,327,21,15)]]


def character_alpha(image, index):
    """Flood exterior paper only, then discard detached motion lines and shadow."""
    paper = Image.new('L', image.size)
    paper.putdata([255 if min(c)>240 and max(c)-min(c)<15 else 0
                   for c in image.get_flattened_data()])
    ImageDraw.floodfill(paper, (10,10), 120)
    # These enclosed neutral-paper pockets are outside the character.
    # Do not globally remove whites: the eyes and original scarf print need them.
    seeds=[[(240,622)],[(322,638)],[(228,511)],[(260,610)]]
    for seed in seeds[index]:
        if paper.getpixel(seed)==255:
            ImageDraw.floodfill(paper,seed,120)
    alpha = paper.point(lambda c: 0 if c==120 else 255)
    pixels = alpha.load()
    # The neutral floor shadow touches some soles, so separate it before labeling.
    original = image.load()
    for y in range(630, image.height):
        for x in range(image.width):
            c = original[x,y]
            if min(c)>165 and max(c)<245 and max(c)-min(c)<35:
                pixels[x,y]=0
    seen = set()
    largest = []
    for y in range(image.height):
        for x in range(image.width):
            if not pixels[x,y] or (x,y) in seen:
                continue
            queue = [(x,y)]
            seen.add((x,y))
            component = []
            while queue:
                xx,yy=queue.pop()
                component.append((xx,yy))
                for nx,ny in ((xx-1,yy),(xx+1,yy),(xx,yy-1),(xx,yy+1)):
                    if 0<=nx<image.width and 0<=ny<image.height and pixels[nx,ny] and (nx,ny) not in seen:
                        seen.add((nx,ny))
                        queue.append((nx,ny))
            if len(component)>len(largest):
                largest=component
    result=Image.new('L',image.size)
    pixels=result.load()
    for x,y in largest:
        pixels[x,y]=255
    return result


def clean_colors(original, index, alpha):
    """Flatten paper grain while retaining the source outlines and enclosed whites."""
    cs=[tuple(bytes.fromhex(c[1:])) for c in COLORS]
    palette=Image.new('P',(1,1))
    palette.putpalette([v for c in cs+[cs[0]]*(256-len(cs)) for v in c])
    image=original.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(.5))
    pixels=image.load()
    mouth=Image.new('L',image.size)
    mouths=[None,[(307,365),(310,355),(323,353),(335,361),(338,384),(333,402),(323,408),(312,400),(307,386)],
            [(350,258),(364,261),(382,259),(395,253),(394,275),(386,294),(373,300),(361,294),(354,279)],None]
    if mouths[index]:
        ImageDraw.Draw(mouth).polygon(mouths[index],fill=255)
    mouth_pixels=mouth.load()
    cx,cy,rx,ry=MUZZLES[index]
    for y in range(image.height):
        for x in range(image.width):
            r,g,b=pixels[x,y]
            if mouth_pixels[x,y] and min(r,g,b)>130 and r>220:
                pixels[x,y]=cs[9] if y<[0,381,274,0][index] else cs[8]
            elif ((x-cx)/rx)**2+((y-cy)/ry)**2<1 and min(r,g,b)>140 and r>220 and r-g<40:
                pixels[x,y]=cs[-1]
            elif y<[275,245,160,235][index] and r>225 and 40<r-g<155 and 20<r-b<170:
                pixels[x,y]=cs[8]
    for cx,cy,rx,ry in CHEEKS[index]:
        for y in range(cy-ry,cy+ry+1):
            for x in range(cx-rx,cx+rx+1):
                if ((x-cx)/rx)**2+((y-cy)/ry)**2<=1:
                    pixels[x,y]=cs[8]
    image=image.quantize(palette=palette,dither=Image.Dither.NONE).convert('RGBA')
    image.putalpha(alpha)
    return image


def white_print(original, mask, index):
    """Trace all original scarf lettering above colour layers; never re-typeset 学ぶ."""
    ink=Image.new('RGBA',original.size,'white')
    p=ink.load(); source=original.load(); m=mask.load()
    boxes=[(294,449,409,524),(240,466,360,537),(282,353,411,424),(244,440,386,511)]
    x0,y0,x1,y1=boxes[index]
    for y in range(y0,y1):
        for x in range(x0,x1):
            r,g,b=source[x,y]
            if m[x,y] and min(r,g,b)>205 and b>200:
                p[x,y]=(0,0,0,255)
    svg=vtracer.convert_pixels(ink.tobytes(),*ink.size,vtracer.Config(
        clustering='bw',mode='spline',filter_speckle=3,length_threshold=2,path_precision=1))
    paths=[]
    for element in ElementTree.fromstring(svg):
        pen=LottiePen()
        parse_path(element.attrib['d'],pen)
        paths.extend(pen.paths)
    return paths


def trace_poses():
    board=Image.open(HERE/'storyboard.png').convert('RGB')
    poses=[]
    for index in range(4):
        original=board.crop((index*543,0,(index+1)*543,724))
        alpha=character_alpha(original,index)
        image=clean_colors(original,index,alpha)
        headmask=Image.new('L',image.size)
        left=[(150,280),(200,300)] if index==0 else [(90,150),(90,270),(130 if index==1 else 150 if index==3 else 183,300)]
        right=[[(510,0),(510,300),(500,390)],[(440,0),(440,300),(430,392)],
               [(490,0),(490,290)],[(460,0),(460,350)]][index]
        polygon=[(0,0),*right,*reversed(NECK[index]),
                 (left[-1][0],NECK[index][0][1]),*reversed(left),(0,0)]
        ImageDraw.Draw(headmask).polygon(polygon,fill=255)
        scarfmask=Image.new('L',image.size)
        ImageDraw.Draw(scarfmask).polygon(SCARF[index],fill=255)
        scarfmask=ImageChops.subtract(scarfmask,headmask)
        bodymask=ImageChops.invert(ImageChops.lighter(headmask,scarfmask))
        parts={}
        for name,mask in [('head',headmask),('scarf',scarfmask),('body',bodymask)]:
            cut=image.copy()
            cut.putalpha(ImageChops.multiply(alpha,mask))
            svg=vtracer.convert_pixels(cut.tobytes(),*cut.size,vtracer.Config(
                mode='spline',palette=COLORS,filter_speckle=4,layer_difference=0,
                corner_threshold=65,length_threshold=3,splice_threshold=45,path_precision=1))
            parts[name]=svg_groups(svg)
        parts['print']=white_print(original,scarfmask,index)
        poses.append(parts)
    return poses
