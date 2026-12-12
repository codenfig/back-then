"""Run with python3 acquire_assets.py. Existing assets are never overwritten."""
import json, urllib.request, struct, shutil
from pathlib import Path
root=Path(__file__).resolve().parent
assets=root/'assets';assets.mkdir(exist_ok=True)
sources={'car.glb':{'url':'https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CarConcept/glTF-Binary/CarConcept.glb','credit':'Eric Chadwick / Darmstadt Graphics Group GmbH, CC BY 4.0; Khronos logos','license':'https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept'}}
manifest=root/'asset_sources.json'
if manifest.exists():sources.update(json.loads(manifest.read_text()))
for name,source in sources.items():
 if name not in ('car.glb','bicycle.glb','motorcycle.glb','cat.glb','bird.glb'):raise ValueError(name)
 dest=assets/name
 if dest.exists():continue
 if shutil.disk_usage(assets).free<2*1024**3:raise RuntimeError('Insufficient disk space')
 tmp=dest.with_suffix('.part')
 try:
  with urllib.request.urlopen(source['url'],timeout=60) as response,tmp.open('wb') as out:
   shutil.copyfileobj(response,out)
  with tmp.open('rb') as f:magic,version,length=struct.unpack('<4sII',f.read(12))
  if magic!=b'glTF' or version!=2 or length!=tmp.stat().st_size:raise ValueError('Invalid GLB')
  tmp.replace(dest)
  print('Downloaded',name)
 finally:
  if tmp.exists():tmp.unlink()
(assets/'CREDITS.json').write_text(json.dumps(sources,indent=2))
print('Missing:',[n for n in ('car.glb','bicycle.glb','motorcycle.glb','cat.glb','bird.glb') if not (assets/n).exists()])
