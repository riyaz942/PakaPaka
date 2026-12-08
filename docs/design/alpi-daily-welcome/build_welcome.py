"""Build the 75-frame Home welcome. Coordinates in the pose tables are in parent space."""
import json
import math
from copy import deepcopy
from trace_parts import HERE, INK, color, group, prop, trace_parts, joint_underpainting, profile_head, body_between_hips

parts = trace_parts()
layers = []
ids = {n:i+1 for i,n in enumerate(parts)}
def anim(keys):
    """Ease between poses with horizontal handles at both ends; no spatial overshoot."""
    def vec(v):
        return list(v) if isinstance(v,(tuple,list)) else [v]
    frames = []
    for i,(t,v) in enumerate(keys):
        k = {'t':t,'s':vec(v)}
        if i+1 < len(keys):
            k.update(o={'x':[.32],'y':[0]},i={'x':[.68],'y':[1]})
        frames.append(k)
    return {'a':1,'k':frames}

def holds(keys):
    return {'a':1,'k':[{'t':t,'s':[v],'h':1} for t,v in keys]}

def as_prop(v):
    return v if isinstance(v,dict) else prop(v)

def xy(keys):
    return anim([(t,(x,y,0)) for t,x,y in keys])

def size(keys):
    return anim([(t,(x,y,100)) for t,x,y in keys])

def layer(name, shapes, anchor, pos, scale=(100,100,100), rot=0, opacity=100, parent=None, ip=0,op=75):
    if name not in ids:
        ids[name] = max(ids.values())+1
    l = {'ddd':0,'ind':ids[name],'ty':4,'nm':name,'sr':1,'ao':0,'bm':0,'st':0,'ip':ip,'op':op,
         'ks':{'a':prop([*anchor,0]),'p':as_prop(pos),'s':as_prop(scale),'r':as_prop(rot),'o':as_prop(opacity)},
         'shapes':shapes}
    if parent:
        l['parent'] = ids[parent]
    layers.append(l)
    return l

def art(name,anchor,pos,parent,**kw):
    return layer(name,parts[name][2],anchor,pos,parent=parent,**kw)

def ellipse(cx,cy,rx,ry):
    k=.5523
    return {'v':[[cx,cy-ry],[cx+rx,cy],[cx,cy+ry],[cx-rx,cy]],
            'i':[[-rx*k,0],[0,-ry*k],[rx*k,0],[0,ry*k]],
            'o':[[rx*k,0],[0,ry*k],[-rx*k,0],[0,-ry*k]],'c':True}

def read_path(d):
    from trace_parts import LottiePen, parse_path
    pen=LottiePen()
    parse_path(d,pen)
    return pen.paths

# Layout in units of the 1100 px storyboard sheet. The stance baseline is
# y=320 and x=0 is the moving centre of the shot. Each key drawing has its
# own set of landmarks; the blank atlas head does not define their spacing.
REF_X = {'run':130,'stop':390,'wave':685,'gather':685,'front':685,'step':685,
         'out':965,'back':965}
PHASE = [(0,'run'),(19,'run'),(27,'stop'),(30,'stop'),(36,'wave'),(49,'wave'),
         (52,'gather'),(55,'front'),(58,'step'),(62,'out'),(67,'back'),(74,'back')]
# Centre, unrotated width and height, and clockwise tilt of the wool mass.
HEAD = {'run':(110,146,146,148,2),'stop':(376,153,162,154,9),
        'wave':(669,137,156,149,13),'gather':(675,145,156,149,8),
        'front':(686,150,156,148,1),'step':(700,142,157,148,-8),
        'out':(998,133,159,146,-13),'back':(994,139,157,146,-6)}

def rotate(pt,angle):
    a=math.radians(angle)
    x,y=pt
    return (x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a))

def rounded(pt):
    return tuple(round(v,2) for v in pt)

def local(pose,x,y):
    return (x-REF_X[pose],y-320)

def head_space(pose,x,y):
    cx,cy,w,h,angle=HEAD[pose]
    dx,dy=rotate((x-cx,y-cy),-angle)
    return (142+dx*284/w,149+dy*298/h)

def head_joint(pose):
    cx,cy,w,h,angle=HEAD[pose]
    dx,dy=rotate((0,(255-149)*h/298),angle)
    return local(pose,cx+dx,cy+dy)

def phased(fn):
    return [(t,*rounded(fn(p))) for t,p in PHASE]

def ink_path(d,fill=INK):
    return group(read_path(d),fill)

