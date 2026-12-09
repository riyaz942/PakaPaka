"""Build Lesson Complete from the actual storyboard drawings.

Four registered drawings provide the contours, face and hoof shapes. Head and
scarf use rigid transforms. Small run-leg deformations stay in the original
stance; synchronized drawing changes occur at braking, takeoff and contact.
Requires Pillow, fonttools, vtracer==1.0.0, numpy and scipy in a tools environment.
"""
from pathlib import Path
from copy import deepcopy
import json
import math
import numpy as np
from scipy.interpolate import RBFInterpolator
from trace_storyboard import trace_poses, COLORS

HERE=Path(__file__).resolve().parent
W,H,N,FPS=800,724,120,30
HEAD=[(344,334,286,257,-4),(277,335,285,260,-6),
      (329,227,284,255,-13),(296,300,291,270,-6)]
GLINTS=[[(366,338,9,10),(450,328,6.5,7)],[(259,326,9,10),(354,309,8,8)],[],
        [(258,314,7,6),(366,292,7,6)]]
# Native drawing changes occur at fast actions, never by morphing incompatible outlines.
BODY_WINDOWS=[(0,24),(24,41),(41,63),(63,120)]
HEAD_WINDOWS=BODY_WINDOWS
LAYERS=[]


def prop(v):
    return {'a':0,'k':v}


def anim(keys,linear=False):
    out=[]
    for j,(t,v) in enumerate(keys):
        k={'t':t,'s':list(v) if isinstance(v,(list,tuple)) else [v]}
        if j<len(keys)-1:
            k.update(o={'x':[.333],'y':[.333 if linear else 0]},
                     i={'x':[.667],'y':[.667 if linear else 1]})
        out.append(k)
    return {'a':1,'k':out}


def rgb(c):
    return [round(v/255,4) for v in bytes.fromhex(c[1:])]


def transform():
    return {'ty':'tr','p':prop([0,0]),'a':prop([0,0]),'s':prop([100,100]),
            'r':prop(0),'o':prop(100),'sk':prop(0),'sa':prop(0)}


def filled(paths,color):
    return {'ty':'gr','it':[*[{'ty':'sh','ks':prop(p)} for p in paths],
                            {'ty':'fl','c':prop(rgb(color)),'o':prop(100),'r':1},transform()]}


def oval(x,y,rx,ry,color):
    return {'ty':'gr','it':[{'ty':'el','p':prop([x,y]),'s':prop([rx*2,ry*2]),'d':1},
                            {'ty':'fl','c':prop(rgb(color)),'o':prop(100),'r':1},transform()]}


def layer(name,shapes=(),*,p=(0,0,0),a=(0,0,0),s=(100,100,100),r=0,opacity=100,
          parent=None,ip=0,op=N,depth=0):
    value=lambda v:v if isinstance(v,dict) else prop(v)
    l={'ddd':0,'ind':len(LAYERS)+1,'ty':4 if shapes else 3,'nm':name,'sr':1,
       'ks':{'p':value(p),'a':prop(a),'s':value(s),'r':value(r),'o':value(opacity)},
       'ao':0,'bm':0,'ip':ip,'op':op,'st':0,'_depth':depth}
    if shapes:
        l['shapes']=list(shapes)
    if parent is not None:
        l['parent']=parent
    LAYERS.append(l)
    return l['ind']


def interp(rows,t):
    if t<=rows[0][0]:return rows[0][1:]
    if t>=rows[-1][0]:return rows[-1][1:]
    j=next(i for i in range(len(rows)-1) if t<=rows[i+1][0])
    a,b=rows[j:j+2]
    u=(t-a[0])/(b[0]-a[0])
    # Shape-preserving Hermite velocity; travel does not stop at every sample.
    def slope(i,k):
        if i in (0,len(rows)-1):return 0
        l,m,r=rows[i-1:i+2]
        v=(m[k]-l[k])/(m[0]-l[0]);w=(r[k]-m[k])/(r[0]-m[0])
        return 2*v*w/(v+w) if v*w>0 else 0
    return tuple((1+2*u)*(1-u)**2*a[k]+u*(1-u)**2*(b[0]-a[0])*slope(j,k)
                 +u*u*(3-2*u)*b[k]-u*u*(1-u)*(b[0]-a[0])*slope(j+1,k)
                 for k in range(1,len(a)))


