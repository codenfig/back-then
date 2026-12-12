# Run in Blender 4.x: blender -b -t 4 --python build.py
import bpy, math, os, random
from mathutils import Vector
ROOT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT' if bpy.app.version >= (4,2,0) else 'BLENDER_EEVEE'
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24;s.frame_start=1;s.frame_end=4858
s.world.color=(0,0,0)
def mat(name,c):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True;n=m.node_tree.nodes;n.clear();e=n.new('ShaderNodeEmission');e.inputs[0].default_value=(*c,1);o=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs[0]);return m
ink=mat('Silhouette',(.012,.016,.027)); mid=mat('Distant shapes',(.12,.10,.17)); gold=mat('Sun', (1,.55,.20)); pale=mat('Window light',(.95,.65,.32));
def shape(name,pts,m,z=0,parent=None):
 mesh=bpy.data.meshes.new(name);mesh.from_pydata([(x,y,z) for x,y in pts],[],[list(range(len(pts)))]);mesh.update();o=bpy.data.objects.new(name,mesh);s.collection.objects.link(o);o.data.materials.append(m);o.parent=parent;return o
def rect(name,x,y,w,h,m,z=0,p=None):return shape(name,[(x,y),(x+w,y),(x+w,y+h),(x,y+h)],m,z,p)
def oval(name,x,y,rx,ry,m,z=0,p=None):return shape(name,[(x+rx*math.cos(i*math.tau/48),y+ry*math.sin(i*math.tau/48)) for i in range(48)],m,z,p)
def line(name,a,b,w,m,z=0,p=None):
 dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy);u=(-dy/l*w/2,dx/l*w/2);return shape(name,[(a[0]+u[0],a[1]+u[1]),(b[0]+u[0],b[1]+u[1]),(b[0]-u[0],b[1]-u[1]),(a[0]-u[0],a[1]-u[1])],m,z,p)
def empty(name):
 o=bpy.data.objects.new(name,None);s.collection.objects.link(o);return o
def boy(name,x,y,scale=1):
 p=empty(name);p.location=(x,y,0);p.scale=(scale,scale,scale)
 oval('Head',0,2.55,.48,.53,ink,3,p)
 shape('Swept hair',[(-.48,2.5),(-.61,2.85),(-.36,2.79),(-.49,3.06),(-.18,2.99),(.03,3.22),(.35,3.08),(.55,2.82),(.45,2.52)],ink,3.1,p)
 oval('Hood',0,1.96,.43,.26,ink,3,p);shape('Jacket',[(-.4,2.05),(.4,2.05),(.48,1.02),(-.48,1.02)],ink,3,p)
 for sign in [-1,1]:
  line('Sleeve',(sign*.34,1.9),(sign*.53,1.17),.25,ink,3,p);line('Leg',(sign*.23,1.12),(sign*.26,.12),.32,ink,3,p);oval('Sneaker',sign*.29,.10,.24,.12,ink,3,p)
 return p
# Camera looks straight down on layered XY artwork.
bpy.ops.object.camera_add(location=(0,0,30));cam=bpy.context.object;cam.rotation_euler=(0,0,0);cam.data.type='ORTHO';cam.data.ortho_scale=16;s.camera=cam
# Separate sets along X; hard cuts via constant camera keyframes.
scenes=[('Road and map',0,24,(.48,.23,.22)),('Changing seasons',24,54,(.69,.29,.13)),('Old apartment',54,82,(.32,.22,.32)),('Clock and passing time',82,108,(.20,.22,.39)),('Memories on the road',108,140,(.53,.23,.25)),('Room to breathe',140,158,(.30,.37,.43)),('Meeting younger self',158,190,(.72,.37,.19)),('Already home',190,202.392,(.35,.22,.32))]
random.seed(8)
for i,(name,start,end,color) in enumerate(scenes):
 X=i*24; root=empty(name);root.location.x=X
 sky=mat('Sky '+name,color);rect('Sky',-10,-6,20,12,sky,-3,root)
 oval('Sun',3.7,1.5,1.15,1.15,gold,-2,root)
 shape('Distant hills',[(-10,-3),(-10,-.8),(-6,.5),(-3,-.5),(0,.6),(4,-.7),(7,.2),(10,-1),(10,-4)],mid,-1,root)
 rect('Ground',-10,-6,20,3.8,ink,0,root)
 if i in (2,3,7):
  rect('Apartment',-6,-2.3,4.8,5.8,ink,1,root)
  for xx in [-5.4,-3.4]:
   for yy in [-1.4,.5,2.3]:rect('Window',xx,yy,.9,.8,pale,1.1,root)
 if i in (0,4):
  for j in range(7):
   xx=-7+j*2.2;line('Road marker',(xx,-3.4),(xx+.8,-3.4),.06,pale,.1,root)
 if i==1:
  for xx in [-6,5.8]:
   line('Tree',(xx,-2.3),(xx,2),.25,ink,1,root)
   for j in range(5):oval('Leaves',xx+random.uniform(-.9,.9),1.7+random.uniform(-.3,.8),.8,.65,ink,1,root)
 if i==3:
  oval('Clock face',2.8,1.1,1.3,1.3,pale,1,root);line('Clock hand',(2.8,1.1),(2.8,2.1),.09,ink,2,root);line('Clock hand',(2.8,1.1),(3.5,.7),.09,ink,2,root)
 p=boy('Younger self '+name,X-1.5,-2.3,.88)
 if i==6:boy('Older self',X+1.0,-2.3,1.17)
 if i in (0,4):
  p.location.x=X-3;p.keyframe_insert(data_path='location',frame=round(start*24)+1);p.location.x=X+1;p.keyframe_insert(data_path='location',frame=round(end*24))
 f=round(start*24)+1;cam.location.x=X;cam.keyframe_insert(data_path='location',frame=f);cam.data.ortho_scale=16;cam.data.keyframe_insert(data_path='ortho_scale',frame=f)
 cam.data.ortho_scale=15.2;cam.data.keyframe_insert(data_path='ortho_scale',frame=min(4858,round(end*24)))
 s.timeline_markers.new(name,frame=f)
# Camera position uses hard cuts. Zoom resets at each cut.
if cam.animation_data and cam.animation_data.action:
 try:
  for fc in cam.animation_data.action.fcurves:
   for k in fc.keyframe_points:k.interpolation='CONSTANT'
 except AttributeError: pass
# Keep reference image available in project.
ref=bpy.data.images.load(os.path.join(ROOT,'reference.webp'));ref.pack()
seq=s.sequence_editor_create();strips=getattr(seq,'strips',None) or getattr(seq,'sequences',None)
if strips is None: strips=seq.strips
strips.new_sound('Original song',os.path.join(ROOT,'song.mp3'),channel=1,frame_start=1)
s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.audio_codec='AAC';s.render.filepath=os.path.join(ROOT,'music_video.mp4');s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,'music_video.blend'))
