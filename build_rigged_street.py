import os
"""Uses the locally generated MPFB asset; no binary upload required."""
import bpy, math, runpy
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
asset=root/'mpfb_dressed.blend'
if not asset.exists(): asset=root/'mpfb_character.blend'
if not asset.exists(): raise FileNotFoundError(asset)
g=runpy.run_path(str(root/'build_living_street.py'))
s=g['s']; fps=s.render.fps; end=s.frame_end
# Append rig, body, clothing and widget dependencies from the source scene.
with bpy.data.libraries.load(str(asset),link=False) as (src,dst):
 dst.objects=src.objects
objs=[o for o in dst.objects if o is not None]
rig=next((o for o in objs if o.type=='ARMATURE' and o.name.startswith('Street Human Rig')),None)
if rig is None: raise RuntimeError('Street Human Rig not found in asset')
meshes=[o for o in objs if o.type=='MESH' and any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers)]
if not meshes: raise RuntimeError('No bound human meshes')
template=bpy.data.collections.new('Human source')
for o in [rig]+meshes: template.objects.link(o)
# Use a dark material for the undressed source to retain the silhouette aesthetic.
if asset.name=='mpfb_character.blend':
 for o in meshes:
  o.data.materials.clear();o.data.materials.append(g['ink'])
for o in meshes:
 for poly in o.data.polygons: poly.use_smooth=True
# Rigify FK controls and IK/FK switches. Missing controls are reported.
required=['thigh_fk.L','thigh_fk.R','shin_fk.L','shin_fk.R','upper_arm_fk.L','upper_arm_fk.R','forearm_fk.L','forearm_fk.R']
missing=[n for n in required if n not in rig.pose.bones]
if missing: raise RuntimeError('Missing FK controls: '+str(missing))
def descendants(o):
 return [c for c in o.children for c in [c]+descendants(c)]
def actor(parent,mode):
 r=rig.copy();r.data=rig.data;r.animation_data_clear();s.collection.objects.link(r)
 r.parent=parent;r.matrix_parent_inverse.identity();r.location=(0,0,0);r.rotation_euler=(0,0,0)
 # MPFB normally faces -Y; align to the street actor's +Y direction.
 r.rotation_euler.z=math.pi
 for source in meshes:
  m=source.copy();m.data=source.data;s.collection.objects.link(m)
  m.parent=r;m.matrix_parent_inverse=source.matrix_parent_inverse.copy();m.matrix_basis=source.matrix_basis.copy()
  for mod in m.modifiers:
   if mod.type=='ARMATURE' and mod.object==rig:mod.object=r
 for pb in r.pose.bones:
  if 'IK_FK' in pb:pb['IK_FK']=1.0
  for constraint in pb.constraints:
   if getattr(constraint,'target',None)==rig:constraint.target=r
   if getattr(constraint,'pole_target',None)==rig:constraint.pole_target=r
 for n in required:r.pose.bones[n].rotation_mode='XYZ'
 def pose(n,x=0,y=0,z=0):
  r.pose.bones[n].rotation_euler=(x,y,z)
 # Short repeating actions rather than thousands of keys.
 period=24 if mode=='walk' else 32
 for f in range(1,period+2,4):
  t=(f-1)/period*math.tau
  for side,sign in [('L',1),('R',-1)]:
   w=math.sin(t)*sign
   if mode=='walk':
    pose('thigh_fk.'+side,.42*w);pose('shin_fk.'+side,-.65*max(0,-w))
    pose('upper_arm_fk.'+side,-.32*w,0,sign*.9);pose('forearm_fk.'+side,-.22)
   elif mode=='wave':
    pose('thigh_fk.'+side);pose('shin_fk.'+side)
    pose('upper_arm_fk.'+side,.2,0,sign*(.4 if side=='R' else 1.1));pose('forearm_fk.'+side,-1.0+.35*w)
   else:
    pedal=.25*w if mode=='cycle' else 0
    pose('thigh_fk.'+side,-1.05+pedal);pose('shin_fk.'+side,-1.15-pedal)
    pose('upper_arm_fk.'+side,-.75,0,sign*.75);pose('forearm_fk.'+side,-.65)
  for n in required:r.pose.bones[n].keyframe_insert(data_path='rotation_euler',frame=f)
 for layer in r.animation_data.action.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:fc.modifiers.new('CYCLES')
 return r
targets=[o for o in list(s.objects) if o.type=='EMPTY' and (o.name.startswith('Crossing pedestrian') or o.name.startswith('Window caller') or o.name.startswith('Rider'))]
for p in targets:
 mode='walk' if p.name.startswith('Crossing') else 'wave' if p.name.startswith('Window') else 'cycle' if p.parent and p.parent.name.startswith('Bicycle') else 'motor'
 for o in reversed(descendants(p)):bpy.data.objects.remove(o,do_unlink=True)
 actor(p,mode)
# Add seated driver silhouettes to cars. Existing cabin geometry may obscure them.
for p in [o for o in list(s.objects) if o.type=='EMPTY' and o.name.startswith('Moving car')]:
 seat=g['empty']('Driver seat');seat.parent=p;seat.location=(-.35,.05,.25);seat.scale=(.65,)*3
 actor(seat,'motor')
# Improve asphalt surface with procedural microtexture.
road=g['g']['road'];nt=road.node_tree;bs=nt.nodes.get('Principled BSDF')
noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=180
bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.22;bump.inputs['Distance'].default_value=.025
nt.links.new(noise.outputs['Fac'],bump.inputs['Height']);nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
s.render.resolution_percentage=50
s.render.filepath='//rigged_street.mp4';s.frame_set(1)
if not os.environ.get("STREET_SKIP_INTERMEDIATE"): bpy.ops.wm.save_as_mainfile(filepath=str(root/'rigged_street.blend'),compress=True)
print('Saved rigged street with',len(targets),'replacement actors; source:',asset.name)
