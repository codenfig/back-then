import bpy, math, random, json
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
source=next((root/n for n in ('lit_street.blend','cinematic_street.blend','traffic_street.blend','final_street.blend') if (root/n).exists()),None)
if not source:raise FileNotFoundError('Build final_street.blend first')
bpy.ops.wm.open_mainfile(filepath=str(source))
s=bpy.context.scene
rng=random.Random(42)
def material(name,color):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);return m
asphalt=material('City asphalt',(.045,.05,.055))
pavement=material('City pavement',(.32,.29,.25))
paint=material('City lane paint',(.8,.75,.55))
walls=[material('City facade '+str(i),c) for i,c in enumerate([(.35,.28,.22),(.22,.27,.31),(.48,.43,.35),(.28,.23,.2)])]
glass=material('City glazing',(.08,.14,.19))
def cube(name,loc,dim,mat):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object;o.name=name;o.dimensions=dim;o.data.materials.append(mat);return o
# New district east of existing street, connected by a cross road.
xs=[40,100,160];ys=[20,80,140,200]
for x in xs:
 cube('City avenue',(x,110,-.12),(12,192,.2),asphalt)
 for y in range(20,201,8):cube('Avenue marking',(x,y,.005),(.12,3,.02),paint)
for y in ys:
 cube('City cross road',(80,y,-.11),(172,12,.2),asphalt)
 for x in range(4,161,8):cube('Cross road marking',(x,y,.015),(3,.12,.02),paint)
for x in (70,130):
 for y in (50,110,170):
  cube('City block pavement',(x,y,.05),(48,48,.2),pavement)
  for dx in (-12,12):
   for dy in (-12,12):
    h=rng.uniform(9,25);bx=x+dx;by=y+dy
    cube('City building',(bx,by,h/2),(18,18,h),rng.choice(walls))
    for z in range(3,int(h)-1,3):
     for offset in (-5,0,5):
      for side in (-1,1):
       cube('Facade window',(bx+offset,by+side*9.01,z),(2,.06,1.5),glass)
       cube('Facade window',(bx+side*9.01,by+offset,z),(.06,2,1.5),glass)
# Reuse an existing motorcycle with its attached rider hierarchy.
bike=next((o for o in s.objects if o.type=='EMPTY' and o.name.startswith('Motorcycle') and any(c.name.startswith('Rider') for c in o.children)),None)
if not bike:raise RuntimeError('No motorcycle with rider found')
bike.name='Lead singer motorcycle';bike.animation_data_clear()
# Closed route with rounded corners, entirely on new district roads.
corners=[Vector((40,20,0)),Vector((160,20,0)),Vector((160,200,0)),Vector((100,200,0)),Vector((100,80,0)),Vector((40,80,0))]
points=[]
for i,p in enumerate(corners):
 a=p+(corners[i-1]-p).normalized()*4
 b=p+(corners[(i+1)%len(corners)]-p).normalized()*4
 for j in range(13):
  t=j/12;points.append((1-t)**2*a+2*(1-t)*t*p+t*t*b)
points.append(points[0])
dist=[0.]
for a,b in zip(points,points[1:]):dist.append(dist[-1]+(b-a).length)
import bisect
def route(t):
 d=(t%1)*dist[-1];i=min(len(points)-2,bisect.bisect_right(dist,d)-1)
 u=(d-dist[i])/max(.00001,dist[i+1]-dist[i])
 return points[i].lerp(points[i+1],u),(points[i+1]-points[i]).normalized()
first,last=s.frame_start,s.frame_end
for marker in list(s.timeline_markers):
 if marker.camera:s.timeline_markers.remove(marker)
cams=[]
for i in range(8):
 data=bpy.data.cameras.new('Rider shot %02d'%i);cam=bpy.data.objects.new(data.name,data);s.collection.objects.link(cam);data.lens=32;data.clip_end=500;cams.append(cam)
 a=first+round((last-first+1)*i/8);marker=s.timeline_markers.new(cam.name,frame=a);marker.camera=cam
s.camera=cams[0]
offsets=[(-7,0,3),(7,0,2.5),(0,5,2.5),(0,-5,2.5),(0,-8,14),(-5,2,2),(5,-3,4),(0,-10,8)]
prev=None
for f in range(first,last+1):
 t=(f-first)/max(1,last-first);p,d=route(t*2)
 bike.location=p;bike.rotation_mode='QUATERNION';q=d.to_track_quat('Y','Z')
 if prev:q.make_compatible(prev)
 bike.rotation_quaternion=q;prev=q.copy()
 bike.keyframe_insert(data_path='location',frame=f);bike.keyframe_insert(data_path='rotation_quaternion',frame=f)
 i=min(7,int(t*8));cam=cams[i];side=Vector((d.y,-d.x,0));x,y,z=offsets[i]
 cam.location=p+side*x+d*y+Vector((0,0,z))
 cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(p+Vector((0,0,1.1))-cam.location).to_track_quat('-Z','Y')
 cam.keyframe_insert(data_path='location',frame=f);cam.keyframe_insert(data_path='rotation_quaternion',frame=f)
# Keep existing rider pose; identify available facial controls for future lip sync.
rigs=[o for o in bike.children_recursive if o.type=='ARMATURE']
facial=[b.name for o in rigs for b in o.pose.bones if any(k in b.name.lower() for k in ('jaw','lip','mouth'))]
s.frame_set(first);s.sync_mode='AUDIO_SYNC';s.render.filepath='//city_ride.mp4'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'city_ride.blend'),compress=True)
report={'source':source.name,'rider':bike.name,'route_length_m':dist[-1],'laps':2,'frames':last-first+1,'cameras':8,'facial_controls':facial,'limitations':['Procedural city buildings','Existing rider pose retained','Song playback only: no verified vocal lip sync','Camera and route clearance require visual testing']}
(root/'city_ride_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
