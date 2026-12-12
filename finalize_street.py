"""Finalize rigged street with locally sourced animated GLB assets.
Asset convention: meters, Z up after Blender import, +Y forward, origin at ground.
Animated GLBs should contain looping in-place actions at 24 fps.
"""
import bpy, math, json, runpy, os
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
os.environ['STREET_SKIP_INTERMEDIATE']='1'
g=runpy.run_path(str(root/'build_rigged_street.py'))
s=bpy.context.scene
assets=root/'assets'
report={'replaced':{},'missing':[],'character_source':g['asset'].name}
def descendants(p):
 return [c for child in p.children for c in [child]+descendants(child)]
def replace(prefix,filename,height,keep_riders=False):
 targets=[o for o in list(s.objects) if o.type=='EMPTY' and o.name.startswith(prefix)]
 path=assets/filename
 if not path.exists():
  report['missing'].append(filename);return
 before=set(bpy.data.objects)
 bpy.ops.import_scene.gltf(filepath=str(path))
 imported=list(set(bpy.data.objects)-before)
 if not imported:raise RuntimeError('Empty asset '+filename)
 roots=[o for o in imported if o.parent not in imported]
 bpy.context.view_layer.update()
 points=[o.matrix_world@Vector(v) for o in imported if o.type=='MESH' for v in o.bound_box]
 if not points:raise RuntimeError('No mesh '+filename)
 low=Vector(tuple(min(v[i] for v in points) for i in range(3)))
 high=Vector(tuple(max(v[i] for v in points) for i in range(3)))
 factor=height/max(.001,high.z-low.z)
 center=Vector(((low.x+high.x)/2,(low.y+high.y)/2,low.z))
 for p in targets:
  old=list(p.children)
  holder=bpy.data.objects.new(filename+' instance',None);s.collection.objects.link(holder);holder.parent=p
  holder.scale=(factor,)*3;holder.location=-center*factor
  copies={}
  for o in imported:
   n=o.copy();s.collection.objects.link(n);copies[o]=n
  for o,n in copies.items():
   n.parent=copies.get(o.parent,holder)
   n.matrix_parent_inverse=o.matrix_parent_inverse.copy() if o.parent in copies else __import__('mathutils').Matrix.Identity(4)
   n.matrix_basis=o.matrix_basis.copy() if o.parent in copies else o.matrix_world.copy()
   for mod in n.modifiers:
    if mod.type=='ARMATURE' and mod.object in copies:mod.object=copies[mod.object]
   if n.animation_data and n.animation_data.action:
    n.animation_data.action=n.animation_data.action.copy()
    for layer in n.animation_data.action.layers:
     for strip in layer.strips:
      for bag in strip.channelbags:
       for fc in bag.fcurves:
        if not any(m.type=='CYCLES' for m in fc.modifiers):fc.modifiers.new('CYCLES')
  for child in old:
   if keep_riders and child.name.startswith(('Rider','Driver seat')):continue
   for o in reversed(descendants(child)):bpy.data.objects.remove(o,do_unlink=True)
   bpy.data.objects.remove(child,do_unlink=True)
 for o in imported:bpy.data.objects.remove(o,do_unlink=True)
 report['replaced'][filename]=len(targets)
for spec in [('Moving car','car.glb',1.5,True),('Bicycle','bicycle.glb',1.1,True),('Motorcycle','motorcycle.glb',1.2,True),('Street cat','cat.glb',.35,False),('Flying bird','bird.glb',.25,False)]:
 replace(*spec)
# Add zebra markings near pedestrian routes.
paint=g['g']['g']['paint']
cube=g['g']['cube']
for y in range(12,180,30):
 for x in range(-4,5):
  cube('Zebra crossing',(x,y,.02),(.48,2.6,.025),paint)
# Improve existing facade materials with noise-driven roughness and bump.
for name in ('Brick','Dark architecture','Pavement'):
 m=bpy.data.materials.get(name)
 if not m or not m.use_nodes:continue
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 if not bs:continue
 noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=65
 bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.18;bump.inputs['Distance'].default_value=.035
 nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
# Keep preview lightweight; full resolution selectable in Blender.
s.render.resolution_percentage=50
s.render.filepath='//final_street.mp4'
s.frame_set(1)
report['camera_markers']=len([m for m in s.timeline_markers if m.camera])
report['audio_strips']=len([x for x in s.sequence_editor.strips if x.type=='SOUND'])
report['frames']=s.frame_end
report['dressed_character']=g['asset'].name=='mpfb_dressed.blend'
report['limitations']=['Imported animation and rider fit require visual inspection','No shouting audio or facial lip sync','Procedural buildings and clouds retained']
(root/'final_street_report.json').write_text(json.dumps(report,indent=2))
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'final_street.blend'),compress=True)
print(json.dumps(report,indent=2))
