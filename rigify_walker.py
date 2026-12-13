import bpy,json
from pathlib import Path
root=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(root/'city_walk.blend'))
s=bpy.context.scene
walker=bpy.data.objects.get('Lead walking singer')
if not walker:raise RuntimeError('Run city_walk.py first')
rig=next((o for o in walker.children_recursive if o.type=='ARMATURE'),None)
if not rig:raise RuntimeError('Walking character has no armature')
required=['thigh_fk.L','thigh_fk.R','shin_fk.L','shin_fk.R','upper_arm_fk.L','upper_arm_fk.R','forearm_fk.L','forearm_fk.R']
missing=[n for n in required if n not in rig.pose.bones]
if missing:raise RuntimeError('Missing Rigify controls: '+str(missing))
meshes=[o for o in s.objects if o.type=='MESH' and any(m.type=='ARMATURE' and m.object==rig for m in o.modifiers)]
if not meshes:raise RuntimeError('No meshes bound to lead rig')
rig.name='Lead Singer Rigify'
rig.hide_viewport=False;rig.hide_set(False);rig.show_in_front=True
for o in meshes:
 o.hide_viewport=False;o.hide_render=False;o.hide_set(False)
for pb in rig.pose.bones:
 if 'IK_FK' in pb:pb['IK_FK']=1.0
for c in rig.data.collections_all:
 if any(n in c.name.lower() for n in ('fk','torso','face','head','root','fingers')):c.is_visible=True
bpy.ops.object.select_all(action='DESELECT')
rig.select_set(True);bpy.context.view_layer.objects.active=rig
s.frame_set(s.frame_start)
report={'rig':rig.name,'bones':len(rig.pose.bones),'bound_meshes':[o.name for o in meshes],'fk_controls':required,'facial_controls':[b.name for b in rig.pose.bones if any(k in b.name.lower() for k in ('jaw','lip','mouth','lid'))],'has_animation':bool(rig.animation_data and rig.animation_data.action),'limitations':['Existing FK walking action retained; no new IK foot planting or weight painting','Rigify UI requires trusted embedded scripts for custom panels','Visual deformation and lip sync require local inspection']}
if not report['has_animation']:raise RuntimeError('Lead rig has no walking action')
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'city_walk_rigify.blend'),compress=True)
(root/'walker_rig_report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