# Register features by the pupil or mouth centre. The projected spacing of
# the far eye changes as the face comes around, while the skull keeps volume.
FACE = {
    # far/near atlas eye centres, muzzle centre, two cheek centres; screen left first.
    'run': ((44,145),(75,147),(40,165),(43,173),(84,173)),
    'stop':((329,151),(384,161),(344,181),(311,172),(386,189)),
    'wave':((635,133),(698,150),(657,166),(617,150),(702,175)),
    'gather':((643,142),(704,152),(669,173),(626,159),(710,174)),
    'front':((656,149),(717,149),(688,174),(645,167),(726,167)),
    'step':((674,146),(735,137),(710,164),(665,167),(744,152)),
    'out':((990,152),(1044,125),(1031,158),(990,172),(1062,142)),
    'back':((966,150),(1026,142),(1006,168),(955,171),(1040,159)),
}
def feature_pos(index):
    return xy(phased(lambda p:head_space(p,*FACE[p][index])))

def stop_muzzle():
    # The round stop muzzle is already on the near cheek when the closed
    # profile lip disappears. The far eye follows into view a beat later.
    keys=phased(lambda p:head_space(p,*FACE[p][2]))
    return xy(sorted(keys+[(21,*head_space('run',69,177)),
                            (24,*head_space('stop',339,180))]))

# Both eyes belong to the same pose decision. The far eye appears on
# the first three-quarter drawing and the near eye stays open into the wink.
EYE_POSES=[(0,(None,'open')),(21,('wide','wide')),(31,('open','open')),
           (58,('happy','open'))]
for n,side in enumerate(['left','right']):
    for state in ['open','wide','happy']:
        name=f'eyes-{state}-{side}'
        w,h,_=parts[name]
        visibility=[(t,100 if pair[n]==state else 0) for t,pair in EYE_POSES]
        # Eye size includes the space up to the eyebrow. Scale the far
        # expression on the face plane rather than squeezing the head.
        def eye_size(p):
            hw,hh=HEAD[p][2:4]
            width=34 if state!='happy' else 39
            if state=='wide': width=22 if n==0 else 31
            if p=='run': width=8 if state=='wide' and n==0 else 32
            height=48 if state=='open' else (47 if state=='wide' else 43)
            return (100*width/w*284/hw,100*height/h*298/hh)
        position=phased(lambda p:head_space(p,*FACE[p][n]))
        scales=phased(eye_size)
        if state=='wide':
            # Place both pupils inside the turned cheek before changing the
            # drawing. The far eye progressively widens as it clears the nose.
            eye=(62,148) if n==0 else (106,149)
            position.append((21,*head_space('run',*eye)))
            width,height=eye_size('stop')
            scales.append((21,width*(.78 if n==0 else 1),height*.97))
        if state=='open' and n==1:
            position.append((20,*head_space('run',90,148)))
        art(name,(w*.50,h*(.78 if state!='happy' else .85)),xy(sorted(position)),'head',
            scale=size(sorted(scales)),opacity=holds(visibility))

# Re-project the atlas laugh into profile. The jaw and tongue keep the atlas
# curves. One projecting upper lip covers the second lobe and central nose.
# Coordinates in this registration patch start at sheet (23,136).
laugh = parts['muzzle-laugh'][2]
jaw = deepcopy(laugh[:-1])
jaw_open=[(0,37),(5,32),(9,35),(12,37),(16,32),(19,37),(21,34)]
jaw_tr={'ty':'tr','a':prop([0,62]),'p':prop([-7.2,28]),'s':size([(t,27,v) for t,v in jaw_open]),
        'r':prop(0),'o':prop(100),'sk':prop(0),'sa':prop(0)}
profile = [
    ink_path('M5 11 C6 8 11 7 15 8 C18 9 16 12 11 13 C8 14 5 13 5 11Z'),
    ink_path('M3 20 C2 25 5 28 9 28 C16 29 22 27 24 23 Q26 20 27 23 C26 30 21 33 12 33 C4 33 0 29 0 24Z'),
    ink_path('M22 2 C16 5 10 4 7 8 C5 10 7 11 5 14 C1 20 2 26 6 28 C12 31 21 29 24 24 C30 21 32 17 31 12Z','#ffd8b5'),
    {'ty':'gr','it':[*jaw,jaw_tr]},
]
sx=284/HEAD['run'][2]; sy=298/HEAD['run'][3]
layer('muzzle-profile-smile',profile,(0,0),[*head_space('run',23,136),0],
      scale=(sx*100,sy*100,100),rot=-2,parent='head',ip=0,op=21)
for exp,on in {'o':[(0,0),(21,100),(31,0)],'laugh':[(0,0),(31,100),(54,0),(62,100)],
               'smirk':[(0,0),(58,100),(62,0)],'smile':[(0,0),(54,100),(58,0)]}.items():
    name='muzzle-'+exp
    w,h,_=parts[name]
    def mouth_size(p):
        width,height=(48,53) if exp=='o' else (62,52)
        if p in ('out','back'): width,height=56,52
        return (100*width/w*284/HEAD[p][2],100*height/h*298/HEAD[p][3])
    art(name,(w*.5,h*.5),stop_muzzle() if exp=='o' else feature_pos(2),'head',
        scale=size(phased(mouth_size)),opacity=holds(on))
