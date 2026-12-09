"""Build Lesson Complete from the adjacent four-panel storyboard.

PYTHONPATH=/path/to/vtracer python3 build_lesson.py
Requires Pillow, fonttools and vtracer==1.0.0, as do the other Alpi builders.
All geometry is vector; no bitmap or font is embedded in the Lottie.
"""
import json
import math
import sys
from copy import deepcopy
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'alpi-daily-welcome'))
from trace_parts import svg_groups, traced_svg, LottiePen, parse_path

W, H, N, FPS = 800, 600, 120, 30
INK, WOOL, SHADE, BLUSH = '#281509', '#fff1e2', '#ffdab9', '#ffa28c'
PARTS = HERE.parent / 'alpi-daily-welcome' / 'parts'
LAYERS = []
CACHE = {}

def prop(v):
    return {'a': 0, 'k': v}

def track(keys, ease=(.33, 0, .67, 1)):
    out = []
    for j, (t, v) in enumerate(keys):
        k = {'t': t, 's': list(v) if isinstance(v, (list, tuple)) else [v]}
        if j < len(keys)-1:
            k.update(o={'x': [ease[0]], 'y': [ease[1]]}, i={'x': [ease[2]], 'y': [ease[3]]})
        out.append(k)
    return {'a': 1, 'k': out}

def holds(keys):
    return {'a': 1, 'k': [{'t': t, 's': [v], 'h': 1} for t, v in keys]}

def val(v):
    return v if isinstance(v, dict) else prop(v)

def layer(name, shapes=(), p=(0, 0, 0), a=(0, 0, 0), s=(100, 100, 100), r=0,
          opacity=100, parent=None, ip=0, op=N, depth=0):
    i = len(LAYERS)+1
    l = {'ddd': 0, 'ind': i, 'ty': 4 if shapes else 3, 'nm': name, 'sr': 1,
         'ks': {'p': val(p), 'a': prop(a), 's': val(s), 'r': val(r), 'o': val(opacity)},
         'ao': 0, 'bm': 0, 'ip': ip, 'op': op, 'st': 0, '_depth': depth}
    if parent is not None:
        l['parent'] = parent
    if shapes:
        l['shapes'] = list(shapes)
    LAYERS.append(l)
    return i

def rgb(c):
    return [round(v/255, 4) for v in bytes.fromhex(c[1:])]

def transform(p=(0, 0), a=(0, 0), s=(100, 100), r=0):
    return {'ty': 'tr', 'p': prop(p), 'a': prop(a), 's': prop(s), 'r': prop(r),
            'o': prop(100), 'sk': prop(0), 'sa': prop(0)}

def art(d, fill=None, stroke=None, width=2.5):
    pen = LottiePen()
    parse_path(d, pen)
    items = [{'ty': 'sh', 'ks': prop(p)} for p in pen.paths]
    if stroke:
        items.append({'ty': 'st', 'c': prop(rgb(stroke)), 'o': prop(100), 'w': prop(width), 'lc': 2, 'lj': 2})
    if fill:
        items.append({'ty': 'fl', 'c': prop(rgb(fill)), 'o': prop(100), 'r': 1})
    return {'ty': 'gr', 'it': items+[transform()]}

def oval(x, y, rx, ry, fill):
    return {'ty': 'gr', 'it': [{'ty': 'el', 'p': prop([x, y]), 's': prop([rx*2, ry*2]), 'd': 1},
                             {'ty': 'fl', 'c': prop(rgb(fill)), 'o': prop(100), 'r': 1}, transform()]}

def part(name):
    if name not in CACHE:
        im = Image.open(PARTS / (name+'.png')).convert('RGBA')
        CACHE[name] = (im.width, im.height, svg_groups(traced_svg(im, name)))
    return CACHE[name]

