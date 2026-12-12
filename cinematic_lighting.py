import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parent
source=next((root/n for n in ('cinematic_street.blend','traffic_street.blend','final_street.blend') if (root/n).exists()),None)
if source is None:raise FileNotFoundError('Build street first')
bpy.ops.wm.open_mainfile(filepath=str(source))
s=bpy.context.scene
report={'source':source.name,'addons':{},'lights':{}}
# Discover actual operators, never invoke unknown third-party operators blindly.
if '--addons' in sys.argv:
 for name in ('parallume','NeonSignPro2','mistwright_lite','toonsky_lite','archcycles_studio'):
  module='bl_ext.www_blenderkit_com.'+name
  before={n:set(dir(getattr(bpy.ops,n))) for n in dir(bpy.ops) if not n.startswith('_')}
  try:
   result=bpy.ops.preferences.addon_enable(module=module)
   added={n:sorted(set(dir(getattr(bpy.ops,n)))-before.get(n,set())) for n in dir(bpy.ops) if not n.startswith('_')}
   report['addons'][module]={'enable':str(result),'operators':{n:v for n,v in added.items() if v}}
  except Exception as e:report['addons'][module]={'error':str(e)}
s.render.engine='CYCLES' if '--cycles' in sys.argv else 'CYCLES' if False else 'BLENDER_EEVEE'
if s.render.engine=='CYCLES':s.cycles.samples=32;s.cycles.use_denoising=True;s.cycles.device='CPU'
s.view_settings.view_transform='AgX'
s.view_settings.exposure=0
world=bpy.data.worlds.new('Golden hour sky');s.world=world;world.use_nodes=True
nt=world.node_tree;bg=nt.nodes.get('Background')
sky=nt.nodes.new('ShaderNodeTexSky');sky.sky_type='NISHITA';sky.sun_elevation=math.radians(9);sky.sun_rotation=math.radians(135);sky.sun_disc=False
nt.links.new(sky.outputs['Color'],bg.inputs['Color']);bg.inputs['Strength'].default_value=.25
for o in list(s.objects):
 if o.type=='LIGHT':o.hide_render=True
col=bpy.data.collections.new('Cinematic lighting');s.collection.children.link(col)
def light(name,kind,loc,power,color,target=None,parent=None):
 d=bpy.data.lights.new(name,kind);d.energy=power;d.color=color
 o=bpy.data.objects.new(name,d);col.objects.link(o);o.parent=parent;o.location=loc
 if target is not None:o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
 report['lights'][kind]=report['lights'].get(kind,0)+1
 return o
sun=light('Golden sun','SUN',(30,-20,25),2.0,(1,.66,.38),(0,30,0));sun.data.angle=math.radians(4)
fill=light('Cool sky fill','SUN',(-20,20,30),.35,(.48,.65,1),(0,0,0));fill.data.angle=.3
for y in range(5,201,16):
 for side in (-1,1):
  lamp=light('Warm street pool','POINT',(side*5,y,4.5),110,(1,.55,.23));lamp.data.shadow_soft_size=.35
for p in list(s.objects):
 if p.type=='EMPTY' and p.name.startswith('Moving car'):
  for x in (-.65,.65):
   o=light('Car headlight','SPOT',(x,1.8,.65),45,(1,.9,.72),(x,12,.1),p)
   o.data.spot_size=math.radians(42);o.data.spot_blend=.55
   o=light('Car tail light','POINT',(x,-1.8,.65),4,(1,.025,.01),parent=p);o.data.shadow_soft_size=.12
if '--fog' in sys.argv:
 bpy.ops.mesh.primitive_cube_add(size=1,location=(0,100,9))
 fog=bpy.context.object;fog.name='Atmospheric haze';fog.dimensions=(80,240,24)
 m=bpy.data.materials.new('Subtle atmospheric scattering');m.use_nodes=True
 n=m.node_tree;n.nodes.clear();out=n.nodes.new('ShaderNodeOutputMaterial');vol=n.nodes.new('ShaderNodeVolumeScatter')
 vol.inputs['Density'].default_value=.003;vol.inputs['Anisotropy'].default_value=.25
 n.links.new(vol.outputs['Volume'],out.inputs['Volume']);fog.data.materials.append(m)
s.use_nodes=True
n=s.node_tree;n.nodes.clear();rl=n.nodes.new('CompositorNodeRLayers');gl=n.nodes.new('CompositorNodeGlare');gl.glare_type='FOG_GLOW';out=n.nodes.new('CompositorNodeComposite')
n.links.new(rl.outputs['Image'],gl.inputs['Image']);n.links.new(gl.outputs['Image'],out.inputs['Image'])
s.render.resolution_percentage=50;s.render.filepath='//lit_street.mp4'
s.frame_set(s.frame_start)
report['limitations']=['Lighting uses native Blender lights and shaders; third-party addons are only enabled and inspected when requested','Lamp and headlight positions are approximate and require visual alignment','Fog is optional for performance']
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'lit_street.blend'),compress=True)
(root/'lighting_report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
