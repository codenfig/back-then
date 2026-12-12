"""Run with Blender 4.5 and installed MPFB/Rigify extensions."""
import bpy
from pathlib import Path
import json
root = Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
for module in ("rigify", "bl_ext.blender_org.mpfb"):
    bpy.ops.preferences.addon_enable(module=module)
def invoke(name):
    op = getattr(bpy.ops.mpfb, name)
    if not op.poll():
        raise RuntimeError("MPFB operator unavailable in current context: "+name)
    result = op()
    if "FINISHED" not in result:
        raise RuntimeError(name+" returned "+str(result))
    print(name, result)
invoke("create_human")
body = bpy.context.view_layer.objects.active
if body is None or body.type != "MESH":
    raise RuntimeError("MPFB did not select a human mesh")
body.name = "Street Human"
invoke("add_rigify_rig")
rigs = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
if not rigs:
    raise RuntimeError("No metarig created")
meta = bpy.context.view_layer.objects.active
if meta not in rigs:
    meta = rigs[-1]
bpy.ops.object.select_all(action="DESELECT")
meta.select_set(True)
bpy.context.view_layer.objects.active = meta
invoke("generate_rigify_rig")
rigs = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
rig = next((o for o in rigs if any(b.name.startswith("DEF-") for b in o.data.bones)), None)
if rig is None:
    raise RuntimeError("Generated Rigify deformation rig not found")
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and any(m.type == "ARMATURE" and m.object == rig for m in o.modifiers)]
if not meshes:
    raise RuntimeError("No mesh bound to generated Rigify rig; inspect MPFB rig generation")
rig.name = "Street Human Rig"
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
bpy.context.view_layer.objects.active = rig
rig.asset_mark()
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(root/"mpfb_character.blend"))
report = {"rig": rig.name, "bones": len(rig.data.bones), "bound_meshes": [o.name for o in meshes]}
(root/"mpfb_character_report.json").write_text(json.dumps(report, indent=2))
print("SUCCESS", report)
