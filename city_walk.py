import bpy, math, json, shutil, subprocess, array
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'city_final.blend'))
s=bpy.context.scene
first,last=s.frame_start,s.frame_end
fps=s.render.fps/s.render.fps_base
bike=bpy.data.objects['Lead singer motorcycle']
rig=next(o for o in bike.children_recursive if o.type=='ARMATURE')
walker=bpy.data.objects.new('Lead walking singer',None);s.collection.objects.link(walker)
rig.parent=walker;rig.matrix_parent_inverse.identity();rig.location=(0,0,0);rig.rotation_mode='XYZ';rig.rotation_euler=(0,0,math.pi);rig.scale=(1,1,1)
rig.animation_data_clear()
for pb in rig.pose.bones:
 pb.matrix_basis.identity()
 if 'IK_FK' in pb:pb['IK_FK']=1.
for o in list(bike.children_recursive):o.hide_render=True;o.hide_viewport=True
bike.hide_render=True;bike.hide_viewport=True
# Walk on the inner edge of the block pavements, at human walking speed.
points=[Vector(p) for p in [(46.6,27,0.15),(46.6,73,0.15),(93.4,73,0.15),(93.4,27,0.15),(46.6,27,0.15)]]
dist=[0.]
for a,b in zip(points,points[1:]):dist.append(dist[-1]+(b-a).length)
import bisect
def route(d):
 d=d%dist[-1];i=min(len(points)-2,bisect.bisect_right(dist,d)-1)
 return points[i].lerp(points[i+1],(d-dist[i])/(dist[i+1]-dist[i])),(points[i+1]-points[i]).normalized()
for m in list(s.timeline_markers):
 if m.camera:s.timeline_markers.remove(m)
cams=[]
for i in range(8):
 data=bpy.data.cameras.new('Walking performance %02d'%i);data.lens=35;data.clip_end=300
 cam=bpy.data.objects.new(data.name,data);s.collection.objects.link(cam);cams.append(cam)
 marker=s.timeline_markers.new(cam.name,frame=first+round((last-first+1)*i/8));marker.camera=cam
s.camera=cams[0]
offsets=[(0,3,1.6),(2,1,1.6),(-2,1,1.6),(0,-3,2),(0,4,3),(1.5,2,1.7),(-1.5,2,1.7),(0,-4,4)]
# Optional background-safe amplitude analysis with locally installed ffmpeg.
audio=[];ff=shutil.which('ffmpeg')
if ff:
 try:
  raw=subprocess.check_output([ff,'-v','error','-i',str(root/'song.mp3'),'-af','highpass=f=250,lowpass=f=3000','-ac','1','-ar','12000','-f','f32le','-'])
  samples=array.array('f');samples.frombytes(raw)
  for i in range(last-first+1):
   a=int(i*12000/fps);b=int((i+1)*12000/fps);v=samples[a:b]
   audio.append(math.sqrt(sum(x*x for x in v)/max(1,len(v))))
 except Exception as e:print('Audio analysis failed:',e,flush=True)
jaw=next((b for b in rig.pose.bones if b.name.lower() in ('jaw_master','jaw')),None)
if jaw:jaw.rotation_mode='XYZ'
peak=sorted(audio)[int(.95*(len(audio)-1))] if audio else 1
frames=sorted(set(range(first,last+1,4))|{last}|{first+round((last-first+1)*i/8) for i in range(8)})
for f in frames:
 t=(f-first)/fps;p,d=route(t*1.05)
 walker.location=p;walker.location.z+=.025*(1-math.cos(t*math.tau*1.8))
 walker.rotation_euler.z=math.atan2(-d.x,d.y)
 walker.keyframe_insert(data_path='location',frame=f);walker.keyframe_insert(data_path='rotation_euler',frame=f)
 phase=t*math.tau*.9
 for side,sign in [('L',1),('R',-1)]:
  w=math.sin(phase)*sign
  for name,rot in [('thigh_fk',(.38*w,0,0)),('shin_fk',(-.58*max(0,-w),0,0)),('upper_arm_fk',(-.25*w-.12*math.sin(t*1.1),0,sign*.95)),('forearm_fk',(-.25-.35*max(0,math.sin(t*.8+sign)),0,0))]:
   pb=rig.pose.bones.get(name+'.'+side)
   if pb:pb.rotation_mode='XYZ';pb.rotation_euler=rot;pb.keyframe_insert(data_path='rotation_euler',frame=f)
 if jaw and audio:
  jaw.rotation_euler.x=.22*min(1,audio[f-first]/max(.001,peak));jaw.keyframe_insert(data_path='rotation_euler',frame=f)
 i=min(7,int((f-first)*8/(last-first+1)));cam=cams[i];side=Vector((d.y,-d.x,0));x,y,z=offsets[i]
 cam.location=p+side*x+d*y+Vector((0,0,z));cam.rotation_euler=(p+Vector((0,0,1.35))-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_euler',frame=f)
for o in [walker,rig]+cams:
 if o.animation_data and o.animation_data.action:
  for layer in o.animation_data.action.layers:
   for strip in layer.strips:
    for bag in strip.channelbags:
     for fc in bag.fcurves:
      for k in fc.keyframe_points:k.interpolation='LINEAR'
s.frame_set(first);s.sync_mode='AUDIO_SYNC';s.render.filepath='//city_walk.mp4'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'city_walk.blend'),compress=True)
report={'frames':last-first+1,'walking_speed_m_s':1.05,'cameras':8,'audio_amplitude_animation':bool(audio and jaw),'jaw':jaw.name if jaw else None,'limitations':['Approximate FK gait and gestures; foot contact and camera clearance untested','Audio amplitude is not phoneme alignment; requires ffmpeg and compatible jaw','No separate spoken dialogue supplied']}
(root/'city_walk_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