def interp(rows, t):
    if t <= rows[0][0]:
        return rows[0][1:]
    if t >= rows[-1][0]:
        return rows[-1][1:]
    j = next(i for i in range(len(rows)-1) if t <= rows[i+1][0])
    a, b = rows[j:j+2]
    u = (t-a[0])/(b[0]-a[0])
    # Monotone Hermite tangents keep travel continuous without overshooting contacts.
    def tangent(i, c):
        if i in (0, len(rows)-1):
            return 0
        l, m, r = rows[i-1:i+2]
        v = (m[c]-l[c])/(m[0]-l[0]); w = (r[c]-m[c])/(r[0]-m[0])
        return 2*v*w/(v+w) if v*w > 0 else 0
    return tuple((1+2*u)*(1-u)**2*a[c]+u*(1-u)**2*(b[0]-a[0])*tangent(j,c)
                 +u*u*(3-2*u)*b[c]-u*u*(1-u)*(b[0]-a[0])*tangent(j+1,c)
                 for c in range(1, len(a)))

def sampled(fn, times):
    return track([(t, fn(t)) for t in times], (.333, .333, .667, .667))

# Sheet coordinates at 50%. Register all four poses on the same floor y=325.
# head centre / size / tilt; torso centre / size / tilt; scarf neckline / size / tilt.
POSES = {
 'run': {'head': (174, 166, 143, 128, -7), 'body': (130, 254, 159, 88, 5),
         'scarf': (167, 219, 94, 65, -6), 'tail': (78, 206),
         'legs': [(112,271,77,312),(99,258,39,279),(188,269,230,287),(157,275,181,314)]},
 'crouch': {'head': (140, 168, 143, 128, -7), 'body': (135, 278, 133, 73, 0),
            'scarf': (144, 225, 94, 62, -7), 'tail': (78, 276),
            'legs': [(100,289,86,313),(103,289,135,316),(187,257,228,214),(100,257,52,216)]},
 'hop': {'head': (165, 116, 143, 128, -13), 'body': (128, 208, 149, 83, -3),
         'scarf': (169, 173, 92, 62, -11), 'tail': (65, 170),
         'legs': [(101,229,87,263),(77,220,55,246),(196,212,214,229),(154,224,172,247)]},
 'land': {'head': (151, 173, 144, 134, -3), 'body': (128, 271, 136, 85, 0),
          'scarf': (156, 231, 94, 63, -5), 'tail': (69, 232),
          'legs': [(98,271,100,316),(86,270,77,316),(191,271,192,316),(153,270,153,316)]},
 'final': {'head': (150, 151, 144, 134, -7), 'body': (126, 255, 137, 90, 0),
           'scarf': (155, 209, 94, 65, -6), 'tail': (68, 224),
           'legs': [(97,270,100,316),(86,269,77,316),(198,250,219,214),(153,269,153,316)]},
}
# A landing drawing is supplied between the airborne panel and the raised hoof.
PHASE = [(0,'run'),(9,'run'),(19,'run'),(25,'crouch'),(33,'crouch'),(39,'crouch'),
         (48,'hop'),(59,'land'),(65,'land'),(76,'final'),(88,'final'),(119,'final')]
TIMES = sorted({t for t, _ in PHASE} | set(range(0, 89, 2)) | {119})

def rows(field):
    return [(t, *POSES[p][field]) for t, p in PHASE]

def pose(field, t):
    return interp(rows(field), t)

def angle_track(fn):
    keys=[]
    for t in TIMES:
        angle=fn(t)
        if keys:
            angle=keys[-1][1]+(angle-keys[-1][1]+180)%360-180
        keys.append((t,round(angle,3)))
    return track(keys,(.333,.333,.667,.667))

def vec_track(fn):
    return sampled(lambda t: [*[round(v,3) for v in fn(t)], 0], TIMES)

# Actor travel. Settle at x=450; starting pose is visible entering from the left.
travel = [(0,85),(5,172),(10,275),(16,372),(21,420),(26,448),(32,450),(119,450)]
# The hop arc moves every body part, with the feet clearing the floor together.
vertical = [(0,-7),(4,2),(8,-10),(12,2),(16,-8),(20,0),(39,0),(48,-12),(59,0),(119,0)]
root = layer('Alpi • travel and ballistic lift', p=vec_track(lambda t:(interp(travel,t)[0]-135*1.5,
                     550-325*1.5+interp(vertical,t)[0])), s=(150,150,100))