for i in range(2):
    cheeks=phased(lambda p:head_space(p,*FACE[p][3+i]))
    cheeks.append((21,*head_space('run',*((51,167) if i==0 else (111,170)))))
    layer('cheek-'+str(i+1),[group([ellipse(0,0,20,15)],'#ffa28c')],(0,0),xy(sorted(cheeks)),
          parent='head',opacity=holds([(0,0),(21,100)]) if i==0 else 100,
          scale=size([(21,62,80),(27,100,100)]) if i==0 else (100,100,100))

head_r=anim([(0,1),(4,4),(8,-2),(12,2),(16,4),(20,-2),(24,13),(27,9),(30,9),
             (34,10),(38,14),(42,13),(46,16),(49,13),(52,8),(55,1),(58,-8),
             (62,-13),(65,-10),(68,-6),(72,-9),(74,-6)])
# Keep the leading edge of the muzzle in the same continuous ink silhouette
# as the face. The three-quarter skull takes over as the far eye comes into view.
profile_skull,padding=profile_head(lambda x,y:head_space('run',x,y))
def skull_group(shapes,pad,visible):
    for g in shapes:
        paths=[s['ks']['k']['v'] for s in g['it'] if s['ty']=='sh']
        vertices=[v for path in paths for v in path]
        if vertices:
            xs,ys=zip(*vertices)
            if 68+pad[0] < min(xs)<95+pad[0] and 180+pad[0]<max(xs)<220+pad[0] and max(ys)<130+pad[1]:
                g['it'][-1]['p']=prop([-16 if pad[0] else 0,-23])
    return {'ty':'gr','it':[*shapes,{'ty':'tr','a':prop(list(pad)),'p':prop([0,0]),
        'r':prop(0),'s':prop([100,100]),'o':holds(visible),'sk':prop(0),'sa':prop(0)}]}
skulls=[skull_group(profile_skull,padding,[(0,100),(21,0)]),
        skull_group(parts['head'][2],(0,0),[(0,0),(21,100)])]
layer('head',skulls,(142,255),xy(phased(head_joint)),parent='body',
    scale=size(phased(lambda p:(100*HEAD[p][2]/284,100*HEAD[p][3]/298))),rot=head_r)

# A pin and a tip per ear. The tip lags; the base stays buried in the crown.
EARS={
    'run':(((135,95),(187,65)),((148,124),(214,101))),
    'stop':(((359,101),(414,54)),((427,137),(472,77))),
    'wave':(((639,100),(636,39)),((715,124),(750,65))),
    'gather':(((643,108),(635,44)),((718,124),(751,65))),
    'front':(((649,114),(630,50)),((724,114),(750,49))),
    'step':(((655,109),(623,54)),((730,98),(744,38))),
    'out':(((952,117),(913,71)),((1010,87),(984,37))),
    'back':(((950,120),(904,82)),((1014,102),(995,42))),
}
for index,side in enumerate(['left','right']):
    joint=(82,144) if index==0 else (41,145)
    tip=(54,5) if index==0 else (69,5)
    vx,vy=tip[0]-joint[0],tip[1]-joint[1]
    def ear_fit(p):
        pin,end=EARS[p][index]
        px,py=head_space(p,*pin); ex,ey=head_space(p,*end)
        ex-=px; ey-=py
        k=math.hypot(ex,ey)/math.hypot(vx,vy)
        ang=math.degrees(math.atan2(ey,ex)-math.atan2(vy,vx))
        return (px,py,k*100,(ang+180)%360-180)
    positions=xy(phased(lambda p:ear_fit(p)[:2]))
    scales=size(phased(lambda p:(ear_fit(p)[2]*(.63 if p=='run' and index==0 else .78),ear_fit(p)[2])))
    angles=[(min(t+(1 if 0<t<74 else 0),74),round(ear_fit(p)[3],2)) for t,p in PHASE]
    for t,offset in [(4,7),(8,-4),(13,4),(16,8)]:
        angles.append((t,round(ear_fit('run')[3]+offset,2)))
    art('ear-'+side,joint,positions,'head',scale=scales,rot=anim(sorted(angles)))

# The scarf is a cloth triangle draped from an oblique neckline. Three
# atlas pins keep the lettering and long corner in the plane of the cloth.
SCARF={
    'run':((65,206),(164,193),(92,266)), 'stop':((323,214),(430,205),(350,275)),
    'wave':((611,183),(715,193),(631,263)), 'gather':((620,192),(720,198),(647,267)),
    'front':((635,194),(732,194),(678,267)), 'step':((656,193),(747,179),(718,259)),
    'out':((933,184),(1039,186),(1012,250)), 'back':((938,189),(1040,195),(1007,256))
}
def scarf_fit(p):
    l,r,tip=SCARF[p]
    cx,cy=(l[0]+r[0])/2,(l[1]+r[1])/2
    a=math.degrees(math.atan2(r[1]-l[1],r[0]-l[0]))
    dx,dy=rotate((tip[0]-cx,tip[1]-cy),-a)
    return (local(p,cx,cy),a,math.dist(l,r)/252*100,dy/180*100,
            -math.degrees(math.atan2(dx,dy)))
