import bpy, math, json
from pathlib import Path
from mathutils import Vector, Quaternion
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'city_ride.blend'))
s=bpy.context.scene
bike=bpy.data.objects['Lead singer motorcycle']
first,last=s.frame_start,s.frame_end
fps=s.render.fps/s.render.fps_base
print('Calculating banking directly from animation curves',flush=True)
action=bike.animation_data.action
slot=bike.animation_data.action_slot
curves={}
for layer in action.layers:
 for strip in layer.strips:
  for bag in strip.channelbags:
   if bag.slot_handle==slot.handle:
    for fc in bag.fcurves:curves[(fc.data_path,fc.array_index)]=fc
def sample(path,n,f):
 return [curves[(path,i)].evaluate(f) for i in range(n)]
poses=[(Vector(sample('location',3,f)),Quaternion(sample('rotation_quaternion',4,f))) for f in range(first,last+1)]
values=[]
for i,(p,q) in enumerate(poses):
 a=poses[max(0,i-4)][1]@Vector((0,1,0))
 b=poses[min(len(poses)-1,i+4)][1]@Vector((0,1,0))
 yaw=math.atan2(a.cross(b).z,a.dot(b))
 speed=(poses[min(len(poses)-1,i+1)][0]-poses[max(0,i-1)][0]).length*fps/2
 rate=yaw*fps/max(1,min(len(poses)-1,i+4)-max(0,i-4))
 lean=max(-.38,min(.38,-math.atan(speed*rate/9.81)))
 v=q@Quaternion((0,1,0),lean)
 if values:v.make_compatible(values[-1])
 values.append(v)
for j in range(4):
 fc=curves[('rotation_quaternion',j)]
 fc.keyframe_points.clear()
 fc.keyframe_points.add(len(values))
 fc.keyframe_points.foreach_set('co',[x for i,q in enumerate(values) for x in (first+i,q[j])])
 for k in fc.keyframe_points:k.interpolation='LINEAR'
 fc.update()
print('Banking complete; preparing audio and traffic',flush=True)
# Bake audio amplitude onto an independent control object using Blender's graph operator.
control=bpy.data.objects.new('Vocal amplitude control',None);s.collection.objects.link(control)
control['amplitude']=0.;control.keyframe_insert(data_path='["amplitude"]',frame=first)
bpy.ops.object.select_all(action='DESELECT');control.select_set(True);bpy.context.view_layer.objects.active=control
audio_status='Not baked'
try:
 if bpy.app.background:raise RuntimeError('Audio bake requires interactive Graph Editor; skipped in background mode')
 area=next(iter(bpy.context.screen.areas));old=area.type;area.type='GRAPH_EDITOR'
 try:
  region=next(r for r in area.regions if r.type=='WINDOW')
  with bpy.context.temp_override(area=area,region=region):
   bpy.ops.graph.select_all(action='SELECT')
   op=getattr(bpy.ops.graph,'sound_to_samples',None)
   if op is None:op=bpy.ops.graph.sound_bake
   props=op.get_rna_type().properties
   args={'filepath':str(root/'song.mp3')}
   if 'low' in props:args['low']=250
   if 'high' in props:args['high']=3000
   s.frame_set(first);audio_status=str(op(**args))
 finally:area.type=old
except Exception as exc:audio_status=str(exc)
jaw_names=[]
if 'FINISHED' in audio_status:
 for rig in [o for o in bike.children_recursive if o.type=='ARMATURE']:
  jaw=next((b for b in rig.pose.bones if b.name.lower() in ('jaw_master','jaw','jaw_master.001')),None)
  if jaw is None:continue
  jaw.rotation_mode='XYZ'
  fc=jaw.driver_add('rotation_euler',0);d=fc.driver;d.type='SCRIPTED'
  v=d.variables.new();v.name='amp';v.type='SINGLE_PROP';v.targets[0].id=control;v.targets[0].data_path='["amplitude"]'
  d.expression='min(0.25,max(0,amp*0.35))'
  jaw_names.append(jaw.name)
# Copy imported car visual hierarchies without driver rigs for district traffic.
cars=[o for o in s.objects if o.type=='EMPTY' and o.name.startswith('Moving car')]
count=0
if cars:
 template=next((c for c in cars[0].children if c.name.startswith('car.glb instance')),None)
 if template:
  for i in range(8):
   p=bpy.data.objects.new('District traffic %02d'%i,None);s.collection.objects.link(p)
   copies={}
   for o in [template]+list(template.children_recursive):
    n=o.copy();s.collection.objects.link(n);n.animation_data_clear();copies[o]=n
   for o,n in copies.items():n.parent=copies.get(o.parent,p);n.matrix_parent_inverse=o.matrix_parent_inverse.copy();n.matrix_basis=o.matrix_basis.copy()
   # Use the central cross road, outside the lead rider's route except at intersections.
   direction=1 if i%2==0 else -1
   p.rotation_euler.z=-direction*math.pi/2
   a=first+i*int(fps*18);b=min(last,a+int(fps*30))
   for f,x in [(a,8 if direction==1 else 166),(b,166 if direction==1 else 8)]:
    p.location=(x,140+direction*3,0);p.keyframe_insert(data_path='location',frame=f)
   for layer in p.animation_data.action.layers:
    for strip in layer.strips:
     for bag in strip.channelbags:
      for fc in bag.fcurves:
       for k in fc.keyframe_points:k.interpolation='LINEAR'
   # Hide queued/finished cars rather than stacking at endpoints.
   for o in copies.values():
    for f,hide in [(first,True),(a,False),(b,False),(min(last+1,b+1),True)]:
     o.hide_render=hide;o.keyframe_insert(data_path='hide_render',frame=f)
   count+=1
print('Saving performance project',flush=True)
s.frame_set(first);s.render.filepath='//city_performance.mp4'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'city_performance.blend'),compress=True)
report={'banking':'Applied','audio_bake':audio_status,'jaw_controls':jaw_names,'district_cars':count,'limitations':['Amplitude-driven jaw motion is not phoneme lip sync and includes instrumental sound','Jaw axis and amplitude require visual verification','District traffic is not collision-tested at intersections','No new clothing or facial expression assets']}
(root/'city_performance_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