# Ground shadow stays on the ground, narrows in flight and settles under the stance.
layer('Ground contact shadow', [oval(0,0,96,7,'#e8ddd8')],
      p=vec_track(lambda t:(interp(travel,t)[0],550)),
      s=track([(0,(100,100,100)),(39,(100,100,100)),(48,(69,70,100)),(51,(69,70,100)),
               (59,(106,105,100)),(76,(90,100,100)),(119,(90,100,100))]),
      opacity=track([(0,65),(39,65),(48,35),(51,35),(59,65),(119,65)]), depth=-100)

# Body: use the atlas curves and keep the hip and shoulder sockets covered.
bw,bh,bs = part('body')
layer('Torso • fleece', bs, parent=root, a=(bw/2,bh/2,0),
      p=vec_track(lambda t:pose('body',t)[:2]),
      s=sampled(lambda t:[round(pose('body',t)[2]/bw*100,3),round(pose('body',t)[3]/bh*100,3),100],TIMES),
      r=sampled(lambda t:round(pose('body',t)[4],3),TIMES), depth=0)

tw,th,ts=part('tail')
layer('Tail • delayed settle',ts,parent=root,a=(tw*.55,th*.65,0),
      p=vec_track(lambda t:pose('tail',t)),s=(30,30,100),
      r=track([(0,-18),(6,9),(14,-11),(22,15),(28,-9),(36,7),(43,22),(52,-14),(60,13),(69,-9),(79,4),(88,0),(119,0)]),depth=-20)

# Two rigid fleece segments per leg. The hoof never scales through the bend.
upper = [art('M-12 -5 C-21 -7 -23 3 -19 9 C-23 15 -20 24 -15 26 '
             'C-18 32 -11 40 -4 37 C2 43 12 39 14 33 C22 30 23 21 18 17 '
             'C22 10 17 1 11 0 Q1 -10 -12 -5Z',WOOL,INK,2.6)]
lower = list(reversed([
    art('M-12 -5 C-19 -6 -23 1 -19 8 C-24 15 -20 22 -16 23 '
        'C-18 31 -11 35 -5 32 C0 37 9 34 12 30 C20 31 23 24 19 19 '
        'C24 13 20 5 14 4 C13 -4 5 -9 0 -5 Q-6 -9 -12 -5Z',WOOL,INK,2.6),
    art('M-16 24 Q-15 18 -17 15 C-14 22 -7 25 0 23 Q7 26 17 20 '
        'Q17 29 9 30 Q4 35 -3 30 Q-12 32 -16 24Z',SHADE),
]))
hoof = list(reversed([
    art('M-14 23 Q-19 32 -12 40 Q-3 46 12 40 Q19 33 14 23 Q0 27 -14 23Z','#935931',INK,2.6),
    art('M-12 33 Q0 35 13 31 Q12 36 8 37 Q-4 40 -12 36Z','#ae7045'),
    art('M1 35 L2 41',None,INK,2),
]))

def foot_rows(index):
    rr=[]
    for t,p in PHASE:
        rr.append((t,*POSES[p]['legs'][index]))
    return rr

def leg_points(index,t):
    sx,sy,fx,fy=interp(foot_rows(index),t)
    # Entry contacts move back relative to the torso as travel carries it forward.
    if t < 20:
        phase=t/11*math.tau+index*1.6
        fx += 13*math.sin(phase)
        fy -= max(0,math.cos(phase))*17
    # Keep the three planted soles fixed during the final lift and expression hold.
    if t >= 59 and index != 2:
        fy=316
    # Let the shoulder slide in the fleece when reaching, keeping both bones rigid.
    reach=math.hypot(fx-sx,fy-sy)
    if reach>49.8:
        sx=fx+(sx-fx)*49.8/reach
        sy=fy+(sy-fy)*49.8/reach
    return sx,sy,fx,fy

