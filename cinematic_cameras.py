"""Create a moving multi-angle camera sequence without rebuilding the street."""
import bpy, math, json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
source=next((root/n for n in ('traffic_street.blend','final_street.blend') if (root/n).exists()),None)
if source is None:raise FileNotFoundError('Build final_street.blend first')
bpy.ops.wm.open_mainfile(filepath=str(source))
s=bpy.context.scene
first,last=s.frame_start,s.frame_end
for marker in list(s.timeline_markers):
 if marker.camera:s.timeline_markers.remove(marker)
collection=bpy.data.collections.new('Cinematic moving cameras');s.collection.children.link(collection)
def lerp(a,b,t):return Vector(a).lerp(Vector(b),t)
def shot(name,start,end,lens,position,target):
 data=bpy.data.cameras.new(name);cam=bpy.data.objects.new(name,data);collection.objects.link(cam)
 data.lens=lens;data.clip_start=.05;data.clip_end=500
 prev=None
 frames=list(range(start,end+1,3))
 if frames[-1]!=end:frames.append(end)
 for f in frames:
  t=(f-start)/max(1,end-start)
  t=t*t*(3-2*t)
  cam.location=position(t)
  q=(Vector(target(t))-cam.location).to_track_quat('-Z','Y')
  if prev is not None:q.make_compatible(prev)
  cam.rotation_mode='QUATERNION';cam.rotation_quaternion=q;prev=q.copy()
  cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f)
 for layer in cam.animation_data.action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     for k in fc.keyframe_points:k.interpolation='LINEAR'
 marker=s.timeline_markers.new(name,frame=start);marker.camera=cam
 return cam
def dolly(a,b,c,d):return (lambda t:lerp(a,b,t),lambda t:lerp(c,d,t))
specs=[
 ('01 Forward street glide',28,*dolly((0,0,2.2),(0,23,2.2),(0,15,2),(0,38,2))),
 ('02 Left facade tracking',32,*dolly((2,25,2.5),(2,48,2.5),(-7,27,3),(-7,50,3))),
 ('03 Right facade tracking',32,*dolly((-2,48,2.5),(-2,70,2.5),(7,50,3),(7,72,3))),
 ('04 Rear facing dolly',28,*dolly((0,72,2.4),(0,92,2.4),(0,57,2),(0,77,2))),
 ('05 Ground level traffic',24,*dolly((-3.8,95,.65),(-3.8,115,.85),(0,105,1),(0,125,1))),
 ('06 Rising window view',30,*dolly((0,120,1.8),(0,126,10),(6,124,4),(6,130,7))),
 ('07 Overhead tracking',26,*dolly((0,125,38),(0,150,38),(0,125,0),(0,150,0))),
 ('08 Full aerial orbit',28,lambda t:(38*math.cos(math.tau*t),145+38*math.sin(math.tau*t),42),lambda t:(0,145,2)),
 ('09 Bird height descent',28,*dolly((0,150,24),(0,165,8),(0,165,2),(0,180,2))),
 ('10 Cross street reveal',24,*dolly((-4,172,3),(4,178,3),(0,185,2),(0,191,2))),
 ('11 Reverse wide view',24,*dolly((0,198,7),(0,185,5),(0,170,2),(0,155,2))),
 ('12 Final crane pullback',28,*dolly((0,185,2.4),(0,200,35),(0,198,2),(0,155,2)))
]
# Allocate the whole song duration, with no missing frames.
report=[]
for i,(name,lens,pos,target) in enumerate(specs):
 a=first+round((last-first+1)*i/len(specs))
 b=first+round((last-first+1)*(i+1)/len(specs))-1
 cam=shot(name,a,b,lens,pos,target)
 if i==0:s.camera=cam
 report.append(dict(shot=name,start=a,end=b,lens_mm=lens))
s.frame_set(first)
s.render.filepath='//cinematic_street.mp4'
s.sync_mode='AUDIO_SYNC'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'cinematic_street.blend'),compress=True)
(root/'camera_report.json').write_text(json.dumps({'source':source.name,'shots':report,'limitations':['Camera paths are authored, not collision-tested against buildings or moving actors','Aerial orbit may reveal unfinished backs of procedural buildings']},indent=2))
print('Saved cinematic_street.blend with',len(report),'moving shots')
