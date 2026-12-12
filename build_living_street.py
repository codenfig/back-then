import os
import bpy, math, random, runpy
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
g=runpy.run_path(str(root/'build_street.py'))
s=g['s']; cube=g['cube']; mat=g['mat']; ink=g['ink']; cam=g['cam']
rng=random.Random(21); end=s.frame_end; fps=s.render.fps
def empty(n):
 o=bpy.data.objects.new(n,None);s.collection.objects.link(o);return o
def part(p,n,loc,dim,m=ink):
 o=cube(n,loc,dim,m);o.parent=p;return o
def ball(p,n,loc,scale,m=ink):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,location=loc)
 o=bpy.context.object;o.name=n;o.scale=scale;o.data.materials.append(m);o.parent=p;return o
def linear(o):
 a=o.animation_data
 if a and a.action:
  for l in a.action.layers:
   for st in l.strips:
    for bag in st.channelbags:
     for fc in bag.fcurves:
      for k in fc.keyframe_points:k.interpolation='LINEAR'
def move(p,a,b,f1=1,f2=end):
 p.location=a;p.keyframe_insert(data_path='location',frame=f1)
 p.location=b;p.keyframe_insert(data_path='location',frame=f2);linear(p)
def person(p,scale=1):
 ball(p,'Head',(0,0,1.55),(.14,.14,.17))
 part(p,'Torso',(0,0,1.12),(.34,.23,.62))
 joints=[]
 for side in [-1,1]:
  for arm in [False,True]:
   j=empty('Arm joint' if arm else 'Leg joint');j.parent=p;j.location=(side*(.23 if arm else .10),0,1.36 if arm else .84)
   part(j,'Limb',(0,0,-.30 if arm else -.39),(.10,.12,.60 if arm else .78));joints.append((j,side,arm))
 p.scale=(scale,)*3
 return joints
def gait(joints,a,b,gesture=False):
 for j,side,arm in joints:
  for f in range(a,b+1,6):
   phase=(f-a)/fps*math.tau*1.5
   j.rotation_euler.x=side*math.sin(phase)*(.65 if not gesture else .12)
   if gesture and arm:j.rotation_euler.y=side*(1.5+.5*math.sin(phase))
   j.keyframe_insert(data_path='rotation_euler',frame=f)
# Pedestrians crossing at several blocks.
for i in range(12):
 p=empty('Crossing pedestrian');j=person(p,rng.uniform(.85,1.1))
 y=12+i*15;a=max(1,int(end*i/13));b=min(end,a+fps*12)
 side=(-1)**i;p.rotation_euler.z=-side*math.pi/2
 move(p,(side*6,y,.25),(-side*6,y,.25),a,b);gait(j,a,b)
# Window figures stand at illuminated facades, gesturing as if calling out.
for i in range(8):
 p=empty('Window caller');j=person(p,.75);side=(-1)**i
 p.location=(side*6.8,16+i*22,3.5);p.rotation_euler.z=-side*math.pi/2
 gait(j,1,end,True)
# Cats with four animated legs and raised tails.
for i in range(6):
 p=empty('Street cat');ball(p,'Cat body',(0,0,.32),(.16,.32,.15));ball(p,'Cat head',(0,.28,.42),(.13,.13,.13))
 for x in [-.08,.08]:
  part(p,'Ear',(x,.28,.55),(.07,.07,.13))
 for x in [-.10,.10]:
  for y in [-.19,.19]:
   j=empty('Cat leg joint');j.parent=p;j.location=(x,y,.28);part(j,'Paw',(0,0,-.13),(.07,.07,.26))
   a=max(1,int(end*(i+.3)/7));b=min(end,a+fps*8)
   for f in range(a,b+1,4):
    j.rotation_euler.x=math.sin((f-a)*.5+x*10+y*10)*.6;j.keyframe_insert(data_path='rotation_euler',frame=f)
 tail=part(p,'Tail',(0,-.34,.42),(.07,.07,.36));tail.rotation_euler.x=-.6
 p.rotation_euler.z=math.pi/2
 move(p,(5,25+i*28,.02),(-5,25+i*28,.02),a,b)
