import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector, Quaternion
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'city_performance.blend'))
s=bpy.context.scene
bike=bpy.data.objects['Lead singer motorcycle']
first,last=s.frame_start,s.frame_end
fps=s.render.fps/s.render.fps_base
s.frame_set(first)
report={'wheels':[],'facial_controls':[],'limitations':[]}
# Only animate independently identifiable wheel meshes; never rotate the entire motorcycle mesh.
holder=next((o for o in bike.children if o.name.startswith('motorcycle.glb instance')),None)
wheels=[]
if holder:
 for o in holder.children_recursive:
  name=o.name.lower()
  if o.type=='MESH' and any(k in name for k in ('wheel','tyre','tire')) and not any(k in name for k in ('spare','cover','steering')):
   if any(p in wheels for p in o.parent_recursive):continue
   wheels.append(o)
for o in wheels:
 # Derive axle from the narrowest local bounding-box dimension.
 dims=[max(v[i] for v in o.bound_box)-min(v[i] for v in o.bound_box) for i in range(3)]
 axis=min(range(3),key=lambda i:dims[i])
 scale=o.matrix_world.to_scale()
 radius=max(dims[i]*abs(scale[i]) for i in range(3) if i!=axis)/2
 if radius<.08 or radius>1:continue
 base=o.rotation_quaternion.copy() if o.rotation_mode=='QUATERNION' else o.rotation_euler.to_quaternion()
 vec=Vector(tuple(1 if i==axis else 0 for i in range(3)))
 o.rotation_mode='QUATERNION'
 distance=0;previous=None;prevq=None
 for f in range(first,last+1):
  s.frame_set(f);p=bike.location.copy()
  if previous is not None:distance+=(p-previous).length
  previous=p
  q=base@Quaternion(vec,-distance/radius)
  if prevq is not None:q.make_compatible(prevq)
  o.rotation_quaternion=q;prevq=q.copy();o.keyframe_insert(data_path='rotation_quaternion',frame=f)
 report['wheels'].append({'object':o.name,'radius_m':radius,'local_axis':axis})
if not report['wheels']:report['limitations'].append('No independently named wheel meshes detected; wheel separation or manual mapping required')
# Add subtle periodic blinks only to explicitly named eyelid controls.
for rig in [o for o in bike.children_recursive if o.type=='ARMATURE']:
 for bone in rig.pose.bones:
  if bone.name.lower() not in ('lid.t.l','lid.t.r','lid_t.l','lid_t.r'):continue
  bone.rotation_mode='XYZ';base=bone.rotation_euler.x
  for f in range(first+int(fps*3),last-4,int(fps*5)):
   for offset,value in ((-2,base),(0,base+.12),(3,base)):
    bone.rotation_euler.x=value;bone.keyframe_insert(data_path='rotation_euler',index=0,frame=f+offset)
  report['facial_controls'].append(bone.name)
report['limitations']+=['Wheel pivot, rotation sign and eyelid axis require visual verification','Exact phoneme lip sync requires timed vocal alignment and verified facial rig mapping','Hand-to-handlebar IK and clothing remain unverified']
s.frame_set(first)
s.render.resolution_x=1920;s.render.resolution_y=1080
s.render.resolution_percentage=100 if '--full-hd' in sys.argv else 50
s.render.image_settings.file_format='FFMPEG'
s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.audio_codec='AAC'
s.render.filepath=str(root/'back_then_city.mp4')
report['audio_strips']=sum(x.type=='SOUND' for x in s.sequence_editor.strips) if s.sequence_editor else 0
report['frames']=last-first+1
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'city_final.blend'),compress=True)
(root/'city_final_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if '--render' in sys.argv:bpy.ops.render.render(animation=True)
