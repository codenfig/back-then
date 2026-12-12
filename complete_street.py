import bpy, os, sys, runpy, json, shutil
from pathlib import Path
root=Path(__file__).resolve().parent
os.environ['STREET_SKIP_INTERMEDIATE']='1'
if shutil.disk_usage(root).free < 2*1024**3:
 raise RuntimeError('Free at least 2 GiB before building; more is needed for rendering.')
base=root/'mpfb_character.blend'
dressed=root/'mpfb_dressed.blend'
if not base.exists() and not dressed.exists():
 runpy.run_path(str(root/'build_mpfb_character.py'))
# Explicit asset paths avoid guessing which installed clothes fit.
manifest=root/'wardrobe.json'
if manifest.exists():
 bpy.ops.wm.open_mainfile(filepath=str(base))
 for module in ('rigify','bl_ext.blender_org.mpfb'):
  bpy.ops.preferences.addon_enable(module=module)
 body=bpy.data.objects['Street Human']
 for item in json.loads(manifest.read_text()):
  bpy.ops.object.select_all(action='DESELECT')
  body.select_set(True);bpy.context.view_layer.objects.active=body
  path=Path(item['path']).expanduser()
  if not path.is_absolute():path=root/path
  if not path.is_file():raise FileNotFoundError(path)
  op=bpy.ops.mpfb.load_clothes
  if not op.poll():raise RuntimeError('MPFB clothing context unavailable')
  result=op(filepath=str(path))
  if 'FINISHED' not in result:raise RuntimeError(str(result))
 bpy.ops.file.pack_all()
 bpy.ops.wm.save_as_mainfile(filepath=str(dressed),compress=True)
missing=[str(root/'assets'/n) for n in ('car.glb','bicycle.glb','motorcycle.glb','cat.glb','bird.glb') if not (root/'assets'/n).is_file()]
if not dressed.exists():missing.append(str(dressed))
if missing:
 print('Missing realistic assets:',json.dumps(missing,indent=2))
 if '--strict' in sys.argv:raise RuntimeError('Realistic asset preflight failed')
runpy.run_path(str(root/'finalize_street.py'))
s=bpy.context.scene
s.render.resolution_percentage=100 if '--full-hd' in sys.argv else 50
s.render.fps=24
s.sync_mode='AUDIO_SYNC'
s.render.image_settings.file_format='FFMPEG'
s.render.ffmpeg.format='MPEG4';s.render.ffmpeg.codec='H264';s.render.ffmpeg.audio_codec='AAC'
s.render.filepath='//final_street.mp4'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'final_street.blend'),compress=True)
if '--render' in sys.argv:bpy.ops.render.render(animation=True)
