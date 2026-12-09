#!/usr/bin/env python3
"""Build a play kit (public half only) for one scenario. Usage: build_kit.py <scenario-id>
Reads /root/trp/interim/world/{world.yaml,scenarios/<id>/scenario.yaml} and <swan>/plays/src/<id>/{renderings.yaml,effects.json}."""
import sys, os, json, shutil, yaml
here=os.path.dirname(os.path.abspath(__file__)); world=os.path.join(here, '..', 'world'); sid=sys.argv[1]
W=yaml.safe_load(open(f'{world}/world.yaml'))
sc=yaml.safe_load(open(f'{world}/scenarios/{sid}/scenario.yaml'))
kit=f'{here}/kits/{sid}'; os.makedirs(kit, exist_ok=True)
shutil.copy(f'{world}/scenarios/{sid}/scenario.yaml', kit+'/scenario.yaml')
for f in ('renderings.yaml','effects.json'):
    shutil.copy(f'{here}/src/{sid}/{f}', kit+'/'+f)
# a readable summary of the world, as the system viewer would show it
L=[f"# {W['title']} — the system as its operators see it", "", W['context']['description'], "", "## Components", ""]
for c in W['components']:
    p=c.get('props',{}); card=p.get('card',{})
    L.append(f"### {c['id']} — {c['title']} ({c['use']})")
    if card.get('purpose'): L.append(f"Purpose: {card['purpose']}")
    if card.get('owner') or p.get('team'): L.append(f"Owner: {card.get('owner') or p.get('team')}")
    if p.get('stat'): L.append(f"Status line: {p['stat']}")
    for k,v in (p.get('config') or []): L.append(f"- {k}: {v}")
    for q in card.get('quirks',[]): L.append(f"- quirk: {q}")
    L.append("")
L+=["## Connectors", ""]+[f"- {k['from']} -> {k['to']} ({k.get('kind','')})" for k in W.get('connectors',[])]
open(kit+'/world.md','w').write('\n'.join(L)+'\n')
cat=json.load(open(os.path.join(here, 'src', 'catalog.json')))   # the engine's public catalogue, shipped with its scenario-author skill
kinds={c['use'].split('/')[1].split('@')[0] for c in W['components'] if c['use'].startswith('builtin/')}
M=[f"# Failure-mode catalogue (the engine's public list, for the component kinds in this world)", ""]
for m in cat['mechanisms']:
    ks=[k for k in m['kinds'] if k in kinds]
    if ks: M.append(f"- `{m['id']}` — {m['title']} (applies to: {', '.join(m['kinds'])})")
open(kit+'/catalogue.md','w').write('\n'.join(M)+'\n')
print(kit, len(M)-3, 'failure modes')
