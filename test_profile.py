"""Regression checks for the installed profile and all twelve integrations."""
import build as b
from collections import Counter
import json, zipfile

installed = b.pack/'mods'/b.jar.name
assert installed.read_bytes() == b.jar.read_bytes()
assert not list((b.pack/'mods').glob('burrowers_worldgen_compat*.jar'))
assert set.union(*b.added.values()) <= b.declared
assert all(b.added.values())
assert not any(v & b.expand('#'+k) for k,v in b.added.items())
assert {'bookofdragons','rottencreatures','bearback','endermanoverhaul','hapi'} <= {k.split(':')[0] for k in b.added}
assert {'creeperoverhaul','hedges_bestiary','knightquest','ecologics','wandering_ribbit','mutant_iceologer'} <= {k.split(':')[0] for k in b.mods_added}
for name,clause in b.config.items():
    cfg = json.loads((b.pack/'config/alexsmobs'/name).read_text())
    assert cfg['biomes'].count(clause) == 1
    assert clause[0]['value'] in b.added
for key in b.added:
    if key.startswith(('hapi:', 'endermanoverhaul:', 'bearback:')):
        assert any(t == '#'+key for rules in b.orig.values() for t,_ in rules)
for mob,rules in b.orig.items():
    old = Counter(i for t,_ in rules for i in b.expand(t))
    updated = old.copy()
    for t,_ in rules:
        if isinstance(t,str) and t.startswith('#'):
            updated.update(b.added.get(t[1:],set()))
    updated.update(b.mods_added.get(mob,set()))
    assert all(n <= max(1,old[i]) for i,n in updated.items()),mob
with zipfile.ZipFile(installed) as z:
    assert len(z.namelist()) == len(set(z.namelist()))
    for name in z.namelist():
        if '/forge/biome_modifier/' in name:
            rule = json.loads(z.read(name))
            spawner = rule['spawners']
            assert any(spawner == orig for _,orig in b.orig[spawner['type']])
            assert rule['biomes'][1:] in b.added
    for p in (b.root/'base/data/burrowers').rglob('*.json'):
        assert z.read(p.relative_to(b.root/'base').as_posix()) == p.read_bytes()
print('OK: installed JAR, all integrations, habitats, Citadel, weights and duplicates')