cloth_transform={'ty':'tr','a':prop([133,9]),'p':prop([0,0]),
    's':size(phased(lambda p:scarf_fit(p)[2:4])),'sk':anim([(t,scarf_fit(p)[4]) for t,p in PHASE]),
    'sa':prop(0),'o':prop(100),'r':prop(0)}
cloth_angles=[(t,scarf_fit(p)[1]) for t,p in PHASE]
cloth_angles.extend([(4,-12),(9,-4),(15,-12),(24,-13),(33,-1),(40,8),(46,4),(60,3)])
# Anchor the print independently at the centre of the visible triangle; the
# long trailing corner of the cloth can shear much more than its lettering.
PRINT={'run':(99,234),'stop':(357,245),'wave':(647,228),'gather':(661,236),
       'front':(680,235),'step':(712,227),'out':(1007,217),'back':(1001,225)}
cloth=[];letters=[]
for g in parts['bandana'][2]:
    fill=next(s['c']['k'] for s in g['it'] if s['ty']=='fl')
    (letters if min(fill)>.94 else cloth).append(g)
def print_pos(p):
    x,y=local(p,*PRINT[p]); (cx,cy),a,*_=scarf_fit(p)
    return rotate((x-cx,y-cy),-a)
print_tr={'ty':'tr','a':prop([133,93]),'p':xy(phased(print_pos)),'s':prop([41,35]),
          'r':prop(0),'o':prop(100),'sk':prop(0),'sa':prop(0)}
layer('bandana',[{'ty':'gr','it':[*letters,print_tr]},
                 {'ty':'gr','it':[*cloth,cloth_transform]}],(0,0),
      xy(phased(lambda p:scarf_fit(p)[0])),rot=anim(sorted(cloth_angles)),parent='body')

# Joint position and centre of the dark hoof in each drawing. The four
# pins pass each other in depth during the turn, without mirroring a leg.
LEGS={
 'run':[(107,251,65,301),(80,244,37,275),(182,243,230,273),(147,261,178,294)],
 'stop':[(370,256,346,315),(329,257,304,313),(441,250,404,315),(407,253,402,311)],
 'wave':[(618,221,573,178),(662,254,634,316),(733,253,736,315),(692,260,690,314)],
 'gather':[(637,222,610,205),(665,255,641,316),(733,254,735,315),(692,258,691,315)],
 'front':[(665,243,648,288),(702,253,680,314),(714,254,732,313),(668,253,664,312)],
 'step':[(713,232,754,254),(685,244,700,304),(659,256,647,309),(642,253,628,295)],
 'out':[(1006,226,1057,260),(980,234,997,274),(952,252,905,311),(911,248,867,296)],
 'back':[(1007,231,1054,268),(978,237,1006,281),(951,254,907,312),(910,250,867,296)],
}
LEG_NAMES=['leg-front-near','leg-front-far','leg-hind-near','leg-hind-far']
HOOF=[(62.1,167.6),(56.2,170.8),(50.9,171.2),(76.1,170.9)]
# The front feet land first, sweep back under the advancing shoulders,
# and release. The hind pair gathers, bears the load and then pushes off.
# Each row gives four hoof centres in storyboard coordinates.
ENTRY_FEET={
    0: [(66,299),(39,276),(228,277),(183,288)],
    3: [(49,316),(32,302),(179,288),(143,286)],
    5: [(78,318),(61,317),(145,313),(125,297)],
    7: [(124,301),(100,313),(163,315),(145,317)],
    9: [(110,280),(84,275),(224,295),(187,303)],
    12:[(65,301),(37,275),(230,273),(178,294)],
    15:[(55,315),(35,302),(171,291),(140,289)],
    16:[(70,318),(50,314),(150,307),(123,297)],
    18:[(119,303),(102,313),(166,317),(143,315)],
    20:[(81,295),(47,278),(221,285),(180,301)],
    21:[(65,307),(35,302),(214,291),(166,304)],
}
# Rightward lead. The far forehoof folds behind the near one, then
# touches down first. The near forehoof takes the weight a beat later.
# X is relative to the actor, Y is relative to the storyboard ground.
EXIT_FEET={
    58:[(66,-58),(17,-29),(-39,-7),(-62,-18)],
    60:[(85,-67),(29,-49),(-47,-9),(-79,-21)],
    62:[(94,-61),(33,-47),(-60,-9),(-98,-24)],
    64:[(98,-34),(37,-7),(-63,-23),(-77,-33)],
    65:[(85,-18),(14,-3),(-41,-27),(-54,-38)],
    66:[(73,-5),(-13,-5),(-22,-36),(-40,-30)],
    67:[(42,-4),(-25,-19),(-9,-17),(-28,-13)],
    68:[(13,-8),(-12,-40),(-22,-7),(-50,-8)],
    69:[(10,-30),(18,-55),(-42,-7),(-74,-14)],
    71:[(68,-64),(38,-45),(-65,-23),(-93,-33)],
    73:[(97,-45),(45,-17),(-70,-28),(-78,-39)],
    74:[(96,-26),(27,-6),(-51,-32),(-63,-39)],
}
# The scapula slides forward on the reach and drops over a planted foot.
# This keeps the forelegs at a plausible length throughout weight transfer.
EXIT_SHOULDERS={
    58:((30,-82),(0,-76)),60:((35,-89),(13,-82)),62:((38,-89),(21,-79)),
    64:((47,-85),(25,-70)),65:((50,-78),(25,-67)),66:((49,-73),(19,-69)),
    67:((44,-71),(15,-71)),68:((36,-72),(11,-76)),69:((33,-79),(12,-80)),
    71:((34,-89),(18,-80)),73:((42,-88),(25,-74)),74:((48,-84),(25,-68)),
}
LEG_PHASE=[*((t,'run') for t in ENTRY_FEET),(24,'stop'),(27,'stop'),(30,'stop'),
           (36,'wave'),(39,'wave'),(42,'wave'),(45,'wave'),(48,'wave'),(50,'wave'),
           (52,'gather'),(55,'front'),*((t,'step' if t<62 else 'out' if t<67 else 'back')
                                        for t in EXIT_FEET)]
