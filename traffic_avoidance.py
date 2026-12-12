"""Run after finalize_street.py. Preserve soundtrack and camera animation."""
import bpy, math, json
from pathlib import Path
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'final_street.blend'))
s=bpy.context.scene
fps=s.render.fps/s.render.fps_base
cars=sorted([o for o in s.objects if o.type=='EMPTY' and o.name.startswith('Moving car')],key=lambda o:o.name)
if not cars:raise RuntimeError('No car roots found')
# Sample original trajectories before replacing animation.
samples={o.name:[] for o in cars}
for f in range(s.frame_start,s.frame_end+1):
 s.frame_set(f)
 for o in cars:samples[o.name].append(tuple(o.location))
states=[]
for o in cars:
 path=samples[o.name];a,b=path[0],path[-1]
 direction=1 if b[1]>a[1] else -1
 start=next((i for i,p in enumerate(path) if abs(p[1]-a[1])>.001),0)
 stop=next((i for i in range(len(path)-1,-1,-1) if abs(path[i][1]-b[1])>.001),len(path)-1)
 speed=abs(b[1]-a[1])*fps/max(1,stop-start+2)
 # Queue offscreen rather than stacking cars at their original spawn.
 lane=a[0]
 rank=sum(1 for q in states if q['d']==direction and abs(q['x']-lane)<.5)
 length=4.8;width=2.0
 holder=next((c for c in o.children if c.name.startswith('car.glb instance')),None)
 if holder:
  inv=o.matrix_world.inverted_safe()
  pts=[inv@m.matrix_world@__import__('mathutils').Vector(v) for m in holder.children_recursive if m.type=='MESH' for v in m.bound_box]
  if pts:
   length=max(length,max(v.y for v in pts)-min(v.y for v in pts))
   width=max(width,max(v.x for v in pts)-min(v.x for v in pts))
 states.append(dict(o=o,d=direction,x=lane,y=direction*a[1],z=a[2],start=start,v=0,target=speed,L=length,W=width,rank=rank))
gap=2.0
for d in (-1,1):
 group=sorted([q for q in states if q['d']==d],key=lambda q:(-q['y'],q['start']))
 for i,q in enumerate(group):
  if i:
   lead=group[i-1];q['y']=min(q['y'],lead['y']-(q['L']+lead['L'])/2-gap)
for q in states:q['o'].animation_data_clear()
brakes=0;min_gap=None
dt=1/fps
for i,f in enumerate(range(s.frame_start,s.frame_end+1)):
 for d in (-1,1):
  group=sorted([q for q in states if q['d']==d],key=lambda q:-q['y'])
  lead=None
  for q in group:
   desired=q['target'] if i>=q['start'] else 0
   if lead:
    clearance=lead['y']-q['y']-(lead['L']+q['L'])/2
    # Time headway and braking-distance envelope.
    safe=max(0,clearance-gap)
    desired=min(desired, max(0,(safe+lead['v']*1.4)/1.4),math.sqrt(max(0,lead['v']**2+2*4*safe)))
   old=q['v'];v=max(0,min(old+2*dt,max(old-5*dt,desired)))
   step=v*dt
   if lead:
    step=min(step,max(0,lead['y']-q['y']-(lead['L']+q['L'])/2-gap))
   q['v']=step/dt;q['y']+=step
   if q['v']<old-.01:brakes+=1
   if lead:
    actual=lead['y']-q['y']-(lead['L']+q['L'])/2
    min_gap=actual if min_gap is None else min(min_gap,actual)
   o=q['o'];o.location=(q['x'],d*q['y'],q['z'])
   o.keyframe_insert(data_path='location',frame=f)
   lead=q
for q in states:
 for layer in q['o'].animation_data.action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(s.frame_start)
report={'cars':len(cars),'braking_frame_events':brakes,'minimum_same_direction_gap_m':min_gap,'opposing_lane_center_separation_m':min((abs(a['x']-b['x']) for a in states for b in states if a['d']!=b['d']),default=None),'limitations':['Lane following and emergency braking only; no lane changes','No pedestrian or bicycle detection','Opposing traffic clearance depends on model width and original lane geometry','Offline baked trajectories, not live rigid-body response']}
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'traffic_street.blend'),compress=True)
(root/'traffic_report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
