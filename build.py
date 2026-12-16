"""Build from the exact Optimized fps profile. Python 3.10+, standard library."""
from pathlib import Path
import zipfile,json,re,collections,os
root=Path(__file__).resolve().parent
pack=Path(os.getenv('PACK',Path(os.environ['APPDATA'])/'ModrinthApp/profiles/Optimized fps'))
os.chdir(pack)
tags=collections.defaultdict(list)
rules={}
bad=[]
def read(n,raw):
 try:d=json.loads(re.sub(r'\s+//[^\n]*','',raw.decode('utf-8-sig')))
 except:bad.append(n);return
 ns=n.split('/')[1]
 if '/tags/worldgen/biome/' in n:
  key='#'+ns+':'+n.split('/biome/')[1][:-5]
  if d.get('replace'):tags[key]=[]
  tags[key].extend(v if isinstance(v,str) else v['id'] for v in d.get('values',[]))
 elif '/biome_modifier/' in n:rules[n]=d

declared=set()
mods=sorted(p for p in Path('mods').glob('*.jar') if not p.name.startswith('worldgen_compat-'))
for p in [Path('../../meta/versions/1.20.1-47.4.28/1.20.1-47.4.28.jar'),next(Path('../../meta/libraries/net/minecraftforge/forge/1.20.1-47.4.28').glob('*universal.jar'))]+mods:
 z=zipfile.ZipFile(p)
 for n in z.namelist():
  match=re.fullmatch(r'data/([^/]+)/worldgen/biome/(.+)\.json',n)
  if match:declared.add(':'.join(match.groups()))
  if n.startswith('data/') and n.endswith('.json') and any(k in n for k in ['/tags/worldgen/biome/','/biome_modifier/']):read(n,z.read(n))
for p in Path('moonlight-global-datapacks/modpack_tweaks/data').rglob('*.json'):
 if 'biome' in str(p):read('data/'+p.as_posix().split('/data/')[-1],p.read_bytes())
def expand(t,seen=()):
 if isinstance(t,list):return set().union(*(expand(k,seen) for k in t))
 if not t.startswith('#'):return {t if ':' in t else 'minecraft:'+t}
 if t in seen:return set()
 return expand(tags.get(t,[]),seen+(t,))

assert not bad,bad
out=root/'build'
out.mkdir(exist_ok=True)
resources={p.relative_to(root/'base').as_posix():p.read_bytes() for p in (root/'base').rglob('*') if p.is_file()}
def put(path,data):
 assert path not in resources,path
 resources[path]=(json.dumps(data,indent=2)+'\n').encode()
def group(prefix):
 return lambda names:{prefix+':'+name for name in names.split()}
R=group('regions_unexplored')
T=group('terralith')
N=group('betternether')
E=group('betterend')
H=group('hybrid_aquatic')
wet=R('marsh fen bayou old_growth_bayou')|T('orchid_swamp')|{'wetland_whimsy:marsh'}
snow=R('frozen_tundra frozen_pine_taiga cold_boreal_taiga')|T('wintry_lowlands wintry_forest snowy_maple_forest snowy_cherry_grove snowy_shield siberian_taiga siberian_grove')
ice=R('icy_heights')|T('glacial_chasm frozen_cliffs')
taiga=R('pine_taiga boreal_taiga golden_boreal_taiga blackwood_taiga redwoods sparse_redwoods')|T('birch_taiga alpine_grove')
forest=R('maple_forest deciduous_forest temperate_grove magnolia_woodland autumnal_maple_forest silver_birch_forest willow_forest')|T('lavender_forest forested_highlands moonlight_grove')
desert=R('joshua_desert saguaro_desert outback')|T('ancient_sands desert_oasis desert_canyon desert_spires sandstone_valley red_oasis')
savanna=R('baobab_savanna')|T('ashen_savanna fractured_savanna savanna_slopes')
plains=R('clover_plains prairie grassland barley_fields orchard highland_fields')|T('valley_clearing steppe shield_clearing')
flowers=R('flower_fields poppy_fields')|T('blooming_valley blooming_plateau lavender_valley sakura_valley')
jungle=R('rainforest sparse_rainforest bamboo_forest tropics')|T('tropical_jungle rocky_jungle jungle_mountains')
peaks=R('mountains spires towering_cliffs')|T('rocky_mountains emerald_peaks stony_spires windswept_spires')
beach=R('grassy_beach gravel_beach')|T('gravel_beach')
river=R('muddy_river tropical_river cold_river')|T('warm_river')|H('tropical_river')
mesa=T('bryce_canyon warped_mesa white_mesa savanna_badlands')
wastes=N('gravel_desert magma_land poor_nether_grasslands')|R('blackstone_basin')
crimson=N('crimson_pinewood crimson_glowing_woods')
warped=N('old_warped_woods')
soul=N('soul_plain')
reef=H('coral_reef tropical_deep_coral_reef deep_coral_reef deep_warm_ocean')
meadow=H('red_meadow seagrass_bed')
# Extend local tags only. Do not change vanilla structure tags or biome classifications.
added={}
def extend(key,values):
 ns,name=key.split(':')
 new=values-expand('#'+key)
 if not new:return
 added[key]=new
 put(f'data/{ns}/tags/worldgen/biome/{name}.json',{'replace':False,'values':[{'id':i,'required':False} for i in sorted(new)]})
