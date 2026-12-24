"""blender -b --factory-startup -P tools/blender/build.py -- [animals|props] [name ...] --out dir   (one GLB per asset; see build.sh)"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import kit
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = os.path.join(HERE, '..', '..', 'assets')
if '--out' in args: i = args.index('--out'); out = args[i + 1]; del args[i:i + 2]
sets = [a for a in args if a in ('animals', 'props')] or ['animals', 'props']; only = [a for a in args if a not in ('animals', 'props')]
for s in sets:
    m = __import__(s)
    for f, n in zip(m.ALL, m.NAMES):
        if not only or n in only: kit.export([f()], os.path.abspath(os.path.join(out, n + '.glb')))
