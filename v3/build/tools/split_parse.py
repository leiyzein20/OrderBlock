"""Split the assembled file into ~120-line chunks at top-level statements, each with a v6 header,
so the slow pynescript parser can check them in parallel. Usage: split_parse.py FILE OUTDIR"""
import os, re, sys
src = open(sys.argv[1]).read().split('\n')
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    os.remove(os.path.join(out, f))
body = [l for l in src if not l.startswith('//@version') and not l.startswith('indicator(')]
chunks, cur = [], []
for l in body:
    top = l and not l[0].isspace() and not l.startswith('//')
    if top and len(cur) >= 120 and not l.startswith('else'):
        chunks.append(cur); cur = []
    cur.append(l)
chunks.append(cur)
for n, c in enumerate(chunks):
    open(f'{out}/c{n:02d}.pine', 'w').write('//@version=6\nindicator("t")\n' + '\n'.join(c) + '\n')
print(len(chunks), 'chunks')