def folded_foreleg(length,sx,rest_length,ankle):
    """Find the wrist angle that puts a two-bone foreleg at the desired reach."""
    ux,uy=ankle
    sy=rest_length/uy
    def end(angle):
        lx,ly=rotate((ux*.5,uy*.5),angle)
        return ux*.5+lx,uy*.5+ly
    def reach(angle):
        x,y=end(angle)
        return math.hypot(x*sx,y*sy)
    lo,hi=0.,118.
    for _ in range(18):
        mid=(lo+hi)*.5
        if reach(mid)>length:
            lo=mid
        else:
            hi=mid
    bend=round((lo+hi)*.5,1)
    x,y=end(bend)
    sy=math.sqrt(max(1,length*length-(x*sx)**2))/y
    return bend,sy,(x*sx,y*sy)

def flex_paths(groups,wrist,bends):
    """Bend the fleece continuously across the wrist; keep the hoof rigid."""
    wx,wy=wrist
    # A planted, straight leg often holds through several travel keys.
    # Store just the two ends of each constant drawing.
    bends=[key for i,key in enumerate(bends)
           if i==0 or i==len(bends)-1 or bends[i-1][1]!=key[1] or bends[i+1][1]!=key[1]]
    for g in groups:
        for item in g['it']:
            if item['ty']!='sh':continue
            base=item['ks']['k']
            if max(y for x,y in base['v'])<wy-20:continue
            def drawing(degrees):
                if degrees==0:return base
                def point(x,y):
                    u=min(1,max(0,(y-wy+20)/40))
                    weight=u*u*(3-2*u)
                    dx,dy=rotate((x-wx,y-wy),degrees*weight)
                    return wx+dx,wy+dy
                pts=[point(x,y) for x,y in base['v']]
                result={'v':[[round(x),round(y)] for x,y in pts],'c':base['c']}
                for key in ('i','o'):
                    result[key]=[]
                    for (x,y),(dx,dy),(px,py) in zip(base['v'],base[key],pts):
                        cx,cy=point(x+dx,y+dy)
                        result[key].append([round(cx-px),round(cy-py)])
                return result
            item['ks']=anim([(t,[drawing(bend)]) for t,bend in bends])

