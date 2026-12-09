#!/usr/bin/env python3
"""Pack interim/world for the project upload: world.yaml and scenarios/<id>/{scenario,sealed,rubric}.yaml.
Usage: pack.py [output.zip]   (default interim/copperline-latest.zip)"""
import os, sys, zipfile
here = os.path.dirname(os.path.abspath(__file__)); world = os.path.join(here, 'world')
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'copperline-latest.zip')
names = ['world.yaml'] + [f'scenarios/{s}/{n}' for s in sorted(os.listdir(f'{world}/scenarios'))
                          for n in ('scenario.yaml', 'sealed.yaml', 'rubric.yaml')]
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for n in names:
        z.write(os.path.join(world, n), n)
print(out, os.path.getsize(out), 'bytes', len(names), 'files')