def patch(ns,mapping):
 for name,values in mapping.items():extend(ns+':'+name,values)
patch('bookofdragons',dict(
 cold=snow|ice|R('cold_deciduous_forest boreal_taiga cold_river'),frozen_heights=ice,
 marshes=wet,grasslands=plains,forests=forest,flower_valleys=flowers,taigas=taiga,
 mountains=peaks,jungles=jungle,badlands=mesa,gravel_beaches=R('gravel_beach'),
 hills=R('mauve_hills rocky_meadow highland_fields'),rocky_caves=R('redstone_caves prismachasm'),
 has_roost_barrens=desert|savanna|mesa,has_roost_cave=peaks|R('rocky_meadow chalk_cliffs'),
 has_roost_cliff=ice|R('towering_cliffs mountains spires')|T('granite_cliffs white_cliffs'),
 has_roost_glade=forest|R('redwoods rainforest'),has_roost_wetland=wet))
for mob,area in dict(frostbitten=snow|ice,glacial_hunter=snow|ice,mummy=desert,
 swampy=wet|R('fungal_fen willow_forest ancient_delta'),dead_beard=beach,burned=wastes).items():
 extend('rottencreatures:can_'+mob+'_spawn_on',area)
patch('endermanoverhaul',dict(badlands_spawns=mesa,desert_spawns=desert,swamp_spawns=wet,
 snowy_spawns=snow,ice_spikes_spawns=ice,flower_fields_spawns=flowers,
 dark_oak_spawns=R('blackwood_taiga'),windswept_hills_spawns=peaks,
 coral_spawns=reef,crimson_forest_spawns=crimson,warped_forest_spawns=warped,
 soulsand_valley_spawns=soul,nether_wastes_spawns=wastes,
 end_islands_spawns=E('flower_islets blossoming_spires crystal_mountains painted_mountains')))
patch('hapi',dict(marshes=R('fen')|{'wetland_whimsy:marsh'},swamp=R('old_growth_bayou ancient_delta'),
 rocky_beaches=R('gravel_beach')|T('gravel_beach'),cold_rivers=R('cold_river'),
 jungle=jungle-R('bamboo_forest'),tropical_rivers=H('tropical_river')))
extend('bearback:black_bear_spawns',forest|taiga)

# Forge rules are additive. Subtract all existing rules for the same entity,
# including the profile's Moonlight overrides, before copying the original weights.
orig=collections.defaultdict(list)
for path,d in rules.items():
 if d.get('type')!='forge:add_spawns':continue
 sp=d['spawners']
 for x in sp if isinstance(sp,list) else [sp]:
  orig[x['type']].append((d['biomes'],x))
mods_added={}
def spawn(ns,groups):
 for mob,area in groups.items():
  entity=ns+':'+mob
  sources=orig[entity]
  assert sources,entity
  remain=area-set().union(*(expand(t) for t,x in sources))
  if not remain:continue
  key='worldgen_compat:'+ns+'/'+mob
  extend(key,remain)
  mods_added[entity]=remain
  put('data/worldgen_compat/forge/biome_modifier/'+ns+'/'+mob+'.json',
      {'type':'forge:add_spawns','biomes':'#'+key,'spawners':sources[0][1]})
