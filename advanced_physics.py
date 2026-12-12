"""Non-destructive physics test scene alongside the cinematic scene.
Run with Blender --python advanced_physics.py -- --bake to request cache baking.
"""
import bpy, math, json, sys
from pathlib import Path
root=Path(__file__).resolve().parent
source=root/'physics_street.blend'
if not source.exists():raise FileNotFoundError('Run apply_physics.py first')
bpy.ops.wm.open_mainfile(filepath=str(source))
main=bpy.context.scene
report={}
bpy.ops.object.effector_add(type='WIND',location=(0,80,8))
wind=bpy.context.object;wind.name='Street wind';wind.rotation_euler=(0,math.pi/2,0)
wind.field.strength=12;wind.field.noise=1.5
report['wind']='Wind effector added; only compatible simulations respond'
test=bpy.data.scenes.new('Vehicle physics laboratory')
bpy.context.window.scene=test
test.render.fps=24;test.frame_end=240
def body(name,loc,scale,mass,passive=False,shape='BOX'):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object;o.name=name;o.dimensions=scale
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 bpy.ops.rigidbody.object_add();r=o.rigid_body
 r.type='PASSIVE' if passive else 'ACTIVE';r.mass=mass;r.collision_shape=shape;r.friction=.85
 return o
def joint(name,loc,a,b,kind):
 bpy.ops.object.empty_add(location=loc);o=bpy.context.object;o.name=name
 bpy.ops.rigidbody.constraint_add();c=o.rigid_body_constraint;c.type=kind;c.object1=a;c.object2=b;c.disable_collisions=True
 return o,c
body('Test road',(0,0,-.25),(16,60,.5),1,True)
body('Collision barrier',(0,12,.6),(4,.5,1.2),1,True)
chassis=body('Dynamic chassis',(0,0,1.0),(1.5,3,.5),1100)
for x in (-.9,.9):
 for y in (-1.1,1.1):
  hub=body('Suspension hub',(x,y,.55),(.18,.18,.18),12)
  hub.rigid_body.collision_collections=[False,True]+[False]*18
  o,c=joint('Suspension',(x,y,.55),chassis,hub,'GENERIC_SPRING')
  for axis in ('x','y','z'):
   setattr(c,'use_limit_lin_'+axis,True)
   setattr(c,'limit_lin_'+axis+'_lower',-.18 if axis=='z' else 0)
   setattr(c,'limit_lin_'+axis+'_upper',.18 if axis=='z' else 0)
   setattr(c,'use_limit_ang_'+axis,True)
   setattr(c,'limit_ang_'+axis+'_lower',0);setattr(c,'limit_ang_'+axis+'_upper',0)
  c.use_spring_z=True;c.spring_stiffness_z=18000;c.spring_damping_z=1800
  bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.36,depth=.22,location=(x,y,.55),rotation=(0,math.pi/2,0))
  wheel=bpy.context.object;wheel.name='Driven wheel'
  bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
  bpy.ops.rigidbody.object_add();wheel.rigid_body.mass=22;wheel.rigid_body.collision_shape='CONVEX_HULL';wheel.rigid_body.friction=1.1
  o,c=joint('Axle hinge',(x,y,.55),hub,wheel,'HINGE');o.rotation_euler.y=math.pi/2
  o,c=joint('Wheel motor',(x,y,.55),hub,wheel,'MOTOR');o.rotation_euler=(0,0,0)
  c.use_motor_ang=True;c.motor_ang_target_velocity=12;c.motor_ang_max_impulse=30
report['vehicle']='Experimental dynamic chassis, spring hubs, motor constraints and collision barrier in separate scene; not tuned or validated'
report['ragdoll']='Not implemented: requires per-bone collision shapes and joint limits'
report['cloth_hair']='Not implemented: dressed character and simulation meshes required'
report['animals']='Not implemented: articulated animal rigs required'
for scene in (main,test):
 if scene.rigidbody_world:
  scene.rigidbody_world.point_cache.frame_start=scene.frame_start
  scene.rigidbody_world.point_cache.frame_end=scene.frame_end
  if '--bake' in sys.argv:
   bpy.context.window.scene=scene
   try:
    with bpy.context.temp_override(scene=scene,point_cache=scene.rigidbody_world.point_cache):
     result=bpy.ops.ptcache.bake(bake=True)
    report['cache_'+scene.name]=str(result)
   except RuntimeError as exc:report['cache_'+scene.name]=str(exc)
bpy.context.window.scene=main
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'advanced_physics.blend'),compress=True)
(root/'advanced_physics_report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
