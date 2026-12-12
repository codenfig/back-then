import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'advanced_physics.blend'))
main=bpy.context.scene
s=bpy.data.scenes.new('Deformable physics laboratory')
bpy.context.window.scene=s
s.frame_end=240
def body(name,a,b,width,mass):
 a,b=Vector(a),Vector(b)
 bpy.ops.mesh.primitive_cube_add(size=1,location=(a+b)/2)
 o=bpy.context.object;o.name=name;o.dimensions=(width,width,(b-a).length)
 o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 bpy.ops.rigidbody.object_add();o.rigid_body.mass=mass
 return o
def joint(a,b,p):
 bpy.ops.object.empty_add(location=p)
 bpy.ops.rigidbody.constraint_add()
 c=bpy.context.object.rigid_body_constraint;c.type='GENERIC';c.object1=a;c.object2=b;c.disable_collisions=True
 for axis in 'xyz':
  setattr(c,'use_limit_lin_'+axis,True)
  setattr(c,'limit_lin_'+axis+'_lower',0);setattr(c,'limit_lin_'+axis+'_upper',0)
  setattr(c,'use_limit_ang_'+axis,True)
  setattr(c,'limit_ang_'+axis+'_lower',-.65);setattr(c,'limit_ang_'+axis+'_upper',.65)
floor=body('Ground', (0,0,-.5),(0,0,0),20,1)
floor.rigid_body.type='PASSIVE';floor.modifiers.new('Cloth collision','COLLISION')
torso=body('Ragdoll torso',(0,0,1.8),(0,0,2.4),.32,30)
head=body('Ragdoll head',(0,0,2.4),(0,0,2.65),.23,5);joint(torso,head,(0,0,2.4))
for sign in (-1,1):
 for name,points,width,masses in [('Arm',[(sign*.18,0,2.3),(sign*.45,0,2.05),(sign*.65,0,1.9)],.12,(2,1.5)),('Leg',[(sign*.12,0,1.8),(sign*.15,0,1.35),(sign*.15,0,.9)],.16,(8,4))]:
  a=body(name+' upper',points[0],points[1],width,masses[0]);b=body(name+' lower',points[1],points[2],width,masses[1])
  joint(torso,a,points[0]);joint(a,b,points[1])
bpy.ops.object.effector_add(type='WIND',location=(3,-3,2))
w=bpy.context.object;w.rotation_euler=(math.pi/2,0,0);w.field.strength=15;w.field.noise=2
bpy.ops.mesh.primitive_grid_add(x_subdivisions=25,y_subdivisions=25,size=2,location=(3,0,2.5))
cloth=bpy.context.object;cloth.name='Pinned fabric test';cloth.rotation_euler.x=math.pi/2
vg=cloth.vertex_groups.new(name='Pinned edge')
vg.add([v.index for v in cloth.data.vertices if v.co.y>.95],1,'REPLACE')
mod=cloth.modifiers.new('Wind responsive cloth','CLOTH');mod.settings.vertex_group_mass=vg.name;mod.settings.quality=8
mod.point_cache.frame_end=s.frame_end
report={'ragdoll':'Generic articulated rigid body prototype; not bound to MPFB','cloth':'Pinned fabric prototype; not character clothing','hair':'Not implemented','animals':'Not implemented; asset articulation required','bake':{}}
if '--bake' in sys.argv:
 for cache in (s.rigidbody_world.point_cache,mod.point_cache):
  cache.frame_end=s.frame_end
  try:
   with bpy.context.temp_override(point_cache=cache):
    report['bake'][str(cache.name)]=str(bpy.ops.ptcache.bake(bake=True))
  except RuntimeError as e:print(e)
bpy.context.window.scene=main
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'deformable_physics.blend'),compress=True)
(root/'deformable_physics_report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
