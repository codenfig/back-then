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
# MPFB add_rigify_rig already generates the final rig.
rigs = [o for o in bpy.context.scene.objects if o.type == "ARMATURE"]
rig = next((o for o in rigs if o.name == "Human.rigify"), None)
if rig is None:
    rig = next((o for o in rigs if any(b.name.startswith("DEF-") and b.use_deform for b in o.data.bones)), None)
if rig is None:
    raise RuntimeError("Generated Rigify deformation rig not found")
body = bpy.data.objects.get("Street Human") or body
def bound(o):
    return any(m.type == "ARMATURE" and m.object == rig for m in o.modifiers)
def weighted(o):
    indices = {g.index for g in o.vertex_groups if g.name in rig.data.bones and rig.data.bones[g.name].use_deform}
    return sum(any(g.group in indices and g.weight > 0 for g in v.groups) for v in o.data.vertices)
print("Armatures:", [(o.name, len(o.data.bones)) for o in rigs])
print("Body modifiers:", [(m.name, m.type, getattr(getattr(m, "object", None), "name", None)) for m in body.modifiers])
if not bound(body) or not weighted(body):
    if bpy.context.object and bpy.context.object.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")
    matrix = body.matrix_world.copy()
    if weighted(body):
        mod = next((m for m in body.modifiers if m.type == "ARMATURE"), None)
        if mod is None:
            mod = body.modifiers.new("Rigify deformation", "ARMATURE")
        mod.object = rig
        body.parent = rig
        body.matrix_world = matrix
    else:
        # Save a recovery file before attempting Blender heat weights.
        bpy.ops.wm.save_as_mainfile(filepath=str(root/"mpfb_character_unbound.blend"))
        for m in list(body.modifiers):
            if m.type == "ARMATURE":
                body.modifiers.remove(m)
        body.parent = None
        body.matrix_world = matrix
        bpy.ops.object.select_all(action="DESELECT")
        body.select_set(True)
        rig.select_set(True)
        bpy.context.view_layer.objects.active = rig
        bpy.ops.object.parent_set(type="ARMATURE_AUTO")
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH" and bound(o) and weighted(o)]
if body not in meshes:
    raise RuntimeError("Body binding failed; inspect mpfb_character_unbound.blend")
print("Weighted body vertices:", weighted(body), "/", len(body.data.vertices))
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