def sampled(fn,times):
    return anim([(t,fn(t)) for t in times],linear=True)


TRAVEL=[(0,-310),(4,-208),(8,-102),(12,0),(18,94),(22,121),(27,128),(32,128),(119,128)]
TIMES=sorted(set(range(0,120,2))|{12,22,24,27,30,39,41,48,51,62,63,65,76,79,88,119})
root=layer('Alpi • floor registration',a=(0,650,0),
           p=sampled(lambda t:[round(interp(TRAVEL,t)[0],3),650,0],TIMES),
           s=anim([(0,(100,100,100)),(18,(100,100,100)),(22,(104,96,100)),
                   (28,(100,100,100)),(34,(102,98,100)),(39,(98,102,100)),
                   (41,(100,100,100)),(62,(100,100,100)),(63,(104,94,100)),
                   (68,(98,102,100)),(76,(100,100,100)),(119,(100,100,100))]))
layer('Ground shadow',[oval(0,0,190,13,'#b8a49b')],
      p=sampled(lambda t:[round(interp(TRAVEL,t)[0]+280,3),650,0],TIMES),
      s=anim([(0,(100,100,100)),(39,(100,100,100)),(51,(65,80,100)),
              (63,(100,100,100)),(119,(100,100,100))]),
      opacity=anim([(0,30),(39,30),(51,18),(63,30),(119,30)]),depth=-100)


def flight(t):
    # Takeoff at 39, apex 51, contact 63. The board's airborne drawing is the apex.
    return 99*((t-51)/12)**2


def body_x(index,t):
    if index==2:
        return interp([(41,-30),(48,0),(51,0),(60,-22),(62,-30)],t)[0]
    return 0

def body_y(index,t):
    if index==0:
        return -5*math.sin(math.pi*t/12)**2 if t<18 else 0
    if index==1:
        return interp([(24,-9),(29,0),(30,0),(33,0),(34,5),(37,-3),(40,-40)],t)[0]
    if index==2:
        return flight(t)
    return 0


# Pin the neckline, torso and each actual drawn joint before adding small motion.
CONTROLS=[[(248,423),(428,447),(354,547),(157,427),(123,518),(241,564),
           (205,563),(170,599),(144,627),(142,514),(112,546),(76,564),
           (403,523),(433,550),(463,583),(269,554),(321,594),(371,630),(149,406)],
          [],
          [(242,333),(421,349),(349,446),(176,347),(112,430),(246,483),
           (205,480),(184,505),(174,531),(135,437),(128,473),(105,503),
           (421,420),(439,439),(436,466),(278,447),(314,478),(345,505),(128,340)],
          [(212,416),(400,413),(343,530),(188,449),(123,531),(245,580),
           (232,562),(215,595),(200,630),(161,541),(157,586),(151,632),
           (401,500),(437,476),(440,426),(302,548),(299,594),(300,637),(140,445)]]


def body_field(index,t):
    base=np.array(CONTROLS[index],float)
    target=base.copy()
    if index==0:
        fade=max(0,min(1,(24-t)/6))
        for leg,j in enumerate([6,9,12,15]):
            angle=math.tau*(t-12)/12+leg*math.pi/2
            dx=12*math.sin(angle)*fade
            dy=-9*max(0,math.sin(angle))*fade
            target[j+1]+=[dx*.45,dy*.5]
            target[j+2]+=[dx,dy]
        # The registered run drawing itself is exact at frame 12.
        if t==12:target=base.copy()
        target[-1]+=[0,2*math.sin(math.tau*t/12)]
    field=RBFInterpolator(base,target,kernel='thin_plate_spline',smoothing=0)
    def rigid_hooves(points):
        result=field(points)
        for j in [8,11,14,17]:
            distance=np.linalg.norm(points-base[j],axis=1)
            weight=np.clip((48-distance)/22,0,1)
            weight=(weight*weight*(3-2*weight))[:,None]
            result=result*(1-weight)+(points+target[j]-base[j])*weight
        return result
    return rigid_hooves