leg_ink=[]
def limb(index):
    name=LEG_NAMES[index]
    w,h,artwork=parts[name]
    ax,ay=w*.5,43
    hx,hy=HOOF[index]
    positions=[];sizes=[];angles=[];skews=[]
    bends=[(55,0)]
    for t,p in LEG_PHASE:
        x,y,foot_x,foot_y=LEGS[p][index]
        if p=='run':
            foot_x,foot_y=ENTRY_FEET[t][index]
        elif t in EXIT_FEET:
            foot_x,foot_y=EXIT_FEET[t][index]
            foot_x+=REF_X[p]
            foot_y+=320
            if index<2:
                x,y=EXIT_SHOULDERS[t][index]
                x+=REF_X[p]; y+=320
        if p=='wave' and index==0:
            dx,dy={36:(-4,8),39:(11,-14),42:(0,0),45:(11,-14),
                   48:(-4,6),50:(0,0)}[t]
            foot_x+=dx;foot_y+=dy
        width=([44,39,49,40] if p in ('run','out','back') else [42,49,52,42])[index]
        if p=='wave' and index==0:width=43
        sx=width/w
        dx,dy=foot_x-x,foot_y-y
        ox=(hx-ax)*sx
        # Shear into the skid so the soles stay flat on the floor. Ease out
        # of the shear into a bent raised shoulder for the greeting.
        planted=p=='stop' or (p in ('wave','gather','front') and index!=0)
        if planted:
            angle=2 if index==1 and p!='stop' else 0
            tx,ty=rotate((dx,dy),-angle)
            sy=ty/(hy-ay)
            skew=-math.degrees(math.atan2(tx-ox,ty))
        elif t in EXIT_FEET and index<2:
            bend,sy,(ex,ey)=folded_foreleg(math.hypot(dx,dy),sx,66 if index==0 else 60,(hx-ax,hy-ay))
            bends.append((t,bend))
            angle=math.degrees(math.atan2(dy,dx)-math.atan2(ey,ex))
            skew=0
        else:
            sy=math.sqrt(max(1,dx*dx+dy*dy-ox*ox))/(hy-ay)
            angle=math.degrees(math.atan2(dy,dx)-math.atan2((hy-ay)*sy,ox))
            skew=0
        # Follow the short arc across the +/-180 degree boundary.
        if angles:
            while angle-angles[-1][1]>180:angle-=360
            while angle-angles[-1][1]<-180:angle+=360
        positions.append((t,*local(p,x,y)))
        sizes.append((t,round(100*sx,2),round(100*sy,2)))
        angles.append((t,round(angle,2)))
        # This transform precedes the layer scale, so convert the shear
        # from board units into the source leg's coordinate system.
        source_skew=math.degrees(math.atan(math.tan(math.radians(skew))*sy/sx))
        skews.append((t,round(source_skew,2)))
    inner={'ty':'tr','p':prop([ax,ay]),'a':prop([ax,ay]),'s':prop([100,100]),'r':prop(0),
           'sk':anim(skews),'sa':prop(0),'o':prop(100)}
    wrist=((ax+hx)/2,(ay+hy)/2)
    # Keep the planted, camera-facing leg over the chest during the wave.
    # As Alpi pivots it becomes the far foreleg, painted behind the torso.
    front_art=deepcopy(artwork) if index==1 else artwork
    if index<2:flex_paths(artwork,wrist,bends)
    wrapper={'ty':'gr','it':[*front_art,inner]}
    l=layer(name,[wrapper],(ax,ay),xy(positions),size(sizes),anim(angles),parent='body')
    if index!=3:
        ink=joint_underpainting(name)
        if index<2:flex_paths([ink],wrist,bends)
        rear=[ink,inner]
        if index==1:
            l['op']=56
            depth_switch={'ty':'tr','p':prop([0,0]),'a':prop([0,0]),'s':prop([100,100]),
                         'r':prop(0),'o':holds([(0,0),(56,100)]),'sk':prop(0),'sa':prop(0)}
            rear.insert(0,{'ty':'gr','it':[*artwork,depth_switch]})
        leg_ink.append({'ty':'gr','it':[{'ty':'gr','it':rear},
                       {'ty':'tr',**l['ks'],'sk':prop(0),'sa':prop(0)}]})
for index in (0,2,1):limb(index)

# The torso turns behind the chest. It keeps its depth through the front
# drawing. Only its wool markings change handedness there; head, feet,
# scarf and tail all have continuous, independent screen-space arcs.
TORSO={'run':(137,241,151,89,-9),'stop':(390,255,157,89,-11),
       'wave':(680,244,151,98,-2),'gather':(683,246,143,98,0),
       'front':(685,246,120,97,0),'step':(688,241,136,96,4),
       'out':(954,236,158,89,12),'back':(956,241,154,91,6)}
body_src,body_alpha=body_between_hips()
# In the front view, project the asymmetrical lower edge to a centred
# cross-section. Its silhouette registers on both sides of the mirror key.
def frontal_body():
    alpha=body_alpha
    cx=[]
    for y in range(alpha.height):
        box=alpha.crop((0,y,alpha.width,y+1)).getbbox()
        cx.append((box[0]+box[2])/2 if box else 165.5)
    def center(y):
        j=max(0,min(len(cx)-1,round(y)))
        return sum(cx[max(0,j-3):j+4])/len(cx[max(0,j-3):j+4])
    def front(v):
        x,y=v
        return (round(x+165.5-center(y),1),y)
    def bend(path):
        result={'v':[front(v) for v in path['v']],'c':path['c']}
        for side in ('i','o'):
            result[side]=[]
            for (x,y),(dx,dy),(bx,by) in zip(path['v'],path[side],result['v']):
                tx,ty=front((x+dx,y+dy))
                result[side].append([round(tx-bx,1),round(ty-by,1)])
        return result
    for g in body_src:
        for item in g['it']:
            if item['ty']!='sh':continue
            side=item['ks']['k']
            centre=bend(side)
            item['ks']=anim([(51,[side]),(55,[centre]),(56,[centre]),(61,[side])])