# Traffic, with wheels oriented along the street.
colors=[mat('Vehicle '+str(i),c) for i,c in enumerate([(.12,.03,.03),(.03,.10,.15),(.18,.15,.10)])]
def wheel(p,x,y,z,r):
 bpy.ops.mesh.primitive_torus_add(major_segments=16,minor_segments=6,location=(x,y,z),major_radius=r,minor_radius=r*.18,rotation=(0,math.pi/2,0))
 o=bpy.context.object;o.parent=p;o.data.materials.append(ink)
for i in range(12):
 p=empty('Moving car');m=colors[i%3]
 part(p,'Car body',(0,0,.55),(1.65,3.5,.65),m);part(p,'Cabin',(0,-.2,1.05),(1.4,1.8,.65),ink)
 for x in [-.8,.8]:
  for y in [-1.1,1.1]:wheel(p,x,y,.34,.28)
  part(p,'Headlight',(x*.8,1.76,.55),(.25,.05,.18),g['light'])
 side=(-1)**i;p.rotation_euler.z=0 if side==1 else math.pi
 a=1+int(i*end/15);b=min(end,a+fps*38)
 move(p,(side*2.5,-12 if side==1 else 215,0),(side*2.5,215 if side==1 else -12,0),a,b)
for i in range(8):
 p=empty('Bicycle' if i%2==0 else 'Motorcycle')
 for y in [-.65,.65]:wheel(p,0,y,.36,.30)
 part(p,'Frame',(0,0,.65),(.12,1.1,.12),colors[i%3])
 part(p,'Handlebar',(0,.55,1.02),(.55,.09,.09))
 rider=empty('Rider');rider.parent=p;rider.location=(0,-.1,.65);person(rider,.65)
 a=1+int(i*end/10);b=min(end,a+fps*65)
 move(p,(3.8,-10,0),(3.8,215,0),a,b)
# Clouds and flapping birds.
cloudmat=mat('Soft clouds',(.55,.32,.27),.25)
for i in range(10):
 p=empty('Cloud'); 
 for j in range(4):ball(p,'Cloud puff',(j*2,0,rng.uniform(-.5,.5)),(2.8,1.4,.65),cloudmat)
 move(p,(-35,i*24,19+rng.random()*5),(35,i*24,19+rng.random()*5))
for i in range(15):
 p=empty('Flying bird');ball(p,'Bird body',(0,0,0),(.08,.20,.08))
 a=1+int(i*end/18);b=min(end,a+fps*12)
 for side in [-1,1]:
  j=empty('Wing pivot');j.parent=p
  part(j,'Wing',(side*.28,0,0),(.56,.16,.035))
  for f in range(a,b+1,3):
   j.rotation_euler.y=side*math.sin((f-a)*.7)*.65;j.keyframe_insert(data_path='rotation_euler',frame=f)
 move(p,(-16,10+i*12,12+i%4),(16,22+i*12,14+i%4),a,b)
# Eight distinct shots using camera markers and continuous local movement.
cam.animation_data_clear()
times=[0,24,54,82,108,140,158,190,202.392]
shots=[((0,0,2.1),(0,22,2.1),(0,1,.02)),((4,28,2.2),(4,48,2.2),(-1,.15,.05)),((0,57,2.5),(0,66,3.2),(1,.15,.65)),((0,76,17),(0,95,15),(0,1,-.65)),((-4,102,.8),(-4,123,.8),(.65,1,.05)),((0,132,6),(0,143,5),(0,1,-.25)),((0,150,2.5),(0,175,2.5),(0,-1,.02)),((0,175,2.1),(0,185,2.1),(0,1,.04))]
for i,(start,finish,direction) in enumerate(shots):
 a=1+round(end*times[i]/times[-1]);b=min(end,round(end*times[i+1]/times[-1]))
 bpy.ops.object.camera_add(location=start);c=bpy.context.object;c.name='Shot %02d'%(i+1);c.data.lens=28;c.data.clip_end=350
 c.rotation_euler=Vector(direction).to_track_quat('-Z','Y').to_euler();move(c,start,finish,a,b)
 marker=s.timeline_markers.new(c.name,frame=a);marker.camera=c
 if i==0:s.camera=c
s.render.filepath='//living_street.mp4';s.frame_set(1)
if not os.environ.get("STREET_SKIP_INTERMEDIATE"): bpy.ops.wm.save_as_mainfile(filepath=str(root/'living_street.blend'))
