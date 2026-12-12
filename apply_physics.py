"""Apply hybrid physics to the existing final street without rebuilding assets."""
import bpy, math, json
from pathlib import Path
from mathutils import Vector, Matrix
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'final_street.blend'))
s=bpy.context.scene
s.use_gravity=True;s.gravity=(0,0,-9.81)
s.frame_set(s.frame_start)
if not s.rigidbody_world:bpy.ops.rigidbody.world_add()
world=s.rigidbody_world
world.substeps_per_frame=5;world.solver_iterations=20
world.point_cache.frame_start=s.frame_start;world.point_cache.frame_end=s.frame_end
collection=bpy.data.collections.new('Physics collision proxies');s.collection.children.link(collection)
report={'static':0,'kinematic':0,'dynamic':0,'excluded':[]}
def rigid(o,kind,mass=1):
 bpy.ops.object.select_all(action='DESELECT')
 o.select_set(True);bpy.context.view_layer.objects.active=o
 bpy.ops.rigidbody.object_add()
 r=o.rigid_body;r.type='PASSIVE' if kind=='static' else 'ACTIVE'
 r.kinematic=kind=='kinematic';r.collision_shape='BOX'
 r.mass=mass;r.friction=.65;r.restitution=.05
 r.use_margin=True;r.collision_margin=.005
 report[kind]+=1
def descendants(p):
 for c in p.children:
  yield c
  yield from descendants(c)
def proxy(p,mass):
 inv=p.matrix_world.inverted_safe()
 pts=[inv@o.matrix_world@Vector(v) for o in descendants(p) if o.type=='MESH' for v in o.bound_box]
 if not pts:return
 lo=Vector([min(v[i] for v in pts) for i in range(3)])
 hi=Vector([max(v[i] for v in pts) for i in range(3)])
 center=(lo+hi)/2;half=(hi-lo)/2
 verts=[(x*half.x,y*half.y,z*half.z) for x,y,z in [(-1,-1,-1),(-1,-1,1),(-1,1,-1),(-1,1,1),(1,-1,-1),(1,-1,1),(1,1,-1),(1,1,1)]]
 mesh=bpy.data.meshes.new(p.name+' collision mesh')
 mesh.from_pydata(verts,[],[(0,4,6,2),(1,3,7,5),(0,1,5,4),(2,6,7,3),(0,2,3,1),(4,5,7,6)]);mesh.update()
 o=bpy.data.objects.new(p.name+' collision',mesh);collection.objects.link(o)
 o.matrix_world=p.matrix_world@Matrix.Translation(center)
 # Bake the animated parent transform into the proxy via a constraint.
 c=o.constraints.new('CHILD_OF');c.target=p;c.inverse_matrix=p.matrix_world.inverted_safe()
 o.display_type='WIRE';o.hide_render=True
 rigid(o,'kinematic',mass)
for o in list(s.objects):
 if o.type=='MESH' and o.parent is None and o.name.startswith(('Road','Sidewalk','Building','Lamp pole')):
  rigid(o,'static')
 elif o.type=='EMPTY' and o.name.startswith(('Moving car','Bicycle','Motorcycle','Crossing pedestrian','Window caller','Street cat','Flying bird')):
  mass=1400 if o.name.startswith('Moving car') else 180 if o.name.startswith('Motorcycle') else 95 if o.name.startswith('Bicycle') else 70 if o.name.startswith(('Crossing','Window')) else 4 if o.name.startswith('Street cat') else .3
  proxy(o,mass)
report['excluded']=['Cameras, lights, soundtrack, clouds, decorative surfaces and rig internals: no rigid body simulation']
report['limitations']=['Kinematic actors follow authored paths and do not react dynamically to collisions','No cloth, fur, fluid or articulated wheel simulation','Physics cache not baked; local playback validation required']
s.frame_set(s.frame_start)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'physics_street.blend'),compress=True)
(root/'physics_report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