frontal_body()
body_shape_scale=size([(t,TORSO[p][2]/331*100*(1 if t<=55 else -1),
                         TORSO[p][3]/257*100) for t,p in PHASE])
# Switch between matching frontal silhouettes, keeping full torso width.
for i,k in enumerate(body_shape_scale['k']):
    if k['t']==55:
        k['h']=1
        at56={'t':56,'s':[-k['s'][0],k['s'][1],100],
              'e':body_shape_scale['k'][i+1]['s'],'o':{'x':[.32],'y':[0]},'i':{'x':[.68],'y':[1]}}
        body_shape_scale['k'].insert(i+1,at56)
        break
torso_tr={'ty':'tr','a':prop([165.5,128.5]),'p':xy(phased(lambda p:local(p,*TORSO[p][:2]))),
          'r':anim([(t,TORSO[p][4]) for t,p in PHASE]),'s':body_shape_scale,
          'o':prop(100),'sk':prop(0),'sa':prop(0)}
def velocity_handles(track,velocities):
    # Hermite tangents in stage pixels/frame. Adjacent Beziers meet with
    # the same velocity, including when hooves load up or leave the floor.
    keys=track['k']
    for key,nxt in zip(keys,keys[1:]):
        t,end=key['t'],nxt['t']
        if t not in velocities or end not in velocities:continue
        delta=nxt['s'][0]-key['s'][0]
        if delta==0:continue
        dt=end-t
        key['o']={'x':[1/3],'y':[round(velocities[t]*dt/(3*delta),4)]}
        key['i']={'x':[2/3],'y':[round(1-velocities[end]*dt/(3*delta),4)]}

x_track=anim([(0,1840),(3,1685),(5,1620),(7,1517),(10,1325),(12,1230),
              (15,1127),(16,1100),(18,1007),(21,873),(27,784),(31,791),(36,801),
              (49,802),(52,798),(55,796),(58,818),(62,941),(74,1886)])
velocity_handles(x_track,{0:-52,3:-48,5:-18,7:-75,10:-55,12:-40,15:-35,16:-19,
                          18:-66,21:-32,27:0,55:0,58:18,62:54,74:98})
root_y=anim([(0,668),(3,686),(4,689),(5,700),(7,697),(10,650),(12,655),(15,690),
             (16,699),(18,692),(19,682),(21,700),(24,709),(27,706),(30,707),
             (34,708),(38,706),(42,706),(46,703),(49,704),(52,705),(55,716),
             (58,701),(62,689),(64,699),(65,703),(66,703),(67,704),(68,708),(69,700),
             (71,675),(74,708)])
velocity_handles(root_y,{0:6,3:4,4:5,5:6,7:-16,10:-2,12:8,15:10,16:3,18:-10,19:0,21:8,24:0})
stretch=size([(0,207,205),(3,207,210),(5,224,191),(7,201,218),(10,210,210),(12,210,207),
              (15,210,207),(16,224,192),(18,202,218),(20,208,205),(21,207,208),
              (24,216,199),(27,208,208),(30,210,206),(34,207,210),(38,208,208),
              (49,208,208),(53,211,202),(55,213,199),(58,205,211),(62,208,208),
              (65,215,202),(67,219,198),(69,204,214),(71,207,211),(74,208,206)])
layer('body',[{'ty':'gr','it':[*body_src,torso_tr]},*leg_ink],(0,0),
      {'s':True,'x':x_track,'y':root_y},scale=stretch,
      rot=anim([(0,0),(3,-2),(5,2),(7,3),(10,-2),(12,0),(15,-2),(16,2),(18,3),(21,0)]))
limb(3)

TAIL={'run':(190,219,49,49,-8),'stop':(456,239,56,55,1),'wave':(733,235,54,56,0),
      'gather':(727,237,54,55,2),'front':(689,230,50,55,8),'step':(648,223,52,54,-8),
      'out':(903,219,54,55,-12),'back':(907,224,55,55,-10)}
def tail_pin(p):
    x,y,w,h,a=TAIL[p]
    # The pin crosses behind the back; the pom appears on the other side.
    return local(p,x,y)
# Use the centre as an art offset from its base, following the sweep in depth.
tail_shapes=parts['tail'][2]
offset=xy([(0,17,-12),(27,20,-14),(49,19,-13),(55,0,-15),(58,-14,-15),(62,-15,-17),(74,-16,-15)])
tail_group={'ty':'tr','p':offset,'a':prop([70,72]),'s':size(phased(
    lambda p:(100*TAIL[p][2]/141,100*TAIL[p][3]/145))),'r':prop(0),'o':prop(100),'sk':prop(0),'sa':prop(0)}
