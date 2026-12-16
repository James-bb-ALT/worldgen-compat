"""Connect Citadel configs to the installed Worldgen Compat pack, preserving user filters."""
from pathlib import Path
import json,os,shutil,zipfile,datetime
root=Path(__file__).resolve().parent
pack=Path(os.getenv('PACK',Path(os.environ['APPDATA'])/'ModrinthApp/profiles/Optimized fps'))
backup=Path(os.environ.get('WGC_BACKUP',pack/'observatory-backups'/datetime.datetime.now().strftime('worldgen-config-%Y%m%d-%H%M%S')))
changes={}
with zipfile.ZipFile(pack/'mods/worldgen_compat-2.0.0.jar') as jar:
 for name,group in json.loads((root/'build/citadel.json').read_text()).items():
  path=pack/'config/alexsmobs'/name
  data=json.loads(path.read_text(encoding='utf-8-sig'))
  tag=group[0]['value'].split(':')[1]
  assert jar.read('data/worldgen_compat/tags/worldgen/biome/'+tag+'.json')
  if group not in data['biomes']:
   data['biomes'].append(group)
   changes[path]=data
for p,data in changes.items():
 dest=backup/'config/alexsmobs'/p.name
 dest.parent.mkdir(parents=True,exist_ok=True)
 if dest.exists():raise FileExistsError(dest)
 shutil.copy2(p,dest)
for p,data in changes.items():
 temp=p.with_suffix('.json.wgc-tmp')
 with temp.open('x',encoding='utf8') as f:json.dump(data,f,indent=2);f.write('\n')
 temp.replace(p)
 assert json.loads(p.read_text())==data
print(len(changes),'configs updated')