spawn('knightquest',dict(bad_patch=jungle|wastes,eldbomb=forest|taiga|snow,
 eldknight=forest|taiga|snow,fallen_knight=forest|taiga|desert,
 ghosty=forest|taiga|mesa,gremlin=wastes|crimson|warped|soul,lizzy=forest|taiga|desert,
 ratman=desert|jungle,swampman=beach|river|jungle))
spawn('hedges_bestiary',dict(burodon=snow,plombo=flowers,chub=meadow,skib=meadow,
 tearacuda=meadow,spotted_striker=reef,gild_glider=reef,
 murk=H('trench'),ferocetus=H('cold_trench trench'),zipperling=H('cold_trench trench'),
 zippermouth=H('lukewarm_trench trench'),gawk=H('frozen_trench')))
spawn('ecologics',dict(squirrel=plains,penguin=R('frozen_tundra')|T('wintry_lowlands')|H('frozen_trench')))
spawn('mutant_iceologer',dict(mutant_iceologer=snow|ice))
spawn('wandering_ribbit',dict(wandering_ribbit=forest|plains|savanna|snow))
spawn('creeperoverhaul',dict(hills_creeper=peaks,desert_creeper=desert,swamp_creeper=wet,
 snowy_creeper=snow|ice,badlands_creeper=mesa,ocean_creeper=reef,
 spruce_creeper=taiga,jungle_creeper=jungle,beach_creeper=beach))
# Citadel reads user-owned JSON, outside the resource pack. Emit only extra
# OR clauses for matching configs. Preserve all pre-existing filters.
config={}
for mob,area in dict(sugar_glider=R('silver_birch_forest')|T('birch_taiga'),
 potoo=R('blackwood_taiga'),terrapin=R('muddy_river tropical_river')|H('tropical_river'),
 platypus=R('muddy_river tropical_river')|H('tropical_river'),
 caiman=R('bayou old_growth_bayou ancient_delta'),alligator_snapping_turtle=wet,
 flutter=R('bioshroom_caves')|T('cave/underground_jungle')).items():
 file=mob+'_spawns.json'
 key='worldgen_compat:alexsmobs/'+mob
 groups=json.loads((Path('config/alexsmobs')/file).read_text())['biomes']
 for g in groups:
  matches=set(area)
  for x in g:
   if x['value']==key:matches.clear();break
   assert x['type'] in ('BIOME_TAG','REGISTRY_NAME')
   v=expand(('#' if x['type']=='BIOME_TAG' else '')+x['value'])
   matches=matches-v if x['negate'] else matches&v
  area=area-matches
 if area:
  extend(key,area)
  config[file]=[dict(type='BIOME_TAG',negate=False,value=key)]
def write(name,data):
 (out/name).write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
write('citadel.json',config)
write('coverage.json',{k:sorted(v) for k,v in added.items()})
valid=set().union(*(expand('#minecraft:is_'+dim) for dim in ('overworld','nether','end')))
missing=set.union(*added.values())-valid-declared
assert not missing,missing
print('IDs present in tags only:',sorted(set.union(*added.values())-declared))
assert len([k for k in added if k.startswith('bookofdragons:has_roost')])==5
assert len([k for k in mods_added if k.startswith('knightquest:')])==9
assert config and any(k.startswith('hapi:') for k in added)
for n,v in added.items():
 assert not (v&expand('#'+n))
 assert not any(x.startswith('minecraft:') for x in v)
for entity,area in mods_added.items():
 for t,_ in orig[entity]:assert not area&expand(t)
assert not any(n.startswith('data/minecraft/') for n in resources)
jar=out/'worldgen_compat-2.0.0.jar'
with zipfile.ZipFile(jar,'w') as z:
 for n,v in sorted(resources.items()):
  if n.endswith(('.json','.mcmeta')):json.loads(v)
  z.writestr(zipfile.ZipInfo(n),v,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(jar) as z:
 assert z.testzip() is None
 print(jar,len(added),'tags',len(mods_added),'modifiers',len(config),'Citadel configs')
 print(collections.Counter(k.split(':')[0] for k in added))