def joints(index,t):
    sx,sy,fx,fy=leg_points(index,t)
    # Two 25-unit bones; the shoulder slides under the wool on an extended reach.
    dx,dy=fx-sx,fy-sy
    d=min(49.9,max(.1,math.hypot(dx,dy)))
    theta=math.atan2(dy,dx)
    alpha=math.acos(max(-1,min(1,(25**2+d*d-25**2)/(2*25*d))))
    side=1 if index in (0,1) else -1
    angle=theta+side*alpha
    ex,ey=sx+25*math.cos(angle),sy+25*math.sin(angle)
    if fy>=305 and ey>fy-15:
        angle=theta-side*alpha
        ex,ey=sx+25*math.cos(angle),sy+25*math.sin(angle)
    return sx,sy,ex,ey,fx,fy

for idx in range(4):
    depth=[-5,-12,5,10][idx]
    name=['Hind far','Hind near','Front far • raised finish','Front near'][idx]
    layer(name+' • shoulder', [{'ty':'gr','it':[*upper,transform(s=(85,75))]}],parent=root,
          p=vec_track(lambda t,i=idx:joints(i,t)[:2]),
          r=angle_track(lambda t,i=idx:math.degrees(math.atan2(joints(i,t)[3]-joints(i,t)[1],
                                  joints(i,t)[2]-joints(i,t)[0]))-90),depth=depth)
    layer(name+' • wrist',[{'ty':'gr','it':[*lower,transform(s=(85,75))]}],parent=root,
          p=vec_track(lambda t,i=idx:joints(i,t)[2:4]),
          r=angle_track(lambda t,i=idx:math.degrees(math.atan2(joints(i,t)[5]-joints(i,t)[3],
                                  joints(i,t)[4]-joints(i,t)[2]))-90),depth=depth+1)
    # Soles stay flat on contact; the raised hoof faces up after the weight transfer.
    layer(name+' • rigid hoof', [{'ty':'gr','it':[*hoof,transform(a=(0,34),s=(85,85))]}],parent=root,
          p=vec_track(lambda t,i=idx:leg_points(i,t)[2:4]),
          r=track([(0,15 if idx<2 else -25),(19,5),(25,170 if idx>1 else 0),
                   (39,170 if idx>1 else 0),(46,25),(51,25),(59,0),(65,0),
                   (76,180 if idx==2 else 0),(119,180 if idx==2 else 0)]),depth=depth+2)

# The scarf follows the neckline; the original vector lettering remains attached.
sw,sh,ss=part('bandana')
layer('Bandana • 学ぶ',ss,parent=root,a=(sw/2,sh*.09,0),
      p=vec_track(lambda t:pose('scarf',t)[:2]),
      s=sampled(lambda t:[pose('scarf',t)[2]/sw*100,pose('scarf',t)[3]/sh*100,100],TIMES),
      r=sampled(lambda t:pose('scarf',t)[4]+(3*math.sin((t-39)*.5) if 39<t<73 else 0),TIMES),depth=20)

# Features share one head coordinate system and one timing sheet.
head = layer('Head • pose registration',parent=root,
             p=vec_track(lambda t:pose('head',t)[:2]),
             s=sampled(lambda t:[pose('head',t)[2]/144*100,pose('head',t)[3]/134*100,100],TIMES),
             r=sampled(lambda t:pose('head',t)[4],TIMES))
hw,hh,hs=part('head')
layer('Head • wool silhouette',hs,parent=head,a=(hw/2,hh/2,0),s=(144/hw*100,134/hh*100,100),depth=40)
for side,x,rest in [('left',-39,-24),('right',40,23)]:
    ew,eh,es=part('ear-'+side)
    layer('Ear • '+side,es,parent=head,a=(ew*.5,eh*.84,0),p=(x,-49,0),s=(36/ew*100,53/eh*100,100),
          r=track([(0,rest-30),(19,rest-27),(25,rest+3),(34,rest),(41,rest-13),(48,rest-8),
                   (59,rest+12),(65,rest-4),(77,rest+4),(88,rest),(119,rest)]),depth=30)
for x in (-44,45):
    layer('Cheek • blush',[oval(x,23,11,7.5,BLUSH)],parent=head,depth=50)

def face(name,shapes,windows):
    visible=[(0,0)] if windows[0][0] else []
    for start,end in windows:
        visible.extend([(start,100),(end,0)])
    layer(name,shapes,parent=head,opacity=holds(visible),depth=60)

