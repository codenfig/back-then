import bpy, json
from pathlib import Path
addons = list(bpy.context.preferences.addons.keys())
report = {"blender": bpy.app.version_string, "enabled_addons": addons, "operators": {}, "armatures": [], "actions": []}
for namespace in ("mpfb", "rokoko", "rsl", "blenderkit", "mh_community", "pose"):
    group = getattr(bpy.ops, namespace)
    report["operators"][namespace] = [n for n in dir(group) if not n.startswith("_")]
for obj in bpy.data.objects:
    if obj.type == "ARMATURE":
        report["armatures"].append({"name": obj.name, "bones": list(obj.data.bones.keys())})
report["actions"] = list(bpy.data.actions.keys())
out = Path(__file__).resolve().parent / "addon_report.json"
out.write_text(json.dumps(report, indent=2))
print("ADDON REPORT:", out)