layer('tail',[{'ty':'gr','it':[*tail_shapes,tail_group]}],(0,0),xy(phased(tail_pin)),
      rot=anim([(0,-7),(5,9),(10,-10),(14,-2),(19,10),(24,-17),(29,5),(37,-5),
                (48,2),(52,7),(56,14),(60,-8),(64,-12),(69,6),(74,-8)]),parent='body')

def accent(name,d,x,y,parent=None,ip=0,op=75,**kw):
    return layer(name,[ink_path(d)],(0,0),[x,y,0],parent=parent,ip=ip,op=op,**kw)

for i,(x,y,length) in enumerate([(76,-166,50),(63,-154,49),(70,-141,29)]):
    accent('speed-in-'+str(i),f'M0 0 Q6 -2 {length} -1 Q{length+2} 0 {length} 1 Q1 3 0 1Z',
           x,y,'body',op=22,opacity=anim([(0,0),(4,100),(19,100),(22,0)]))
for i,(x,y,length) in enumerate([(-150,-71,47),(-142,-60,37)]):
    accent('speed-out-'+str(i),f'M0 0 Q8 -3 {length} -2 Q{length+2} 0 {length} 1 Q2 3 0 1Z',
           x,y,'body',ip=58,op=73,opacity=anim([(58,0),(61,100),(70,100),(73,0)]))
for name,marks,start,end,peaks in [
    ('greeting',[(-128,-165,-65),(-122,-175,-39),(-112,-183,-17)],36,52,
     [(36,0),(39,100),(42,90),(44,20),(46,100),(49,85),(52,0)]),
    ('surprise',[(-99,-207,-82),(-93,-225,-49),(-82,-237,-32)],21,32,
     [(21,0),(24,100),(28,100),(32,0)])]:
    for i,(x,y,a) in enumerate(marks):
        accent(name+str(i),'M-2 0 Q-3 -5 -2 -15 Q0 -19 2 -15 L2 0 Q0 3 -2 0Z',
               x,y,'body',ip=start,op=end,rot=a,opacity=anim(peaks))
def dust(name,base_x,start,peak,end,sign):
    # A single hand-drawn scalloped silhouette plus a drifting fleck and wake.
    outline='M2 -3 C13 -7 22 -10 32 -16 C23 -35 44 -47 59 -38 C56 -71 103 -78 111 -48 C134 -52 146 -26 128 -16 C138 1 109 9 93 -2 C80 8 66 6 56 0 C36 3 20 3 2 2Z'
    shapes=[group(read_path('M28 -9 Q51 -20 63 -15 Q50 -16 37 -8Z'),'#edc29f'),
            group(read_path(outline),'#fff4e7')]
    fill=shapes[-1]['it']
    fill.insert(-2,{'ty':'st','c':prop(color('#51301b')),'o':prop(100),'w':prop(5.5),'lc':2,'lj':2})
    layer(name,shapes,(0,0),xy([(start,base_x,716),(peak,base_x+sign*18,714),
          (end,base_x+sign*48,703)]),
          scale=size([(start,10*sign,16),(peak,sign*101,84),(end,sign*124,99)]),
          opacity=anim([(start,0),(start+2,100),(peak,100),(end,0)]),ip=start,op=end)
    for i,(dx,dy) in enumerate([(131,43),(150,21)]):
        layer(name+'-fleck-'+str(i+1),[group([ellipse(0,0,6-i,4-i)],'#684128')],
              (0,0),xy([(start+1,base_x+sign*40,705),(peak,base_x+sign*dx,714-dy),
                        (end,base_x+sign*(dx+59),707-dy)]),
              opacity=anim([(start+1,0),(peak,100),(end,0)]),ip=start+1,op=end)

# Ground contact connects each skidding back hoof to its trailing puff.
for name,start,peak,end,x,y,sign in [('skid',21,27,35,819,717,1),('exit',58,63,70,790,716,-1)]:
    for i,(dx,dy,length) in enumerate([(0,0,136),(45,-8,83)]):
        accent(name+'-wake-'+str(i),f'M0 0 Q{length*.5} -4 {length} -1 Q{length+2} 1 {length} 2 Q18 4 0 1Z',
               x+sign*dx,y+dy,ip=start,op=end,
               scale=size([(start,12*sign,25),(peak,100*sign,100),(end,84*sign,50)]),
               opacity=anim([(start,0),(peak-2,100),(peak,100),(end,0)]))
dust('skid-dust',919,21,27,35,1)
dust('push-off-dust',748,57,63,71,-1)

def write():
    obj={'v':'5.7.4','fr':30,'ip':0,'op':75,'w':1600,'h':800,'nm':'Alpi · daily welcome',
         'ddd':0,'assets':[],'layers':layers}
    out=HERE/'alpi-daily-welcome.json'
    out.write_text(json.dumps(obj,ensure_ascii=False,separators=(',',':'))+'\n')
    assert out.stat().st_size < 500000
    print(f'{out.name}: {len(layers)} shape layers, {out.stat().st_size:,} bytes')

if __name__=='__main__':
    write()
