"""Which functions cost the most compiled size: own tokens x number of times inlined."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pinelex import clean
code = clean(open(sys.argv[1]).read())
TOK = re.compile(r'""|#[0-9A-Fa-f]{6,8}|[A-Za-z_][A-Za-z0-9_]*|\d+\.?\d*(?:e-?\d+)?|:=|==|!=|<=|>=|=>|\+=|-=|[^\s\w]')
bodies, kind, cur, glob = {}, {}, None, []
for ln in code.split('\n'):
    m = re.match(r'^(method\s+)?(\w+)\s*\([^)]*\)\s*=>(.*)$', ln)
    if m:
        cur = m.group(2); bodies[cur] = [ln]; kind[cur] = bool(m.group(1))
        if m.group(3).strip(): cur = None
        continue
    if ln and not ln[0].isspace(): cur = None
    (bodies[cur] if cur else glob).append(ln)
def calls(text):
    return {n: k for n in bodies if (k := len(re.findall((r'\.' if kind[n] else r'(?<![\w\.])') + n + r'\(', text)))}
own = {n: len(TOK.findall('\n'.join(b))) for n, b in bodies.items()}
cl = {n: calls('\n'.join(b[1:]) if len(b) > 1 else b[0].split('=>', 1)[1]) for n, b in bodies.items()}
inst = {n: 0 for n in bodies}
def walk(n, mult, d=0):
    inst[n] += mult
    for m, k in cl[n].items():
        if m != n and d < 20: walk(m, mult * k, d + 1)
for m, k in calls('\n'.join(glob)).items(): walk(m, k)
rows = sorted(((own[n] * inst[n], n, inst[n], own[n]) for n in bodies), reverse=True)
for c, n, i, o in rows[:int(sys.argv[2]) if len(sys.argv) > 2 else 25]:
    print(f"{n:14s} own={o:5d} x{i:3d} = {c}")