for side,x in [('left',-27),('right',29)]:
    for state,windows in [('open',[(0,22),(60,78)]),('wide',[(22,40)]),('happy',[(40,60)])]:
        ew,eh,es=part('eyes-'+state+'-'+side)
        if state=='open':
            # The atlas brows would cross the determined run brows.
            es=[g for g in es if any(max(y for x,y in sh['ks']['k']['v'])>40
                                      for sh in g['it'] if sh['ty']=='sh')]
        # Register pupil centres; the happy eye anchor sits at the lash arc.
        a=(ew*.5,eh*(.76 if state!='happy' else .84),0)
        face('Eye • '+side+' • '+state,[{'ty':'gr','it':[*es,transform((x,5),a[:2],(27/ew*100,35/eh*100))]}],windows)
    face('Brow • relaxed • '+side,[art(f'M{x-11} -20 Q{x} -28 {x+11} -20',None,INK,2.4)],[(60,78)])
    # Confident half lids in the final panel, including preserved white glints.
    eye = list(reversed([
        art(f'M{x-14} 0 Q{x-15} 19 {x} 20 Q{x+15} 18 {x+14} -1Z',INK),
        oval(x-3,6,4.2,4.2,'#fffefd'),
        art(f'M{x-17} -1 Q{x} 1 {x+16} -3',None,INK,3),
        art(f'M{x-12} -19 Q{x-3} -29 {x+10} -22',None,INK,2.4),
    ]))
    face('Eye • '+side+' • confident',eye,[(78,N)])
    # Sloping brows establish the determined run without changing the pupils.
    if side=='left':
        face('Brow • determination',[art('M-41 -24 L-15 -12',None,INK,2.6)],[(0,22)])
    else:
        face('Brow • determination',[art('M18 -12 L40 -24',None,INK,2.6)],[(0,22)])

for state,windows in [('smile',[(0,22),(60,78)]),('o',[(22,40)]),('laugh',[(40,60)]),('smirk',[(78,N)])]:
    mw,mh,ms=part('muzzle-'+state)
    face('Muzzle • '+state,[{'ty':'gr','it':[*ms,transform((3,28),(mw*.5,mh*.5),(45/mw*100,42/mh*100))]}],windows)

# Accents remain separate from the artwork and clear before the final held pose.
for i,(x,y,length) in enumerate([(-95,210,24),(-101,223,26),(-97,236,18)]):
    layer('Run • speed line '+str(i),[art(f'M0 0 Q{length/2} -2 {length} -1',None,INK,2)],
          parent=root,p=(x+135,y,0),ip=0,op=23,
          opacity=track([(0,0),(3,80),(18,80),(23,0)]),depth=-30)
for i in range(3):
    layer('Skid • dust '+str(i),[oval(0,0,8+i*2,5+i,'#e8cbb3')],
          p=track([(21,(360-i*18,547,0)),(29,(334-i*20,536-i*5,0)),(37,(309-i*24,528-i*6,0))]),
          s=track([(21,(20,20,100)),(28,(100,100,100)),(37,(140,120,100))]),
          opacity=track([(21,0),(25,65),(30,45),(37,0)]),ip=21,op=37,depth=-25)

# Stable painter order; parent indices are independent of display order.
LAYERS.sort(key=lambda l:l['_depth'],reverse=True)
for l in LAYERS:
    del l['_depth']
clip={'v':'5.7.4','fr':FPS,'ip':0,'op':N,'w':W,'h':H,'nm':'Alpi • Lesson Complete',
      'ddd':0,'assets':[],'layers':LAYERS,
      'markers':[{'tm':t,'cm':name,'dr':0} for t,name in [(9,'run'),(30,'crouch'),(48,'hop'),(59,'contact'),(88,'final hold')]]}
out=HERE/'alpi-lesson-complete.json'
out.write_text(json.dumps(clip,ensure_ascii=False,separators=(',',':'))+'\n')
assert out.stat().st_size<500000, out.stat().st_size
assert len({l['ind'] for l in LAYERS})==len(LAYERS)
print(f'{out.name}: {len(LAYERS)} layers, {N/FPS:.1f}s, {out.stat().st_size:,} bytes')
