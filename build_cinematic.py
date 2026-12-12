"""Run with Blender 4.5: blender -b --python-exit-code 1 --python build_cinematic.py"""
import bpy, math, runpy
from pathlib import Path
from mathutils import Vector
ROOT=Path(__file__).resolve().parent
# Reuse the original sets and soundtrack.
g=runpy.run_path(str(ROOT/'build.py'))
s=g['s']; cam=g['cam']; ink=g['ink']; oval=g['oval']; line=g['line']; empty=g['empty']
fps=s.render.fps
seq=s.sequence_editor
sound=next((x for x in seq.strips if x.type=='SOUND'),None)
if sound: s.frame_end=int(sound.frame_final_end)-1
# Blender 4.5 layered actions: explicitly access the assigned slot.
def curves(id):
 a=id.animation_data
 if not a or not a.action: return []
 if hasattr(a.action,'layers') and len(a.action.layers):
  return [f for l in a.action.layers for st in l.strips for bag in st.channelbags if bag.slot_handle==a.action_slot.handle for f in bag.fcurves]
 return list(getattr(a.action,'fcurves',[]))
for f in curves(cam):
 for k in f.keyframe_points: k.interpolation='CONSTANT'
# Articulated cutout limbs, preserving the original character design.
def pivot(obj, parent, x,y):
 p=empty(obj.name+' joint');p.parent=parent;p.location=(x,y,0)
 obj.parent=p;obj.location=(-x,-y,0)
 return p
for p in list(s.objects):
 if not (p.name.startswith('Younger self') or p.name.startswith('Older self')): continue
 idx=next((i for i,(name,*_) in enumerate(g['scenes']) if name in p.name),6)
 _,start,end,_=g['scenes'][idx]
 a=round(start*fps)+1;b=min(s.frame_end,round(end*fps))
 walking=idx in (0,4)
 limbs=[o for o in list(p.children) if o.name.startswith(('Sleeve','Leg','Sneaker'))]
 for o in limbs:
  if o.name.startswith('Sneaker'): continue
  side=1 if sum(v.co.x for v in o.data.vertices)>0 else -1
  arm=o.name.startswith('Sleeve')
  j=pivot(o,p,side*(.34 if arm else .23),1.9 if arm else 1.12)
  if not arm:
   for shoe in limbs:
    if shoe.name.startswith('Sneaker') and (sum(v.co.x for v in shoe.data.vertices)>0)==(side>0):
     shoe.parent=j;shoe.location=(-side*.23,-1.12,0)
  for frame in range(a,b+1,6 if walking else 24):
   phase=(frame-a)/fps*math.tau*(1.4 if walking else .23)
   j.rotation_euler.z=side*math.sin(phase)*(.35 if walking else .045)*(1 if arm else -1)
   j.keyframe_insert(data_path='rotation_euler',frame=frame)
 # subtle body movement without replacing horizontal travel
 for frame in range(a,b+1,6 if walking else 24):
  p.location.y=-2.3+(.045 if walking else .018)*math.sin((frame-a)/fps*math.tau*(2.8 if walking else .3))
  p.keyframe_insert(data_path='location',index=1,frame=frame)
# Animated clock hand
for o in list(s.objects):
 if o.name.startswith('Clock hand'):
  root=o.parent
  j=pivot(o,root,2.8,1.1)
  for frame,angle in [(82*fps+1,0),(108*fps,-math.tau*(2 if o.name=='Clock hand' else .5))]:
   j.rotation_euler.z=angle;j.keyframe_insert(data_path='rotation_euler',frame=frame)
  for f in curves(j):
   for k in f.keyframe_points:k.interpolation='LINEAR'
# Drifting leaves and clouds using local geometry.
import random
rng=random.Random(42)
for i,(name,start,end,color) in enumerate(g['scenes']):
 root=bpy.data.objects.get(name)
 if not root:continue
 a=round(start*fps)+1;b=min(s.frame_end,round(end*fps))
 for n in range(5):
  cloud=oval('Drifting cloud',rng.uniform(-7,5),rng.uniform(2.5,4),rng.uniform(.7,1.8),.12,g['mid'],-1.5,root)
  cloud.location.x=-1;cloud.keyframe_insert(data_path='location',frame=a)
  cloud.location.x=2;cloud.keyframe_insert(data_path='location',frame=b)
 if i==1:
  for n in range(24):
   leaf=oval('Falling leaf',0,0,.07,.035,ink,2,root)
   x=rng.uniform(-7,7);y=rng.uniform(0,4)
   leaf.location=(x,y,0);leaf.keyframe_insert(data_path='location',frame=a)
   leaf.location=(x+1.4,y-4,0);leaf.keyframe_insert(data_path='location',frame=b)
# Camera fade using animated black plane parented to camera.
fade=g['rect']('Fade overlay',-20,-20,40,40,ink,0,cam)
fade.location.z=-1
# Scale from zero to cover camera at end.
for frame,scale in [(1,0),(max(1,s.frame_end-72),0),(s.frame_end,1)]:
 fade.scale=(scale,scale,1);fade.keyframe_insert(data_path='scale',frame=frame)
s.render.filepath=str(ROOT/'cinematic_video.mp4')
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'cinematic_video.blend'))
print('Cinematic project saved. Optional installed add-ons are not invoked: no rig or mocap assets were supplied.')