def deform(groups,index,times):
    shapes=deepcopy(groups)
    fields={t:body_field(index,t) for t in times}
    for group in shapes:
        for item in group['it']:
            if item['ty']!='sh':continue
            original=item['ks']['k']
            v=np.array(original['v']);inn=v+np.array(original['i']);out=v+np.array(original['o'])
            data=np.r_[v,inn,out]
            keys=[]
            for t in times:
                vv,ii,oo=np.split(fields[t](data),3)
                path={'v':np.round(vv,1).tolist(),'i':np.round(ii-vv,1).tolist(),
                      'o':np.round(oo-vv,1).tolist(),'c':original['c']}
                keys.append((t,[path]))
            # Do not store deformed keys for contours unaffected by the motion.
            if all(k[1]==keys[0][1] for k in keys):
                item['ks']=prop(keys[0][1][0])
            else:
                item['ks']=anim(keys,linear=True)
    return shapes


poses=trace_poses()
for index,(start,end) in enumerate(BODY_WINDOWS):
    times=sorted(set(range(start,min(end,83)+1,3))|{start,min(end,83)}|
                 {t for t in [12,18,22,29,30,34,37,40,41,48,51,62,63,68,76,82] if start<=t<=end})
    position=sampled(lambda t,i=index:[round(body_x(i,t),3),round(body_y(i,t),3),0],times)
    groups=deform(poses[index]['body'],index,times) if index==0 else poses[index]['body']
    layer(f'{index+1} • storyboard body',groups,parent=root,p=position,ip=start,op=end,depth=0)
    # Actual scarf artwork and its exact original lettering share one transform.
    cloth=[filled(poses[index]['print'],'#fffefd'),*poses[index]['scarf']]
    layer(f'{index+1} • scarf and original 学ぶ',cloth,parent=root,p=position,ip=start,op=end,depth=20)

# Head and body drawings change together, keeping their traced neck seams registered.
for index,(start,end) in enumerate(HEAD_WINDOWS):
    cx,cy,w,h,angle=HEAD[index]
    times=sorted({start,end}|set(range(start,end+1,2))|{12,30,51,88,119})
    times=[t for t in times if start<=t<=end]
    groups=[*[oval(x,y,rx,ry,'#fffefd') for x,y,rx,ry in GLINTS[index]],*poses[index]['head']]
    layer(f'{index+1} • storyboard head and expression',groups,parent=root,
          a=(cx,cy,0),p=sampled(lambda t,i=index:[round(cx+body_x(i,t),3),
                                              round(cy+body_y(i,t),3),0],times),
          ip=start,op=end,depth=40)

# The storyboard's speed marks stay separate from the character artwork.
from trace_storyboard import LottiePen, parse_path
for index,(start,end,marks) in enumerate([
    (0,24,['M28 406 Q52 395 78 393','M54 379 Q78 372 100 371','M28 433 Q54 427 71 426']),
    (24,35,['M31 618 Q57 613 90 612','M52 594 L98 591','M65 639 L109 637'])
]):
    for number,d in enumerate(marks):
        pen=LottiePen();parse_path(d,pen)
        g=filled(pen.paths,COLORS[0])
        g['it'][-2]={'ty':'st','c':prop(rgb(COLORS[0])),'o':prop(100),'w':prop(4.2),'lc':2,'lj':2}
        layer(f'Speed marks {index+1}.{number+1}',[g],parent=root,ip=start,op=end,depth=-20,
              opacity=anim([(start,100),(end-4,100),(end,0)]))

LAYERS.sort(key=lambda l:l['_depth'],reverse=True)
for entry in LAYERS:del entry['_depth']
clip={'v':'5.7.4','fr':FPS,'ip':0,'op':N,'w':W,'h':H,'nm':'Alpi • Lesson Complete • storyboard redraw',
      'ddd':0,'assets':[],'layers':LAYERS,
      'markers':[{'tm':t,'cm':name,'dr':0} for t,name in
                 [(12,'storyboard 1 • run'),(30,'storyboard 2 • crouch'),
                  (51,'storyboard 3 • hop'),(63,'landing contact'),(88,'storyboard 4 • final')]]}
out=HERE/'alpi-lesson-complete.json'
out.write_text(json.dumps(clip,ensure_ascii=False,separators=(',',':'))+'\n')
print(f'{out.name}: {len(LAYERS)} layers, {N/FPS:.1f}s, {out.stat().st_size:,} bytes')
assert all(l['ty'] in (3,4) for l in LAYERS)
