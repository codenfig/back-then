"""Run with python3 acquire_assets.py. Existing assets are never overwritten."""
import json, urllib.request, struct, shutil
from pathlib import Path
root=Path(__file__).resolve().parent
assets=root/'assets';assets.mkdir(exist_ok=True)
sources={'car.glb':{'url':'https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CarConcept/glTF-Binary/CarConcept.glb','credit':'Eric Chadwick / Darmstadt Graphics Group GmbH, CC BY 4.0; Khronos logos','license':'https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept'}}
# Select public-domain models from the published catalog, not guessed file URLs.
with urllib.request.urlopen('https://raw.githubusercontent.com/mintdotgg/free-3d-models/main/catalog.json',timeout=90) as response:
 catalog=json.load(response)
def records(node):
 if isinstance(node,dict):
  if 'glbUrl' in node:yield node
  else:
   for value in node.values():yield from records(value)
 elif isinstance(node,list):
  for value in node:yield from records(value)
rows=list(records(catalog))
for filename,terms in {'car.glb':['sedan','compact car'],'bicycle.glb':['beach cruiser bicycle','mountain bicycle','road bicycle'],'motorcycle.glb':['blue street motorbike','black cruiser motorcycle'],'cat.glb':['domestic cat','tabby cat','orange cat'],'bird.glb':['pigeon','sparrow']}.items():
 if (assets/filename).exists():continue
 for term in terms:
  candidates=[row for row in rows if term in str(row.get('name',row.get('title',''))).lower()]
  if candidates:
   row=candidates[0]
   sources[filename]={'url':row['glbUrl'],'credit':'Mint Modeler, CC0 1.0','license':'https://github.com/mintdotgg/free-3d-models','model':row.get('name',row.get('title'))}
   break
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
