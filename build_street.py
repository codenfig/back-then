import os
import bpy, math, random
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
song=root/'song.mp3'
if not song.is_file(): raise FileNotFoundError(song)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='BLENDER_EEVEE_NEXT'
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.fps=24
s.world=bpy.data.worlds.new('Sunset world');s.world.use_nodes=True
s.world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.13,.08,1)
s.world.node_tree.nodes['Background'].inputs[1].default_value=.5
def mat(n,c,glow=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1)
 p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=glow
 return m
road=mat('Asphalt',(.045,.05,.065));walk=mat('Pavement',(.17,.15,.15));ink=mat('Dark architecture',(.035,.028,.045));wall=mat('Brick',(.13,.075,.065));light=mat('Amber windows',(1,.48,.12),3);paint=mat('Road markings',(.7,.55,.3));sky=mat('Sunset horizon',(.8,.22,.08),.8)
def cube(n,loc,dim,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;o.data.materials.append(m);return o
cube('Road',(0,100,-.12),(10,240,.24),road)
for side in [-1,1]:
 cube('Sidewalk',(side*6,100,.08),(2,240,.35),walk)
 for y in range(-10,220,8):
  rng=random.Random(y+side*1000);h=rng.uniform(5,13);x=side*10
  cube('Building',(x,y,h/2),(6,7,h),wall if y%3 else ink)
  for z in range(2,int(h),2):
   for dy in [-2,0,2]:
    if rng.random()>.25:cube('Lit window',(side*6.98,y+dy,z),(.06,.85,1.1),light)
 for y in range(0,210,14):
  cube('Lamp pole',(side*5.6,y,2.5),(.12,.12,5),ink)
  cube('Lamp arm',(side*5.1,y,5),(1.1,.12,.12),ink)
  cube('Lamp glow',(side*4.6,y,4.9),(.4,.35,.12),light)
  bpy.ops.object.light_add(type='POINT',location=(side*4.6,y,4.7));bpy.context.object.data.energy=90;bpy.context.object.data.color=(1,.48,.18)
for y in range(-10,220,6):cube('Lane dash',(0,y,.015),(.13,2.6,.025),paint)
cube('Horizon',(0,225,20),(300,1,100),sky)
bpy.ops.object.light_add(type='SUN',location=(0,200,40));sun=bpy.context.object;sun.rotation_euler=(math.radians(65),math.radians(-20),math.radians(155));sun.data.energy=1.4;sun.data.color=(1,.48,.23)
seq=s.sequence_editor_create();sound=seq.strips.new_sound('Original soundtrack',str(song),channel=1,frame_start=1)
s.frame_start=1;s.frame_end=int(sound.frame_final_end)-1
bpy.ops.object.camera_add(location=(0,0,2.1));cam=bpy.context.object;s.camera=cam;cam.data.lens=32;cam.data.clip_end=350
cam.rotation_euler=Vector((0,1,.025)).to_track_quat('-Z','Y').to_euler()
for f,y in [(1,0),(s.frame_end,185)]:
 cam.location.y=y;cam.keyframe_insert(data_path='location',frame=f)
a=cam.animation_data
for layer in a.action.layers:
 for strip in layer.strips:
  for bag in strip.channelbags:
   for fc in bag.fcurves:
    for k in fc.keyframe_points:k.interpolation='LINEAR'
s.sync_mode='AUDIO_SYNC'
s.render.image_settings.file_format='FFMPEG';s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.audio_codec='AAC';s.render.filepath='//street_music.mp4'
s.frame_set(1)
for screen in bpy.data.screens:
 for area in screen.areas:
  if area.type=='VIEW_3D':
   area.spaces.active.region_3d.view_perspective='CAMERA'
   area.spaces.active.shading.type='MATERIAL'
   area.spaces.active.shading.use_scene_world=True
   area.spaces.active.shading.use_scene_lights=True
if not os.environ.get("STREET_SKIP_INTERMEDIATE"): bpy.ops.wm.save_as_mainfile(filepath=str(root/'street_music.blend'))
