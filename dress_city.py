import bpy,json,random
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
source=next((root/n for n in ('city_walk_rigify.blend','city_walk.blend') if (root/n).exists()),None)
if not source:raise RuntimeError('Build city_walk.py first')
bpy.ops.wm.open_mainfile(filepath=str(source))
s=bpy.context.scene
rng=random.Random(42)
def mat(name,c):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(*c,1);bs.inputs['Roughness'].default_value=.85
 return m
shirts=[mat('Cotton '+str(i),c) for i,c in enumerate([(.08,.16,.25),(.35,.12,.08),(.55,.48,.36),(.13,.25,.16),(.16,.16,.18)])]
pants=[mat('Trousers '+str(i),c) for i,c in enumerate([(.035,.055,.09),(.12,.10,.08),(.08,.08,.09)])]
shoes=mat('Dark footwear',(.025,.022,.02))
skin=mat('Warm skin',(.32,.19,.12))
report=[]
for rig in [o for o in s.objects if o.type=='ARMATURE' and not o.hide_render]:
 bodies=[o for o in s.objects if o.type=='MESH' and not o.hide_render and any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers)]
 if not bodies:continue
 if any('clothes' in o.name.lower() or 'shirt' in o.name.lower() for o in bodies):continue
 body=max(bodies,key=lambda o:len(o.data.vertices))
 # Build fitted garment shells from the original weighted rest mesh.
 # Region selection uses normalized rest height and deform-group names.
 z=[v.co.z for v in body.data.vertices];lo,hi=min(z),max(z)
 if hi-lo<.01:continue
 names={g.index:g.name.lower() for g in body.vertex_groups}
 def region(v):
  h=(v.co.z-lo)/(hi-lo)
  groups=[names.get(g.group,'') for g in v.groups if g.weight>.15]
  if any(any(k in n for k in ('finger','thumb','palm','hand','jaw','head','face','eye','lip')) for n in groups):return None
  if h<.085:return 'shoes'
  if h<.51:return 'pants'
  if h<.83:return 'shirt'
  return None
 body.data=body.data.copy()
 body.data.materials.clear();body.data.materials.append(skin)
 for p in body.data.polygons:p.material_index=0
 made=[]
 for kind,material in [('shirt',rng.choice(shirts)),('pants',rng.choice(pants)),('shoes',shoes)]:
  faces=[tuple(p.vertices) for p in body.data.polygons if all(region(body.data.vertices[i])==kind for i in p.vertices)]
  if not faces:continue
  ids=sorted(set(i for f in faces for i in f));mapping={v:i for i,v in enumerate(ids)}
  verts=[body.data.vertices[i].co+body.data.vertices[i].normal*.012 for i in ids]
  mesh=bpy.data.meshes.new(kind+' fitted shell');mesh.from_pydata(verts,[],[tuple(mapping[i] for i in f) for f in faces]);mesh.update()
  o=bpy.data.objects.new(rig.name+' '+kind,mesh);s.collection.objects.link(o)
  o.parent=body.parent;o.matrix_parent_inverse=body.matrix_parent_inverse.copy();o.matrix_basis=body.matrix_basis.copy()
  mesh.materials.append(material)
  for p in mesh.polygons:p.use_smooth=True
  for g in body.vertex_groups:o.vertex_groups.new(name=g.name)
  for i,old in enumerate(ids):
   for g in body.data.vertices[old].groups:o.vertex_groups[g.group].add([i],g.weight,'REPLACE')
  for src in body.modifiers:
   if src.type=='ARMATURE':
    m=o.modifiers.new(src.name,'ARMATURE');m.object=src.object;m.use_deform_preserve_volume=src.use_deform_preserve_volume
  m=o.modifiers.new('Fabric thickness','SOLIDIFY');m.thickness=.004
  made.append(kind)
 report.append({'rig':rig.name,'garments':made})
bpy.context.preferences.filepaths.save_version=0
s.render.filepath='//city_dressed.mp4'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'city_dressed.blend'),compress=True)
result={'source':source.name,'characters':len(report),'outfits':report,'limitations':['Procedural fitted shells, not MPFB wardrobe assets','Coverage, seams and clipping require visual inspection','Existing hidden characters are excluded; no cloth simulation']}
(root/'city_dressed_report.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
